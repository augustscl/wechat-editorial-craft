---
name: wechat-editorial-craft
description: >-
  微信公众号代码级精修排版与微信官方草稿箱直推标准（80% 浅纸呼吸感 + 单一暗黑终端框 + CoreText 纯矢量错峰行内微动画 + currentColor 微信深色模式全兼容 + 280px 滚动仓 / 横滑标尺 / 鼠标点击 SVG / 提示词复制卡 + 官方 API 直推与 draft/get 云端回读）。当撰写、排版、预览微信公众号文章或直推公众号草稿箱时使用。
license: MIT
---

# 公众号代码级精修排版与草稿箱直推标准（v2）

本技能提供一套「轻纸画册 + 桌面器物 + 零 JS 动态 SVG」公众号代码级排版组件库与官方 API 草稿箱直推工作流。所有样式全部内联（零 `<style>`、零 `<br>` 空行、零原生 `<h1>-<h6>` / `<strong>`），可稳定通过微信后台安全清洗并原生兼容微信深色模式。

---

## 一、六大排版硬指标（v2 精修标准）

1. **微信深色模式全兼容（P0）**：
   - 所有透明背景 `<svg>`（开篇头图、行内微动画、浏览器三点、横滑标尺、绿点分割符）中的深色文字与线条**严禁写死 `fill="#111827"` 或 `stroke="#111827"`**，必须在 `<svg>` 或外层 `<g>` 挂 `style="color: rgb(17, 24, 39);"` 并统一使用 `fill="currentColor"` / `stroke="currentColor"`。
   - 半色调波点底纹使用半透明冷灰 `rgba(148, 163, 184, 0.45)`；细下划线使用 `border-bottom: 1px solid currentColor;`；玻璃卡片叠字层使用 `fill="currentColor" fill-opacity="0.06"`。
2. **80% 浅纸明暗节律（P1）**：
   - 全文仅允许留 **1 处** `#0F1115` 暗黑终端监视器框（留给命令行日志、报错现场或核心实测回读制造焦点反差）；
   - 其余配图优先直接放入真机截图（套 `#F3F4F6` 三圆点浏览器壳）、浅灰 `#F9FAFB` 横滑多联图谱，以及浅纸风互动点击账单卡，避免在白纸画布上连堆多块纯黑面板。
3. **CoreText 纯矢量行内微动画 + 错峰快闪（P1）**：
   - 严禁在行内微动画 `<svg>` 中使用 `<text>`（防安卓微信字体回退错位）；一律调用 `<SKILL_DIR>/scripts/glyph_to_svg_path.swift` 从 macOS 原生 `PingFangSC-Semibold` 导出真实贝塞尔 `<path fill="currentColor">` 轮廓。
   - 4~6 枚行内微动画必须设置互不相同的 `dur`（`5.6s~6.4s`）与错峰 `begin`（如 `0s / 0.7s / 1.4s / 2.1s / 2.8s`），且**文字常驻占 64% 时长（`0..0.32` 与 `0.68..1.0`），图标弹性快闪占 34%（`0.33..0.67`）**，不打断顺读节奏。
4. **中长文耐读字排印（P2）**：
   - 外层 `max-width: 677px; margin: 0 auto; background: rgb(255, 255, 255);`，每块套 `<section style="padding: 0px 12px;">`；
   - 正文 `<p>` 统一 `font-size: 15px; font-weight: 400; line-height: 1.9; letter-spacing: 0.4px; color: rgb(44, 52, 64); text-align: justify;`，单段 1~3 句，全部用 `margin-bottom` 控距，**0 个 `<p><br></p>` 空行**。
5. **重点克制与去英文灰框（P2）**：
   - 普通英文、工具名与命令参数采用无边框裸排 `Menlo`（`bare_code()`），取消繁琐灰底边框胶囊；
   - 全文半色调波点底纹 + `1px` 细下划线合计严格控制在 **`<= 10` 处**；章节头用双拼状态胶囊（`make_badge_heading`）+ `16px` `800` 字重一句话结论替代传统 H2。
6. **连续等距头图 + 限高滚动仓 + 提示词复制卡 + 极简尾签（P3）**：
   - 开篇 `1246×220` SMIL 头图采用连续等距地面串联左侧形象、中部主题动态示意与右侧指标 HUD；
   - 长提示词、长配置清单或命令回显收进 `height: 280px; overflow-y: scroll;` 的 `#F9FAFB` 折叠滚动仓（底栏自动统计 `<N> 行 · <M> 字`）；
   - 需要读者在手机端长按复制的单句提示词或开源链接，使用 `make_prompt_copy_card(...)`（自带 `overflow-wrap: anywhere` 窄屏防溢出与深色反白兼容）；
   - 文末用 `168×8` `currentColor` 细线夹 `#0DA77D` 祖母绿圆点分割符收口，配一行 `Menlo` `10px` 虚线极简落款。

---

## 二、标准四步生产流水线

脚本目录：`<SKILL_DIR>/scripts/`

### Step 1：为行内微动画关键词导出 CoreText 纯矢量 `<path>` 轮廓
```bash
swift <SKILL_DIR>/scripts/glyph_to_svg_path.swift \
  --out ./assets/inline_glyphs.json \
  --size 15.0 \
  "关键词一" "关键词二" "关键词三" "关键词四" "关键词五"
```

### Step 2：调用 `editorial_v2_kit.py` 组装文章、跑红线与深色模式断言、输出三端预览
在文章构建脚本中将 `<SKILL_DIR>/scripts` 加入 `sys.path` 后直接 `import editorial_v2_kit as kit`：
- 使用 `kit.wrap_p`、`kit.dot_hl`、`kit.ul_hl`、`kit.bare_code`、`kit.make_inline_vector_svg`、`kit.make_badge_heading`、`kit.make_browser_card(..., asset_key="xxx.png")`、`kit.make_hscroll_gallery(..., asset_key="xxx.png")`、`kit.make_dark_terminal_card`、`kit.make_mouse_click_svg_card(..., asset_key="xxx.png")`、`kit.make_scrollable_drawer`、`kit.make_prompt_copy_card`、`kit.make_emerald_divider`、`kit.make_colophon_stamp`、`kit.wrap_root_section` 组装纯内联正文；
- 调用 `kit.lint_v2_article(inner_html)` 自动断言：
  - 常见套话与禁用词 `0` 命中（若本机配置了 `~/.config/wechat-editorial-craft/privacy_rules.json`，自动叠加校验个人隐私脱敏词表）；
  - `br=0`、`style=0`、`h1-h6=0`、`strong=0`；
  - 透明背景 SVG 中裸写 `#111827` 为 `0`（100% `currentColor`）；
  - 行内微动画 `<text>` 为 `0` 且 `begin` 全错峰；重点标注总数 `<= 10`；暗黑监视器卡 `<= 1`；
- 调用 `kit.build_preview_shell(...)` 输出本地自包含 `图文预览.html`（内置 `桌面 677px / 手机 390px / 模拟微信深色模式 / 一键复制富文本` 工具条）。

### Step 3：Playwright 三态（桌面 / 手机 / 微信深色模式）截屏与目视复核
```bash
python3 <SKILL_DIR>/scripts/qa_verify.py \
  --preview ./图文预览.html \
  --out-dir ./qa_shots
```
逐张目视检查 `qa_shots/` 截图，确认零横向溢出、移动端浏览器地址栏无截断、提示词卡片与曲线文字零重叠、微信深色模式下 SVG 字形与头图 100% 清晰反白。

### Step 4：通过微信官方 API 直推草稿箱并云端回读核验
```bash
python3 <SKILL_DIR>/scripts/push_wechat_draft.py \
  --html ./公众号富文本_v2直接粘贴版.html \
  --title "文章完整标题" \
  --digest "不超过120字节的中文摘要" \
  --cover ./images/00-封面.png \
  --assets-dir ./images \
  --author "作者名" \
  --out ./公众号草稿箱交付记录.json
```
- 如需原地更新已有草稿而非新建副本，追加 `--update-media-id "<已有草稿media_id>"`（优先走 `cgi-bin/draft/update`，若原草稿已移除则自动回退 `cgi-bin/draft/add`）。
- 强制使用 `urllib.request.ProxyHandler({})` 绕过本地代理直连 `api.weixin.qq.com`（按环境变量 -> `~/.config/wechat-editorial-craft/.env` -> `~/.baoyu-skills/.env` 顺序在内存读取 `WECHAT_APP_ID` / `WECHAT_APP_SECRET`，不打印密钥）。
- 自动将所有 `data-asset-key` 图片与 `data-bg-asset-key` SVG 背景图上传至 `mmbiz.qpic.cn`，写入 `data-src` 与 `data-lazy-bgimg`，提交后立即调用 `cgi-bin/draft/get` 回读核验云端保留的 `<svg>`、`<animate>`、`currentColor` 数量与 `0` 处 `base64` 残留。

---

## 三、常见问题与硬避坑

- **浏览器卡片地址栏在 390px 手机端超长**：`url_text` 控制在 24 个中文宽度以内，避免窄屏省略截断。
- **外部知识库与微信草稿箱分工**：标准 Markdown 知识库接口会清洗定制 `<section>` 与 SMIL `<svg>`；正文母稿与静态原图归档到笔记库，定制排版富文本则通过本技能直推微信官方草稿箱或交付本地交互预览页。
- **遇到微信接口 `40125`（AppSecret 失效）或 `40164`（公网 IP 变动未进白名单）**：停止重试，提示用户刷新 `~/.config/wechat-editorial-craft/.env` 中的 `WECHAT_APP_SECRET` 或把报错里提示的直连公网 IP 加入微信开发者平台白名单后再推。
