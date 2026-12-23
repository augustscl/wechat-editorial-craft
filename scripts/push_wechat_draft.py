#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generalized WeChat Official Account API Draft Box pusher for `wechat-editorial-craft`.
- Forces direct connection (ProxyHandler({})) so egress IP matches local broadband IP.
- Reads WECHAT_APP_ID / WECHAT_APP_SECRET from env, ~/.config/wechat-editorial-craft/.env,
  or ~/.baoyu-skills/.env in-memory only (never logs secrets).
- Auto-uploads cover (material/add_material) and every asset referenced via
  `data-asset-key="<file>"` / `data-bg-asset-key="<file>"` to mmbiz.qpic.cn (media/uploadimg).
- Rewrites <img> `src`+`data-src` and <svg> `background-image`+`data-lazy-bgimg`, strips debug
  `data-v2*` / `data-*asset-key` attrs, updates an existing draft (`draft/update`) or creates
  a new draft (`draft/add`), and verifies via `draft/get` cloud readback.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import pathlib
import re
import urllib.parse
import urllib.request
import uuid
from PIL import Image

DIRECT_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _parse_env_file(env_p: pathlib.Path) -> dict[str, str]:
    vals: dict[str, str] = {}
    if not env_p.exists():
        return vals
    for line in env_p.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s and not s.startswith("#") and "=" in s:
            k, v = s.split("=", 1)
            vals[k.strip()] = v.strip().strip("\"'")
    return vals


def load_wechat_creds() -> tuple[str, str]:
    app_id = os.environ.get("WECHAT_APP_ID", "").strip()
    app_secret = os.environ.get("WECHAT_APP_SECRET", "").strip()
    if app_id and app_secret:
        return app_id, app_secret
    candidates = [
        pathlib.Path.home() / ".config" / "wechat-editorial-craft" / ".env",
        pathlib.Path.home() / ".baoyu-skills" / ".env",
    ]
    for env_p in candidates:
        vals = _parse_env_file(env_p)
        app_id = app_id or vals.get("WECHAT_APP_ID", "")
        app_secret = app_secret or vals.get("WECHAT_APP_SECRET", "")
        if app_id and app_secret:
            return app_id, app_secret
    return app_id, app_secret


def multipart_post(url: str, field_name: str, filename: str, content_type: str, file_bytes: bytes) -> dict:
    boundary = "----WeChatEditorialDraft" + uuid.uuid4().hex
    body = bytearray()
    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(f'Content-Disposition: form-data; name="{field_name}"; filename="{filename}"\r\n'.encode("utf-8"))
    body.extend(f"Content-Type: {content_type}\r\n\r\n".encode("utf-8"))
    body.extend(file_bytes)
    body.extend(f"\r\n--{boundary}--\r\n".encode("utf-8"))
    req = urllib.request.Request(
        url, data=bytes(body), method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with DIRECT_OPENER.open(req, timeout=60) as resp:
        return json.load(resp)


def to_jpeg_under_limit(img_path: pathlib.Path, max_bytes: int = 900_000) -> bytes:
    with Image.open(img_path) as im:
        rgb = im.convert("RGB")
        buf = io.BytesIO()
        for q in (92, 86, 80, 74):
            buf = io.BytesIO()
            rgb.save(buf, format="JPEG", quality=q, optimize=True)
            if buf.tell() <= max_bytes:
                return buf.getvalue()
        return buf.getvalue()


def prepare_inline_image(img_path: pathlib.Path, max_bytes: int = 950_000) -> tuple[str, str, bytes]:
    raw = img_path.read_bytes()
    if len(raw) <= max_bytes and img_path.suffix.lower() == ".png":
        return img_path.name, "image/png", raw
    return img_path.stem + ".jpg", "image/jpeg", to_jpeg_under_limit(img_path, max_bytes=max_bytes)


def collect_asset_keys(raw_html: str) -> list[str]:
    keys = re.findall(r'data-(?:bg-)?asset-key="([^"]+)"', raw_html)
    seen: list[str] = []
    for k in keys:
        if k not in seen:
            seen.append(k)
    return seen


def rewrite_html_with_urls(raw_html: str, url_map: dict[str, str]) -> str:
    out = raw_html

    def _repl_img(m: re.Match) -> str:
        tag = m.group(0)
        km = re.search(r'data-asset-key="([^"]+)"', tag)
        if not km:
            return tag
        url = url_map[km.group(1)]
        tag = re.sub(r'src="[^"]*"', f'src="{url}" data-src="{url}"', tag, count=1)
        return tag

    out = re.sub(r"<img\b[^>]*data-asset-key=\"[^\"]+\"[^>]*>", _repl_img, out)

    def _repl_svg(m: re.Match) -> str:
        tag = m.group(0)
        km = re.search(r'data-bg-asset-key="([^"]+)"', tag)
        if not km:
            return tag
        url = url_map[km.group(1)]
        tag = re.sub(
            r"background-image:\s*url\([^)]+\)",
            f"background-image: url(&quot;{url}&quot;)",
            tag,
            count=1,
        )
        if "data-lazy-bgimg=" not in tag:
            tag = tag[:-1] + f' data-lazy-bgimg="{url}">'
        return tag

    out = re.sub(r"<svg\b[^>]*data-bg-asset-key=\"[^\"]+\"[^>]*>", _repl_svg, out)

    # Strip internal debug & mapping attributes
    out = re.sub(r'\s+data-(?:v2(?:-[a-z]+)?|(?:bg-)?asset-key)="[^"]*"', "", out)

    assert "data:image/" not in out, "Found remaining data:image/ URI (ensure every image carries data-asset-key or data-bg-asset-key)"
    assert len(out.encode("utf-8")) < 2_000_000, "Final HTML exceeds WeChat 2 MB limit"
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Push wechat-editorial-craft v2 HTML directly to WeChat Draft Box")
    parser.add_argument("--html", required=True, help="Path to pure inner HTML file")
    parser.add_argument("--title", required=True, help="Article title")
    parser.add_argument("--digest", required=True, help="Article digest (<= 120 UTF-8 bytes)")
    parser.add_argument("--cover", required=True, help="Path to 2.35:1 cover image")
    parser.add_argument("--assets-dir", required=True, help="Directory holding inline images named in data-(bg-)asset-key")
    parser.add_argument("--out", required=True, help="Output path for receipt JSON")
    parser.add_argument("--author", default=os.environ.get("WECHAT_AUTHOR", ""), help="Author name (or set WECHAT_AUTHOR)")
    parser.add_argument("--fallback-title", default="", help="Optional shorter title if API returns 45003")
    parser.add_argument("--update-media-id", default="", help="Existing draft media_id to update in-place via draft/update (falls back to draft/add)")
    parser.add_argument("--dry-run", action="store_true", help="Validate locally without calling WeChat API")
    args = parser.parse_args()

    assert len(args.digest.encode("utf-8")) <= 120, f"Digest exceeds 120 UTF-8 bytes: {len(args.digest.encode('utf-8'))}"
    raw_html = pathlib.Path(args.html).read_text(encoding="utf-8")
    assets_dir = pathlib.Path(args.assets_dir)
    keys = collect_asset_keys(raw_html)
    cover_bytes = to_jpeg_under_limit(pathlib.Path(args.cover), max_bytes=1_800_000)

    if args.dry_run:
        mock_map = {k: f"https://mmbiz.qpic.cn/mmbiz_png/mock_{i}/0?wx_fmt=png" for i, k in enumerate(keys, 1)}
        for k in keys:
            fp = assets_dir / k
            assert fp.exists(), f"Missing asset file: {fp}"
            prepare_inline_image(fp)
        rewritten = rewrite_html_with_urls(raw_html, mock_map)
        print(f"Dry-run PASSED: html_kb={len(rewritten.encode('utf-8')) / 1024:.1f}, assets={len(keys)}, cover_kb={len(cover_bytes) / 1024:.1f}")
        return

    app_id, app_secret = load_wechat_creds()
    assert app_id and app_secret, "Missing WECHAT_APP_ID / WECHAT_APP_SECRET in env or ~/.config/wechat-editorial-craft/.env"
    qs = urllib.parse.urlencode({"grant_type": "client_credential", "appid": app_id, "secret": app_secret})
    tok = json.load(DIRECT_OPENER.open(f"https://api.weixin.qq.com/cgi-bin/token?{qs}", timeout=30))
    assert "access_token" in tok, f"WeChat token error: {tok}"
    token = tok["access_token"]

    cov_res = multipart_post(
        f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={token}&type=image",
        "media", "cover.jpg", "image/jpeg", cover_bytes,
    )
    assert "media_id" in cov_res, f"Cover upload failed: {cov_res}"
    thumb_media_id = cov_res["media_id"]

    url_map: dict[str, str] = {}
    for k in keys:
        up_name, ctype, data = prepare_inline_image(assets_dir / k)
        up_res = multipart_post(
            f"https://api.weixin.qq.com/cgi-bin/media/uploadimg?access_token={token}",
            "media", up_name, ctype, data,
        )
        assert "url" in up_res, f"Inline upload failed for {k}: {up_res}"
        url_map[k] = up_res["url"].replace("http://", "https://")

    content_html = rewrite_html_with_urls(raw_html, url_map)

    def _build_article_obj(t: str) -> dict:
        return {
            "article_type": "news",
            "title": t,
            "author": args.author,
            "digest": args.digest,
            "content": content_html,
            "thumb_media_id": thumb_media_id,
            "need_open_comment": 1,
            "only_fans_can_comment": 0,
        }

    def _post_json(endpoint: str, payload: dict) -> dict:
        req = urllib.request.Request(
            f"https://api.weixin.qq.com/cgi-bin/{endpoint}?access_token={token}",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            method="POST",
            headers={"Content-Type": "application/json; charset=utf-8"},
        )
        with DIRECT_OPENER.open(req, timeout=60) as resp:
            return json.load(resp)

    used_title = args.title
    draft_id = ""
    push_mode = "created_new"

    if args.update_media_id:
        upd_payload = {
            "media_id": args.update_media_id,
            "index": 0,
            "articles": _build_article_obj(used_title),
        }
        upd_res = _post_json("draft/update", upd_payload)
        if upd_res.get("errcode") == 45003 and args.fallback_title:
            used_title = args.fallback_title
            upd_payload["articles"] = _build_article_obj(used_title)
            upd_res = _post_json("draft/update", upd_payload)
        if upd_res.get("errcode", -1) == 0:
            draft_id = args.update_media_id
            push_mode = "updated_in_place"

    if not draft_id:
        draft_res = _post_json("draft/add", {"articles": [_build_article_obj(used_title)]})
        if draft_res.get("errcode") == 45003 and args.fallback_title:
            used_title = args.fallback_title
            draft_res = _post_json("draft/add", {"articles": [_build_article_obj(used_title)]})
        assert "media_id" in draft_res, f"Draft push failed: {draft_res}"
        draft_id = draft_res["media_id"]
        push_mode = "created_new"

    rb = _post_json("draft/get", {"media_id": draft_id})
    c = rb["news_item"][0].get("content", "")
    stats = {
        "title": rb["news_item"][0].get("title"),
        "cloud_html_bytes": len(c.encode("utf-8")),
        "svg_count": len(re.findall(r"<svg\b", c, re.I)),
        "animate_count": len(re.findall(r"<animate\b", c, re.I)),
        "animateTransform_count": len(re.findall(r"<animateTransform\b", c, re.I)),
        "currentColor_count": c.count("currentColor"),
        "radial_gradient_count": c.count("radial-gradient"),
        "overflow_y_scroll_count": c.count("overflow-y"),
        "overflow_x_scroll_count": c.count("overflow-x"),
        "mmbiz_img_count": c.count("mmbiz.qpic.cn"),
        "data_lazy_bgimg_count": c.count("data-lazy-bgimg"),
        "base64_left": c.count("data:image/"),
    }

    rec = {
        "ok": True,
        "mode": push_mode,
        "draft_media_id": draft_id,
        "thumb_media_id": thumb_media_id,
        "title": used_title,
        "author": args.author,
        "digest": args.digest,
        "uploaded_inline_urls": url_map,
        "cloud_readback_verification": stats,
    }
    pathlib.Path(args.out).write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(rec, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
