#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Minimal runnable demo for wechat-editorial-craft v2."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import editorial_v2_kit as kit  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a minimal v2 WeChat editorial preview HTML")
    parser.add_argument("--out", default="", help="Optional output path for preview HTML (e.g. demo_preview.html)")
    args = parser.parse_args()

    sample_glyph = {"width": 64, "height": 23, "d": "M2 16 L10 4 L18 16 Z"}
    svg_inline = kit.make_inline_vector_svg(
        "矢量词",
        sample_glyph,
        '<circle cx="32" cy="11" r="5" fill="#0DA77D"></circle>',
        (48, 5),
        dur="5.8s",
        begin="0s",
    )

    inner = kit.wrap_root_section([
        kit.make_badge_heading("示例章", "DEMO V2", "轻纸呼吸感与微信深色模式原生反色示例"),
        kit.wrap_p(
            f"这是一段 15px 常规字重正文，包含纯矢量行内微动画{svg_inline}、"
            f"{kit.dot_hl('半色调波点重点')}、裸排等宽代码 {kit.bare_code('currentColor')}，"
            f"以及 {kit.ul_hl('随夜间模式自动反白的细下划线')}。"
        ),
        kit.make_scrollable_drawer(
            "CONFIG.ENV",
            "微信草稿箱直推配置清单（280px 限高滚动仓）",
            [
                "# 写入 ~/.config/wechat-editorial-craft/.env（权限 600）",
                "WECHAT_APP_ID=你的公众号AppID",
                "WECHAT_APP_SECRET=你的公众号AppSecret",
                "WECHAT_AUTHOR=你的署名",
            ],
            height_px=150,
        ),
        kit.make_prompt_copy_card(
            "INSTALL",
            "长按复制发给你的 AI 编程助手",
            "请帮我安装 wechat-editorial-craft 这个技能：https://github.com/augustscl/wechat-editorial-craft",
            footnote="兼容 Claude Code · Codex · Cursor · Antigravity",
        ),
        kit.make_emerald_divider(),
        kit.make_colophon_stamp(left_env="MINIMAL DEMO · wechat-editorial-craft v2"),
    ])

    stats = kit.lint_v2_article(inner)
    print(f"Minimal demo lint PASSED: {stats}")

    if args.out:
        preview = kit.build_preview_shell(
            title="wechat-editorial-craft v2 最小排版示例",
            cover_uri="",
            inner_html=inner,
            author="示例作者",
        )
        out_p = Path(args.out).resolve()
        out_p.write_text(preview, encoding="utf-8")
        print(f"Wrote preview HTML -> {out_p}")


if __name__ == "__main__":
    main()
