#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reusable modular component library, dark-mode-safe HTML/SMIL-SVG builder, preview shell,
and editorial/WeChat DOM linter for the `wechat-editorial-craft` v2.1 standard.
"""
from __future__ import annotations

import argparse
import base64
from datetime import datetime
import html
import json
import os
import re
from io import BytesIO
from pathlib import Path
from PIL import Image

BANNED_LITERAL = [
    "——", "—", "然而", "因此", "综上所述", "值得注意的是", "需要强调的是",
    "首先", "其次", "最后", "赋能", "助力", "深度", "全面", "闭环",
    "抓手", "颗粒度", "底层逻辑", "心智", "居然", "震惊", "颠覆",
]

BANNED_REGEX = [
    r"不是.{0,30}而是",
    r"并非.{0,30}而是",
    r"不仅.{0,30}而且",
]


def load_local_privacy_rules() -> tuple[list[str], str | None]:
    """Load optional user-configured local privacy tokens/regex outside the repo."""
    env_path = os.environ.get("WECHAT_EDITORIAL_PRIVACY_FILE", "").strip()
    rule_path = Path(env_path).expanduser() if env_path else (
        Path.home() / ".config" / "wechat-editorial-craft" / "privacy_rules.json"
    )
    if not rule_path.exists():
        return [], None
    try:
        data = json.loads(rule_path.read_text(encoding="utf-8"))
        tokens = [str(t) for t in data.get("tokens", []) if str(t).strip()]
        price_regex = data.get("price_regex") or None
        return tokens, price_regex
    except Exception:
        return [], None


def img_uri(fp: Path | str, compact_jpeg: bool = False, max_w: int = 1600, quality: int = 84) -> str:
    p = Path(fp)
    if not compact_jpeg:
        ext = p.suffix.lower().lstrip(".")
        mime = "image/jpeg" if ext in ("jpg", "jpeg") else "image/png"
        return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")
    im = Image.open(p).convert("RGB")
    if im.width > max_w:
        nh = round(im.height * max_w / im.width)
        im = im.resize((max_w, nh), Image.Resampling.LANCZOS)
    buf = BytesIO()
    im.save(buf, format="JPEG", quality=quality, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def dot_hl(text: str) -> str:
    """WeChat Dark-Mode friendly halftone dot-grid highlight."""
    return (
        '<span data-v2="hl-dot" style="color: rgb(17, 24, 39); font-weight: 600; padding: 1px 3px; '
        'background: radial-gradient(rgba(148, 163, 184, 0.45) 0.75px, rgba(255, 255, 255, 0) 0.95px) '
        '0px 0px / 3.6px 3.6px; -webkit-box-decoration-break: clone; '
        f'box-decoration-break: clone;">{text}</span>'
    )


def ul_hl(text: str) -> str:
    """WeChat Dark-Mode friendly 1px currentColor bottom underline."""
    return (
        '<span data-v2="hl-ul" style="color: rgb(17, 24, 39); font-weight: 600; '
        'border-bottom: 1px solid currentColor; padding-bottom: 2px; '
        '-webkit-box-decoration-break: clone; box-decoration-break: clone;">'
        f"{text}</span>"
    )


def contrast_ul(text: str) -> str:
    """Subtle coral-red underline strictly for pitfalls, negations, or contrast points."""
    return (
        '<span data-v2="hl-contrast" style="color: rgb(17, 24, 39); font-weight: 600; '
        'border-bottom: 1.5px solid rgba(239, 68, 68, 0.65); padding-bottom: 2px; '
        '-webkit-box-decoration-break: clone; box-decoration-break: clone;">'
        f"{text}</span>"
    )


def strike_old(text: str) -> str:
    """Muted strikethrough for retired habits or deprecated approaches."""
    return (
        '<span data-v2="strike-old" style="color: rgb(156, 163, 175); '
        f'text-decoration: line-through;">{html.escape(text)}</span>'
    )


def bare_code(text: str) -> str:
    """Clean bare Menlo inline code/English token without boxy pill clutter."""
    return (
        '<span style="font-family: Menlo, &quot;SF Mono&quot;, Consolas, &quot;Courier New&quot;, monospace; '
        'font-size: 13.5px; color: rgb(17, 24, 39); letter-spacing: 0px;">'
        f"{html.escape(text)}</span>"
    )


def wrap_p(inner_html: str, mb: int = 17) -> str:
    """v2 body paragraph: 15px / weight 400 / #2C3440 / line-height 1.9."""
    return (
        '<section style="padding: 0px 12px;">'
        f'<p style="margin: 0px 0px {mb}px; font-size: 15px; font-weight: 400; '
        'line-height: 1.9; letter-spacing: 0.4px; color: rgb(44, 52, 64); text-align: justify;">'
        f"{inner_html}</p></section>"
    )


def make_inline_vector_svg(
    phrase: str,
    glyph_info: dict,
    icon_inner: str,
    sparkle_xy: tuple[float, float],
    dur: str = "5.8s",
    begin: str = "0s",
) -> str:
    """CoreText Bezier <path> inline micro-SVG (64% text dwell / 34% icon flash, dark-mode safe)."""
    w = int(glyph_info["width"])
    h = int(glyph_info["height"])
    d_path = glyph_info["d"]
    cx = w / 2.0
    cy = h / 2.0
    sx, sy = sparkle_xy
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" data-v2="inline-svg" data-v2-transparent="1" '
        'style="display: inline-block; vertical-align: -5.4px; overflow: visible; margin: 0px 1px; color: rgb(17, 24, 39);" '
        f'role="img" aria-label="{html.escape(phrase)}">'
        '<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
        'keyTimes="0;0.31;0.35;0.64;0.68;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="{dur}" begin="{begin}" repeatCount="indefinite"></animate>'
        f'<g transform="translate({cx:.1f} {cy:.1f})">'
        '<g>'
        '<animateTransform attributeName="transform" type="scale" '
        'values="0.5 0.5;0.5 0.5;1.08 1.08;1 1;1 1;0.45 0.45;0.45 0.45" '
        'keyTimes="0;0.31;0.37;0.41;0.62;0.67;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.23 1 0.32 1;0.45 0 0.55 1;0.45 0 0.55 1;0.55 0 0.85 0.45;0.45 0 0.55 1" '
        f'dur="{dur}" begin="{begin}" repeatCount="indefinite"></animateTransform>'
        f'<g transform="translate(-{cx:.1f} -{cy:.1f})">'
        f'<ellipse cx="{cx:.1f}" cy="{h - 2.0:.1f}" rx="{min(18, w * 0.25):.1f}" ry="1.5" '
        'fill="currentColor" fill-opacity="0.16"></ellipse>'
        f"{icon_inner}"
        f'<g transform="translate({sx:.1f} {sy:.1f})">'
        '<g>'
        '<animateTransform attributeName="transform" type="scale" '
        'values="0;0;1.25;1;1;0;0" keyTimes="0;0.52;0.56;0.59;0.63;0.67;1" '
        'calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.23 1 0.32 1;0.45 0 0.55 1;0.45 0 0.55 1;0.55 0 0.85 0.45;0.45 0 0.55 1" '
        f'dur="{dur}" begin="{begin}" repeatCount="indefinite"></animateTransform>'
        '<path d="M0 -3.2 Q0.5 -0.5 3.2 0 Q0.5 0.5 0 3.2 Q-0.5 0.5 -3.2 0 Q-0.5 -0.5 0 -3.2 Z" fill="#0DA77D"></path>'
        "</g></g></g></g></g></g>"
        '<g opacity="1">'
        '<animate attributeName="opacity" values="1;1;0;0;1;1" '
        'keyTimes="0;0.30;0.34;0.66;0.70;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="{dur}" begin="{begin}" repeatCount="indefinite"></animate>'
        f'<g transform="translate({cx:.1f} {cy:.1f})">'
        '<g>'
        '<animateTransform attributeName="transform" type="scale" '
        'values="1 1;1 1;0.35 0.35;0.35 0.35;1.05 1.05;1 1;1 1" '
        'keyTimes="0;0.28;0.34;0.66;0.72;0.76;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.7 0 0.84 0;0.45 0 0.55 1;0.16 1 0.3 1;0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="{dur}" begin="{begin}" repeatCount="indefinite"></animateTransform>'
        f'<g transform="translate(-{cx:.1f} -{cy:.1f})">'
        f'<path d="{d_path}" fill="currentColor"></path>'
        "</g></g></g></g></svg>"
    )


def make_badge_heading(left_lbl: str, right_lbl: str, heading: str) -> str:
    return (
        '<section style="padding: 0px 12px;" data-v2="badge-heading">'
        '<section style="margin: 30px 0px 12px;">'
        '<section style="line-height: 0; margin-bottom: 7px;">'
        '<section style="display: inline-flex;">'
        '<section style="display: flex; border: 1px solid rgb(229, 231, 235); border-radius: 4px; overflow: hidden;">'
        '<p style="margin: 0px; font-size: 10px; font-weight: 700; line-height: 1; '
        'background: rgb(243, 244, 246); color: rgb(156, 163, 175); padding: 4px 6px;">'
        f"{html.escape(left_lbl)}</p>"
        '<p style="margin: 0px; font-family: Menlo, &quot;SF Mono&quot;, Consolas, &quot;Courier New&quot;, monospace; '
        'font-size: 10px; font-weight: 700; line-height: 1; background: rgb(255, 255, 255); '
        f'color: rgb(17, 24, 39); padding: 4px 7px;">{html.escape(right_lbl)}</p>'
        "</section></section></section>"
        '<p style="margin: 0px; font-size: 16px; font-weight: 800; color: rgb(17, 24, 39); '
        f'line-height: 1.55; letter-spacing: 0.4px;">{html.escape(heading)}</p>'
        "</section></section>"
    )


def make_lead_quote_card(quote_text: str, attribution: str = "") -> str:
    """Airy light-paper thesis / quote callout with left emerald accent bar (no dashed box)."""
    attr_html = (
        '<p style="margin: 8px 0px 0px; font-size: 12px; color: rgb(107, 114, 128); '
        f'line-height: 1.5; text-align: right;">{html.escape(attribution)}</p>'
        if attribution
        else ""
    )
    return (
        '<section style="padding: 0px 12px;" data-v2="quote-card">'
        '<section style="margin: 18px 0px 22px; background: rgb(249, 250, 251); '
        'border: 1px solid rgb(229, 231, 235); border-left: 3px solid rgb(13, 167, 125); '
        'border-radius: 6px; padding: 14px 16px;">'
        '<p style="margin: 0px; font-size: 14.5px; font-weight: 600; color: rgb(17, 24, 39); '
        f'line-height: 1.85; text-align: justify;">{html.escape(quote_text)}</p>'
        f"{attr_html}"
        "</section></section>"
    )


def make_numbered_steps(items: list[tuple[str, str]]) -> str:
    """Clean numbered action checklist (flex badge + bold lead + readable body)."""
    rows: list[str] = []
    for idx, (title, desc) in enumerate(items, 1):
        mb = 0 if idx == len(items) else 14
        rows.append(
            f'<section style="display: flex; align-items: flex-start; gap: 11px; margin: 0px 0px {mb}px;">'
            '<section style="width: 22px; height: 22px; border-radius: 5px; background: rgb(31, 41, 55); '
            'flex-shrink: 0; margin-top: 2px; display: flex; align-items: center; justify-content: center;">'
            '<p style="margin: 0px; font-family: Menlo, &quot;SF Mono&quot;, Consolas, monospace; '
            f'font-size: 11px; font-weight: 700; color: rgb(255, 255, 255); line-height: 1;">{idx}</p>'
            "</section>"
            '<section style="flex: 1 1 0%; min-width: 0px;">'
            '<p style="margin: 0px 0px 3px; font-size: 14.5px; font-weight: 700; '
            f'color: rgb(17, 24, 39); line-height: 1.55;">{html.escape(title)}</p>'
            '<p style="margin: 0px; font-size: 14px; font-weight: 400; color: rgb(75, 85, 99); '
            f'line-height: 1.8; text-align: justify;">{html.escape(desc)}</p>'
            "</section></section>"
        )
    return (
        '<section style="padding: 0px 12px;" data-v2="step-list">'
        '<section style="margin: 18px 0px 22px; background: rgb(249, 250, 251); '
        'border: 1px solid rgb(229, 231, 235); border-radius: 8px; padding: 16px 16px;">'
        + "".join(rows)
        + "</section></section>"
    )


def make_comparison_table(headers: list[str], rows: list[list[str]], caption: str = "") -> str:
    """Minimalist light-paper comparison matrix (mobile-wrap safe, dark-mode safe)."""
    col_n = max(1, len(headers))
    first_w = "28%" if col_n == 3 else (f"{100 // col_n}%")
    other_w = "36%" if col_n == 3 else (f"{100 // col_n}%")

    def _col_style(ci: int) -> str:
        w = first_w if ci == 0 else other_w
        return f"width: {w}; flex: 0 0 {w}; min-width: 0px; box-sizing: border-box; padding: 9px 10px;"

    head_cells = "".join(
        f'<section style="{_col_style(ci)}">'
        '<p style="margin: 0px; font-size: 12px; font-weight: 700; color: rgb(17, 24, 39); '
        f'line-height: 1.45; overflow-wrap: anywhere;">{html.escape(h)}</p></section>'
        for ci, h in enumerate(headers)
    )
    body_rows: list[str] = []
    for ri, row in enumerate(rows):
        bg = "rgb(255, 255, 255)" if ri % 2 == 0 else "rgb(249, 250, 251)"
        cells = "".join(
            f'<section style="{_col_style(ci)}">'
            f'<p style="margin: 0px; font-size: 12.5px; font-weight: {600 if ci == 0 else 400}; '
            f'color: {"rgb(17, 24, 39)" if ci == 0 else "rgb(55, 65, 81)"}; '
            f'line-height: 1.65; overflow-wrap: anywhere;">{html.escape(cell)}</p></section>'
            for ci, cell in enumerate(row[:col_n])
        )
        body_rows.append(
            f'<section style="display: flex; align-items: stretch; background: {bg}; '
            f'border-top: 1px solid rgb(229, 231, 235);">{cells}</section>'
        )
    cap_html = (
        '<p style="margin: 7px 0px 0px; font-size: 11px; color: rgb(156, 163, 175); '
        f'line-height: 1.5; text-align: center;">{html.escape(caption)}</p>'
        if caption
        else ""
    )
    return (
        '<section style="padding: 0px 12px;" data-v2="editorial-table">'
        '<section style="margin: 18px 0px 22px;">'
        '<section style="border: 1px solid rgb(229, 231, 235); border-radius: 8px; overflow: hidden;">'
        '<section style="display: flex; align-items: stretch; background: rgb(243, 244, 246); '
        f'border-top: 2px solid rgb(13, 167, 125);">{head_cells}</section>'
        + "".join(body_rows)
        + "</section>"
        + cap_html
        + "</section></section>"
    )


def make_timeline_list(events: list[tuple[str, str, str]]) -> str:
    """Chronological milestone rail with emerald node dots (tag/time, title, concise detail)."""
    nodes: list[str] = []
    for idx, (stamp, title, detail) in enumerate(events):
        is_last = idx == len(events) - 1
        border_l = "none" if is_last else "1px solid rgba(148, 163, 184, 0.45)"
        pb = "0px" if is_last else "16px"
        nodes.append(
            '<section style="display: flex; align-items: stretch;">'
            '<section style="width: 18px; flex-shrink: 0; display: flex; flex-direction: column; align-items: center;">'
            '<section style="width: 8px; height: 8px; border-radius: 50%; background: rgb(13, 167, 125); '
            'margin-top: 6px; flex-shrink: 0;"></section>'
            f'<section style="flex: 1 1 0%; width: 0px; border-left: {border_l}; margin-top: 4px;"></section>'
            "</section>"
            f'<section style="flex: 1 1 0%; min-width: 0px; padding: 0px 0px {pb} 10px;">'
            '<p style="margin: 0px 0px 2px; font-family: Menlo, &quot;SF Mono&quot;, Consolas, monospace; '
            f'font-size: 10.5px; font-weight: 700; color: rgb(13, 167, 125); line-height: 1.4;">{html.escape(stamp)}</p>'
            '<p style="margin: 0px 0px 3px; font-size: 14.5px; font-weight: 700; color: rgb(17, 24, 39); '
            f'line-height: 1.5;">{html.escape(title)}</p>'
            '<p style="margin: 0px; font-size: 14px; font-weight: 400; color: rgb(75, 85, 99); '
            f'line-height: 1.8; text-align: justify;">{html.escape(detail)}</p>'
            "</section></section>"
        )
    return (
        '<section style="padding: 0px 12px;" data-v2="timeline">'
        '<section style="margin: 18px 0px 22px; padding: 4px 2px;">'
        + "".join(nodes)
        + "</section></section>"
    )


def make_clean_image(img_src: str, alt: str = "", caption: str = "", asset_key: str = "") -> str:
    """Adaptive standalone image: never stretches small images blurry; omits empty caption."""
    ak = f' data-asset-key="{html.escape(asset_key)}"' if asset_key else ""
    cap_html = (
        '<p style="margin: 8px 0px 0px; font-size: 12px; color: rgb(156, 163, 175); '
        f'line-height: 1.5; text-align: center;">{html.escape(caption)}</p>'
        if caption.strip()
        else ""
    )
    return (
        '<section style="padding: 0px 12px;" data-v2="clean-image">'
        '<section style="margin: 16px 0px 22px; text-align: center;">'
        f'<img src="{img_src}" alt="{html.escape(alt)}"{ak} '
        'style="display: block; max-width: 100%; height: auto; margin: 0px auto; '
        'border-radius: 6px; border: 1px solid rgb(229, 231, 235);">'
        f"{cap_html}"
        "</section></section>"
    )


def _three_dots_svg() -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="34" height="10" viewBox="0 0 34 10" '
        'data-v2-transparent="1" style="display: block; color: rgb(17, 24, 39);" role="img" aria-label="窗口控制点">'
        '<circle cx="5" cy="5" r="3.6" fill="currentColor"></circle>'
        '<circle cx="17" cy="5" r="3.6" fill="#9CA3AF"></circle>'
        '<circle cx="29" cy="5" r="3.6" fill="#D1D5DB"></circle>'
        "</svg>"
    )


def make_browser_card(url_text: str, img_src: str, alt: str, asset_key: str = "") -> str:
    ak = f' data-asset-key="{html.escape(asset_key)}"' if asset_key else ""
    return (
        '<section style="padding: 0px 12px;" data-v2="browser-card">'
        '<section style="margin: 16px 0px 22px;">'
        '<section style="border: 1px solid rgb(229, 231, 235); border-radius: 8px; overflow: hidden;">'
        '<section style="display: flex; align-items: center; padding: 8px 10px; '
        'background: rgb(243, 244, 246); border-bottom: 1px solid rgb(229, 231, 235);">'
        f'<section style="line-height: 0; flex-shrink: 0;">{_three_dots_svg()}</section>'
        '<section style="flex: 1 1 0%; min-width: 0px; margin-left: 8px; '
        'background: rgb(255, 255, 255); border-radius: 4px; padding: 3px 8px;">'
        '<p style="margin: 0px; font-family: Menlo, &quot;SF Mono&quot;, Consolas, &quot;Courier New&quot;, monospace; '
        'font-size: 10px; color: rgb(156, 163, 175); line-height: 1.3; overflow: hidden; '
        f'text-overflow: ellipsis; white-space: nowrap;">{html.escape(url_text)}</p>'
        "</section></section>"
        '<section style="line-height: 0;">'
        f'<img src="{img_src}" alt="{html.escape(alt)}"{ak} '
        'style="display: block; width: 100%; height: auto; margin: 0px; padding: 0px;">'
        "</section></section></section></section>"
    )


def make_hscroll_gallery(
    tag_text: str,
    img_src: str,
    alt: str,
    width_px: int = 1020,
    hint: str = "← 拖动看全图 →",
    asset_key: str = "",
) -> str:
    ticks = [
        f'<rect x="{x}" y="0" width="1" height="7" fill="currentColor"></rect>'
        if x % 50 == 0
        else f'<rect x="{x}" y="0" width="1" height="4" fill="#9CA3AF" fill-opacity="0.5"></rect>'
        for x in range(0, width_px + 1, 10)
    ]
    labels = [
        (2, "0%", "start"),
        (round(width_px * 0.25), "25%", "middle"),
        (round(width_px * 0.50), "50%", "middle"),
        (round(width_px * 0.75), "75%", "middle"),
        (width_px - 2, "100%", "end"),
    ]
    lbl_svg = "".join(
        f'<text x="{lx}" y="17" text-anchor="{anch}" font-family="Menlo, Consolas, monospace" '
        f'font-size="8.5" fill="#9CA3AF">{txt}</text>'
        for lx, txt, anch in labels
    )
    ruler_svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width_px}" height="20" viewBox="0 0 {width_px} 20" '
        'data-v2-transparent="1" style="display: block; margin-top: 4px; color: rgb(17, 24, 39);" '
        f'role="img" aria-label="横向滚动刻度尺">{"".join(ticks)}{lbl_svg}</svg>'
    )
    ak = f' data-asset-key="{html.escape(asset_key)}"' if asset_key else ""
    return (
        '<section style="padding: 0px 12px;" data-v2="hscroll-gallery">'
        '<section style="margin: 16px 0px 22px;">'
        '<section style="display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 8px;">'
        '<span style="display: inline-block; background: rgb(17, 24, 39); color: rgb(255, 255, 255); '
        'font-family: &quot;Avenir Next&quot;, &quot;Helvetica Neue&quot;, Roboto, Arial, sans-serif; '
        'font-size: 10px; font-weight: 700; letter-spacing: 1px; padding: 3px 7px; line-height: 1.3;">'
        f"{html.escape(tag_text)}</span>"
        '<p style="margin: 0px; font-size: 11px; color: rgb(156, 163, 175); line-height: 1; '
        f'letter-spacing: 0.5px; white-space: nowrap;">{html.escape(hint)}</p>'
        "</section>"
        '<section data-v2="hscroll-viewport" style="display: flex; align-items: flex-start; overflow-x: scroll; -webkit-overflow-scrolling: touch;">'
        f'<section style="flex-shrink: 0; width: {width_px + 2}px; margin-right: 0px;">'
        '<section style="border: 1px solid rgb(229, 231, 235); line-height: 0;">'
        f'<img src="{img_src}" alt="{html.escape(alt)}"{ak} '
        f'style="display: block; width: {width_px}px; height: auto; margin: 0px; padding: 0px;">'
        "</section>"
        f"{ruler_svg}"
        "</section></section></section></section>"
    )


def make_dark_terminal_card(
    label_left: str,
    label_right: str,
    screen_svg: str,
    pill_right: str,
    caption: str = "",
) -> str:
    battery_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="22" height="10" viewBox="0 0 22 10" '
        'style="display: block; flex-shrink: 0;" role="img" aria-label="电量">'
        '<rect x="0.5" y="0.5" width="18" height="9" rx="2" fill="none" stroke="#9CA3AF"></rect>'
        '<rect x="2.5" y="2.5" width="12" height="5" rx="1" fill="#9CA3AF"></rect>'
        '<rect x="19.5" y="3" width="2" height="4" rx="1" fill="#9CA3AF"></rect>'
        "</svg>"
    )
    heights = [3, 5, 8, 12, 15, 13, 10, 12, 16, 18, 14, 9, 6, 4, 2]
    spec_bars = "".join(
        f'<rect x="{i * 3}" y="{18 - h}" width="2.2" height="{h}" '
        f'fill="#FFFFFF" fill-opacity="{0.35 + i * 0.03:.2f}"></rect>'
        for i, h in enumerate(heights)
    )
    spectrum_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="46" height="18" viewBox="0 0 46 18" '
        f'style="display: block; flex-shrink: 0;" role="img" aria-label="频谱">{spec_bars}</svg>'
    )
    cap_html = (
        '<p style="margin: 6px 0px 0px; font-size: 10.5px; color: rgb(178, 178, 178); '
        f'line-height: 1.5; text-align: center;">{html.escape(caption)}</p>'
        if caption
        else ""
    )
    return (
        '<section style="padding: 0px 12px;" data-v2="dark-monitor">'
        '<section style="margin: 18px 0px 22px;">'
        '<section style="background: rgb(15, 17, 21); border-radius: 10px; overflow: hidden; padding: 0px 6px;">'
        '<section style="display: flex; align-items: center; justify-content: space-between; padding: 7px 10px;">'
        '<section style="display: flex; align-items: center;">'
        '<p style="margin: 0px 10px 0px 0px; font-family: Menlo, &quot;SF Mono&quot;, Consolas, &quot;Courier New&quot;, monospace; '
        f'font-size: 9px; color: rgb(255, 255, 255); letter-spacing: 1.5px; line-height: 1.4; font-weight: 700; flex-shrink: 0;">{html.escape(label_left)}</p>'
        '<p style="margin: 0px; font-family: Menlo, &quot;SF Mono&quot;, Consolas, &quot;Courier New&quot;, monospace; '
        f'font-size: 9px; color: rgb(156, 163, 175); letter-spacing: 0.6px; line-height: 1.4;">{html.escape(label_right)}</p>'
        "</section>"
        f"{battery_svg}"
        "</section>"
        f'<section style="line-height: 0;">{screen_svg}</section>'
        '<section style="display: flex; align-items: center; justify-content: space-between; padding: 7px 10px 8px;">'
        f'<section style="line-height: 0; margin-right: 10px; flex-shrink: 0;">{spectrum_svg}</section>'
        '<p style="margin: 0px; font-family: Menlo, &quot;SF Mono&quot;, Consolas, &quot;Courier New&quot;, monospace; '
        'font-size: 8px; color: rgb(15, 17, 21); background: rgb(156, 163, 175); padding: 2px 6px; '
        f'border-radius: 3px; letter-spacing: 1px; line-height: 1.4; font-weight: 700; flex-shrink: 0;">{html.escape(pill_right)}</p>'
        "</section></section>"
        f"{cap_html}"
        "</section></section>"
    )


def make_mouse_click_svg_card(
    url_text: str,
    bg_src: str,
    viewbox_h: int,
    hl_box: tuple[int, int, int, int],
    pill_box: tuple[int, int, int, int],
    pill_text: str,
    cursor_from: tuple[int, int],
    cursor_to: tuple[int, int],
    asset_key: str = "",
    dur: str = "5.5s",
) -> str:
    hx, hy, hw, hh = hl_box
    px, py, pw, ph = pill_box
    fx, fy = cursor_from
    tx, ty = cursor_to
    bg_ak = f' data-bg-asset-key="{html.escape(asset_key)}"' if asset_key else ""
    svg_body = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="100%" viewBox="0 0 1000 {viewbox_h}" '
        f'data-v2="mouse-click-svg"{bg_ak} '
        f"style=\"display: block; background-image: url('{bg_src}'); background-size: cover; "
        'background-position: center center; background-repeat: no-repeat;" '
        'role="img" aria-label="动态鼠标点击高亮演示">'
        f'<rect x="0" y="0" width="1000" height="{viewbox_h}" fill="#FFFFFF" fill-opacity="0"></rect>'
        '<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.43;0.49;0.84;0.90;1" dur="{dur}" repeatCount="indefinite"></animate>'
        f'<rect x="{hx}" y="{hy}" width="{hw}" height="{hh}" rx="10" fill="#34D399" fill-opacity="0.11" stroke="#0DA77D" stroke-width="3.5"></rect>'
        f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="{ph // 2}" fill="#0DA77D"></rect>'
        f'<circle cx="{px + 24}" cy="{py + ph // 2}" r="5" fill="#FFFFFF"></circle>'
        f'<text x="{px + 38}" y="{py + ph // 2 + 5}" font-family="&quot;PingFang SC&quot;, -apple-system, sans-serif" '
        f'font-size="15.5" font-weight="700" fill="#FFFFFF">{html.escape(pill_text)}</text>'
        "</g>"
        f'<g transform="translate({tx} {ty})">'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="{fx} {fy};{fx} {fy};{tx} {ty};{tx} {ty};{fx} {fy}" '
        'keyTimes="0;0.08;0.34;0.92;1" calcMode="spline" '
        'keySplines="0.65 0 0.35 1;0.65 0 0.35 1;0.65 0 0.35 1;0.65 0 0.35 1" '
        f'dur="{dur}" repeatCount="indefinite"></animateTransform>'
        '<g>'
        f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.06;0.84;0.90;1" dur="{dur}" repeatCount="indefinite"></animate>'
        '<g>'
        f'<animateTransform attributeName="transform" type="scale" values="1;1;0.82;1;1" keyTimes="0;0.38;0.42;0.48;1" dur="{dur}" repeatCount="indefinite"></animateTransform>'
        '<path d="M0 0 V48 L12 37 L20.5 55.5 L29 51.8 L20.5 33.5 H36.5 Z" '
        'fill="#FFFFFF" stroke="#111827" stroke-width="2.8" stroke-linejoin="round"></path>'
        "</g></g></g></svg>"
    )
    return (
        '<section style="padding: 0px 12px;" data-v2="mouse-click-card">'
        '<section style="margin: 16px 0px 22px;">'
        '<section style="border: 1px solid rgb(229, 231, 235); border-radius: 8px; overflow: hidden;">'
        '<section style="display: flex; align-items: center; padding: 8px 10px; '
        'background: rgb(243, 244, 246); border-bottom: 1px solid rgb(229, 231, 235);">'
        f'<section style="line-height: 0; flex-shrink: 0;">{_three_dots_svg()}</section>'
        '<section style="flex: 1 1 0%; min-width: 0px; margin-left: 8px; '
        'background: rgb(255, 255, 255); border-radius: 4px; padding: 3px 8px;">'
        '<p style="margin: 0px; font-family: Menlo, &quot;SF Mono&quot;, Consolas, &quot;Courier New&quot;, monospace; '
        f'font-size: 10px; color: rgb(156, 163, 175); line-height: 1.3;">{html.escape(url_text)}</p>'
        "</section></section>"
        f'<section style="line-height: 0;">{svg_body}</section>'
        "</section></section></section>"
    )


def make_scrollable_drawer(tag: str, title: str, lines: list[str], height_px: int = 280) -> str:
    """Use ONLY when the article truly has >=10 lines of long prompt, config, or log."""
    line_count = len(lines)
    char_count = sum(len(re.sub(r"\s+", "", ln)) for ln in lines)
    body_ps = "".join(
        '<p style="margin: 0px 0px 8px; font-size: 12.5px; color: rgb(55, 65, 81); '
        f'line-height: 1.9; text-align: left; overflow-wrap: anywhere;">{html.escape(ln).replace("  ", "　")}</p>'
        for ln in lines
    )
    return (
        '<section style="padding: 0px 12px;" data-v2="prompt-drawer">'
        '<section style="margin: 24px 0px 22px;">'
        '<section style="background: rgb(249, 250, 251); border: 1px solid rgb(229, 231, 235); '
        'border-radius: 8px; overflow: hidden;">'
        '<section style="display: flex; align-items: center; justify-content: space-between; gap: 8px; '
        'padding: 10px 14px 9px; border-bottom: 1px solid rgb(229, 231, 235);">'
        '<section style="display: flex; align-items: center; min-width: 0px;">'
        '<span style="display: inline-block; background: rgb(17, 24, 39); color: rgb(255, 255, 255); '
        'font-family: &quot;Avenir Next&quot;, &quot;Helvetica Neue&quot;, Roboto, Arial, sans-serif; '
        'font-size: 10px; font-weight: 700; letter-spacing: 1px; padding: 2px 6px; border-radius: 3px; '
        f'line-height: 1.4; flex-shrink: 0;">{html.escape(tag)}</span>'
        '<p style="margin: 0px 0px 0px 8px; font-size: 13px; font-weight: 700; color: rgb(17, 24, 39); '
        f'line-height: 1.4;">{html.escape(title)}</p>'
        "</section>"
        '<p style="margin: 0px; font-size: 11px; color: rgb(156, 163, 175); line-height: 1; '
        'letter-spacing: 0.5px; white-space: nowrap;">上下滑动 ↕</p>'
        "</section>"
        f'<section data-v2="drawer-scroll-body" style="height: {height_px}px; overflow-y: scroll; '
        f'box-sizing: border-box; padding: 14px 16px 8px;">{body_ps}</section>'
        '<section style="display: flex; justify-content: space-between; border-top: 1px solid rgb(229, 231, 235); '
        'padding: 7px 14px 8px; background: rgb(255, 255, 255);">'
        '<p style="margin: 0px; font-size: 11px; color: rgb(156, 163, 175); line-height: 1.5; '
        f'text-align: left;">{html.escape(tag)}</p>'
        '<p style="margin: 0px; font-size: 11px; color: rgb(156, 163, 175); line-height: 1.5; '
        f'text-align: right;">{line_count} 行 · {char_count} 字</p>'
        "</section></section></section></section>"
    )


def make_prompt_copy_card(
    tag: str,
    title: str,
    prompt_text: str,
    footnote: str = "",
    badge_right: str = "OPEN SOURCE",
) -> str:
    """Use ONLY when the article provides a real install prompt or URL readers need to copy."""
    foot_html = (
        '<section style="padding: 7px 14px 8px; background: rgb(255, 255, 255); '
        'border-top: 1px solid rgb(229, 231, 235);">'
        '<p style="margin: 0px; font-size: 11px; color: rgb(107, 114, 128); '
        f'line-height: 1.55; text-align: left; overflow-wrap: anywhere;">{html.escape(footnote)}</p>'
        "</section>"
        if footnote
        else ""
    )
    return (
        '<section style="padding: 0px 12px;" data-v2="copy-card">'
        '<section style="margin: 20px 0px 22px;">'
        '<section style="background: rgb(249, 250, 251); border: 1px solid rgb(229, 231, 235); '
        'border-radius: 8px; overflow: hidden;">'
        '<section style="display: flex; align-items: center; justify-content: space-between; gap: 8px; '
        'padding: 9px 14px 8px; background: rgb(243, 244, 246); border-bottom: 1px solid rgb(229, 231, 235);">'
        '<section style="display: flex; align-items: center; min-width: 0px;">'
        '<span style="display: inline-block; background: rgb(17, 24, 39); color: rgb(255, 255, 255); '
        'font-family: &quot;Avenir Next&quot;, &quot;Helvetica Neue&quot;, Roboto, Arial, sans-serif; '
        'font-size: 10px; font-weight: 700; letter-spacing: 1px; padding: 2px 6px; border-radius: 3px; '
        f'line-height: 1.4; flex-shrink: 0;">{html.escape(tag)}</span>'
        '<p style="margin: 0px 0px 0px 8px; font-size: 12.5px; font-weight: 700; color: rgb(17, 24, 39); '
        f'line-height: 1.4;">{html.escape(title)}</p>'
        "</section>"
        '<p style="margin: 0px; font-family: Menlo, &quot;SF Mono&quot;, Consolas, monospace; '
        'font-size: 10px; color: rgb(107, 114, 128); line-height: 1.2; white-space: nowrap; '
        f'flex-shrink: 0;">{html.escape(badge_right)}</p>'
        "</section>"
        '<section style="padding: 14px 16px; background: rgb(249, 250, 251); '
        'border-left: 3px solid rgb(13, 167, 125);">'
        '<p style="margin: 0px; font-size: 14px; font-weight: 600; color: rgb(17, 24, 39); '
        'line-height: 1.8; text-align: left; overflow-wrap: anywhere; word-break: break-word;">'
        f"{html.escape(prompt_text)}</p>"
        "</section>"
        f"{foot_html}"
        "</section></section></section>"
    )


def make_emerald_divider() -> str:
    return (
        '<section style="padding: 0px 12px;" data-v2="emerald-divider">'
        '<section style="margin: 30px 0px; text-align: center; line-height: 0;">'
        '<svg xmlns="http://www.w3.org/2000/svg" width="168" height="8" viewBox="0 0 168 8" '
        'data-v2-transparent="1" style="display: inline-block; color: rgb(17, 24, 39);" role="img" aria-label="分割线">'
        '<path d="M0 4 Q38 3.2 74 4 Q38 4.8 0 4 Z" fill="currentColor"></path>'
        '<circle cx="84" cy="4" r="2.2" fill="#0DA77D"></circle>'
        '<path d="M168 4 Q130 3.2 94 4 Q130 4.8 168 4 Z" fill="currentColor"></path>'
        "</svg></section></section>"
    )


def make_colophon_stamp(
    left_env: str = "LOCAL TEST · macOS · Chromium 2x",
    right_sign: str = "EDITORIAL CRAFT · V2.1",
) -> str:
    return (
        '<section style="padding: 0px 12px;" data-v2="colophon">'
        '<section style="margin: 22px 0px 4px; padding-top: 12px; '
        'border-top: 1px dashed rgba(156, 163, 175, 0.4); '
        'display: flex; justify-content: space-between; align-items: center; gap: 8px;">'
        '<p style="margin: 0px; font-family: Menlo, &quot;SF Mono&quot;, Consolas, monospace; '
        f'font-size: 10px; color: rgb(156, 163, 175); line-height: 1.4;">{html.escape(left_env)}</p>'
        '<p style="margin: 0px; font-family: Menlo, &quot;SF Mono&quot;, Consolas, monospace; '
        f'font-size: 10px; color: rgb(156, 163, 175); line-height: 1.4; white-space: nowrap;">{html.escape(right_sign)}</p>'
        "</section></section>"
    )


def wrap_root_section(blocks: list[str]) -> str:
    return (
        '<section style="max-width: 677px; margin: 0px auto; background: rgb(255, 255, 255); '
        'font-family: &quot;PingFang SC&quot;, -apple-system, BlinkMacSystemFont, &quot;Hiragino Sans GB&quot;, '
        '&quot;Microsoft YaHei&quot;, sans-serif; color: rgb(44, 52, 64); line-height: 1.75; '
        'letter-spacing: 0.4px; padding: 12px 0px 24px;">'
        + "\n".join(blocks)
        + "</section>"
    )


def build_preview_shell(
    title: str,
    cover_uri: str,
    inner_html: str,
    date_str: str = "",
    author: str = "公众号作者",
    location: str = "",
) -> str:
    if not date_str:
        date_str = datetime.now().strftime("%Y年%m月%d日")
    loc_html = f"\n        <span>{html.escape(location)}</span>" if location else ""
    cover_drawer = (
        f"""    <details class="cover-drawer">
      <summary><span>公众号 2.35:1 封面图预览（仅上传封面栏，不粘贴进正文）</span><span style="color:#9CA3AF;font-weight:500;">点击展开 / 收起</span></summary>
      <div style="padding:12px;"><img src="{cover_uri}" alt="公众号封面"></div>
    </details>"""
        if cover_uri
        else ""
    )
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · 公众号精排预览</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; background: #F3F4F6;
    font-family: "PingFang SC", -apple-system, BlinkMacSystemFont, "Microsoft YaHei", sans-serif;
    color: #111827; padding: 20px 12px 64px; transition: background 0.2s ease;
  }}
  body.wx-dark {{ background: #111111; color: #E5E7EB; }}
  .toolbar {{
    max-width: 720px; margin: 0 auto 16px; background: #111827; color: #F9FAFB; border-radius: 10px;
    padding: 12px 16px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;
    box-shadow: 0 10px 28px rgba(17, 24, 39, 0.16);
  }}
  .tb-title {{ font-size: 13px; font-weight: 700; display: flex; align-items: center; gap: 8px; }}
  .tb-dot {{ width: 8px; height: 8px; border-radius: 50%; background: #0DA77D; display: inline-block; }}
  .tb-actions {{ display: flex; flex-wrap: wrap; gap: 7px; align-items: center; }}
  .btn {{
    border: 1px solid #374151; background: #1F2937; color: #F9FAFB;
    padding: 6px 11px; border-radius: 6px; font-size: 12px; font-weight: 600; cursor: pointer;
  }}
  .btn.active {{ background: #F9FAFB; color: #111827; border-color: #F9FAFB; }}
  .btn-em {{ background: #0DA77D; border-color: #0DA77D; color: #FFFFFF; }}
  .stage {{ max-width: 720px; margin: 0 auto; transition: max-width 0.25s ease; }}
  .stage.mobile {{ max-width: 390px; }}
  .cover-drawer {{ background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 10px; margin-bottom: 14px; overflow: hidden; }}
  body.wx-dark .cover-drawer {{ background: #1E1E1E; border-color: #2E2E2E; }}
  .cover-drawer summary {{
    padding: 10px 16px; font-size: 12px; font-weight: 700; color: #374151; cursor: pointer; list-style: none;
    display: flex; justify-content: space-between; align-items: center; background: #F9FAFB; border-bottom: 1px solid #E5E7EB;
  }}
  body.wx-dark .cover-drawer summary {{ background: #232323; color: #D1D5DB; border-color: #2E2E2E; }}
  .cover-drawer img {{ display: block; width: 100%; height: auto; }}
  .wx-paper {{ background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 10px; padding: 26px 20px 32px; }}
  body.wx-dark .wx-paper {{ background: #191919; border-color: #2B2B2B; }}
  .stage.mobile .wx-paper {{ padding: 18px 4px 24px; border-radius: 18px; }}
  .wx-title {{ max-width: 677px; margin: 0 auto 12px; padding: 0 12px; font-size: 22px; font-weight: 700; line-height: 1.4; color: #111827; }}
  body.wx-dark .wx-title {{ color: #ECECEC; }}
  .stage.mobile .wx-title {{ font-size: 20px; }}
  .wx-meta {{ max-width: 677px; margin: 0 auto 18px; padding: 0 12px; font-size: 13px; color: #9CA3AF; display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }}
  .wx-orig {{ font-size: 11px; color: #6B7280; background: #F3F4F6; padding: 2px 6px; border-radius: 3px; }}
  body.wx-dark .wx-orig {{ background: #2A2A2A; color: #9CA3AF; }}
  .wx-author {{ color: #576B95; font-weight: 600; }}
  body.wx-dark .wx-author {{ color: #7D90A9; }}
  .wx-foot {{ max-width: 677px; margin: 16px auto 0; padding: 14px 12px 0; border-top: 1px solid #F3F4F6; display: flex; justify-content: space-between; font-size: 12px; color: #9CA3AF; }}
  body.wx-dark .wx-foot {{ border-color: #2A2A2A; }}
  body.wx-dark #wechat-body > section {{ background: #191919 !important; color: #D4D4D8 !important; }}
  body.wx-dark #wechat-body p {{ color: #D4D4D8 !important; }}
  body.wx-dark #wechat-body [data-v2="badge-heading"] p:last-child {{ color: #F4F4F5 !important; }}
  body.wx-dark #wechat-body [data-v2="badge-heading"] p[style*="rgb(243, 244, 246)"] {{ background: #262626 !important; color: #9CA3AF !important; }}
  body.wx-dark #wechat-body [data-v2="badge-heading"] p[style*="rgb(255, 255, 255)"] {{ background: #1F1F1F !important; color: #F4F4F5 !important; }}
  body.wx-dark #wechat-body [data-v2="hl-dot"],
  body.wx-dark #wechat-body [data-v2="hl-ul"],
  body.wx-dark #wechat-body [data-v2="hl-contrast"] {{ color: #F4F4F5 !important; }}
  body.wx-dark #wechat-body span[style*="Menlo"] {{ color: #E4E4E7 !important; }}
  body.wx-dark #wechat-body svg[data-v2-transparent="1"] {{ color: #E4E4E7 !important; }}
  body.wx-dark #wechat-body [data-v2="browser-card"] > section > section,
  body.wx-dark #wechat-body [data-v2="mouse-click-card"] > section > section,
  body.wx-dark #wechat-body [data-v2="prompt-drawer"] > section > section,
  body.wx-dark #wechat-body [data-v2="copy-card"] > section > section,
  body.wx-dark #wechat-body [data-v2="editorial-table"] > section > section {{ border-color: #2E2E2E !important; background: #212121 !important; }}
  body.wx-dark #wechat-body [data-v2="quote-card"] > section,
  body.wx-dark #wechat-body [data-v2="step-list"] > section {{ background: #212121 !important; border-color: #2E2E2E !important; }}
  body.wx-dark #wechat-body [data-v2="quote-card"] p:first-child,
  body.wx-dark #wechat-body [data-v2="step-list"] p[style*="font-weight: 700"],
  body.wx-dark #wechat-body [data-v2="timeline"] p[style*="rgb(17, 24, 39)"] {{ color: #F4F4F5 !important; }}
  body.wx-dark #wechat-body [data-v2="step-list"] section[style*="rgb(31, 41, 55)"] {{ background: #0DA77D !important; }}
  body.wx-dark #wechat-body [data-v2="browser-card"] section[style*="rgb(243, 244, 246)"],
  body.wx-dark #wechat-body [data-v2="mouse-click-card"] section[style*="rgb(243, 244, 246)"],
  body.wx-dark #wechat-body [data-v2="copy-card"] section[style*="rgb(243, 244, 246)"],
  body.wx-dark #wechat-body [data-v2="editorial-table"] section[style*="rgb(243, 244, 246)"] {{ background: #262626 !important; border-color: #2E2E2E !important; }}
  body.wx-dark #wechat-body [data-v2="copy-card"] section[style*="rgb(249, 250, 251)"],
  body.wx-dark #wechat-body [data-v2="editorial-table"] section[style*="rgb(249, 250, 251)"] {{ background: #212121 !important; border-color: #2E2E2E !important; }}
  body.wx-dark #wechat-body [data-v2="copy-card"] section[style*="rgb(249, 250, 251)"] p {{ color: #F4F4F5 !important; }}
  body.wx-dark #wechat-body [data-v2="browser-card"] section[style*="rgb(255, 255, 255)"],
  body.wx-dark #wechat-body [data-v2="mouse-click-card"] section[style*="rgb(255, 255, 255)"],
  body.wx-dark #wechat-body [data-v2="prompt-drawer"] section[style*="rgb(255, 255, 255)"],
  body.wx-dark #wechat-body [data-v2="copy-card"] section[style*="rgb(255, 255, 255)"],
  body.wx-dark #wechat-body [data-v2="editorial-table"] section[style*="rgb(255, 255, 255)"] {{ background: #1B1B1B !important; border-color: #2E2E2E !important; }}
  body.wx-dark #wechat-body [data-v2="clean-image"] img {{ border-color: #2E2E2E !important; }}
</style>
</head>
<body>
  <div class="toolbar">
    <div class="tb-title"><span class="tb-dot"></span>wechat-editorial-craft · v2.1 预览台</div>
    <div class="tb-actions">
      <button class="btn active" id="btnDesk" type="button">桌面 677px</button>
      <button class="btn" id="btnMob" type="button">手机 390px</button>
      <button class="btn" id="btnDark" type="button">模拟微信深色模式</button>
      <button class="btn btn-em" id="btnCopyRich" type="button">一键复制富文本</button>
    </div>
  </div>
  <div class="stage" id="stage">
{cover_drawer}
    <main class="wx-paper">
      <h1 class="wx-title" id="activity-name">{html.escape(title)}</h1>
      <div class="wx-meta">
        <span class="wx-orig">原创</span>
        <span class="wx-author">{html.escape(author)}</span>
        <span>{html.escape(date_str)}</span>{loc_html}
      </div>
      <div id="wechat-body">{inner_html}</div>
      <div class="wx-foot">
        <span>{html.escape(author)} · v2.1 精修版</span>
        <span>赞 · 分享 · 推荐 · 写留言</span>
      </div>
    </main>
  </div>
  <script>
    const stage = document.getElementById('stage');
    const btnDesk = document.getElementById('btnDesk');
    const btnMob = document.getElementById('btnMob');
    const btnDark = document.getElementById('btnDark');
    btnDesk.addEventListener('click', () => {{ stage.classList.remove('mobile'); btnDesk.classList.add('active'); btnMob.classList.remove('active'); }});
    btnMob.addEventListener('click', () => {{ stage.classList.add('mobile'); btnMob.classList.add('active'); btnDesk.classList.remove('active'); }});
    btnDark.addEventListener('click', () => {{
      const isDark = document.body.classList.toggle('wx-dark');
      btnDark.classList.toggle('active', isDark);
      btnDark.textContent = isDark ? '切回浅色日间' : '模拟微信深色模式';
    }});
    document.getElementById('btnCopyRich').addEventListener('click', () => {{
      const m = stage.classList.contains('mobile'); const d = document.body.classList.contains('wx-dark');
      if (m) stage.classList.remove('mobile'); if (d) document.body.classList.remove('wx-dark');
      const range = document.createRange(); range.selectNodeContents(document.getElementById('wechat-body'));
      const sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(range);
      document.execCommand('copy'); sel.removeAllRanges();
      if (m) stage.classList.add('mobile'); if (d) document.body.classList.add('wx-dark');
      const b = document.getElementById('btnCopyRich'); b.textContent = '已复制，直接粘贴进公众号后台';
      setTimeout(() => b.textContent = '一键复制富文本', 2500);
    }});
  </script>
</body>
</html>"""


def lint_v2_article(
    inner_html: str,
    extra_sources: dict[str, str] | None = None,
    max_highlights: int = 10,
    privacy_tokens: list[str] | None = None,
    privacy_price_regex: str | None = None,
) -> dict:
    assert len(re.findall(r"<br\b", inner_html, flags=re.I)) == 0, "Found <br> in body"
    assert len(re.findall(r"<style\b", inner_html, flags=re.I)) == 0, "Found <style> in body"
    assert len(re.findall(r"<h[1-6]\b", inner_html, flags=re.I)) == 0, "Found <h1>-<h6> in body"
    assert len(re.findall(r"<strong\b", inner_html, flags=re.I)) == 0, "Found <strong> in body"
    style_attrs = re.findall(r'style=(?:"([^"]*)"|\'([^\']*)\')', inner_html, flags=re.I)
    pre_hits = sum(
        1 for a, b in style_attrs if re.search(r"white-space\s*:\s*pre\b", a or b, flags=re.I)
    )
    assert pre_hits == 0, (
        "Found white-space: pre in inline style (breaks WeChat paste indentation; use per-line <p>)"
    )

    trans_svgs = re.findall(r'<svg\b[^>]*data-v2-transparent="1"[^>]*>.*?</svg>', inner_html, flags=re.S)
    raw_dark_hits = sum(len(re.findall(r'(?:fill|stroke)="#111827"', sv, flags=re.I)) for sv in trans_svgs)
    assert raw_dark_hits == 0, f"Found {raw_dark_hits} dark-mode unsafe raw #111827 attributes in transparent SVGs"

    inline_svgs = re.findall(r'<svg\b[^>]*data-v2="inline-svg"[^>]*>.*?</svg>', inner_html, flags=re.S)
    inline_text_tags = sum(len(re.findall(r"<text\b", sv, flags=re.I)) for sv in inline_svgs)
    assert inline_text_tags == 0, f"Found {inline_text_tags} <text> tags inside inline micro-SVGs"
    if len(inline_svgs) > 1:
        begins = {re.search(r'begin="([^"]+)"', sv).group(1) for sv in inline_svgs if re.search(r'begin="([^"]+)"', sv)}
        assert len(begins) == len(inline_svgs), f"Inline micro-SVGs must use distinct staggered begin offsets: {begins}"

    hl_dots = inner_html.count('data-v2="hl-dot"')
    hl_uls = inner_html.count('data-v2="hl-ul"')
    hl_contrast = inner_html.count('data-v2="hl-contrast"')
    total_hl = hl_dots + hl_uls + hl_contrast
    assert total_hl <= max_highlights, f"Highlights {hl_dots}+{hl_uls}+{hl_contrast} exceed budget {max_highlights}"
    dark_monitors = inner_html.count('data-v2="dark-monitor"')
    assert dark_monitors <= 1, f"Expected <= 1 dark monitor card, got {dark_monitors}"

    local_tokens, local_price_regex = load_local_privacy_rules()
    active_tokens = local_tokens if privacy_tokens is None else privacy_tokens
    active_price_regex = local_price_regex if privacy_price_regex is None else privacy_price_regex

    def _scan(label: str, raw_text: str) -> tuple[list[str], list[str]]:
        cleaned = re.sub(r"data:image/[a-zA-Z0-9+.-]+;base64,[A-Za-z0-9+/=]+", "", raw_text)
        cleaned = re.sub(r"/Users/[^\s\"'<>]+", "", cleaned)
        visible = html.unescape(re.sub(r"<[^>]+>", " ", cleaned))
        b = [f"{label}: '{tok}'" for tok in BANNED_LITERAL if tok in visible]
        for pat in BANNED_REGEX:
            m = re.search(pat, visible)
            if m:
                b.append(f"{label}: regex '{m.group(0)}'")
        p = [f"{label}: privacy '{tok}'" for tok in active_tokens if tok in visible]
        if active_price_regex:
            pm = re.search(active_price_regex, visible)
            if pm:
                p.append(f"{label}: price '{pm.group(0)}'")
        return b, p

    b_hits, p_hits = _scan("inner_html", inner_html)
    for k, src in (extra_sources or {}).items():
        eb, ep = _scan(k, src)
        b_hits.extend(eb)
        p_hits.extend(ep)
    assert not b_hits, f"Banned word hits: {b_hits}"
    assert not p_hits, f"Privacy hits: {p_hits}"

    return {
        "transparent_svgs": len(trans_svgs),
        "inline_svgs": len(inline_svgs),
        "highlights": total_hl,
        "dark_monitors": dark_monitors,
        "banned_hits": 0,
        "privacy_hits": 0,
    }


def _self_test() -> None:
    sample_glyph = {"width": 64, "height": 23, "d": "M2 16 L10 4 L18 16 Z"}
    svg1 = make_inline_vector_svg("测试词", sample_glyph, '<circle cx="32" cy="11" r="5" fill="#0DA77D"></circle>', (48, 5), "5.6s", "0s")
    svg2 = make_inline_vector_svg("另一词", sample_glyph, '<rect x="26" y="7" width="12" height="8" fill="currentColor"></rect>', (48, 5), "6.0s", "1.4s")
    body = wrap_root_section([
        make_badge_heading("示例章", "V2.1 KIT", "按体裁按需取组件，不为凑数塞卡片"),
        make_lead_quote_card("组件是为正文服务的，文章里没有长配置就零滚动仓，没有安装指令就零复制卡。", "版式原则"),
        wrap_p(
            f"测试段落包含{svg1}与{dot_hl('关键数字')}，拿掉{strike_old('旧式彩虹标色')}，"
            f"用{contrast_ul('反例对比')}和{bare_code('editorial_v2_kit.py')}以及{ul_hl('干净下划线')}和{svg2}。"
        ),
        make_numbered_steps([
            ("先判体裁再挑组件", "观点随笔、复盘案例与教程实操各有合适节奏，点缀组件不超过三种。"),
            ("开篇第二幕一文一景", "从当篇具体物件或冲突动作提炼微缩动效，告别固定爬阶梯。"),
        ]),
        make_comparison_table(
            ["文章体裁", "核心组合", "建议省略"],
            [
                ["观点判断", "浅纸正文 + 左竖条金句卡", "0 滚动仓、0 暗黑框、0 复制卡"],
                ["工具横评", "对比表 + 浅纸浏览器图", "不硬塞长提示词滚动框"],
            ],
            caption="按体裁灵活选配对照示例",
        ),
        make_timeline_list([
            ("STAGE 01", "先搭浅纸骨架", "15px 常规字重与干净段落留白先立住阅读节奏。"),
            ("STAGE 02", "按需装配焦点组件", "仅在信息密度真正需要处放置表格、步骤或滚动仓。"),
        ]),
        make_emerald_divider(),
        make_colophon_stamp(),
    ])
    res = lint_v2_article(body)
    print(f"Self-test PASSED: {res}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        _self_test()
