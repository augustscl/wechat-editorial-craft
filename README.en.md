# WeChat Editorial Craft

[简体中文](./README.md) | **[English](./README.en.md)**

An open-source Agent Skill for **Claude Code, Google Antigravity, OpenAI Codex, and Cursor** that compiles Markdown articles into pure-inline WeChat Official Account (`mp.weixin.qq.com`) HTML + SMIL SVG layouts with full WeChat Dark Mode compatibility, runs 3-state Playwright visual QA, and pushes directly to the WeChat Draft Box via official API with cloud readback verification.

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

## Key Features (v2 Standard)

- **Native WeChat Dark Mode (`currentColor`)**: Eliminates invisible black-on-black text/lines in transparent SVGs by anchoring `style="color: rgb(17, 24, 39);"` + `fill="currentColor"` / `stroke="currentColor"` and `fill-opacity="0.06"` glass fills.
- **80% Light Paper Rhythm + Sole Dark Focus**: Limits dark `#0F1115` terminal monitor cards to at most 1 per article while keeping remaining visuals on airy light-paper browser frames, horizontal scroll galleries with percentage rulers, and interactive click cards.
- **macOS CoreText Bezier Inline Micro-SVGs**: `scripts/glyph_to_svg_path.swift` converts Chinese/English inline phrases into pure `<path>` outlines with zero `<text>` tags (preventing Android vs iOS font drift) and staggered 64% text / 34% icon animation timing.
- **Playwright 3-State Visual QA**: `scripts/qa_verify.py` verifies `0` unexpected horizontal overflows on Desktop `677px` and Mobile `390px`, and generates a side-by-side Mobile Day vs Simulated WeChat Dark Mode proof strip.
- **Direct WeChat Draft API + Cloud Readback**: `scripts/push_wechat_draft.py` bypasses local proxies via `ProxyHandler({})` for deterministic IP whitelisting, uploads all inline/SVG-background assets to `mmbiz.qpic.cn` (`0` remaining `base64`), supports both `draft/add` and in-place `--update-media-id` (`draft/update`), and verifies retained SVGs, SMIL animation nodes, and `currentColor` anchors via `draft/get`.

---

## Quick Local Test

```bash
python3 scripts/editorial_v2_kit.py --self-test
python3 examples/minimal_demo.py --out demo_preview.html
```

---

## Credentials Setup (Only for Direct WeChat Draft Box Push)

Create `~/.config/wechat-editorial-craft/.env` (`chmod 600`):

```dotenv
WECHAT_APP_ID=your_app_id
WECHAT_APP_SECRET=your_app_secret
WECHAT_AUTHOR=your_author_name
```

Add your direct (non-proxied) public IPv4 address to the WeChat Official Account API IP whitelist.

## License

[MIT](./LICENSE)
