#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Minimal runnable demo for wechat-editorial-craft v2.2."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import editorial_v2_kit as kit  # noqa: E402
import hero_two_act_kit as hero_kit  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a minimal v2.2 WeChat editorial preview HTML")
    parser.add_argument("--out", default="", help="Optional output path for preview HTML (e.g. demo_preview.html)")
    args = parser.parse_args()

    hero_svg = hero_kit.build_runway_spotlight_hero(
        tool_name="Editorial Craft",
        concept_tags=["纯矢量 SMIL", "夜间反白"],
        right_concept="云端回读零残留",
        led_left="EDITORIAL",
        led_right="CRAFT V2.2",
        use_local_profile=False,
        aria_label="双层跑道可动小人片头示例",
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
        kit.make_badge_heading("示例章", "DEMO V2.2", "双层跑道动态片头与按体裁选配轻纸组件示例"),
        kit.wrap_p(
            f"这是一段 15px 常规字重正文，包含纯矢量行内微动画{svg_inline}、"
            f"{kit.dot_hl('半色调波点重点')}、裸排等宽代码 {kit.bare_code('currentColor')}、"
            f"{kit.strike_old('满屏堆砌彩色标签')}，以及 {kit.ul_hl('随夜间模式自动反白的细下划线')}"
            f"与 {kit.contrast_ul('避坑红细线')}。"
        ),
        kit.make_lead_quote_card(
            "上层品牌天幕稳住辨识度，下层可动小人跑过点亮本篇工具名与核心概念，正文按体裁按需选配组件。",
            "wechat-editorial-craft v2.2 编排原则",
        ),
        kit.make_numbered_steps([
            ("先判体裁", "对照 references/editorial-recipes-and-act2.md 选出 2~3 项核心组件。"),
            ("选跑道模式", "按文章主题从工具招牌点亮、跃入工作台切换或三站流水线中选配片头。"),
            ("三态验图直推", "Playwright 核验桌面、手机与深色反白后，直推官方草稿箱并云端回读。"),
        ]),
        kit.make_comparison_table(
            ["跑道片头模式", "核心展示物", "适配体裁"],
            [
                ["跑过点亮工具招牌", "工具大字 + 概念胶囊 + 动态实操台", "工具实测、新功能上手"],
                ["跃入屏幕概念切换", "旧痛点 -> 新方案实时切换 + 绿勾卡", "观点对比、架构拆解"],
                ["三站流水线跟跑", "终端敲代码 >>> 线框网格 >>> 成片播放器", "工程实录、代码工作流"],
            ],
            caption="v2.2 双层跑道片头三模式选型表",
        ),
        kit.make_prompt_copy_card(
            "INSTALL",
            "长按复制发给你的 AI 编程助手",
            "请帮我安装 wechat-editorial-craft 这个技能：https://github.com/augustscl/wechat-editorial-craft",
            footnote="兼容 Claude Code · Codex · Cursor · Antigravity",
        ),
        kit.make_emerald_divider(),
        kit.make_colophon_stamp(left_env="MINIMAL DEMO · wechat-editorial-craft v2.2"),
    ])

    stats = kit.lint_v2_article(inner, privacy_tokens=[], privacy_price_regex=None)
    print(f"Minimal demo lint PASSED: {stats}")

    if args.out:
        preview = kit.build_preview_shell(
            title="wechat-editorial-craft v2.2 最小排版示例",
            cover_uri="",
            inner_html=inner,
            author="示例作者",
        )
        out_p = Path(args.out).resolve()
        out_p.write_text(preview, encoding="utf-8")
        print(f"Wrote preview HTML -> {out_p}")


if __name__ == "__main__":
    main()
