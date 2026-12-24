# WeChat Editorial Craft (v2.3)

[简体中文](./README.md) | **[English](./README.en.md)**

An open-source Agent Skill for **Claude Code, Google Antigravity, OpenAI Codex, and Cursor** that compiles Markdown articles into pure-inline WeChat Official Account (`mp.weixin.qq.com`) HTML + SMIL SVG layouts featuring a content-driven autonomous animated masthead engine, adaptive per-archetype component recipes, full WeChat Dark Mode compatibility, 3-state Playwright visual QA, and direct WeChat Draft Box API publishing with cloud readback verification.

---

## Quick Install (Copy to Your AI Agent)

Paste this single sentence into Claude Code, Codex, Cursor, or Antigravity:

```text
请帮我安装 wechat-editorial-craft 这个技能：https://github.com/augustscl/wechat-editorial-craft
```

Or install manually from the terminal:

```bash
# Via skills CLI
npx skills add augustscl/wechat-editorial-craft

# Via git clone
git clone https://github.com/augustscl/wechat-editorial-craft.git \
  ~/.agents/skills/wechat-editorial-craft
```

---

## Key Features (v2.3 Standard)

- **Content-Driven Autonomous Masthead Engine (`scripts/hero_two_act_kit.py`)**: Renders a `1200x330` zero-JS, zero-`<text>`, `currentColor` dark-mode-safe opening animation (`6.4s` loop) anchored by an upright round-LED dot-matrix top brand marquee (+ 6-row mirror reflection), smooth macOS CoreText pure-Bezier stage typography, and a locally `crispEdges` `32x48` pixel-art runner/standing mascot. Instead of forcing every article into rigid templates, agents automatically tailor the lower stage to each article's content:
  1. `compose_runway_hero`: Freeform bespoke stage composer with public primitives (`stage_card_box`, `draw_runway_path`, `pop_in_group`, `pulsing_chevrons`, `vector_text_group`, `vector_pill_badge`) and flexible runner choreography (`pass_through`, `inspect_stop`, `leap_in`, `none`).
  2. `build_content_driven_hero`: Content-aware router & synthesizer that automatically picks or combines topic-matched `STAGE_MOTIFS` (`shield_gate`, `agent_graph`, `data_chart`, `doc_editorial`, `prism_camera`), old-vs-new `switch_enter`, content-matched 3-stage `pipeline` (`editorial_card` / `verified_dashboard` / `landscape`), or compact `1246x220` horizontal `build_two_act_hero` scenes.
- **Adaptive Per-Archetype Recipes (`references/editorial-recipes-and-act2.md`)**: Routes each article across 6 archetypes to select 2-3 core components plus at most 2 light accents. Enforces zero scrollable drawers when no `>=10`-line prompt/config exists, zero copy cards when no copyable command exists, and zero dark monitor frames on pure essays.
- **14 Light-Paper Editorial Components + Sole Dark Focus**: Includes left-bar lead quote cards, numbered action checklists, mobile-safe comparison tables, vertical emerald-dot timelines, adaptive standalone images (`max-width: 100%; height: auto`), subtle strikethroughs, contrast underlines, browser frames, horizontal scroll galleries, interactive mouse-click SVG cards, scrollable drawers, copy cards, and at most 1 `#0F1115` dark monitor frame.
- **Native WeChat Dark Mode (`currentColor`) & Editor Hygiene**: Zero literal `#111827` in transparent SVGs, zero inline `white-space: pre`, zero `<br>` spacers, and zero `<style>` blocks.
- **Playwright 3-State Visual QA & Direct Draft Box API**: `scripts/qa_verify.py` verifies `0` unexpected horizontal overflows on Desktop `677px` and Mobile `390px` plus Day/Dark proof strips; `scripts/push_wechat_draft.py` bypasses local proxies via `ProxyHandler({})`, uploads all inline assets to `mmbiz.qpic.cn` (`0` remaining `base64`), supports both `draft/add` and in-place `--update-media-id`, and verifies retained SVGs, SMIL animation tags, and `currentColor` anchors via `draft/get`.

---

## Quick Local Test

```bash
python3 scripts/editorial_v2_kit.py --self-test
python3 scripts/hero_two_act_kit.py --self-test
python3 examples/minimal_demo.py --out demo_preview.html
python3 scripts/hero_two_act_kit.py --render-gallery runway_gallery.html
```

---

## Local Private Configuration (Outside Git)

Keep credentials and optional personal brand assets under `~/.config/wechat-editorial-craft/` (`chmod 600`):

- `.env`: `WECHAT_APP_ID`, `WECHAT_APP_SECRET`, `WECHAT_AUTHOR` (only needed for direct WeChat Draft API push; whitelist your direct non-proxied public IPv4).
- `brand_profile.json` (optional): local author `led_left`, `led_right`, `runner_svg_path`, `standing_svg_path`, and `mascot_svg_path` loaded automatically by `hero_two_act_kit.py`.
- `privacy_rules.json` (optional): custom `tokens` and `price_regex` checked automatically by `lint_v2_article()`.

## License

[MIT](./LICENSE)
