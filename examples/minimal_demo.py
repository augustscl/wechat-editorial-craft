#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Minimal runnable demo for wechat-editorial-craft v2.1."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import editorial_v2_kit as kit  # noqa: E402
import hero_two_act_kit as hero_kit  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a minimal v2.1 WeChat editorial preview HTML")
    parser.add_argument("--out", default="", help="Optional output path for preview HTML (e.g. demo_preview.html)")
    args = parser.parse_args()

    hero_svg = hero_kit.build_two_act_hero(
        act2_svg=hero_kit.scene_editorial_scan_wave(),
        led_left="EDITORIAL",
        led_right="CRAFT V2.1",
        use_local_profile=False,
        aria_label="双幕动态片头示例：光束扫排草稿",
    )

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
        hero_svg,
        kit.make_badge_heading("示例章", "DEMO V2.1", "先判体裁再选组件，轻纸呼吸感与夜间反色一体兼容"),
        kit.wrap_p(
            f"这是一段 15px 常规字重正文，包含纯矢量行内微动画{svg_inline}、"
            f"{kit.dot_hl('半色调波点重点')}、裸排等宽代码 {kit.bare_code('currentColor')}、"
            f"{kit.strike_old('满屏堆砌彩色标签')}，以及 {kit.ul_hl('随夜间模式自动反白的细下划线')}"
            f"与 {kit.contrast_ul('避坑红细线')}。"
        ),
        kit.make_lead_quote_card(
            "排版组件应当跟着文章体裁走：没有长配置就零滚动仓，没有安装口令就零复制卡，开篇第二幕按每篇具体物件量身定制。",
            "wechat-editorial-craft v2.1 选配原则",
        ),
        kit.make_numbered_steps([
            ("先判体裁", "对照 references/editorial-recipes-and-act2.md 选出 2~3 项核心组件。"),
            ("定制第二幕", "用 hero_two_act_kit.py 的非阶梯样板或编排原语绘制本篇专属场景。"),
            ("三态验图直推", "Playwright 核验桌面、手机与深色反白后，直推官方草稿箱并云端回读。"),
        ]),
        kit.make_comparison_table(
            ["文章体裁", "推荐轻纸组合", "明确省略"],
            [
                ["观点判断", "浅纸正文 + 左竖条金句卡", "0 滚动仓 · 0 暗黑框 · 0 复制卡"],
                ["工具横评", "对比表 + 浏览器真机图", "无长脚本时 0 滚动仓"],
                ["实操复盘", "时间轴 + 步骤卡 + 真机图", "按需留 0~1 处暗黑终端框"],
            ],
            caption="按体裁弹性选配组件对照表",
        ),
        kit.make_timeline_list([
            ("STEP 0", "判定体裁与组件边界", "避开千篇一律的零件堆砌，保持 80% 浅纸留白。"),
            ("STEP 1-4", "编译、验图并直推草稿箱", "全内联零 style 与零 white-space: pre，推送后云端回读核验。"),
        ]),
        kit.make_prompt_copy_card(
            "INSTALL",
            "长按复制发给你的 AI 编程助手",
            "请帮我安装 wechat-editorial-craft 这个技能：https://github.com/augustscl/wechat-editorial-craft",
            footnote="兼容 Claude Code · Codex · Cursor · Antigravity",
        ),
        kit.make_emerald_divider(),
        kit.make_colophon_stamp(left_env="MINIMAL DEMO · wechat-editorial-craft v2.1"),
    ])

    stats = kit.lint_v2_article(inner, privacy_tokens=[], privacy_price_regex=None)
    print(f"Minimal demo lint PASSED: {stats}")

    if args.out:
        preview = kit.build_preview_shell(
            title="wechat-editorial-craft v2.1 最小排版示例",
            cover_uri="",
            inner_html=inner,
            author="示例作者",
        )
        out_p = Path(args.out).resolve()
        out_p.write_text(preview, encoding="utf-8")
        print(f"Wrote preview HTML -> {out_p}")


if __name__ == "__main__":
    main()
