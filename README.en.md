# WeChat Editorial Craft (v2.1)

[简体中文](./README.md) | **[English](./README.en.md)**

An open-source Agent Skill for **Claude Code, Google Antigravity, OpenAI Codex, and Cursor** that compiles Markdown articles into pure-inline WeChat Official Account (`mp.weixin.qq.com`) HTML + SMIL SVG layouts with adaptive per-archetype component recipes, a multi-scene Two-Act pure-SVG masthead engine, full WeChat Dark Mode compatibility, 3-state Playwright visual QA, and direct WeChat Draft Box API publishing with cloud readback verification.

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

## Key Features (v2.1 Standard)

- **Adaptive Per-Archetype Recipes (`references/editorial-recipes-and-act2.md`)**: Routes each article across 6 archetypes (tutorial, opinion essay, B2B case post-mortem, tool comparison, data report, field essay) to pick 2-3 core components plus at most 2 light accents. Enforces zero scrollable drawers when no `>=10`-line prompt/config exists, zero copy cards when no copyable command exists, and zero dark monitor frames on pure essays.
- **Two-Act Pure-SVG Animated Masthead Engine (`scripts/hero_two_act_kit.py`)**: Renders a `1246x220` zero-JS opening banner with a persistent animated left emblem (auto-loading optional local `~/.config/wechat-editorial-craft/brand_profile.json` outside Git), Act-1 LED dot-matrix brand sign with fading reflection and CRT shutter wipe, and Act-2 bespoke per-article miniature motion scenes (5 built-in non-staircase scenes: `editorial_scan_wave`, `chaos_to_bento`, `balance_tradeoff`, `agent_relay_network`, `lens_layer_peel`, plus composable SMIL primitives).
- **14 Light-Paper Editorial Components + Sole Dark Focus**: Expands `editorial_v2_kit.py` with left-bar lead quote cards, numbered action checklists, mobile-safe comparison tables, vertical emerald-dot timelines, adaptive standalone images (`max-width: 100%; height: auto` without stretching small screenshots), subtle strikethroughs, and contrast underlines alongside browser frames, horizontal scroll galleries, interactive mouse-click SVG cards, scrollable drawers, copy cards, and at most 1 `#0F1115` dark monitor frame.
- **Native WeChat Dark Mode (`currentColor`) & Editor Hygiene**: Anchors transparent SVGs to `style="color: rgb(17, 24, 39);"` + `fill="currentColor"` / `stroke="currentColor"` with `0` literal `#111827`, `0` `white-space: pre`, `0` `<br>` spacers, and `0` `<style>` blocks.
- **macOS CoreText Bezier Inline Micro-SVGs**: `scripts/glyph_to_svg_path.swift` converts inline phrases into pure `<path>` outlines with zero `<text>` tags (preventing Android vs iOS font drift) and staggered 64% text / 34% icon timing, scaled flexibly (`0-5` per article).
- **Playwright 3-State Visual QA & Direct Draft Box API**: `scripts/qa_verify.py` verifies `0` unexpected horizontal overflows on Desktop `677px` and Mobile `390px` plus Day/Dark proof strips; `scripts/push_wechat_draft.py` bypasses local proxies via `ProxyHandler({})`, uploads all inline and SVG-background assets to `mmbiz.qpic.cn` (`0` remaining `base64`), supports both `draft/add` and in-place `--update-media-id` (`draft/update`), and verifies retained SVGs, SMIL nodes, and `currentColor` anchors via `draft/get`.

---

## Quick Local Test

```bash
python3 scripts/editorial_v2_kit.py --self-test
python3 scripts/hero_two_act_kit.py --self-test
python3 examples/minimal_demo.py --out demo_preview.html
python3 scripts/hero_two_act_kit.py --render-gallery scenes_gallery.html
```

---

## Local Private Configuration (Outside Git)

Keep credentials and optional personal brand assets under `~/.config/wechat-editorial-craft/` (`chmod 600`):

- `.env`: `WECHAT_APP_ID`, `WECHAT_APP_SECRET`, `WECHAT_AUTHOR` (only needed for direct WeChat Draft API push; whitelist your direct non-proxied public IPv4).
- `brand_profile.json` (optional): local author `led_left`, `led_right`, and `mascot_svg_path` loaded automatically by `hero_two_act_kit.py`.
- `privacy_rules.json` (optional): custom `tokens` and `price_regex` checked automatically by `lint_v2_article()`.

## License

[MIT](./LICENSE)
