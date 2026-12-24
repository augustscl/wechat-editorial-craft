#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Opening Animated Pure-SVG Masthead Engine for `wechat-editorial-craft` v2.2.

Supports two complementary 100% WeChat Dark-Mode-safe (`currentColor`, zero `#111827`,
zero `<text>`) pure-SVG SMIL opening header architectures:

1. **Two-Tier Runway Runner Masthead (`1200x300`, 4:1, `dur="6.4s"`, v2.2 Primary)**:
   - Top Persistent Brand Marquee (`y=12..88`): Per-character wave-illuminated CoreText
     pure-vector brand banner (`led_left` in `currentColor` + `led_right` in `#0DA77D`)
     with upside-down mirror reflection and twinkling flank sparkles.
   - Bottom Runway & Tool/Concept Showcase (`y=96..282`): Articulated walking/running
     vector mascot (auto-loading optional local `runner_svg_path` & `standing_svg_path`
     from `~/.config/wechat-editorial-craft/brand_profile.json`, or using the built-in
     Dark-Mode-safe geometric runner) across 3 distinct story modes:
       * Mode 1 (`build_runway_spotlight_hero`): Runner passes left-to-right popping up
         the article's Tool/Concept Vector Wordmark + Tags -> Center Animated Mechanism ->
         Right Verified Result Monitor.
       * Mode 2 (`build_runway_switch_enter_hero`): Runner sprints along `>>>` chevrons
         and leaps into a right-side Workbench Screen (standing beside a green-check card)
         while the left Tool/Concept headline flips live from `[Old]` to `[New]`.
       * Mode 3 (`build_runway_pipeline_hero`): Runner escorts a 3-stage pipeline
         (typing `>_` code terminal `>>>` self-drawing wireframe mesh + Tool Badge `>>>`
         animated output player with gliding sailboat & advancing progress bar).

2. **Two-Act Horizontal Switch Masthead (`1246x220`, `dur="7.2s"`, v2.1 Legacy/Compatible)**:
   - Left persistent mascot + Right Act-1 LED dot-matrix CRT wipe -> Act-2 bespoke scene
     (`editorial_scan_wave`, `chaos_to_bento`, `balance_tradeoff`, `agent_relay_network`,
     `lens_layer_peel`, or custom choreography primitives).
"""
from __future__ import annotations

import argparse
import html
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

MASTER_DUR = "7.2s"
RUNWAY_DUR = "6.4s"

_SCRIPT_DIR = Path(__file__).resolve().parent
_GLYPH_SWIFT = _SCRIPT_DIR / "glyph_to_svg_path.swift"
_GLYPH_CACHE: dict[tuple[str, float, str], dict] = {}
_PIXEL_GLYPH_CACHE: dict[tuple[str, int, bool, float], dict] = {}


def _fmt(v: float) -> str:
    r = round(v, 2)
    if r == int(r):
        return str(int(r))
    return f"{r:.2f}".rstrip("0").rstrip(".")


def _fmt1(v: float) -> str:
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def load_local_brand_profile() -> dict:
    """Load optional local author brand profile outside the repository."""
    env_p = os.environ.get("WECHAT_EDITORIAL_BRAND_FILE", "").strip()
    prof_p = Path(env_p).expanduser() if env_p else (
        Path.home() / ".config" / "wechat-editorial-craft" / "brand_profile.json"
    )
    if not prof_p.exists():
        return {}
    try:
        return json.loads(prof_p.read_text(encoding="utf-8"))
    except Exception:
        return {}


# ---------------------------------------------------------------------------
# Pure-Vector Text-to-SVG-Path Engine (Zero <text>, 100% Dark-Mode Safe)
# ---------------------------------------------------------------------------

def _pillow_dot_fallback(text: str, font_size: float) -> dict:
    """Cross-platform Pillow raster-to-dot fallback when macOS swift/CoreText is unavailable."""
    font_candidates = [
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    fp = next((p for p in font_candidates if os.path.exists(p)), "")
    px_sz = max(12, int(round(font_size * 0.72)))
    font = ImageFont.truetype(fp, px_sz, index=0) if fp else ImageFont.load_default()
    im = Image.new("L", (max(40, len(text) * px_sz * 2 + 24), px_sz * 2 + 12), 0)
    dr = ImageDraw.Draw(im)
    dr.text((4, 4), text, fill=255, font=font)
    arr = np.array(im)
    ys, xs = np.where(arr > 110)
    if len(xs) == 0:
        return {"width": max(8, int(font_size * 0.5)), "height": int(round(font_size * 1.53)), "d": ""}
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    sub = arr[y0 : y1 + 1, x0 : x1 + 1]
    step = max(1, int(round(font_size / 20.0)))
    scale = font_size / float(px_sz)
    segs: list[str] = []
    for r in range(0, sub.shape[0], step):
        c = 0
        while c < sub.shape[1]:
            if sub[r, c] > 110:
                c0 = c
                while c < sub.shape[1] and sub[r, c] > 110:
                    c += 1
                rx = 2.0 + c0 * scale
                ry = font_size * 0.22 + r * scale
                rw = (c - c0) * scale
                rh = step * scale + 0.35
                segs.append(f"M{_fmt1(rx)} {_fmt1(ry)}h{_fmt1(rw)}v{_fmt1(rh)}h-{_fmt1(rw)}Z")
            else:
                c += 1
    w = int(round((x1 - x0 + 1) * scale)) + 6
    h = int(round(font_size * 1.53))
    return {"width": w, "height": h, "d": "".join(segs)}


def export_vector_glyphs(
    phrases: list[str],
    font_size: float = 24.0,
    font_name: str = "PingFangSC-Semibold",
) -> dict[str, dict]:
    """Batch-export pure Bezier SVG `<path>` glyphs via macOS CoreText (with Pillow fallback)."""
    unique = []
    for p in phrases:
        if p and (font_name, font_size, p) not in _GLYPH_CACHE and p not in unique:
            unique.append(p)

    if unique:
        if shutil.which("swift") and _GLYPH_SWIFT.exists():
            with tempfile.TemporaryDirectory() as td:
                out_json = Path(td) / "glyphs.json"
                cmd = [
                    "swift", str(_GLYPH_SWIFT),
                    "--out", str(out_json),
                    "--size", f"{font_size:.1f}",
                    "--font", font_name,
                    *unique,
                ]
                res = subprocess.run(cmd, capture_output=True, text=True)
                if res.returncode == 0 and out_json.exists():
                    data = json.loads(out_json.read_text(encoding="utf-8"))
                    for k, v in data.items():
                        _GLYPH_CACHE[(font_name, font_size, k)] = v
        for p in unique:
            if (font_name, font_size, p) not in _GLYPH_CACHE:
                _GLYPH_CACHE[(font_name, font_size, p)] = _pillow_dot_fallback(p, font_size)

    return {p: _GLYPH_CACHE[(font_name, font_size, p)] for p in phrases if p}


def _find_pixel_font(prefer_monaco: bool = False) -> str:
    if prefer_monaco:
        cands = [
            "/System/Library/Fonts/Monaco.ttf",
            "/System/Library/Fonts/Menlo.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
            "/System/Library/Fonts/STHeiti Light.ttc",
        ]
    else:
        cands = [
            "/System/Library/Fonts/STHeiti Light.ttc",
            "/System/Library/Fonts/STHeiti Medium.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    return next((p for p in cands if os.path.exists(p)), "")


def rasterize_pixel_glyph(
    text: str,
    cjk_size: int = 15,
    prefer_monaco_ascii: bool = False,
    dot_pad: float = 0.24,
) -> dict:
    """
    Rasterize text into crisp 1-bit monochrome pixel-bitmap `<path>` (horizontal run-merged
    with `1.0 + dot_pad` square pixel weight) for cohesive `crispEdges` pixel-art headers.
    """
    is_ascii = all(ord(c) < 128 for c in text)
    use_monaco = prefer_monaco_ascii and is_ascii
    px_sz = 12 if use_monaco else cjk_size
    key = (text, px_sz, use_monaco, round(dot_pad, 2))
    if key in _PIXEL_GLYPH_CACHE:
        return _PIXEL_GLYPH_CACHE[key]

    fp = _find_pixel_font(prefer_monaco=use_monaco)
    font = ImageFont.truetype(fp, px_sz, index=0) if fp else ImageFont.load_default()
    canvas_w = max(48, len(text) * (px_sz + 4) + 32)
    canvas_h = px_sz * 2 + 12
    im = Image.new("1", (canvas_w, canvas_h), 0)
    dr = ImageDraw.Draw(im)
    dr.text((2, 2), text, fill=1, font=font)
    arr = np.array(im, dtype=np.uint8)
    ys, xs = np.where(arr > 0)
    if len(xs) == 0:
        res = {"width": max(4, px_sz // 2), "height": px_sz, "d": ""}
        _PIXEL_GLYPH_CACHE[key] = res
        return res

    x0, x1 = int(xs.min()), int(xs.max())
    # Preserve consistent vertical baseline across glyphs by using fixed top=2..px_sz+3
    y0 = min(2, int(ys.min()))
    y1 = max(int(ys.max()), y0 + px_sz - 1)
    sub = arr[y0 : y1 + 1, x0 : x1 + 1]
    h_str = _fmt(1.0 + dot_pad)
    segs: list[str] = []
    for r in range(sub.shape[0]):
        c = 0
        cols = sub.shape[1]
        while c < cols:
            if sub[r, c] > 0:
                c0 = c
                while c < cols and sub[r, c] > 0:
                    c += 1
                w_str = _fmt((c - c0) + dot_pad)
                segs.append(f"M{c0} {r}h{w_str}v{h_str}H{c0}Z")
            else:
                c += 1

    res = {
        "width": int(sub.shape[1]) + 1,
        "height": int(sub.shape[0]),
        "d": "".join(segs),
    }
    _PIXEL_GLYPH_CACHE[key] = res
    return res


def vector_text_group(
    text: str,
    x: float,
    y: float,
    font_size: float = 24.0,
    fill: str = "currentColor",
    max_width: float | None = None,
    align: str = "left",
    font_name: str = "PingFangSC-Semibold",
    shadow_fill: str = "",
    shadow_dx: float = 2.5,
    shadow_dy: float = 2.5,
    shadow_opacity: float = 0.20,
) -> tuple[str, float, float]:
    """Place a crisp CoreText pure-Bezier `<path>` phrase at `(x, y)` (zero `<text>`, 100% Dark-Mode safe)."""
    g = export_vector_glyphs([text], font_size=font_size, font_name=font_name)[text]
    gw, gh, d = float(g["width"]), float(g["height"]), g["d"]
    sc = 1.0
    if max_width is not None and gw > max_width and gw > 0:
        sc = max_width / gw
    rw = gw * sc
    rh = gh * sc
    tx = x if align == "left" else (x - rw / 2.0 if align == "center" else x - rw)
    sh = ""
    if shadow_fill and d:
        sh = (
            f'<path d="{d}" fill="{shadow_fill}" fill-opacity="{shadow_opacity}" '
            f'transform="translate({_fmt1(shadow_dx / sc)} {_fmt1(shadow_dy / sc)})"></path>'
        )
    main = f'<path d="{d}" fill="{fill}"></path>' if d else ""
    svg = (
        f'<g transform="translate({_fmt1(tx)} {_fmt1(y)}) scale({_fmt(sc)})">'
        f"{sh}{main}</g>"
    )
    return svg, rw, rh


def vector_pill_badge(
    text: str,
    x: float,
    y: float,
    height: float = 34.0,
    font_size: float = 17.0,
    bg_fill: str = "#0DA77D",
    bg_opacity: float = 0.14,
    border_stroke: str = "#0DA77D",
    text_fill: str = "#0DA77D",
    pad_x: float = 14.0,
    max_width: float | None = None,
    rx: float = 7.0,
) -> tuple[str, float]:
    """Render a clean rounded pill with smooth CoreText pure-Bezier `<path>` text inside."""
    max_txt_w = (max_width - pad_x * 2) if max_width else None
    g = export_vector_glyphs([text], font_size=font_size)[text]
    gw, gh, d = float(g["width"]), float(g["height"]), g["d"]
    sc = 1.0
    if max_txt_w is not None and gw > max_txt_w and gw > 0:
        sc = max_txt_w / gw
    rw = gw * sc
    rh = gh * sc
    pw = rw + pad_x * 2
    tx = x + pad_x
    ty = y + (height - rh) / 2.0 + 0.5
    stroke_attr = f' stroke="{border_stroke}" stroke-width="1.4"' if border_stroke else ""
    svg = (
        f'<rect x="{_fmt1(x)}" y="{_fmt1(y)}" width="{_fmt1(pw)}" height="{_fmt1(height)}" rx="{_fmt1(rx)}" '
        f'fill="{bg_fill}" fill-opacity="{bg_opacity}"{stroke_attr}></rect>'
        f'<g transform="translate({_fmt1(tx)} {_fmt1(ty)}) scale({_fmt(sc)})">'
        f'<path d="{d}" fill="{text_fill}"></path></g>'
    )
    return svg, pw


# ---------------------------------------------------------------------------
# Generic Open-Source Mascots (Zero Personal Assets)
# ---------------------------------------------------------------------------

def default_left_emblem_svg() -> str:
    """Clean dark-mode-safe minimal animated editorial emblem for v2.1 horizontal layout."""
    return (
        '<ellipse cx="99" cy="198" rx="34" ry="5" fill="currentColor" fill-opacity="0.14">'
        '<animate attributeName="rx" values="34;28;34" dur="2.8s" repeatCount="indefinite"></animate>'
        "</ellipse>"
        '<g transform="translate(0 0)">'
        '<animateTransform attributeName="transform" type="translate" values="0 2;0 -4;0 2" '
        'keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" '
        'dur="2.8s" repeatCount="indefinite"></animateTransform>'
        '<rect x="52" y="42" width="94" height="126" rx="14" fill="currentColor" fill-opacity="0.06" '
        'stroke="currentColor" stroke-width="2.2"></rect>'
        '<line x1="68" y1="68" x2="112" y2="68" stroke="#0DA77D" stroke-width="3.2" stroke-linecap="round"></line>'
        '<line x1="68" y1="88" x2="130" y2="88" stroke="currentColor" stroke-opacity="0.45" stroke-width="2.4" stroke-linecap="round"></line>'
        '<line x1="68" y1="106" x2="122" y2="106" stroke="currentColor" stroke-opacity="0.35" stroke-width="2.4" stroke-linecap="round"></line>'
        '<rect x="68" y="124" width="60" height="26" rx="5" fill="#0DA77D" fill-opacity="0.14" stroke="#0DA77D" stroke-width="1.6"></rect>'
        '<circle cx="82" cy="137" r="3.5" fill="#0DA77D">'
        '<animate attributeName="opacity" values="1;0.25;1" dur="2.0s" repeatCount="indefinite"></animate></circle>'
        '<line x1="92" y1="137" x2="118" y2="137" stroke="#0DA77D" stroke-width="2.2" stroke-linecap="round"></line>'
        "</g>"
    )


def compile_pixel_grid(
    rows: list[str],
    palette: dict[str, str],
    add_dark_halo: bool = True,
    halo_opacity: float = 0.20,
) -> str:
    """Compile an ASCII pixel matrix into compact row-merged SVG `<path>` elements."""
    h = len(rows)
    w = max(len(r) for r in rows)
    norm = [r.ljust(w, ".") for r in rows]
    out: list[str] = []
    if add_dark_halo:
        halo_segs: list[str] = []
        for y in range(-1, h + 1):
            x = -1
            while x <= w:
                occ = 0 <= y < h and 0 <= x < w and norm[y][x] != "."
                adj = (not occ) and any(
                    0 <= y + dy < h and 0 <= x + dx < w and norm[y + dy][x + dx] != "."
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if adj:
                    x0 = x
                    while x <= w:
                        occ2 = 0 <= y < h and 0 <= x < w and norm[y][x] != "."
                        adj2 = (not occ2) and any(
                            0 <= y + dy < h and 0 <= x + dx < w and norm[y + dy][x + dx] != "."
                            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))
                        )
                        if adj2:
                            x += 1
                        else:
                            break
                    halo_segs.append(f"M{x0} {y}h{x - x0}v1h-{x - x0}Z")
                else:
                    x += 1
        if halo_segs:
            out.append(f'<path fill="#FFFFFF" fill-opacity="{halo_opacity}" d="{"".join(halo_segs)}"></path>')

    by_color: dict[str, list[str]] = {}
    for y, row in enumerate(norm):
        x = 0
        while x < w:
            ch = row[x]
            if ch == "." or ch not in palette:
                x += 1
                continue
            x0 = x
            while x < w and row[x] == ch:
                x += 1
            by_color.setdefault(ch, []).append(f"M{x0} {y}h{x - x0}v1h-{x - x0}Z")
    for ch, segs in by_color.items():
        out.append(f'<path fill="{palette[ch]}" d="{"".join(segs)}"></path>')
    return "".join(out)


def _build_default_pixel_explorer(running: bool = True, stride_dur: str = "0.64s") -> str:
    """Open-source generic 32x48 chibi pixel-art explorer (emerald hoodie + headphones, zero personal likeness)."""
    pal = {
        "K": "#141824", "H": "#252E44", "h": "#3A486B", "l": "#5A6E9C",
        "F": "#FFE4CA", "f": "#F6C8A6", "d": "#D69878", "p": "#F39D8E", "m": "#9E5346",
        "W": "#FFFFFF", "C": "#D8E4F2", "E": "#191E2E", "e": "#0DA77D",
        "T": "#0DA77D", "t": "#0A7C5D", "g": "#52F2C2",
        "B": "#1E293B", "b": "#334155", "v": "#475569",
    }
    head_grid = [
        "..........KKKKKKKKKK............",
        "........KKTggggggggTKK..........",
        "......KKTThhhhhhhhhhTTKK........",
        ".....KThhllhhhhhhhhllhhTK.......",
        "....KThhllhhhhhhhhhhllhhTK......",
        "...KThhhhhhhhhhhhhhhhhhhhTK.....",
        "..KThhHHHHHHHHHHHHHHHHHHHHK.....",
        "..KThHHHHHHHHHHHHHHHHHHHHHK.....",
        ".KTTKHHhHHHHHHHHHHHHHHhHHHK.....",
        ".KggKHHhHHhHHHHHHHHHhHHhHHK.....",
        ".KTTKHHhHHFFhHHHHhFFHHHhHHK.....",
        ".KggKHHhKFFFFhHHhFFFFKHHhHK.....",
        ".KTTKHHKFFFFFFFFFFFFFFKHHK......",
        "..KKKHHKFFFFFFFFFFFFFFFKK.......",
        "..KKKTTKFFWEEFFFFFWEEFFK........",
        "...KTggKFFWEEFFFFFWEEFFK........",
        "...KTggKFFWeeFFFFFWeeFFK........",
        "....KTTKfpFFFFFFFFFFFFpK........",
        ".....KKKdfFFFFFFFFFfmFFK........",
        ".......KKddfFFFFFFFmmFFK........",
        ".........KKddFFFFFFFFKK.........",
        "...........KKddFFFFKK...........",
        ".............KKKKKK.............",
    ]
    torso_grid = [
        "......KddFFK......",
        "....KKTTTTTTKK....",
        "..KKgTTTTTTTTgKK..",
        ".KgTTTWWTTWWTTTgK.",
        ".KTTTTTWWWWTTTTTK.",
        ".KTTtTTTTTTTTtTTK.",
        ".KTTtTTTggTTTtTTK.",
        ".KTTtTTTTTTTTtTTK.",
        "..KttTTTTTTTTttK..",
        "..KttTTTTTTTTttK..",
        "..KtttTTTTTTtttK..",
        "...KKttttttttKK...",
        ".....KKKKKKKK.....",
    ]
    back_leg_grid = [
        ".KKKKKK...", "KBbbBBBK..", "KBbbBBBK..", "KBbbBBBK..", ".KBbbBBK..", ".KBbbBBK..",
        ".KBbbBBBK.", ".KBBbbBBK.", ".KBttBBBK.", ".KKKKKKKK.", ".KBbbBBBKK", ".KCCCCCCCK", "..KKKKKKK.",
    ]
    front_leg_grid = [
        ".KKKKKK...", "KbvvbbBK..", "KbvvbbBK..", "KbvvbbBK..", ".KbvvBBK..", ".KbvvBBK..",
        ".KbvvbbBK.", ".KbbvvBBK.", ".KbTTbbBK.", ".KKKKKKKK.", ".KbbbbbBKK", ".KWWWWWWWK", "..KKKKKKK.",
    ]
    back_arm_grid = [
        ".KKKK..", "KttTTK.", "KttTTK.", "KttTTK.", ".KttTK.", ".KttTK.",
        ".KCCCK.", ".KdfFK.", ".KdfFKK", ".KddfFK", "..KKKK.",
    ]
    front_arm_grid = [
        ".KKKKK..", "KggTTTK.", "KgTTTTK.", "KTTTTTK.", ".KTTTTK.", ".KTTTTK.",
        ".KTggTK.", ".KWWWWK.", ".KfFFFK.", ".KfFFFKK", ".KdfFFFK", "..KKKKK.",
    ]
    head = (
        '<g transform="translate(0 1)">'
        + compile_pixel_grid(head_grid, pal, add_dark_halo=True, halo_opacity=0.22)
        + '<path fill="#FFFFFF" d="M12 14h1v1h-1ZM20 14h1v1h-1Z"></path></g>'
    )
    torso = f'<g transform="translate(7 23)">{compile_pixel_grid(torso_grid, pal, add_dark_halo=True, halo_opacity=0.18)}</g>'
    bl = compile_pixel_grid(back_leg_grid, pal, add_dark_halo=True, halo_opacity=0.14)
    fl = compile_pixel_grid(front_leg_grid, pal, add_dark_halo=True, halo_opacity=0.15)
    ba = compile_pixel_grid(back_arm_grid, pal, add_dark_halo=True, halo_opacity=0.14)
    fa = compile_pixel_grid(front_arm_grid, pal, add_dark_halo=True, halo_opacity=0.14)
    shadow = '<path fill="currentColor" fill-opacity="0.22" d="M6 47h21v1H6Z"></path>'

    if running:
        bl_g = f'<g transform="translate(19 35)"><g><animateTransform attributeName="transform" type="rotate" dur="{stride_dur}" repeatCount="indefinite" values="-22;-11;0;16;24;10;-6;-19" calcMode="discrete"></animateTransform><g transform="translate(-3 -1)">{bl}</g></g></g>'
        fl_g = f'<g transform="translate(14 35)"><g><animateTransform attributeName="transform" type="rotate" dur="{stride_dur}" repeatCount="indefinite" values="22;11;0;-16;-24;-10;6;19" calcMode="discrete"></animateTransform><g transform="translate(-3 -1)">{fl}</g></g></g>'
        ba_g = f'<g transform="translate(21 26)"><g><animateTransform attributeName="transform" type="rotate" dur="{stride_dur}" repeatCount="indefinite" values="25;12;0;-14;-25;-11;1;13" calcMode="discrete"></animateTransform><g transform="translate(-2 -1)">{ba}</g></g></g>'
        fa_g = f'<g transform="translate(11 26)"><g><animateTransform attributeName="transform" type="rotate" dur="{stride_dur}" repeatCount="indefinite" values="-25;-12;0;14;25;11;-1;-13" calcMode="discrete"></animateTransform><g transform="translate(-3 -1)">{fa}</g></g></g>'
        upper = f'<g><animateTransform attributeName="transform" type="translate" dur="{stride_dur}" repeatCount="indefinite" values="0 0;0 1;0 0;0 -1;0 0;0 1;0 0;0 -1" calcMode="discrete"></animateTransform>{ba_g}{torso}{head}{fa_g}</g>'
    else:
        bl_g = f'<g transform="translate(19 35)"><g transform="translate(-3 -1)">{bl}</g></g>'
        fl_g = f'<g transform="translate(14 35)"><g transform="translate(-3 -1)">{fl}</g></g>'
        ba_g = f'<g transform="translate(21 26)"><g transform="translate(-2 -1)">{ba}</g></g>'
        fa_g = f'<g transform="translate(11 26)"><g transform="translate(-3 -1)">{fa}</g></g>'
        upper = f'<g><animateTransform attributeName="transform" type="translate" dur="0.96s" repeatCount="indefinite" values="0 0;0 -1;0 0" calcMode="discrete"></animateTransform>{ba_g}{torso}{head}{fa_g}</g>'

    return f'<g shape-rendering="crispEdges" transform="scale(3.15) translate(-16 -47)">{shadow}{bl_g}{fl_g}{upper}</g>'


def default_geometric_runner_svg(stride_dur: str = "0.64s") -> str:
    """Open-source articulated pixel-art runner anchored at foot-ground `(0, 0)`."""
    return _build_default_pixel_explorer(running=True, stride_dur=stride_dur)


def default_geometric_standing_svg() -> str:
    """Matching standing open-source pixel-art explorer anchored at `(0, 0)`."""
    return _build_default_pixel_explorer(running=False)


def _resolve_brand_and_rigs(
    led_left: str | None,
    led_right: str | None,
    runner_svg: str | None,
    standing_svg: str | None,
    use_local_profile: bool,
) -> tuple[str, str, str, str]:
    prof = load_local_brand_profile() if use_local_profile else {}
    l_txt = prof.get("led_left", "EDITORIAL") if led_left is None else led_left
    r_txt = prof.get("led_right", "CRAFT STUDIO") if led_right is None else led_right

    if runner_svg is None:
        rp = prof.get("runner_svg_path", "")
        if rp and Path(rp).expanduser().exists():
            runner_svg = Path(rp).expanduser().read_text(encoding="utf-8")
        else:
            runner_svg = default_geometric_runner_svg()

    if standing_svg is None:
        sp = prof.get("standing_svg_path", "")
        if sp and Path(sp).expanduser().exists():
            standing_svg = Path(sp).expanduser().read_text(encoding="utf-8")
        else:
            standing_svg = default_geometric_standing_svg()

    return l_txt, r_txt, runner_svg, standing_svg


# ---------------------------------------------------------------------------
# v2.2 Two-Tier 1200x300 (4:1) Runway Masthead Components
# ---------------------------------------------------------------------------

def build_top_brand_marquee(
    led_left: str = "EDITORIAL",
    led_right: str = "CRAFT STUDIO",
    dur: str = RUNWAY_DUR,
) -> str:
    """
    Persistent top LED dot-matrix brand banner (`y=12..124` on `1200x330`), using the exact
    upright STHeiti-Medium grayscale-sampled round LED matrix engine (`currentColor` left +
    `#0DA77D` emerald right & blinking cursor `|` + 6-row decaying mirror reflection).
    """
    font_candidates = [
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    font_path = next((p for p in font_candidates if os.path.exists(p)), "")
    font = ImageFont.truetype(font_path, 17, index=0) if font_path else ImageFont.load_default()

    full_text = f"{led_left} {led_right}".strip()
    im = Image.new("L", (260, 26), 0)
    dr = ImageDraw.Draw(im)
    dr.text((2, 2), full_text, fill=255, font=font)
    arr = np.array(im)

    ys, xs = np.where(arr > 95)
    assert len(xs) > 0, f"Failed to rasterize LED marquee text: {full_text}"
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    sub = arr[y0 : y1 + 1, x0 : x1 + 1]
    t_rows, t_cols = sub.shape

    left_advance = int(round(dr.textlength(f"{led_left} ", font=font))) if led_left else 0
    split_col = max(0, (2 + left_advance) - x0) if led_left else 0

    pitch = 5.0 if t_cols <= 148 else max(3.8, 760.0 / (t_cols + 10))
    grid_rows = max(18, t_rows + 2)
    grid_cols = max(t_cols + 14, int(round(820.0 / pitch)))
    panel_w = (grid_cols - 1) * pitch
    gx0 = (1200.0 - panel_w) / 2.0
    gy0 = 12.0

    content_cols = t_cols + 5
    col_off = max(2, (grid_cols - content_cols) // 2)
    row_off = max(1, (grid_rows - t_rows) // 2)
    dot_w = min(3.6, pitch * 0.71)

    bg_lines: list[str] = []
    gx1 = gx0 + panel_w
    for r in range(grid_rows):
        ry = gy0 + r * pitch
        bg_lines.append(
            f'<line x1="{_fmt1(gx0)}" y1="{_fmt1(ry)}" x2="{_fmt1(gx1)}" y2="{_fmt1(ry)}" '
            f'stroke="currentColor" stroke-opacity="0.09" stroke-width="{_fmt1(dot_w * 0.65)}" '
            f'stroke-linecap="round" stroke-dasharray="0.01 {_fmt1(pitch)}"></line>'
        )

    left_dots: list[str] = []
    right_dots: list[str] = []
    refl_left: dict[int, list[str]] = {}
    refl_right: dict[int, list[str]] = {}
    refl_y0 = gy0 + grid_rows * pitch + 4.5
    refl_depth = 6

    for r in range(t_rows):
        py = gy0 + (row_off + r) * pitch
        k_refl = (t_rows - 1) - r
        for c in range(t_cols):
            if sub[r, c] <= 105:
                continue
            px = gx0 + (col_off + c) * pitch
            tok = f"M{_fmt1(px)} {_fmt1(py)}h.01"
            if c < split_col:
                left_dots.append(tok)
            else:
                right_dots.append(tok)
            if 0 <= k_refl < refl_depth:
                ry = refl_y0 + k_refl * pitch
                rtok = f"M{_fmt1(px)} {_fmt1(ry)}h.01"
                if c < split_col:
                    refl_left.setdefault(k_refl, []).append(rtok)
                else:
                    refl_right.setdefault(k_refl, []).append(rtok)

    cur_c0 = col_off + t_cols + 3
    cur_main: list[str] = []
    cur_refl: dict[int, list[str]] = {}
    for r in range(t_rows):
        py = gy0 + (row_off + r) * pitch
        k_refl = (t_rows - 1) - r
        for dc in (0, 1):
            px = gx0 + (cur_c0 + dc) * pitch
            cur_main.append(f"M{_fmt1(px)} {_fmt1(py)}h.01")
            if 0 <= k_refl < refl_depth:
                ry = refl_y0 + k_refl * pitch
                cur_refl.setdefault(k_refl, []).append(f"M{_fmt1(px)} {_fmt1(ry)}h.01")

    refl_ops = [0.22, 0.16, 0.11, 0.075, 0.045, 0.022]
    refl_paths: list[str] = []
    for k in range(refl_depth):
        op = refl_ops[k]
        if k in refl_left:
            refl_paths.append(
                f'<path d="{"".join(refl_left[k])}" fill="none" stroke="currentColor" '
                f'stroke-opacity="{op}" stroke-width="{_fmt1(dot_w)}" stroke-linecap="round"></path>'
            )
        if k in refl_right:
            refl_paths.append(
                f'<path d="{"".join(refl_right[k])}" fill="none" stroke="#0DA77D" '
                f'stroke-opacity="{op}" stroke-width="{_fmt1(dot_w)}" stroke-linecap="round"></path>'
            )

    cur_refl_paths = [
        f'<path d="{"".join(cur_refl[k])}" fill="none" stroke="#0DA77D" '
        f'stroke-opacity="{refl_ops[k]}" stroke-width="{_fmt1(dot_w)}" stroke-linecap="round"></path>'
        for k in range(refl_depth)
        if k in cur_refl
    ]
    cursor_svg = (
        '<g opacity="1">'
        f'<animate attributeName="opacity" values="1;0.12;1;0.12;1;0.12;1" '
        f'keyTimes="0;0.16;0.33;0.50;0.66;0.83;1" dur="{dur}" repeatCount="indefinite"></animate>'
        f'<path d="{"".join(cur_main)}" fill="none" stroke="#0DA77D" stroke-width="{_fmt1(dot_w)}" stroke-linecap="round"></path>'
        + "".join(cur_refl_paths)
        + "</g>"
    )

    return (
        "".join(bg_lines)
        + (f'<path d="{"".join(left_dots)}" fill="none" stroke="currentColor" stroke-width="{_fmt1(dot_w)}" stroke-linecap="round"></path>' if left_dots else "")
        + (f'<path d="{"".join(right_dots)}" fill="none" stroke="#0DA77D" stroke-width="{_fmt1(dot_w)}" stroke-linecap="round"></path>' if right_dots else "")
        + "".join(refl_paths)
        + cursor_svg
    )


def build_runway_ground() -> str:
    """Clean horizontal runway ground line (`y=272`) + 16 emerald dashed track markers (`y=281`)."""
    dashes = "".join(
        f'<line x1="{54 + i * 70}" y1="281" x2="{86 + i * 70}" y2="281" '
        'stroke="#0DA77D" stroke-opacity="0.26" stroke-width="2" stroke-linecap="round"></line>'
        for i in range(16)
    )
    return (
        '<line x1="36" y1="272" x2="1164" y2="272" stroke="currentColor" '
        'stroke-opacity="0.20" stroke-width="2" stroke-linecap="round"></line>'
        + dashes
    )


def _pop_in_group(inner: str, t0: float, t1: float, dy: float = 14.0, dur: str = RUNWAY_DUR) -> str:
    t_mid = round(t0 + (t1 - t0) * 0.72, 4)
    return (
        '<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
        f'keyTimes="0;{t0:.4f};{t_mid:.4f};0.925;0.975;1" dur="{dur}" repeatCount="indefinite"></animate>'
        '<g>'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="0 {_fmt1(dy)};0 {_fmt1(dy)};0 -2;0 0;0 0;0 6;0 {_fmt1(dy)}" '
        f'keyTimes="0;{t0:.4f};{t_mid:.4f};{t1:.4f};0.925;0.975;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.16 1 0.3 1;0.45 0 0.55 1;0.45 0 0.55 1;0.55 0 0.85 0.45;0.45 0 0.55 1" '
        f'dur="{dur}" repeatCount="indefinite"></animateTransform>'
        f"{inner}</g></g>"
    )


def _pulsing_chevrons(x0: float, y0: float, count: int = 3, step: float = 18.0, color: str = "#0DA77D", dur: str = "1.2s") -> str:
    items = []
    for i in range(count):
        cx = x0 + i * step
        begin = f"{i * 0.18:.2f}s"
        items.append(
            f'<path d="M{_fmt1(cx)} {_fmt1(y0 - 9)} L{_fmt1(cx + 9)} {_fmt1(y0)} L{_fmt1(cx)} {_fmt1(y0 + 9)}" '
            f'fill="none" stroke="{color}" stroke-width="3.0" stroke-linecap="round" stroke-linejoin="round" opacity="0.25">'
            f'<animate attributeName="opacity" values="0.22;1;0.22" dur="{dur}" begin="{begin}" repeatCount="indefinite"></animate></path>'
        )
    return "".join(items)


def _pixel_right_arrow(x: float, y_mid: float, color: str) -> str:
    """Clean anti-aliased directional right arrow centered vertically at `y_mid`."""
    return (
        f'<path d="M{_fmt1(x)} {_fmt1(y_mid)} H{_fmt1(x + 22)} '
        f'M{_fmt1(x + 15)} {_fmt1(y_mid - 7)} L{_fmt1(x + 23)} {_fmt1(y_mid)} L{_fmt1(x + 15)} {_fmt1(y_mid + 7)}" '
        f'fill="none" stroke="{color}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"></path>'
    )


def _pixel_check_badge(cx: float, cy: float, size: float = 28.0) -> str:
    """Clean glowing emerald checkmark circle emblem."""
    r = size / 2.0
    return (
        f'<circle cx="{_fmt1(cx)}" cy="{_fmt1(cy)}" r="{_fmt1(r + 4)}" fill="#0DA77D" fill-opacity="0.14" stroke="#0DA77D" stroke-width="1.5"></circle>'
        f'<circle cx="{_fmt1(cx)}" cy="{_fmt1(cy)}" r="{_fmt1(r)}" fill="#0DA77D"></circle>'
        f'<path d="M{_fmt1(cx - 6)} {_fmt1(cy)} L{_fmt1(cx - 1.5)} {_fmt1(cy + 4.5)} L{_fmt1(cx + 6.5)} {_fmt1(cy - 4)}" '
        'fill="none" stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"></path>'
    )


def _wrap_runway_svg(inner: str, aria_label: str) -> str:
    return (
        '<section style="padding: 0px 12px; margin: 0px 0px 22px;">'
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="330" viewBox="0 0 1200 330" '
        'preserveAspectRatio="xMidYMid meet" data-v2="hero-svg" data-v2-transparent="1" '
        f'role="img" aria-label="{html.escape(aria_label)}" '
        'style="display: block; width: 100%; height: auto; max-width: 677px; margin: 0px auto; '
        'background: transparent; color: rgb(24, 34, 52);">'
        f"{inner}</svg></section>"
    )


def _default_spotlight_center_stage(dur: str = RUNWAY_DUR) -> str:
    """Default Mode-1 center animated mechanism: isometric 3D stage + moving optical camera scanning emerald core."""
    return (
        # Isometric floor deck
        '<polygon points="430,218 584,162 738,218 584,264" fill="currentColor" fill-opacity="0.06" '
        'stroke="currentColor" stroke-opacity="0.26" stroke-width="1.5"></polygon>'
        '<line x1="482" y1="199" x2="636" y2="245" stroke="currentColor" stroke-opacity="0.14" stroke-width="1.1"></line>'
        '<line x1="533" y1="180" x2="687" y2="226" stroke="currentColor" stroke-opacity="0.14" stroke-width="1.1"></line>'
        '<line x1="482" y1="234" x2="636" y2="181" stroke="currentColor" stroke-opacity="0.14" stroke-width="1.1"></line>'
        '<line x1="533" y1="249" x2="687" y2="199" stroke="currentColor" stroke-opacity="0.14" stroke-width="1.1"></line>'
        # Central layered emerald prism / core subject
        '<polygon points="584,132 624,154 584,176 544,154" fill="#0DA77D" fill-opacity="0.22" stroke="#0DA77D" stroke-width="2"></polygon>'
        '<polygon points="544,154 584,176 584,218 544,196" fill="currentColor" fill-opacity="0.10" stroke="currentColor" stroke-opacity="0.45" stroke-width="1.5"></polygon>'
        '<polygon points="624,154 584,176 584,218 624,196" fill="#0DA77D" fill-opacity="0.30" stroke="#0DA77D" stroke-width="1.6"></polygon>'
        '<circle cx="584" cy="154" r="7" fill="#0DA77D">'
        '<animate attributeName="r" values="6;9;6" dur="2.0s" repeatCount="indefinite"></animate></circle>'
        # Orbiting / gliding 3D viewfinder camera moving into framing position
        '<g>'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="452 122;452 122;504 156;504 156;452 122" keyTimes="0;0.34;0.54;0.92;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.23 1 0.32 1;0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="{dur}" repeatCount="indefinite"></animateTransform>'
        '<rect x="0" y="0" width="44" height="30" rx="5" fill="currentColor" fill-opacity="0.88"></rect>'
        '<rect x="6" y="6" width="26" height="16" rx="2" fill="#0DA77D"></rect>'
        '<polygon points="44,8 58,2 58,28 44,22" fill="#0DA77D"></polygon>'
        '<circle cx="37" cy="6" r="2.2" fill="#F59E0B"></circle>'
        "</g>"
    )


def build_runway_spotlight_hero(
    tool_name: str,
    concept_tags: list[str] | None = None,
    right_concept: str = "VERIFIED · OK",
    center_stage_svg: str | None = None,
    led_left: str | None = None,
    led_right: str | None = None,
    runner_svg: str | None = None,
    dur: str = RUNWAY_DUR,
    use_local_profile: bool = True,
    aria_label: str = "",
) -> str:
    """
    Mode 1 Runway Hero (Pass-By Spotlight):
    Top persistent wave-lit brand marquee; bottom articulated runner jogs left->right
    popping up [Tool/Concept Wordmark + Pills] -> [Animated Center Stage] -> [Right Result Monitor].
    """
    l_txt, r_txt, r_rig, _ = _resolve_brand_and_rigs(led_left, led_right, runner_svg, None, use_local_profile)
    tags = concept_tags or ["工作流实测", "夜间反白"]

    # Station 1 (Left x=62..376): Big pure-vector Tool/Concept Wordmark + up to 2 crisp concept pills
    word_svg, _, word_h = vector_text_group(
        tool_name, x=66, y=126, font_size=40.0, fill="currentColor",
        max_width=308, align="left", shadow_fill="#0DA77D", shadow_dx=3.0, shadow_dy=3.0, shadow_opacity=0.22,
    )
    pill_parts: list[str] = []
    px = 66.0
    py = 196.0
    for idx, tag in enumerate(tags[:2]):
        is_em = idx == 0
        psvg, pw = vector_pill_badge(
            tag, x=px, y=py, height=34.0, font_size=16.0,
            bg_fill="#0DA77D" if is_em else "currentColor",
            bg_opacity=0.15 if is_em else 0.07,
            border_stroke="#0DA77D" if is_em else "currentColor",
            text_fill="#0DA77D" if is_em else "currentColor",
            pad_x=13.0, max_width=164.0,
        )
        pill_parts.append(psvg)
        px += pw + 10.0
    station1 = _pop_in_group(
        '<rect x="66" y="114" width="44" height="4" rx="2" fill="#0DA77D"></rect>'
        + word_svg + "".join(pill_parts),
        0.09, 0.19, dy=14, dur=dur,
    )

    # Station 2 (Center x=414..756): Animated Mechanism Stage
    stage2_inner = center_stage_svg if center_stage_svg is not None else _default_spotlight_center_stage(dur)
    station2 = _pop_in_group(stage2_inner, 0.27, 0.36, dy=12, dur=dur)

    # Station 3 (Right x=796..1136): Clean Verified Result Monitor
    rc_svg, _, _ = vector_text_group(
        right_concept, x=966, y=202, font_size=18.5, fill="currentColor", max_width=278, align="center"
    )
    station3_inner = (
        '<rect x="796" y="112" width="340" height="148" rx="10" fill="currentColor" fill-opacity="0.05" '
        'stroke="currentColor" stroke-opacity="0.34" stroke-width="1.8"></rect>'
        '<line x1="796" y1="142" x2="1136" y2="142" stroke="currentColor" stroke-opacity="0.18" stroke-width="1.3"></line>'
        '<circle cx="816" cy="127" r="4" fill="#EF4444" fill-opacity="0.80"></circle>'
        '<circle cx="831" cy="127" r="4" fill="#F59E0B" fill-opacity="0.84"></circle>'
        '<circle cx="846" cy="127" r="4" fill="#0DA77D"></circle>'
        '<path d="M818 166 V154 H832 M1114 166 V154 H1100 M818 232 V244 H832 M1114 232 V244 H1100" '
        'fill="none" stroke="#0DA77D" stroke-opacity="0.65" stroke-width="2" stroke-linecap="round"></path>'
        + _pixel_check_badge(966, 174, size=24.0)
        + rc_svg
    )
    station3 = _pop_in_group(station3_inner, 0.56, 0.65, dy=12, dur=dur)

    # Articulated Pixel Runner Layer jogging across full runway (y=272)
    runner_layer = (
        '<g transform="translate(56 272)">'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="56 272;1248 272;-64 272;56 272" keyTimes="0;0.90;0.901;1" dur="{dur}" repeatCount="indefinite"></animateTransform>'
        f'<g transform="scale(0.90)">{r_rig}</g></g>'
    )

    body = (
        build_top_brand_marquee(l_txt, r_txt, dur=dur)
        + '<g transform="translate(0 30)">'
        + build_runway_ground()
        + station1
        + station2
        + station3
        + runner_layer
        + "</g>"
    )
    lbl = aria_label or f"{l_txt} {r_txt} · {tool_name} 跑道动态片头"
    return _wrap_runway_svg(body, lbl)


def build_runway_switch_enter_hero(
    headline: str,
    old_badge: str,
    old_desc: str,
    new_badge: str,
    new_desc: str,
    screen_title: str = "规则已生效",
    led_left: str | None = None,
    led_right: str | None = None,
    runner_svg: str | None = None,
    standing_svg: str | None = None,
    dur: str = RUNWAY_DUR,
    use_local_profile: bool = True,
    aria_label: str = "",
) -> str:
    """
    Mode 2 Runway Hero (Run-In Screen Entry + Live Old->New Concept Switch):
    Runner follows `>>>` chevrons, leaps into the right-side Workbench Laptop (switching
    to standing pose beside an emerald check card), while left headline + comparison bar
    flips dynamically from `[old_badge] -> old_desc` to `[new_badge] -> new_desc`.
    """
    l_txt, r_txt, r_rig, s_rig = _resolve_brand_and_rigs(led_left, led_right, runner_svg, standing_svg, use_local_profile)

    # Left Headline (x=64..700, y=118..182)
    hl_svg, _, _ = vector_text_group(
        headline, x=64, y=122, font_size=38.0, fill="currentColor",
        max_width=620, align="left", shadow_fill="#0DA77D", shadow_dx=3.0, shadow_dy=3.0, shadow_opacity=0.20,
    )
    headline_group = _pop_in_group(
        '<rect x="64" y="110" width="48" height="4" rx="2" fill="#0DA77D"></rect>' + hl_svg,
        0.08, 0.18, dy=14, dur=dur,
    )

    # Dynamic Comparison Bar (y=198..244): State 1 (0.22..0.57) -> State 2 (0.58..0.96)
    old_p_svg, old_pw = vector_pill_badge(
        old_badge, x=64, y=198, height=40.0, font_size=18.0,
        bg_fill="#EF4444", bg_opacity=0.94, border_stroke="", text_fill="#FFFFFF",
        pad_x=14.0, max_width=230.0, rx=7.0,
    )
    old_arrow_x = 64 + old_pw + 12
    old_desc_x = old_arrow_x + 36
    old_d_svg, _, _ = vector_text_group(
        old_desc, x=old_desc_x, y=202, font_size=21.0, fill="currentColor", max_width=max(120.0, 714 - old_desc_x)
    )
    state_old = (
        '<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.22;0.27;0.565;0.58;1" dur="{dur}" repeatCount="indefinite"></animate>'
        + old_p_svg
        + '<g><animateTransform attributeName="transform" type="translate" values="0 0;5 0;0 0" dur="0.8s" repeatCount="indefinite"></animateTransform>'
        + _pixel_right_arrow(old_arrow_x, 218.0, "#EF4444")
        + "</g>"
        + old_d_svg
        + "</g>"
    )

    new_p_svg, new_pw = vector_pill_badge(
        new_badge, x=64, y=198, height=40.0, font_size=18.0,
        bg_fill="#0DA77D", bg_opacity=0.95, border_stroke="", text_fill="#FFFFFF",
        pad_x=14.0, max_width=254.0, rx=7.0,
    )
    new_arrow_x = 64 + new_pw + 12
    new_desc_x = new_arrow_x + 36
    new_d_svg, _, _ = vector_text_group(
        new_desc, x=new_desc_x, y=202, font_size=21.0, fill="#0DA77D", max_width=max(120.0, 714 - new_desc_x)
    )
    state_new = (
        '<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.57;0.60;0.925;0.975;1" dur="{dur}" repeatCount="indefinite"></animate>'
        + new_p_svg
        + '<g><animateTransform attributeName="transform" type="translate" values="0 0;5 0;0 0" dur="0.8s" repeatCount="indefinite"></animateTransform>'
        + _pixel_right_arrow(new_arrow_x, 218.0, "#0DA77D")
        + "</g>"
        + new_d_svg
        + "</g>"
    )

    # Early guide chevrons pointing runner toward right laptop (visible 0..0.28)
    guide_chevrons = (
        '<g opacity="1">'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.24;0.30;1" dur="{dur}" repeatCount="indefinite"></animate>'
        + _pulsing_chevrons(642, 168, count=3, step=20.0, color="#0DA77D", dur="0.95s")
        + "</g>"
    )

    # Right Smart Workbench / Laptop (`x=760..1142, y=106..272`)
    scr_title_svg, _, _ = vector_text_group(
        screen_title, x=1016, y=184, font_size=17.0, fill="#0F172A", max_width=150, align="center"
    )
    laptop_frame = (
        '<rect x="774" y="106" width="356" height="152" rx="12" fill="#182438" stroke="currentColor" stroke-opacity="0.35" stroke-width="1.8"></rect>'
        '<rect x="752" y="256" width="400" height="14" rx="5" fill="#64748B" fill-opacity="0.45" stroke="currentColor" stroke-opacity="0.28" stroke-width="1.2"></rect>'
        '<circle cx="952" cy="263" r="2.8" fill="#0DA77D"></circle>'
        '<rect x="786" y="118" width="332" height="128" rx="6" fill="#0F1B2E"></rect>'
        '<g opacity="1">'
        f'<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;0.45;0.49;0.95;1" dur="{dur}" repeatCount="indefinite"></animate>'
        '<circle cx="932" cy="182" r="5" fill="#34D399"><animate attributeName="opacity" values="0.2;1;0.2" dur="1.1s" begin="0s" repeatCount="indefinite"></animate></circle>'
        '<circle cx="952" cy="182" r="5" fill="#34D399"><animate attributeName="opacity" values="0.2;1;0.2" dur="1.1s" begin="0.22s" repeatCount="indefinite"></animate></circle>'
        '<circle cx="972" cy="182" r="5" fill="#34D399"><animate attributeName="opacity" values="0.2;1;0.2" dur="1.1s" begin="0.44s" repeatCount="indefinite"></animate></circle>'
        "</g>"
        '<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.45;0.50;0.935;0.975;1" dur="{dur}" repeatCount="indefinite"></animate>'
        '<rect x="786" y="118" width="332" height="128" rx="6" fill="#EBF7F3"></rect>'
        '<path d="M786 226 Q858 206 942 220 T1118 214 L1118 246 L786 246 Z" fill="#C6EDE0"></path>'
        '<circle cx="814" cy="140" r="9" fill="#FBBF24" fill-opacity="0.88"></circle>'
        '<rect x="926" y="132" width="178" height="96" rx="8" fill="#FFFFFF" stroke="#0DA77D" stroke-opacity="0.48" stroke-width="1.5"></rect>'
        + _pixel_check_badge(1016, 159, size=24.0)
        + scr_title_svg
        + '<rect x="944" y="213" width="142" height="5" rx="2.5" fill="#E2E8F0"></rect>'
        '<rect x="944" y="213" width="108" height="5" rx="2.5" fill="#0DA77D"></rect>'
        "</g>"
        # Standing character inside laptop screen (`0.55..0.96`)
        '<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.545;0.555;0.935;0.975;1" dur="{dur}" repeatCount="indefinite"></animate>'
        f'<g transform="translate(854 240) scale(0.60)">{s_rig}</g></g>'
    )

    # Running & Leaping Character entering the laptop (`0..0.555`)
    leaping_runner = (
        '<g opacity="1">'
        f'<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;0.548;0.555;0.975;1" dur="{dur}" repeatCount="indefinite"></animate>'
        '<g transform="translate(56 272)">'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="56 272;724 272;768 242;812 224;854 240;854 240;56 272;56 272" '
        f'keyTimes="0;0.435;0.475;0.515;0.552;0.88;0.89;1" dur="{dur}" repeatCount="indefinite"></animateTransform>'
        '<g>'
        f'<animateTransform attributeName="transform" type="scale" '
        f'values="0.88;0.88;0.76;0.66;0.60;0.60;0.88;0.88" '
        f'keyTimes="0;0.435;0.475;0.515;0.552;0.88;0.89;1" dur="{dur}" repeatCount="indefinite"></animateTransform>'
        f"{r_rig}</g></g></g>"
    )

    body = (
        build_top_brand_marquee(l_txt, r_txt, dur=dur)
        + '<g transform="translate(0 30)">'
        + build_runway_ground()
        + headline_group
        + state_old
        + state_new
        + guide_chevrons
        + laptop_frame
        + leaping_runner
        + "</g>"
    )
    lbl = aria_label or f"{l_txt} {r_txt} · {headline} 跃入工作台与概念切换片头"
    return _wrap_runway_svg(body, lbl)


def build_runway_pipeline_hero(
    left_tag: str = "Markdown 原稿",
    center_tool_tag: str = "CoreText · SMIL",
    right_tag: str = "夜间反色直推",
    led_left: str | None = None,
    led_right: str | None = None,
    runner_svg: str | None = None,
    dur: str = RUNWAY_DUR,
    use_local_profile: bool = True,
    aria_label: str = "",
) -> str:
    """
    Mode 3 Runway Hero (3-Stage Pipeline Relay Run):
    Left typing `>_` code terminal `>>>` Center self-drawing 3D wireframe mesh + Tool Badge
    `>>>` Right animated landscape output player with gliding sailboat & emerald progress bar,
    escorted across the lower runway by the articulated running mascot.
    """
    l_txt, r_txt, r_rig, _ = _resolve_brand_and_rigs(led_left, led_right, runner_svg, None, use_local_profile)

    # Station 1: Left Code Terminal (`x=64..344, y=108..258`)
    lt_svg, lt_w = vector_pill_badge(
        left_tag, x=64, y=224, height=28.0, font_size=14.0,
        bg_fill="currentColor", bg_opacity=0.07, border_stroke="currentColor",
        text_fill="currentColor", pad_x=10.0, max_width=280.0, rx=6.0,
    )
    code_lines = [
        (146, 152, "#34D399", 0.03, 0.11),
        (160, 206, "#93C5FD", 0.07, 0.15),
        (174, 178, "#FBBF24", 0.11, 0.19),
        (188, 224, "#93C5FD", 0.15, 0.23),
        (202, 134, "#34D399", 0.19, 0.26),
    ]
    typing_bars = "".join(
        f'<rect x="106" y="{ly}" width="0" height="6" rx="3" fill="{col}">'
        f'<animate attributeName="width" values="0;0;{lw};{lw};0" '
        f'keyTimes="0;{ts:.3f};{te:.3f};0.94;1" dur="{dur}" repeatCount="indefinite"></animate></rect>'
        for ly, lw, col, ts, te in code_lines
    )
    station1 = (
        '<rect x="64" y="108" width="280" height="110" rx="10" fill="#132238" stroke="currentColor" stroke-opacity="0.30" stroke-width="1.6"></rect>'
        '<rect x="64" y="108" width="280" height="24" rx="10" fill="#233758"></rect>'
        '<rect x="64" y="122" width="280" height="10" fill="#233758"></rect>'
        '<circle cx="82" cy="120" r="3.8" fill="#FF846A"></circle>'
        '<circle cx="96" cy="120" r="3.8" fill="#FFD16C"></circle>'
        '<circle cx="110" cy="120" r="3.8" fill="#52DBBF"></circle>'
        '<path d="M80 144 L89 149 L80 154" fill="none" stroke="#52DBBF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"></path>'
        '<rect x="92" y="152" width="8" height="2.4" fill="#FFFFFF">'
        '<animate attributeName="opacity" values="1;0;1" dur="0.8s" repeatCount="indefinite"></animate></rect>'
        + typing_bars
        + f'<g transform="translate({_fmt1((280 - lt_w) / 2.0)} 0)">{lt_svg}</g>'
    )

    # Connector 1 (`x=364..420`)
    conn1 = _pulsing_chevrons(368, 164, count=3, step=18.0, color="#0DA77D", dur="1.5s")

    # Station 2: Center Self-Drawing Wireframe Terrain + Featured Tool Name Badge (`x=444..756, y=104..258`)
    mesh_lines = [
        ("462,202 512,174 556,142 606,166 654,122 700,164 738,196", "#0DA77D", 2.2),
        ("462,202 522,190 584,174 646,164 738,196", "#60A5FA", 1.8),
        ("512,174 522,190 556,142 584,174 606,166 646,164 654,122 700,164", "#60A5FA", 1.5),
        ("484,210 556,142 624,206 654,122 718,208", "#0DA77D", 1.4),
        ("462,202 738,196", "currentColor", 1.4),
    ]
    wireframe_svg = "".join(
        f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round" '
        'stroke-dasharray="420" stroke-dashoffset="420">'
        f'<animate attributeName="stroke-dashoffset" values="420;420;0;0;420" '
        f'keyTimes="0;0.16;0.48;0.94;1" dur="{dur}" repeatCount="indefinite"></animate></polyline>'
        for pts, col, sw in mesh_lines
    )
    vertices = "".join(
        f'<rect x="{vx - 4}" y="{vy - 4}" width="8" height="8" rx="1.5" fill="#0DA77D">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.41;0.47;0.93;0.97;1" dur="{dur}" repeatCount="indefinite"></animate></rect>'
        for vx, vy in ((556, 142), (654, 122), (606, 166), (512, 174))
    )
    ct_svg, ct_w = vector_pill_badge(
        center_tool_tag, x=444, y=224, height=30.0, font_size=15.0,
        bg_fill="#0DA77D", bg_opacity=0.16, border_stroke="#0DA77D",
        text_fill="#0DA77D", pad_x=13.0, max_width=310.0, rx=7.0,
    )
    station2 = (
        wireframe_svg
        + vertices
        + f'<g transform="translate({_fmt1((312 - ct_w) / 2.0)} 0)">{ct_svg}</g>'
    )

    # Connector 2 (`x=778..834`)
    conn2 = _pulsing_chevrons(780, 164, count=3, step=18.0, color="#0DA77D", dur="1.5s")

    # Station 3: Right Animated Landscape Output Player (`x=856..1136, y=108..258`)
    rt_svg, rt_w = vector_pill_badge(
        right_tag, x=856, y=224, height=28.0, font_size=14.0,
        bg_fill="currentColor", bg_opacity=0.07, border_stroke="currentColor",
        text_fill="currentColor", pad_x=10.0, max_width=280.0, rx=6.0,
    )
    station3 = (
        '<rect x="856" y="108" width="280" height="110" rx="10" fill="#132238" stroke="currentColor" stroke-opacity="0.30" stroke-width="1.6"></rect>'
        '<rect x="864" y="116" width="264" height="78" rx="4" fill="#FFF3D6"></rect>'
        # Landscape fades in at 0.45..0.52 with gliding sailboat
        '<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.45;0.51;0.94;1" dur="{dur}" repeatCount="indefinite"></animate>'
        '<circle cx="1078" cy="136" r="11" fill="#F58B62"></circle>'
        '<polygon points="864,180 924,142 986,180" fill="#80CABE"></polygon>'
        '<polygon points="944,180 1018,132 1094,180" fill="#0DA77D"></polygon>'
        '<polygon points="1034,180 1086,150 1128,180" fill="#105578"></polygon>'
        '<rect x="864" y="176" width="264" height="18" fill="#B4E5EE"></rect>'
        # Gliding sailboat
        '<g>'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;72 0;72 0" '
        f'keyTimes="0;0.48;0.94;1" dur="{dur}" repeatCount="indefinite"></animateTransform>'
        '<polygon points="942,179 972,179 966,185 948,185" fill="#132238"></polygon>'
        '<polygon points="956,161 956,177 944,177" fill="#FFFFFF"></polygon>'
        '<polygon points="958,165 958,177 967,177" fill="#E2E8F0"></polygon>'
        "</g></g>"
        # Bottom player bar & advancing emerald scrubber
        '<polygon points="872,201 872,211 881,206" fill="#FFFFFF"></polygon>'
        '<rect x="892" y="204" width="226" height="4" rx="2" fill="#475569"></rect>'
        '<rect x="892" y="204" width="4" height="4" rx="2" fill="#52DBBF">'
        f'<animate attributeName="width" values="4;4;226;226;4" keyTimes="0;0.46;0.92;0.97;1" dur="{dur}" repeatCount="indefinite"></animate></rect>'
        + f'<g transform="translate({_fmt1((280 - rt_w) / 2.0)} 0)">{rt_svg}</g>'
    )

    # Articulated Runner escorting the 3-stage pipeline along y=272
    runner_layer = (
        '<g transform="translate(56 272)">'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="56 272;1248 272;-64 272;56 272" keyTimes="0;0.90;0.901;1" dur="{dur}" repeatCount="indefinite"></animateTransform>'
        f'<g transform="scale(0.90)">{r_rig}</g></g>'
    )

    body = (
        build_top_brand_marquee(l_txt, r_txt, dur=dur)
        + '<g transform="translate(0 30)">'
        + build_runway_ground()
        + station1
        + conn1
        + station2
        + conn2
        + station3
        + runner_layer
        + "</g>"
    )
    lbl = aria_label or f"{l_txt} {r_txt} · {center_tool_tag} 三站流水线跟跑片头"
    return _wrap_runway_svg(body, lbl)


# ---------------------------------------------------------------------------
# v2.1 Legacy Horizontal Two-Act 1246x220 Engine (Backward Compatible)
# ---------------------------------------------------------------------------

def build_act1_led_banner(
    led_left: str = "EDITORIAL",
    led_right: str = "CRAFT V2",
    dur: str = MASTER_DUR,
) -> str:
    """Rasterize a crisp 2-tone LED dot-matrix banner with mirror reflection and CRT shutter."""
    font_candidates = [
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    font_path = next((p for p in font_candidates if os.path.exists(p)), "")
    font = ImageFont.truetype(font_path, 17, index=0) if font_path else ImageFont.load_default()

    full_text = f"{led_left} {led_right}".strip()
    im = Image.new("L", (240, 26), 0)
    dr = ImageDraw.Draw(im)
    dr.text((2, 2), full_text, fill=255, font=font)
    arr = np.array(im)

    ys, xs = np.where(arr > 95)
    assert len(xs) > 0, f"Failed to rasterize LED text: {full_text}"
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    sub = arr[y0 : y1 + 1, x0 : x1 + 1]
    t_rows, t_cols = sub.shape

    left_advance = int(round(dr.textlength(f"{led_left} ", font=font))) if led_left else 0
    split_col = max(0, (2 + left_advance) - x0) if led_left else 0

    pitch = 6.4 if t_cols <= 136 else max(4.6, 910.0 / (t_cols + 10))
    grid_rows = max(19, t_rows + 2)
    grid_cols = int(round(947.0 / pitch))
    gx0 = 224.0
    gy0 = 24.0

    content_cols = t_cols + 5
    col_off = max(2, (grid_cols - content_cols) // 2)
    row_off = max(1, (grid_rows - t_rows) // 2)
    dot_w = min(4.5, pitch * 0.70)

    bg_lines: list[str] = []
    gx1 = gx0 + (grid_cols - 1) * pitch
    for r in range(grid_rows):
        ry = gy0 + r * pitch
        bg_lines.append(
            f'<line x1="{_fmt1(gx0)}" y1="{_fmt1(ry)}" x2="{_fmt1(gx1)}" y2="{_fmt1(ry)}" '
            f'stroke="currentColor" stroke-opacity="0.10" stroke-width="{_fmt1(dot_w * 0.66)}" '
            f'stroke-linecap="round" stroke-dasharray="0.01 {_fmt1(pitch)}"></line>'
        )

    left_dots: list[str] = []
    right_dots: list[str] = []
    refl_left: dict[int, list[str]] = {}
    refl_right: dict[int, list[str]] = {}
    refl_y0 = gy0 + grid_rows * pitch + 5.5
    refl_depth = 8

    for r in range(t_rows):
        py = gy0 + (row_off + r) * pitch
        k_refl = (t_rows - 1) - r
        for c in range(t_cols):
            if sub[r, c] <= 105:
                continue
            px = gx0 + (col_off + c) * pitch
            tok = f"M{_fmt1(px)} {_fmt1(py)}h.01"
            if c < split_col:
                left_dots.append(tok)
            else:
                right_dots.append(tok)
            if 0 <= k_refl < refl_depth:
                ry = refl_y0 + k_refl * pitch
                rtok = f"M{_fmt1(px)} {_fmt1(ry)}h.01"
                if c < split_col:
                    refl_left.setdefault(k_refl, []).append(rtok)
                else:
                    refl_right.setdefault(k_refl, []).append(rtok)

    cur_c0 = col_off + t_cols + 3
    cur_main: list[str] = []
    cur_refl: dict[int, list[str]] = {}
    for r in range(t_rows):
        py = gy0 + (row_off + r) * pitch
        k_refl = (t_rows - 1) - r
        for dc in (0, 1):
            px = gx0 + (cur_c0 + dc) * pitch
            cur_main.append(f"M{_fmt1(px)} {_fmt1(py)}h.01")
            if 0 <= k_refl < refl_depth:
                ry = refl_y0 + k_refl * pitch
                cur_refl.setdefault(k_refl, []).append(f"M{_fmt1(px)} {_fmt1(ry)}h.01")

    refl_ops = [0.24, 0.19, 0.145, 0.105, 0.075, 0.05, 0.032, 0.018]
    refl_paths: list[str] = []
    for k in range(refl_depth):
        op = refl_ops[k]
        if k in refl_left:
            refl_paths.append(
                f'<path d="{"".join(refl_left[k])}" fill="none" stroke="currentColor" '
                f'stroke-opacity="{op}" stroke-width="{_fmt1(dot_w)}" stroke-linecap="round"></path>'
            )
        if k in refl_right:
            refl_paths.append(
                f'<path d="{"".join(refl_right[k])}" fill="none" stroke="#0DA77D" '
                f'stroke-opacity="{op}" stroke-width="{_fmt1(dot_w)}" stroke-linecap="round"></path>'
            )

    cur_refl_paths = [
        f'<path d="{"".join(cur_refl[k])}" fill="none" stroke="#0DA77D" '
        f'stroke-opacity="{refl_ops[k]}" stroke-width="{_fmt1(dot_w)}" stroke-linecap="round"></path>'
        for k in range(refl_depth)
        if k in cur_refl
    ]
    cursor_svg = (
        '<g opacity="1">'
        f'<animate attributeName="opacity" values="1;0.12;1;0.12;1;1" '
        f'keyTimes="0;0.065;0.13;0.195;0.26;1" dur="{dur}" repeatCount="indefinite"></animate>'
        f'<path d="{"".join(cur_main)}" fill="none" stroke="#0DA77D" stroke-width="{_fmt1(dot_w)}" stroke-linecap="round"></path>'
        + "".join(cur_refl_paths)
        + "</g>"
    )

    banner_inner = (
        "".join(bg_lines)
        + (f'<path d="{"".join(left_dots)}" fill="none" stroke="currentColor" stroke-width="{_fmt1(dot_w)}" stroke-linecap="round"></path>' if left_dots else "")
        + (f'<path d="{"".join(right_dots)}" fill="none" stroke="#0DA77D" stroke-width="{_fmt1(dot_w)}" stroke-linecap="round"></path>' if right_dots else "")
        + "".join(refl_paths)
        + cursor_svg
    )

    cx, cy = 698.0, 86.0
    return (
        '<g opacity="1">'
        f'<animate attributeName="opacity" values="1;1;0;0;1;1" '
        f'keyTimes="0;0.302;0.316;0.916;0.930;1" dur="{dur}" repeatCount="indefinite"></animate>'
        f'<g transform="translate({_fmt1(cx)} {_fmt1(cy)})">'
        '<g>'
        '<animateTransform attributeName="transform" type="scale" '
        'values="1 1;1 1;1 0.025;0.02 0.025;0.02 0.025;1 0.025;1 1;1 1" '
        'keyTimes="0;0.274;0.298;0.316;0.916;0.936;0.960;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.55 0 0.85 0.45;0.55 0 0.85 0.45;0.45 0 0.55 1;0.23 1 0.32 1;0.23 1 0.32 1;0.45 0 0.55 1" '
        f'dur="{dur}" repeatCount="indefinite"></animateTransform>'
        f'<g transform="translate(-{_fmt1(cx)} -{_fmt1(cy)})">'
        f"{banner_inner}"
        "</g></g></g></g>"
    )


def wrap_act2_window(inner: str, dur: str = MASTER_DUR) -> str:
    return (
        '<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
        f'keyTimes="0;0.316;0.332;0.888;0.914;1" dur="{dur}" repeatCount="indefinite"></animate>'
        f"{inner}</g>"
    )


def rise_group(inner: str, t0: float, t1: float, dy: float = 20.0, dur: str = MASTER_DUR) -> str:
    t_mid = round(t0 + (t1 - t0) * 0.72, 4)
    kt_op = f"0;{t0:.4f};{t_mid:.4f};0.89;0.915;1"
    kt_tr = f"0;{t0:.4f};{t_mid:.4f};{t1:.4f};0.89;0.915;1"
    return (
        '<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt_op}" dur="{dur}" repeatCount="indefinite"></animate>'
        '<g>'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="0 {_fmt1(dy)};0 {_fmt1(dy)};0 -2;0 0;0 0;0 8;0 {_fmt1(dy)}" '
        f'keyTimes="{kt_tr}" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.16 1 0.3 1;0.45 0 0.55 1;0.45 0 0.55 1;0.55 0 0.85 0.45;0.45 0 0.55 1" '
        f'dur="{dur}" repeatCount="indefinite"></animateTransform>'
        f"{inner}</g></g>"
    )


def fade_group(inner: str, t0: float, t1: float, dur: str = MASTER_DUR) -> str:
    return (
        '<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
        f'keyTimes="0;{t0:.4f};{t1:.4f};0.888;0.912;1" dur="{dur}" repeatCount="indefinite"></animate>'
        f"{inner}</g>"
    )


def draw_stroke_path(
    d: str,
    stroke: str,
    width: float,
    length: float,
    t0: float,
    t1: float,
    dur: str = MASTER_DUR,
    opacity: float = 1.0,
) -> str:
    l_s = _fmt1(length)
    return (
        f'<path d="{d}" fill="none" stroke="{stroke}" stroke-opacity="{opacity}" '
        f'stroke-width="{_fmt1(width)}" stroke-linecap="round" stroke-dasharray="{l_s}" stroke-dashoffset="{l_s}">'
        f'<animate attributeName="stroke-dashoffset" values="{l_s};{l_s};0;0;{l_s}" '
        f'keyTimes="0;{t0:.4f};{t1:.4f};0.89;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.23 1 0.32 1;0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="{dur}" repeatCount="indefinite"></animate></path>'
    )


def scene_editorial_scan_wave(dur: str = MASTER_DUR) -> str:
    parts: list[str] = []
    paper = (
        '<rect x="245" y="26" width="905" height="162" rx="12" fill="currentColor" fill-opacity="0.04" '
        'stroke="currentColor" stroke-opacity="0.16" stroke-width="1.4"></rect>'
        '<circle cx="272" cy="48" r="4" fill="currentColor" fill-opacity="0.45"></circle>'
        '<circle cx="288" cy="48" r="4" fill="#94A3B8" fill-opacity="0.55"></circle>'
        '<circle cx="304" cy="48" r="4" fill="#0DA77D"></circle>'
    )
    parts.append(rise_group(paper, 0.32, 0.38, dy=12, dur=dur))
    for ry, x0, x1, ts, te in ((78, 285, 640, 0.38, 0.48), (106, 285, 790, 0.46, 0.57), (134, 285, 560, 0.55, 0.65)):
        parts.append(
            f'<line x1="{x0}" y1="{ry}" x2="{x1+90}" y2="{ry}" stroke="currentColor" '
            'stroke-opacity="0.12" stroke-width="4" stroke-dasharray="18 10" stroke-linecap="round"></line>'
        )
        parts.append(draw_stroke_path(f"M{x0} {ry} H{x1}", "currentColor", 4.6, x1 - x0, ts, te, dur=dur, opacity=0.78))
        parts.append(fade_group(
            f'<rect x="{x1 + 16}" y="{ry - 7}" width="72" height="14" rx="4" fill="#0DA77D" fill-opacity="0.18" stroke="#0DA77D" stroke-width="1.2"></rect>',
            te - 0.01, te + 0.03, dur=dur,
        ))
    parts.append(
        '<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.37;0.40;0.66;0.70;1" dur="{dur}" repeatCount="indefinite"></animate>'
        '<g><animateTransform attributeName="transform" type="translate" '
        'values="280 0;280 0;1095 0;1095 0" keyTimes="0;0.38;0.66;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.42 0 0.58 1;0.45 0 0.55 1" '
        f'dur="{dur}" repeatCount="indefinite"></animateTransform>'
        '<line x1="0" y1="62" x2="0" y2="152" stroke="#0DA77D" stroke-width="2.2" stroke-opacity="0.75"></line>'
        '<circle cx="0" cy="106" r="5" fill="#0DA77D"></circle></g></g>'
    )
    wave_d = "M285 166 Q345 156 405 166 T525 166 T645 166 T765 166 T885 166 T1005 166 T1110 166"
    parts.append(
        '<g><animateTransform attributeName="transform" type="translate" values="-4 0;4 0;-4 0" dur="2.8s" repeatCount="indefinite"></animateTransform>'
        + draw_stroke_path(wave_d, "#0DA77D", 2.6, 860, 0.56, 0.69, dur=dur, opacity=0.9) + "</g>"
    )
    return wrap_act2_window("".join(parts), dur=dur)


def scene_chaos_to_bento(dur: str = MASTER_DUR) -> str:
    parts: list[str] = []
    for nx, ny, ang, t0 in ((268, 56, -11, 0.33), (338, 108, 9, 0.35), (274, 134, -7, 0.37)):
        note = (
            f'<g transform="rotate({ang} {nx+42} {ny+22})">'
            f'<rect x="{nx}" y="{ny}" width="84" height="44" rx="6" fill="currentColor" fill-opacity="0.06" '
            'stroke="currentColor" stroke-opacity="0.32" stroke-width="1.3"></rect>'
            f'<line x1="{nx+12}" y1="{ny+15}" x2="{nx+58}" y2="{ny+15}" stroke="currentColor" stroke-opacity="0.45" stroke-width="2.2" stroke-linecap="round"></line>'
            f'<line x1="{nx+12}" y1="{ny+27}" x2="{nx+44}" y2="{ny+27}" stroke="#94A3B8" stroke-width="2" stroke-linecap="round"></line></g>'
        )
        parts.append(rise_group(note, t0, t0 + 0.06, dy=14, dur=dur))
    gate = (
        '<rect x="520" y="38" width="12" height="144" rx="6" fill="#0DA77D" fill-opacity="0.22" stroke="#0DA77D" stroke-width="1.8"></rect>'
        '<circle cx="526" cy="110" r="18" fill="#0DA77D" fill-opacity="0.14" stroke="#0DA77D" stroke-width="1.8"></circle>'
        '<path d="M519 110 H533 M528 104 L534 110 L528 116" fill="none" stroke="#0DA77D" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"></path>'
    )
    parts.append(rise_group(gate, 0.36, 0.43, dy=16, dur=dur))
    parts.append(draw_stroke_path("M426 110 H506", "#94A3B8", 2.0, 82, 0.42, 0.49, dur=dur, opacity=0.75))
    parts.append(draw_stroke_path("M546 110 H622", "#0DA77D", 2.4, 78, 0.47, 0.54, dur=dur, opacity=0.95))
    parts.append(rise_group(
        '<rect x="636" y="32" width="510" height="156" rx="12" fill="currentColor" fill-opacity="0.04" stroke="currentColor" stroke-opacity="0.22" stroke-width="1.5"></rect>',
        0.45, 0.52, dy=14, dur=dur,
    ))
    for bx, by, bw, bh, accent, t0 in ((654, 48, 224, 124, True, 0.52), (894, 48, 234, 56, False, 0.57), (894, 116, 234, 56, False, 0.62)):
        st = "#0DA77D" if accent else "currentColor"
        op = "0.14" if accent else "0.06"
        card = (
            f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8" fill="{st}" fill-opacity="{op}" '
            f'stroke="{st}" stroke-opacity="{"0.85" if accent else "0.28"}" stroke-width="1.5"></rect>'
            f'<line x1="{bx+18}" y1="{by+22}" x2="{bx+min(bw-36, 110)}" y2="{by+22}" stroke="{st}" stroke-width="3" stroke-linecap="round"></line>'
            f'<line x1="{bx+18}" y1="{by+38}" x2="{bx+bw-34}" y2="{by+38}" stroke="#94A3B8" stroke-width="2" stroke-linecap="round"></line>'
        )
        if accent:
            card += (
                f'<circle cx="{bx+bw-28}" cy="{by+bh-28}" r="14" fill="#0DA77D"></circle>'
                f'<path d="M{bx+bw-34} {by+bh-28} L{bx+bw-29.5} {by+bh-23.5} L{bx+bw-21} {by+bh-32.5}" '
                'fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"></path>'
            )
        parts.append(rise_group(card, t0, t0 + 0.06, dy=14, dur=dur))
    return wrap_act2_window("".join(parts), dur=dur)


def scene_balance_tradeoff(dur: str = MASTER_DUR) -> str:
    parts: list[str] = []
    base = (
        '<ellipse cx="695" cy="188" rx="185" ry="14" fill="#94A3B8" fill-opacity="0.14"></ellipse>'
        '<polygon points="665,186 725,186 706,112 684,112" fill="currentColor" fill-opacity="0.12" stroke="currentColor" stroke-opacity="0.38" stroke-width="1.5"></polygon>'
        '<circle cx="695" cy="108" r="10" fill="#0DA77D"></circle>'
        '<circle cx="695" cy="108" r="4" fill="#FFFFFF"></circle>'
    )
    parts.append(rise_group(base, 0.32, 0.39, dy=16, dur=dur))
    beam_inner = (
        '<line x1="415" y1="108" x2="975" y2="108" stroke="currentColor" stroke-width="3.2" stroke-linecap="round"></line>'
        '<line x1="455" y1="108" x2="455" y2="146" stroke="currentColor" stroke-opacity="0.45" stroke-width="1.6"></line>'
        '<rect x="375" y="146" width="160" height="8" rx="4" fill="currentColor" fill-opacity="0.35"></rect>'
        '<rect x="392" y="122" width="126" height="22" rx="4" fill="#94A3B8" fill-opacity="0.38" stroke="currentColor" stroke-opacity="0.32" stroke-width="1.2"></rect>'
        '<rect x="404" y="98" width="102" height="22" rx="4" fill="#94A3B8" fill-opacity="0.28" stroke="currentColor" stroke-opacity="0.28" stroke-width="1.2"></rect>'
        '<rect x="418" y="76" width="74" height="20" rx="4" fill="#94A3B8" fill-opacity="0.20" stroke="currentColor" stroke-opacity="0.24" stroke-width="1.2"></rect>'
        '<line x1="935" y1="108" x2="935" y2="146" stroke="#0DA77D" stroke-width="1.8"></line>'
        '<rect x="855" y="146" width="160" height="8" rx="4" fill="#0DA77D"></rect>'
        '<polygon points="935,74 978,100 935,126 892,100" fill="#0DA77D" fill-opacity="0.24" stroke="#0DA77D" stroke-width="2.2"></polygon>'
        '<polygon points="935,88 958,100 935,112 912,100" fill="#0DA77D"></polygon>'
    )
    tilting_beam = (
        '<g><animateTransform attributeName="transform" type="rotate" '
        'values="-10 695 108;-10 695 108;4 695 108;-2 695 108;0 695 108;0 695 108" '
        'keyTimes="0;0.40;0.54;0.62;0.69;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.23 1 0.32 1;0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="{dur}" repeatCount="indefinite"></animateTransform>{beam_inner}</g>'
    )
    parts.append(fade_group(tilting_beam, 0.36, 0.42, dur=dur))
    eq_badge = (
        '<path d="M672 44 H718" stroke="#0DA77D" stroke-width="2.4" stroke-linecap="round"></path>'
        '<circle cx="695" cy="44" r="5" fill="#0DA77D"></circle>'
        '<circle cx="695" cy="44" r="12" fill="none" stroke="#0DA77D" stroke-width="1.2" stroke-opacity="0.45">'
        '<animate attributeName="r" values="6;18;6" dur="2.2s" repeatCount="indefinite"></animate>'
        '<animate attributeName="opacity" values="0.8;0.1;0.8" dur="2.2s" repeatCount="indefinite"></animate></circle>'
    )
    parts.append(fade_group(eq_badge, 0.64, 0.70, dur=dur))
    return wrap_act2_window("".join(parts), dur=dur)


def scene_agent_relay_network(dur: str = MASTER_DUR) -> str:
    parts: list[str] = []
    inp = (
        '<rect x="260" y="74" width="112" height="72" rx="10" fill="currentColor" fill-opacity="0.06" '
        'stroke="currentColor" stroke-opacity="0.35" stroke-width="1.5"></rect>'
        '<line x1="280" y1="98" x2="348" y2="98" stroke="currentColor" stroke-opacity="0.6" stroke-width="3" stroke-linecap="round"></line>'
        '<line x1="280" y1="114" x2="332" y2="114" stroke="#94A3B8" stroke-width="2.4" stroke-linecap="round"></line>'
        '<line x1="280" y1="128" x2="318" y2="128" stroke="#94A3B8" stroke-width="2.4" stroke-linecap="round"></line>'
    )
    parts.append(rise_group(inp, 0.32, 0.38, dy=14, dur=dur))
    for d, ts, te in (("M374 110 C430 110 438 54 510 54", 0.38, 0.46), ("M374 110 H510", 0.40, 0.48), ("M374 110 C430 110 438 166 510 166", 0.42, 0.50)):
        parts.append(draw_stroke_path(d, "#0DA77D", 2.2, 180, ts, te, dur=dur, opacity=0.85))
    for ny, t0 in ((32, 0.44), (88, 0.48), (144, 0.52)):
        node = (
            f'<rect x="512" y="{ny}" width="236" height="44" rx="8" fill="currentColor" fill-opacity="0.06" '
            'stroke="currentColor" stroke-opacity="0.28" stroke-width="1.4"></rect>'
            f'<circle cx="536" cy="{ny+22}" r="6" fill="#0DA77D"></circle>'
            f'<line x1="554" y1="{ny+16}" x2="668" y2="{ny+16}" stroke="currentColor" stroke-opacity="0.65" stroke-width="2.6" stroke-linecap="round"></line>'
            f'<line x1="554" y1="{ny+28}" x2="722" y2="{ny+28}" stroke="#94A3B8" stroke-width="2" stroke-linecap="round"></line>'
        )
        parts.append(rise_group(node, t0, t0 + 0.06, dy=12, dur=dur))
    for d, ts, te in (("M750 54 C826 54 834 110 910 110", 0.54, 0.62), ("M750 110 H910", 0.56, 0.64), ("M750 166 C826 166 834 110 910 110", 0.58, 0.66)):
        parts.append(draw_stroke_path(d, "#0DA77D", 2.2, 200, ts, te, dur=dur, opacity=0.85))
    deliverable = (
        '<rect x="914" y="54" width="224" height="112" rx="12" fill="#0DA77D" fill-opacity="0.12" stroke="#0DA77D" stroke-width="2"></rect>'
        '<circle cx="964" cy="110" r="22" fill="#0DA77D"></circle>'
        '<path d="M954 110 L961 117 L975 103" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"></path>'
        '<line x1="1002" y1="94" x2="1110" y2="94" stroke="currentColor" stroke-width="3.4" stroke-linecap="round"></line>'
        '<line x1="1002" y1="112" x2="1096" y2="112" stroke="#0DA77D" stroke-width="2.6" stroke-linecap="round"></line>'
        '<line x1="1002" y1="128" x2="1076" y2="128" stroke="#94A3B8" stroke-width="2.2" stroke-linecap="round"></line>'
    )
    parts.append(rise_group(deliverable, 0.62, 0.70, dy=16, dur=dur))
    return wrap_act2_window("".join(parts), dur=dur)


def scene_lens_layer_peel(dur: str = MASTER_DUR) -> str:
    parts: list[str] = []
    parts.append(fade_group('<ellipse cx="670" cy="186" rx="220" ry="16" fill="#94A3B8" fill-opacity="0.14"></ellipse>', 0.32, 0.38, dur=dur))
    parts.append(rise_group(
        '<polygon points="480,152 670,118 860,152 670,186" fill="currentColor" fill-opacity="0.08" stroke="currentColor" stroke-opacity="0.35" stroke-width="1.6"></polygon>',
        0.33, 0.39, dy=14, dur=dur,
    ))
    l2_inner = (
        '<polygon points="480,126 670,92 860,126 670,160" fill="#0DA77D" fill-opacity="0.16" stroke="#0DA77D" stroke-width="2"></polygon>'
        '<circle cx="670" cy="126" r="14" fill="#0DA77D" fill-opacity="0.35" stroke="#0DA77D" stroke-width="1.8"></circle>'
        '<circle cx="670" cy="126" r="5" fill="#0DA77D"></circle>'
    )
    parts.append(
        '<g><animateTransform attributeName="transform" type="translate" '
        'values="0 22;0 22;0 -8;0 -8;0 22" keyTimes="0;0.42;0.56;0.88;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.23 1 0.32 1;0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="{dur}" repeatCount="indefinite"></animateTransform>{l2_inner}</g>'
    )
    l3_inner = '<polygon points="480,104 670,70 860,104 670,138" fill="currentColor" fill-opacity="0.06" stroke="currentColor" stroke-opacity="0.55" stroke-width="1.8"></polygon>'
    parts.append(
        '<g><animateTransform attributeName="transform" type="translate" '
        'values="0 38;0 38;0 -34;0 -34;0 38" keyTimes="0;0.42;0.58;0.88;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.23 1 0.32 1;0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="{dur}" repeatCount="indefinite"></animateTransform>{l3_inner}</g>'
    )
    parts.append(draw_stroke_path("M874 68 H960", "currentColor", 1.5, 90, 0.56, 0.63, dur=dur, opacity=0.45))
    parts.append(draw_stroke_path("M874 118 H960", "#0DA77D", 2.0, 90, 0.59, 0.66, dur=dur, opacity=0.90))
    parts.append(draw_stroke_path("M874 152 H960", "currentColor", 1.5, 90, 0.62, 0.69, dur=dur, opacity=0.45))
    for ax, ay, is_em, t0 in ((968, 57, False, 0.61), (968, 107, True, 0.64), (968, 141, False, 0.67)):
        st = "#0DA77D" if is_em else "currentColor"
        pill = (
            f'<rect x="{ax}" y="{ay}" width="152" height="22" rx="5" fill="{st}" fill-opacity="{"0.16" if is_em else "0.06"}" '
            f'stroke="{st}" stroke-opacity="{"0.85" if is_em else "0.30"}" stroke-width="1.3"></rect>'
            f'<line x1="{ax+14}" y1="{ay+11}" x2="{ax+118}" y2="{ay+11}" stroke="{st}" stroke-opacity="{"0.95" if is_em else "0.50"}" stroke-width="2.6" stroke-linecap="round"></line>'
        )
        parts.append(fade_group(pill, t0, t0 + 0.04, dur=dur))
    lens = (
        '<g><animateTransform attributeName="transform" type="translate" '
        'values="310 116;310 116;390 108;390 108" keyTimes="0;0.36;0.54;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.23 1 0.32 1;0.45 0 0.55 1" '
        f'dur="{dur}" repeatCount="indefinite"></animateTransform>'
        '<circle cx="0" cy="0" r="34" fill="#0DA77D" fill-opacity="0.08" stroke="#0DA77D" stroke-width="2.8"></circle>'
        '<line x1="24" y1="24" x2="46" y2="46" stroke="currentColor" stroke-width="5" stroke-linecap="round"></line></g>'
    )
    parts.append(fade_group(lens, 0.34, 0.40, dur=dur))
    return wrap_act2_window("".join(parts), dur=dur)


SCENE_BUILDERS = {
    "editorial_scan_wave": scene_editorial_scan_wave,
    "chaos_to_bento": scene_chaos_to_bento,
    "balance_tradeoff": scene_balance_tradeoff,
    "agent_relay_network": scene_agent_relay_network,
    "lens_layer_peel": scene_lens_layer_peel,
}


def build_two_act_hero(
    act2_svg: str,
    led_left: str | None = None,
    led_right: str | None = None,
    left_mascot_svg: str | None = None,
    aria_label: str = "双幕动态开篇头图",
    dur: str = MASTER_DUR,
    use_local_profile: bool = True,
) -> str:
    """Assemble a legacy v2.1 1246x220 Two-Act Pure-SVG opening hero."""
    prof = load_local_brand_profile() if use_local_profile else {}
    l_txt = prof.get("led_left", "EDITORIAL") if led_left is None else led_left
    r_txt = prof.get("led_right", "CRAFT V2") if led_right is None else led_right

    if left_mascot_svg is None:
        m_path = prof.get("mascot_svg_path", "")
        if m_path and Path(m_path).expanduser().exists():
            left_mascot_svg = Path(m_path).expanduser().read_text(encoding="utf-8")
        else:
            left_mascot_svg = default_left_emblem_svg()

    act1_svg = build_act1_led_banner(led_left=l_txt, led_right=r_txt, dur=dur)
    return (
        '<section style="padding: 0px 12px; margin: 0px 0px 22px;">'
        '<svg xmlns="http://www.w3.org/2000/svg" width="1246" height="220" viewBox="0 0 1246 220" '
        'preserveAspectRatio="xMidYMid meet" data-v2="hero-svg" data-v2-transparent="1" '
        f'role="img" aria-label="{html.escape(aria_label)}" '
        'style="display: block; width: 100%; height: auto; max-width: 1246px; margin: 0px auto; '
        'background: transparent; color: rgb(44, 56, 74);">'
        f"{act1_svg}"
        f"{act2_svg}"
        f"{left_mascot_svg}"
        "</svg></section>"
    )


def _self_test() -> None:
    import editorial_v2_kit as kit

    # Test all 3 v2.2 Runway Runner modes (open-source generic rig)
    runway_cases = [
        ("runway_spotlight", build_runway_spotlight_hero(
            "Claude Code", ["纯矢量 SMIL", "夜间反白"], "一键直推草稿箱",
            led_left="CRAFT", led_right="STUDIO V2.2", use_local_profile=False,
        )),
        ("runway_switch_enter", build_runway_switch_enter_hero(
            "Workspace Minis", "裸挂账号", "权限失控风险", "数字工牌", "拟稿+真人单向门",
            screen_title="护栏已生效", led_left="CRAFT", led_right="STUDIO V2.2", use_local_profile=False,
        )),
        ("runway_pipeline", build_runway_pipeline_hero(
            "Markdown 原稿", "CoreText · SMIL", "草稿箱直推",
            led_left="CRAFT", led_right="STUDIO V2.2", use_local_profile=False,
        )),
    ]
    for name, hero in runway_cases:
        assert "#111827" not in hero, f"Found #111827 in {name}"
        assert "<text" not in hero.lower(), f"Found <text> tag in {name}"
        body = kit.wrap_root_section([hero, kit.wrap_p("示例检验正文。")])
        res = kit.lint_v2_article(body, privacy_tokens=[], privacy_price_regex=None)
        print(f"Runway [{name}] PASSED: {len(hero.encode('utf-8')) / 1024:.1f} KB, anims={hero.count('<animate')}, lint={res}")

    # Test legacy v2.1 5 scenes
    for name, fn in SCENE_BUILDERS.items():
        hero = build_two_act_hero(fn(MASTER_DUR), led_left="CRAFT", led_right="STUDIO", use_local_profile=False)
        assert "#111827" not in hero, f"Found #111827 in {name}"
        body = kit.wrap_root_section([hero, kit.wrap_p("示例检验正文。")])
        res = kit.lint_v2_article(body, privacy_tokens=[], privacy_price_regex=None)
        print(f"TwoAct [{name}] PASSED: {len(hero.encode('utf-8')) / 1024:.1f} KB, anims={hero.count('<animate')}, lint={res}")


def _render_gallery(out_path: str, use_local_profile: bool = False) -> None:
    import editorial_v2_kit as kit

    blocks = [
        kit.make_badge_heading("跑道模式一", "SPOTLIGHT", "小人跑过依次点亮：工具大字招牌 + 动态实操台 + 成果监视屏"),
        build_runway_spotlight_hero(
            "Claude Code", ["纯矢量 SMIL", "夜间反白"], "云端回读零残留",
            use_local_profile=use_local_profile,
        ),
        kit.make_badge_heading("跑道模式二", "SWITCH & ENTER", "小人沿箭头跃入右侧工作台屏幕 + 左侧新旧概念动态切换"),
        build_runway_switch_enter_hero(
            "Google Team Minis", "裸挂个人号", "身份混用高危", "数字工牌 @agents", "拟稿+真人单向门",
            screen_title="护栏已生效", use_local_profile=use_local_profile,
        ),
        kit.make_badge_heading("跑道模式三", "PIPELINE RELAY", "小人全程跟跑护送：敲代码终端 >>> 自绘线框与工具名 >>> 成片播放器"),
        build_runway_pipeline_hero(
            "Markdown 原稿", "CoreText · SMIL", "夜间反色直推",
            use_local_profile=use_local_profile,
        ),
        kit.make_emerald_divider(),
        kit.make_colophon_stamp(left_env="RUNWAY GALLERY · wechat-editorial-craft v2.2"),
    ]
    inner = kit.wrap_root_section(blocks)
    kit.lint_v2_article(inner, privacy_tokens=[], privacy_price_regex=None)
    html_out = kit.build_preview_shell("wechat-editorial-craft v2.2 双层跑道小人三模式总览", "", inner, author="示例作者")
    Path(out_path).write_text(html_out, encoding="utf-8")
    print(f"Wrote v2.2 runway gallery -> {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--render-gallery", default="")
    parser.add_argument("--local-profile", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        _self_test()
    if args.render_gallery:
        _render_gallery(args.render_gallery, use_local_profile=args.local_profile)
