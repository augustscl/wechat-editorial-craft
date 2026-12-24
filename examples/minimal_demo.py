#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Minimal runnable demo for wechat-editorial-craft v2.3."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import editorial_v2_kit as kit  # noqa: E402
import hero_two_act_kit as hero_kit  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a minimal v2.3 WeChat editorial preview HTML")
    parser.add_argument("--out", default="", help="Optional output path for preview HTML (e.g. demo_preview.html)")
    args = parser.parse_args()

    hero_svg = hero_kit.build_content_driven_hero(
        title="公众号代码级排版与夜间深色反白实测",
        summary_or_body="使用 CoreText 纯矢量与 SMIL 自动生成开篇动图并直推草稿箱",
        tool_name="Editorial Craft",
        concepts=["纯矢量 SMIL", "夜间反白", "云端回读零残留"],
        led_left="EDITORIAL",
        led_right="CRAFT V2.3",
        use_local_profile=False,
        aria_label="按正文内容自动生成的双层跑道片头示例",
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
        kit.make_badge_heading("示例章", "DEMO V2.3", "按内容自主生成动态片头与按体裁选配轻纸组件示例"),
        kit.wrap_p(
            f"这是一段 15px 常规字重正文，包含纯矢量行内微动画{svg_inline}、"
            f"{kit.dot_hl('半色调波点重点')}、裸排等宽代码 {kit.bare_code('currentColor')}、"
            f"{kit.strike_old('满屏堆砌彩色标签')}，以及 {kit.ul_hl('随夜间模式自动反白的细下划线')}"
            f"与 {kit.contrast_ul('避坑红细线')}。"
        ),
        kit.make_lead_quote_card(
            "上层圆点阵 LED 招牌稳住辨识度，下层结合正文主题自由生成专属微缩动效，正文按体裁按需选配组件。",
            "wechat-editorial-craft v2.3 编排原则",
        ),
        kit.make_numbered_steps([
            ("先判体裁", "对照 references/editorial-recipes-and-act2.md 选出 2~3 项核心组件。"),
            ("按内容生片头", "用 compose_runway_hero 或 build_content_driven_hero 按本文主题自主生成开篇动图。"),
            ("三态验图直推", "Playwright 核验桌面、手机与深色反白后，直推官方草稿箱并云端回读。"),
        ]),
        kit.make_comparison_table(
            ["生成方式", "核心能力", "适用文章"],
            [
                ["自由舞台编排", "compose_runway_hero 自由组合卡片、连线与驻足/跃入动作", "有专属机制、分流或架构图的文章"],
                ["主题内容自生成", "build_content_driven_hero 自动匹配 5 套主题微缩件或对比/流水线", "工具实测、安全护栏、数据账单与教程"],
                ["紧凑横向双幕", "build_two_act_hero（1246x220）精炼切换 5 套非阶梯场景", "观点短随笔与极简手记"],
            ],
            caption="v2.3 开篇动态片头按内容自主生成对照表",
        ),
        kit.make_prompt_copy_card(
            "INSTALL",
            "长按复制发给你的 AI 编程助手",
            "请帮我安装 wechat-editorial-craft 这个技能：https://github.com/augustscl/wechat-editorial-craft",
            footnote="兼容 Claude Code · Codex · Cursor · Antigravity",
        ),
        kit.make_emerald_divider(),
        kit.make_colophon_stamp(left_env="MINIMAL DEMO · wechat-editorial-craft v2.3"),
    ])

    stats = kit.lint_v2_article(inner, privacy_tokens=[], privacy_price_regex=None)
    print(f"Minimal demo lint PASSED: {stats}")

    if args.out:
        preview = kit.build_preview_shell(
            title="wechat-editorial-craft v2.3 最小排版示例",
            cover_uri="",
            inner_html=inner,
            author="示例作者",
        )
        out_p = Path(args.out).resolve()
        out_p.write_text(preview, encoding="utf-8")
        print(f"Wrote preview HTML -> {out_p}")


if __name__ == "__main__":
    main()
