#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generalized Playwright 3-state visual & geometry QA for `wechat-editorial-craft` v2 previews.
Checks Desktop 677px, Mobile 390px (0 unexpected overflow), drawers, images, and captures
a side-by-side Mobile Day vs Simulated WeChat Dark Mode proof image.
"""
from __future__ import annotations

import argparse
import glob
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright


def find_chromium() -> str | None:
    pats = [
        str(Path.home() / "Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-mac-*/chrome-headless-shell"),
        str(Path.home() / "Library/Caches/ms-playwright/chromium-*/chrome-mac*/Chromium.app/Contents/MacOS/Chromium"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    matches: list[str] = []
    for p in pats:
        matches.extend(sorted(glob.glob(p), reverse=True))
    return matches[0] if matches else None


def check_viewport(page) -> dict:
    return page.evaluate(
        """() => {
          const root = document.getElementById('wechat-body');
          const rootRect = root.getBoundingClientRect();
          const overflows = [];
          const hscrollEl = root.querySelector('[data-v2="hscroll-viewport"]');
          for (const el of root.querySelectorAll('section, p, svg')) {
            if (hscrollEl && (el === hscrollEl || hscrollEl.contains(el))) continue;
            const r = el.getBoundingClientRect();
            if (r.width === 0) continue;
            if (r.right > rootRect.right + 2 || el.scrollWidth > el.clientWidth + 2) {
              if (el.getAttribute('data-v2') === 'inline-svg') continue;
              overflows.push({
                tag: el.tagName,
                v2: el.getAttribute('data-v2') || '',
                scrollW: el.scrollWidth,
                clientW: el.clientWidth,
                rightDiff: Math.round(r.right - rootRect.right)
              });
            }
          }
          const imgs = Array.from(root.querySelectorAll('img')).map(im => ({
            alt: im.alt, complete: im.complete, nw: im.naturalWidth
          }));
          const drawers = Array.from(root.querySelectorAll('[data-v2="drawer-scroll-body"]')).map(d => ({
            scrollH: d.scrollHeight, clientH: d.clientHeight
          }));
          const hscrollInfo = hscrollEl ? { scrollW: hscrollEl.scrollWidth, clientW: hscrollEl.clientWidth } : null;
          return { rootW: Math.round(rootRect.width), overflows, imgs, drawers, hscrollInfo };
        }"""
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="3-state Playwright QA for wechat-editorial-craft previews")
    parser.add_argument("--preview", required=True, help="Path to local 图文预览.html")
    parser.add_argument("--out-dir", required=True, help="Output directory for QA screenshots")
    args = parser.parse_args()

    preview = Path(args.preview).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    exe = find_chromium()
    assert exe, "Playwright/Chromium executable not found!"
    url = preview.as_uri()

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=exe, headless=True)

        # Desktop 677px
        page = browser.new_page(viewport={"width": 860, "height": 980}, device_scale_factor=2)
        page.goto(url, wait_until="load")
        page.wait_for_timeout(300)
        desk = check_viewport(page)
        assert len(desk["overflows"]) == 0, f"Desktop overflows: {desk['overflows']}"
        assert all(im["complete"] and im["nw"] > 0 for im in desk["imgs"]), f"Broken imgs: {desk['imgs']}"

        page.evaluate("window.scrollTo(0, 72)")
        page.wait_for_timeout(150)
        page.screenshot(path=str(out_dir / "01_desktop_hero_intro.png"))

        for idx, (sel, fname, wait_ms) in enumerate([
            ('[data-v2="browser-card"]', "02_desktop_browser_card.png", 200),
            ('[data-v2="dark-monitor"]', "03_desktop_dark_monitor.png", 200),
            ('[data-v2="mouse-click-card"]', "04_desktop_mouse_click.png", 1700),
        ]):
            loc = page.locator(sel)
            if loc.count() > 0:
                loc.first.scroll_into_view_if_needed()
                page.evaluate("window.scrollBy(0, -16)")
                page.wait_for_timeout(wait_ms)
                page.screenshot(path=str(out_dir / fname))
        page.close()

        # Mobile 390px Day vs Dark Mode
        mpage = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        mpage.goto(url, wait_until="load")
        mpage.click("#btnMob")
        mpage.wait_for_timeout(250)
        mob = check_viewport(mpage)
        assert len(mob["overflows"]) == 0, f"Mobile overflows: {mob['overflows']}"

        mpage.evaluate("window.scrollTo(0, 128)")
        mpage.wait_for_timeout(150)
        m_day = out_dir / "_tmp_m_day.png"
        mpage.screenshot(path=str(m_day))

        mpage.click("#btnDark")
        mpage.wait_for_timeout(250)
        m_dark = out_dir / "_tmp_m_dark.png"
        mpage.screenshot(path=str(m_dark))

        if mpage.locator('[data-v2="colophon"]').count() > 0:
            mpage.locator('[data-v2="colophon"]').first.scroll_into_view_if_needed()
            mpage.evaluate("window.scrollBy(0, -480)")
        else:
            mpage.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        mpage.wait_for_timeout(200)
        m_end = out_dir / "_tmp_m_end.png"
        mpage.screenshot(path=str(m_end))
        mpage.close()
        browser.close()

    ims = [Image.open(fp).convert("RGB") for fp in (m_day, m_dark, m_end)]
    w, h = ims[0].size
    canvas = Image.new("RGB", (w * 3 + 32, h), (30, 30, 34))
    for i, im in enumerate(ims):
        canvas.paste(im, (i * (w + 16), 0))
    canvas.save(out_dir / "05_mobile_day_vs_dark_proof.png")
    for fp in (m_day, m_dark, m_end):
        fp.unlink(missing_ok=True)

    print(
        f"QA PASSED (desktop {desk['rootW']}px & mobile {mob['rootW']}px): "
        f"0 unexpected overflows; {len(desk['drawers'])} drawers; "
        f"{len(desk['imgs'])} imgs loaded; hscroll={desk['hscrollInfo']}"
    )


if __name__ == "__main__":
    main()
