# WeChat Editorial Craft (v2.2)

[简体中文](./README.md) | **[English](./README.en.md)**

An open-source Agent Skill for **Claude Code, Google Antigravity, OpenAI Codex, and Cursor** that compiles Markdown articles into pure-inline WeChat Official Account (`mp.weixin.qq.com`) HTML + SMIL SVG layouts featuring a Two-Tier Articulated Runway Runner Masthead engine, adaptive per-archetype component recipes, full WeChat Dark Mode compatibility, 3-state Playwright visual QA, and direct WeChat Draft Box API publishing with cloud readback verification.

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

## Key Features (v2.2 Standard)

- **Two-Tier Articulated Runway Runner Masthead (`scripts/hero_two_act_kit.py`)**: Renders a `1200x300` (4:1) zero-JS, zero-`<text>`, `currentColor` dark-mode-safe opening animation (`6.4s` loop) with a persistent wave-illuminated top brand marquee + mirror reflection above a lower runway where an articulated walking/running vector character highlights each article's real tool names and core concepts across 3 narrative modes:
  1. `build_runway_spotlight_hero`: Runner jogs left-to-right popping up pure-vector Tool/Concept wordmark & pills -> animated center stage -> verified right result monitor.
  2. `build_runway_switch_enter_hero`: Runner follows `>>>` chevrons and leaps into a right-side Workbench Laptop (switching to standing pose beside a green-check card) while the left concept bar flips dynamically from `[Old]` to `[New]`.
  3. `build_runway_pipeline_hero`: Runner escorts a 3-stage pipeline (typing `>_` code terminal `>>>` self-drawing wireframe mesh + Tool Badge `>>>` animated landscape output player with gliding sailboat & emerald progress bar).
  (Also keeps the v2.1 horizontal `build_two_act_hero` engine and its 5 non-staircase scenes for full backward compatibility.)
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
