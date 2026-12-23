#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Two-Act 1246x220 Pure-SVG Opening Masthead Engine for `wechat-editorial-craft` v2.1.

Architecture:
- Always-On Left Anchor: Loads optional local personal brand SVG mascot from
  `~/.config/wechat-editorial-craft/brand_profile.json` (kept strictly outside Git),
  or renders a clean minimal animated geometric emblem for generic open-source use.
- Act 1 (0.00..0.31 of 7.2s): Crisp LED Dot-Matrix Brand Banner (`led_left` in
  `currentColor` + `led_right` & blinking vertical cursor in `#0DA77D` emerald) with
  fading upside-down mirror reflection underneath, collapsing via CRT shutter scale.
- Act 2 (0.32..0.91 of 7.2s): Bespoke story-driven miniature motion scene tailored to
  each article's concrete object, contrast, or turning point (`一文一景`). Includes
  reusable SMIL choreography primitives AND 5 distinct non-staircase scene builders so
  articles never repeat a single cliché animation.

100% Dark-Mode safe (`currentColor`, zero literal `#111827`).
"""
from __future__ import annotations

import argparse
import html
import json
import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

MASTER_DUR = "7.2s"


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


def default_left_emblem_svg() -> str:
    """Clean dark-mode-safe minimal animated editorial emblem when no personal mascot is configured."""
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


# ---------------------------------------------------------------------------
# Act-1 LED Dot-Matrix Brand Banner + Upside-Down Mirror Reflection + CRT Wipe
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


# ---------------------------------------------------------------------------
# Reusable Act-2 Choreography Primitives (0.316..0.914 window of 7.2s)
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# 5 Distinct Non-Staircase Act-2 Reference Story Scenes (`一文一景`)
# ---------------------------------------------------------------------------

def scene_editorial_scan_wave(dur: str = MASTER_DUR) -> str:
    """Archetype 1 (Writing / Typesetting / Review): Optical emerald scan cursor aligns rough copy into clean baselines above a flowing wave."""
    parts: list[str] = []
    # Faint paper stage frame
    paper = (
        '<rect x="245" y="26" width="905" height="162" rx="12" fill="currentColor" fill-opacity="0.04" '
        'stroke="currentColor" stroke-opacity="0.16" stroke-width="1.4"></rect>'
        '<circle cx="272" cy="48" r="4" fill="currentColor" fill-opacity="0.45"></circle>'
        '<circle cx="288" cy="48" r="4" fill="#94A3B8" fill-opacity="0.55"></circle>'
        '<circle cx="304" cy="48" r="4" fill="#0DA77D"></circle>'
    )
    parts.append(rise_group(paper, 0.32, 0.38, dy=12, dur=dur))

    # Three rows of rough misaligned gray strokes snapping into aligned editorial lines as the emerald cursor sweeps across
    row_specs = [
        (78, 285, 640, 0.38, 0.48),
        (106, 285, 790, 0.46, 0.57),
        (134, 285, 560, 0.55, 0.65),
    ]
    for ry, x0, x1, ts, te in row_specs:
        # Rough faint guide
        parts.append(
            f'<line x1="{x0}" y1="{ry}" x2="{x1+90}" y2="{ry}" stroke="currentColor" '
            'stroke-opacity="0.12" stroke-width="4" stroke-dasharray="18 10" stroke-linecap="round"></line>'
        )
        # Clean aligned ink baseline drawn by scan pass
        parts.append(draw_stroke_path(f"M{x0} {ry} H{x1}", "currentColor", 4.6, x1 - x0, ts, te, dur=dur, opacity=0.78))
        # Emerald highlight accent pill at end of row
        parts.append(fade_group(
            f'<rect x="{x1 + 16}" y="{ry - 7}" width="72" height="14" rx="4" fill="#0DA77D" fill-opacity="0.18" stroke="#0DA77D" stroke-width="1.2"></rect>',
            te - 0.01, te + 0.03, dur=dur,
        ))

    # Sweeping vertical emerald optical scanner beam + glowing dot
    parts.append(
        '<g opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.37;0.40;0.66;0.70;1" dur="{dur}" repeatCount="indefinite"></animate>'
        '<g><animateTransform attributeName="transform" type="translate" '
        'values="280 0;280 0;1095 0;1095 0" keyTimes="0;0.38;0.66;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.42 0 0.58 1;0.45 0 0.55 1" '
        f'dur="{dur}" repeatCount="indefinite"></animateTransform>'
        '<line x1="0" y1="62" x2="0" y2="152" stroke="#0DA77D" stroke-width="2.2" stroke-opacity="0.75"></line>'
        '<circle cx="0" cy="106" r="5" fill="#0DA77D"></circle>'
        "</g></g>"
    )

    # Bottom oscillating emerald editorial wave baseline
    wave_d = "M285 166 Q345 156 405 166 T525 166 T645 166 T765 166 T885 166 T1005 166 T1110 166"
    parts.append(
        '<g>'
        '<animateTransform attributeName="transform" type="translate" values="-4 0;4 0;-4 0" '
        'dur="2.8s" repeatCount="indefinite"></animateTransform>'
        + draw_stroke_path(wave_d, "#0DA77D", 2.6, 860, 0.56, 0.69, dur=dur, opacity=0.9)
        + "</g>"
    )
    return wrap_act2_window("".join(parts), dur=dur)


def scene_chaos_to_bento(dur: str = MASTER_DUR) -> str:
    """Archetype 2 (SOP / Workflow / PKM): Chaotic tilted notes pass through an emerald gate and snap into a clean 3-slot bento tray."""
    parts: list[str] = []

    # Left: 3 messy tilted sticky notes floating chaotically
    chaotic_notes = [
        (268, 56, -11, 0.33),
        (338, 108, 9, 0.35),
        (274, 134, -7, 0.37),
    ]
    for nx, ny, ang, t0 in chaotic_notes:
        note = (
            f'<g transform="rotate({ang} {nx+42} {ny+22})">'
            f'<rect x="{nx}" y="{ny}" width="84" height="44" rx="6" fill="currentColor" fill-opacity="0.06" '
            'stroke="currentColor" stroke-opacity="0.32" stroke-width="1.3"></rect>'
            f'<line x1="{nx+12}" y1="{ny+15}" x2="{nx+58}" y2="{ny+15}" stroke="currentColor" stroke-opacity="0.45" stroke-width="2.2" stroke-linecap="round"></line>'
            f'<line x1="{nx+12}" y1="{ny+27}" x2="{nx+44}" y2="{ny+27}" stroke="#94A3B8" stroke-width="2" stroke-linecap="round"></line>'
            "</g>"
        )
        parts.append(rise_group(note, t0, t0 + 0.06, dy=14, dur=dur))

    # Center: Emerald filter prism / sorting gate + flowing transfer pulses
    gate = (
        '<rect x="520" y="38" width="12" height="144" rx="6" fill="#0DA77D" fill-opacity="0.22" stroke="#0DA77D" stroke-width="1.8"></rect>'
        '<circle cx="526" cy="110" r="18" fill="#0DA77D" fill-opacity="0.14" stroke="#0DA77D" stroke-width="1.8"></circle>'
        '<path d="M519 110 H533 M528 104 L534 110 L528 116" fill="none" stroke="#0DA77D" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"></path>'
    )
    parts.append(rise_group(gate, 0.36, 0.43, dy=16, dur=dur))
    parts.append(draw_stroke_path("M426 110 H506", "#94A3B8", 2.0, 82, 0.42, 0.49, dur=dur, opacity=0.75))
    parts.append(draw_stroke_path("M546 110 H622", "#0DA77D", 2.4, 78, 0.47, 0.54, dur=dur, opacity=0.95))

    # Right: Clean 3-slot modular bento tray locking in cleanly
    tray = (
        '<rect x="636" y="32" width="510" height="156" rx="12" fill="currentColor" fill-opacity="0.04" '
        'stroke="currentColor" stroke-opacity="0.22" stroke-width="1.5"></rect>'
    )
    parts.append(rise_group(tray, 0.45, 0.52, dy=14, dur=dur))

    bento_cards = [
        (654, 48, 224, 124, True, 0.52),
        (894, 48, 234, 56, False, 0.57),
        (894, 116, 234, 56, False, 0.62),
    ]
    for bx, by, bw, bh, accent, t0 in bento_cards:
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
    """Archetype 3 (Business ROI / Benchmark / Trade-off): Precision balance beam weighs heavy noise against a compact glowing emerald core."""
    parts: list[str] = []

    # Subtle baseline & pedestal fulcrum centered at x=695, y=184
    base = (
        '<ellipse cx="695" cy="188" rx="185" ry="14" fill="#94A3B8" fill-opacity="0.14"></ellipse>'
        '<polygon points="665,186 725,186 706,112 684,112" fill="currentColor" fill-opacity="0.12" stroke="currentColor" stroke-opacity="0.38" stroke-width="1.5"></polygon>'
        '<circle cx="695" cy="108" r="10" fill="#0DA77D"></circle>'
        '<circle cx="695" cy="108" r="4" fill="#FFFFFF"></circle>'
    )
    parts.append(rise_group(base, 0.32, 0.39, dy=16, dur=dur))

    # Tilting balance beam pivoting cleanly around (695, 108): starts tilted heavy left (-9deg), calibrates to +3deg -> 0deg balanced!
    beam_inner = (
        '<line x1="415" y1="108" x2="975" y2="108" stroke="currentColor" stroke-width="3.2" stroke-linecap="round"></line>'
        # Left heavy stack (bulky gray blocks = high noise/cost)
        '<line x1="455" y1="108" x2="455" y2="146" stroke="currentColor" stroke-opacity="0.45" stroke-width="1.6"></line>'
        '<rect x="375" y="146" width="160" height="8" rx="4" fill="currentColor" fill-opacity="0.35"></rect>'
        '<rect x="392" y="122" width="126" height="22" rx="4" fill="#94A3B8" fill-opacity="0.38" stroke="currentColor" stroke-opacity="0.32" stroke-width="1.2"></rect>'
        '<rect x="404" y="98" width="102" height="22" rx="4" fill="#94A3B8" fill-opacity="0.28" stroke="currentColor" stroke-opacity="0.28" stroke-width="1.2"></rect>'
        '<rect x="418" y="76" width="74" height="20" rx="4" fill="#94A3B8" fill-opacity="0.20" stroke="currentColor" stroke-opacity="0.24" stroke-width="1.2"></rect>'
        # Right compact high-density emerald core
        '<line x1="935" y1="108" x2="935" y2="146" stroke="#0DA77D" stroke-width="1.8"></line>'
        '<rect x="855" y="146" width="160" height="8" rx="4" fill="#0DA77D"></rect>'
        '<polygon points="935,74 978,100 935,126 892,100" fill="#0DA77D" fill-opacity="0.24" stroke="#0DA77D" stroke-width="2.2"></polygon>'
        '<polygon points="935,88 958,100 935,112 912,100" fill="#0DA77D"></polygon>'
    )
    tilting_beam = (
        '<g>'
        '<animateTransform attributeName="transform" type="rotate" '
        'values="-10 695 108;-10 695 108;4 695 108;-2 695 108;0 695 108;0 695 108" '
        'keyTimes="0;0.40;0.54;0.62;0.69;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.23 1 0.32 1;0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="{dur}" repeatCount="indefinite"></animateTransform>'
        f"{beam_inner}</g>"
    )
    parts.append(fade_group(tilting_beam, 0.36, 0.42, dur=dur))

    # Top calibrated equilibrium indicator ticks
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
    """Archetype 4 (Multi-Agent / Enterprise AI): Input brief fans out to 3 specialist nodes along emerald circuit traces and converges to verified output."""
    parts: list[str] = []

    # Input card on left (x=265, y=78)
    inp = (
        '<rect x="260" y="74" width="112" height="72" rx="10" fill="currentColor" fill-opacity="0.06" '
        'stroke="currentColor" stroke-opacity="0.35" stroke-width="1.5"></rect>'
        '<line x1="280" y1="98" x2="348" y2="98" stroke="currentColor" stroke-opacity="0.6" stroke-width="3" stroke-linecap="round"></line>'
        '<line x1="280" y1="114" x2="332" y2="114" stroke="#94A3B8" stroke-width="2.4" stroke-linecap="round"></line>'
        '<line x1="280" y1="128" x2="318" y2="128" stroke="#94A3B8" stroke-width="2.4" stroke-linecap="round"></line>'
    )
    parts.append(rise_group(inp, 0.32, 0.38, dy=14, dur=dur))

    # Fan-out traces to 3 parallel agent nodes
    traces_in = [
        ("M374 110 C430 110 438 54 510 54", 0.38, 0.46),
        ("M374 110 H510", 0.40, 0.48),
        ("M374 110 C430 110 438 166 510 166", 0.42, 0.50),
    ]
    for d, ts, te in traces_in:
        parts.append(draw_stroke_path(d, "#0DA77D", 2.2, 180, ts, te, dur=dur, opacity=0.85))

    # 3 specialist agent nodes (x=512..750)
    node_ys = [(32, 0.44), (88, 0.48), (144, 0.52)]
    for ny, t0 in node_ys:
        node = (
            f'<rect x="512" y="{ny}" width="236" height="44" rx="8" fill="currentColor" fill-opacity="0.06" '
            'stroke="currentColor" stroke-opacity="0.28" stroke-width="1.4"></rect>'
            f'<circle cx="536" cy="{ny+22}" r="6" fill="#0DA77D"></circle>'
            f'<line x1="554" y1="{ny+16}" x2="668" y2="{ny+16}" stroke="currentColor" stroke-opacity="0.65" stroke-width="2.6" stroke-linecap="round"></line>'
            f'<line x1="554" y1="{ny+28}" x2="722" y2="{ny+28}" stroke="#94A3B8" stroke-width="2" stroke-linecap="round"></line>'
        )
        parts.append(rise_group(node, t0, t0 + 0.06, dy=12, dur=dur))

    # Fan-in traces to verified deliverable card on right
    traces_out = [
        ("M750 54 C826 54 834 110 910 110", 0.54, 0.62),
        ("M750 110 H910", 0.56, 0.64),
        ("M750 166 C826 166 834 110 910 110", 0.58, 0.66),
    ]
    for d, ts, te in traces_out:
        parts.append(draw_stroke_path(d, "#0DA77D", 2.2, 200, ts, te, dur=dur, opacity=0.85))

    # Right: Verified deliverable card with glowing emerald check badge
    deliverable = (
        '<rect x="914" y="54" width="224" height="112" rx="12" fill="#0DA77D" fill-opacity="0.12" '
        'stroke="#0DA77D" stroke-width="2"></rect>'
        '<circle cx="964" cy="110" r="22" fill="#0DA77D"></circle>'
        '<path d="M954 110 L961 117 L975 103" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"></path>'
        '<line x1="1002" y1="94" x2="1110" y2="94" stroke="currentColor" stroke-width="3.4" stroke-linecap="round"></line>'
        '<line x1="1002" y1="112" x2="1096" y2="112" stroke="#0DA77D" stroke-width="2.6" stroke-linecap="round"></line>'
        '<line x1="1002" y1="128" x2="1076" y2="128" stroke="#94A3B8" stroke-width="2.2" stroke-linecap="round"></line>'
    )
    parts.append(rise_group(deliverable, 0.62, 0.70, dy=16, dur=dur))
    return wrap_act2_window("".join(parts), dur=dur)


def scene_lens_layer_peel(dur: str = MASTER_DUR) -> str:
    """Archetype 5 (Teardown / Reverse-Engineering / Post-Mortem): An optical lens glides across a sealed block and peels open 3 translucent glass strata revealing the glowing core."""
    parts: list[str] = []

    # Soft floor shadow
    parts.append(fade_group(
        '<ellipse cx="670" cy="186" rx="220" ry="16" fill="#94A3B8" fill-opacity="0.14"></ellipse>',
        0.32, 0.38, dur=dur,
    ))

    # Bottom stratum (stays anchored low)
    l1 = (
        '<polygon points="480,152 670,118 860,152 670,186" fill="currentColor" fill-opacity="0.08" '
        'stroke="currentColor" stroke-opacity="0.35" stroke-width="1.6"></polygon>'
    )
    parts.append(rise_group(l1, 0.33, 0.39, dy=14, dur=dur))

    # Middle glowing emerald core stratum (lifts cleanly upward when peeled!)
    l2_inner = (
        '<polygon points="480,126 670,92 860,126 670,160" fill="#0DA77D" fill-opacity="0.16" '
        'stroke="#0DA77D" stroke-width="2"></polygon>'
        '<circle cx="670" cy="126" r="14" fill="#0DA77D" fill-opacity="0.35" stroke="#0DA77D" stroke-width="1.8"></circle>'
        '<circle cx="670" cy="126" r="5" fill="#0DA77D"></circle>'
    )
    parts.append(
        '<g><animateTransform attributeName="transform" type="translate" '
        'values="0 22;0 22;0 -8;0 -8;0 22" keyTimes="0;0.42;0.56;0.88;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.23 1 0.32 1;0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="{dur}" repeatCount="indefinite"></animateTransform>{l2_inner}</g>'
    )

    # Top glass stratum (peels highest to reveal the glowing core underneath!)
    l3_inner = (
        '<polygon points="480,104 670,70 860,104 670,138" fill="currentColor" fill-opacity="0.06" '
        'stroke="currentColor" stroke-opacity="0.55" stroke-width="1.8"></polygon>'
    )
    parts.append(
        '<g><animateTransform attributeName="transform" type="translate" '
        'values="0 38;0 38;0 -34;0 -34;0 38" keyTimes="0;0.42;0.58;0.88;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.23 1 0.32 1;0.45 0 0.55 1;0.45 0 0.55 1" '
        f'dur="{dur}" repeatCount="indefinite"></animateTransform>{l3_inner}</g>'
    )

    # Vertical dashed dissection callout wires + right annotation pills
    parts.append(draw_stroke_path("M874 68 H960", "currentColor", 1.5, 90, 0.56, 0.63, dur=dur, opacity=0.45))
    parts.append(draw_stroke_path("M874 118 H960", "#0DA77D", 2.0, 90, 0.59, 0.66, dur=dur, opacity=0.90))
    parts.append(draw_stroke_path("M874 152 H960", "currentColor", 1.5, 90, 0.62, 0.69, dur=dur, opacity=0.45))

    annots = [
        (968, 57, False, 0.61),
        (968, 107, True, 0.64),
        (968, 141, False, 0.67),
    ]
    for ax, ay, is_em, t0 in annots:
        st = "#0DA77D" if is_em else "currentColor"
        pill = (
            f'<rect x="{ax}" y="{ay}" width="152" height="22" rx="5" fill="{st}" fill-opacity="{"0.16" if is_em else "0.06"}" '
            f'stroke="{st}" stroke-opacity="{"0.85" if is_em else "0.30"}" stroke-width="1.3"></rect>'
            f'<line x1="{ax+14}" y1="{ay+11}" x2="{ax+118}" y2="{ay+11}" stroke="{st}" stroke-opacity="{"0.95" if is_em else "0.50"}" stroke-width="2.6" stroke-linecap="round"></line>'
        )
        parts.append(fade_group(pill, t0, t0 + 0.04, dur=dur))

    # Optical magnifying ring gliding in on left to trigger the peel
    lens = (
        '<g><animateTransform attributeName="transform" type="translate" '
        'values="310 116;310 116;390 108;390 108" keyTimes="0;0.36;0.54;1" calcMode="spline" '
        'keySplines="0.45 0 0.55 1;0.23 1 0.32 1;0.45 0 0.55 1" '
        f'dur="{dur}" repeatCount="indefinite"></animateTransform>'
        '<circle cx="0" cy="0" r="34" fill="#0DA77D" fill-opacity="0.08" stroke="#0DA77D" stroke-width="2.8"></circle>'
        '<line x1="24" y1="24" x2="46" y2="46" stroke="currentColor" stroke-width="5" stroke-linecap="round"></line>'
        "</g>"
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
    """Assemble a complete 1246x220 Two-Act Pure-SVG opening hero."""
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

    for name, fn in SCENE_BUILDERS.items():
        hero = build_two_act_hero(
            act2_svg=fn(MASTER_DUR),
            led_left="CRAFT",
            led_right="STUDIO",
            use_local_profile=False,
            aria_label=f"双幕示例：{name}",
        )
        assert "#111827" not in hero, f"Found #111827 in {name}"
        body = kit.wrap_root_section([hero, kit.wrap_p("示例检验正文。")])
        res = kit.lint_v2_article(body, privacy_tokens=[], privacy_price_regex=None)
        print(f"Scene [{name}] PASSED: {len(hero.encode('utf-8')) / 1024:.1f} KB, anims={hero.count('<animate')}, lint={res}")


def _render_gallery(out_path: str) -> None:
    import editorial_v2_kit as kit

    blocks: list[str] = []
    titles = {
        "editorial_scan_wave": ("写作与排版审校", "SCAN WAVE", "光束扫过杂乱草稿，收齐行距并化为平滑水波"),
        "chaos_to_bento": ("流程梳理与知识归档", "BENTO GATE", "倾斜散乱便签穿过绿光分拣门，整齐落入三格工作台"),
        "balance_tradeoff": ("成本账单与方案取舍", "CALIBRATE", "精密天平称量厚重噪声与精炼绿核，稳稳归零校准"),
        "agent_relay_network": ("多智能体协同与自动化", "RELAY NET", "单份指令拆给三枚专职节点接力，汇聚成已核验交付件"),
        "lens_layer_peel": ("拆解复盘与透视结构", "LAYER PEEL", "光学镜片滑入将黑箱纵向剥开三层玻璃，露出核心绿核"),
    }
    for key, fn in SCENE_BUILDERS.items():
        l1, l2, hd = titles[key]
        blocks.append(kit.make_badge_heading(l1, l2, hd))
        blocks.append(build_two_act_hero(fn(MASTER_DUR), led_left="CRAFT", led_right="V2.1", use_local_profile=False))

    blocks.extend([
        kit.make_badge_heading("新增组件", "LIGHT PAPER", "不靠滚动仓与复制卡也能撑起杂志节奏的 4 枚浅纸组件"),
        kit.make_lead_quote_card("每篇文章的组件组合应当由内容本身长出来，绝不每篇机械照搬同一张零件表。", "v2.1 选配铁律"),
        kit.make_numbered_steps([
            ("先判体裁", "商业观点、案例复盘、工具横评、实操教程各自匹配不同核心组件。"),
            ("按需取舍", "没有长提示词就零滚动仓，没有安装口令就零复制卡，保持页面呼吸感。"),
        ]),
        kit.make_comparison_table(
            ["体裁", "核心组合", "明确省略"],
            [
                ["观点判断", "浅纸正文 + 左竖条金句卡", "0 滚动仓 · 0 暗黑框 · 0 复制卡"],
                ["工具横评", "对比表 + 浏览器真机图", "不塞无用长提示词滚动框"],
                ["项目复盘", "时间轴 + 对比表 + 步骤卡", "按需留 0~1 个暗黑框"],
            ],
            caption="v2.1 按体裁灵活选配示意表",
        ),
        kit.make_timeline_list([
            ("ACT 1 · 0~2.1s", "点阵品牌屏稳住辨识度", "左侧动态形象配右侧带倒影点阵招牌，两秒后 CRT 收束。"),
            ("ACT 2 · 2.2~6.5s", "按本篇物件定制微缩场景", "从文章具体动作提炼专属动效，告别千篇一律爬阶梯。"),
        ]),
        kit.make_emerald_divider(),
        kit.make_colophon_stamp(),
    ])
    inner = kit.wrap_root_section(blocks)
    kit.lint_v2_article(inner, privacy_tokens=[], privacy_price_regex=None)
    html_out = kit.build_preview_shell("wechat-editorial-craft v2.1 多场景与新组件总览", "", inner, author="示例作者")
    Path(out_path).write_text(html_out, encoding="utf-8")
    print(f"Wrote gallery preview -> {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--render-gallery", default="")
    args = parser.parse_args()
    if args.self_test:
        _self_test()
    if args.render_gallery:
        _render_gallery(args.render_gallery)
