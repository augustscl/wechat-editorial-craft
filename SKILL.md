---
name: wechat-editorial-craft
description: >-
  微信公众号代码级精修排版与微信官方草稿箱直推标准（v2.3：按正文内容自主生成一文一景动态片头 + 圆点阵 LED 招牌与 CoreText 平滑矢量字 + 局部像素小人 + 按文章体裁灵活选配组件配方 + 80% 浅纸呼吸感与 14 枚轻纸组件 + currentColor 微信深色模式全兼容 + 官方 API 直推与 draft/get 云端回读）。当撰写、排版、预览微信公众号文章或直推公众号草稿箱时使用。
license: MIT
---

# 公众号代码级精修排版与草稿箱直推标准（v2.3）

本技能提供一套「按正文内容自主生成开篇动图 + 按体裁选配轻纸组件 + 官方 API 直推」的公众号代码级排版工作流。所有样式全部内联（零 `<style>`、零 `<br>` 空行、零 `white-space: pre`、零原生 `<h1>-<h6>` / `<strong>`），兼顾微信后台直接粘贴与官方 API 直推，并原生兼容微信深色模式。

---

## 一、六大排版硬指标（v2.3 精修标准）

1. **先判体裁，按内容长出组件（P0 · 反套路铁律）**：
   - 严禁每篇文章机械照搬同一张零件表。动笔组装前必须先读 `<SKILL_DIR>/references/editorial-recipes-and-act2.md`，按文章体裁从 14 枚组件中选 **2~3 项核心组件 + 至多 2 项点缀组件**（单篇辅助卡片种类 `<= 3`）。
   - 无 `>= 10` 行长提示词或配置清单时 **`0` 滚动仓**；无真实安装口令或开源链接时 **`0` 复制卡**；纯商业观点或一线随笔 **`0` 暗黑终端框**；行内微动画按语气在 **`0~5` 枚** 之间弹性调节。
2. **微信深色模式全兼容（P0）**：
   - 所有透明背景 `<svg>`（双层跑道片头、行内微动画、浏览器三圆点、横滑标尺、绿点分割符）中的深色线条与文字**严禁写死 `fill="#111827"` 或 `stroke="#111827"`**，必须在 `<svg>` 挂 `style="color: rgb(24, 34, 52);"` 并统一使用 `fill="currentColor"` / `stroke="currentColor"`。
   - 半色调波点底纹用半透明冷灰 `rgba(148, 163, 184, 0.45)`；细下划线用 `border-bottom: 1px solid currentColor;`；玻璃卡片叠层用 `fill="currentColor" fill-opacity="0.06"`。
3. **开篇动态片头默认「按正文内容自主生成（一文一景）」，免中途询问选模板（P1 · v2.3 主力范式）**：
   - 调用 `<SKILL_DIR>/scripts/hero_two_act_kit.py` 生成 `1200×330` 零 JS、零 `<text>` 纯矢量动态开篇头图（循环 `6.4s`），AI 直接读取文章核心冲突、真实工具名与业务流程自主拍板下层舞台，不在中途停下来让作者从固定模板里挑：
     - **固定视觉底座**：上层常驻圆点阵 LED 品牌招牌（`y=12..124`，左段 `currentColor` 夜间自动反白 + 右段 `#0DA77D` 祖母绿与闪烁竖光标 `|` + 6 行渐隐镜面倒影）；下层舞台（`y=136..312`）全部工具名与概念词走 CoreText 平滑贝塞尔矢量 `<path>`（端正无锯齿），奔跑/站定角色采用局部 `shape-rendering="crispEdges"` 的 `32×48` 二头身像素小人（自动读取 `~/.config/wechat-editorial-craft/brand_profile.json`，未配置时走开源默认像素探索小人）；
     - **优先按本文内容自由拼装下层舞台（`compose_runway_hero`）**：凡文章有鲜明机制（分流漏斗、多节点协同、权限闸门、账单天平、前后端拆解），直接用公开积木 `stage_card_box`、`draw_runway_path`、`pop_in_group`、`pulsing_chevrons`、`vector_text_group`、`vector_pill_badge` 为当篇文章现场定制下层动效，并搭配最贴合剧情的小人动作（`pass_through` 全场跑过 / `inspect_stop` 中场驻足操作 / `leap_in` 跃入屏幕站定 / `none`）；
     - **快捷自动合成与内置预设（`build_content_driven_hero`）**：传入文章标题、摘要与关键要素即可自动路由并生成匹配舞台，覆盖 3 套跑道预设（工具招牌点亮 `build_runway_spotlight_hero` + 5 套主题微缩件 `STAGE_MOTIFS`：权限闸门 `shield_gate`、多智能体分发 `agent_graph`、数据柱图 `data_chart`、排版扫描 `doc_editorial`、立体取景台 `prism_camera`；跃入工作台新旧概念切换 `build_runway_switch_enter_hero`；三站流水线跟跑 `build_runway_pipeline_hero` 且右侧成果屏按主题自动切换为文稿卡片 / 指标看板 / 画面播放器），同时保留 `1246×220` 紧凑横向双幕引擎 `build_two_act_hero` 供纯随笔按需切换。
4. **80% 浅纸呼吸感与 14 枚轻纸组件库（P1）**：
   - 全文 `#0F1115` 暗黑终端监视器框上限为 **`1` 处**（仅留给真实命令行日志、报错现场或接口回读，无命令行场景则为 `0` 处）。
   - 正文按需组合浅纸组件：左竖条引用金句卡（`make_lead_quote_card`）、编号步骤卡（`make_numbered_steps`）、三列浅纸对比表（`make_comparison_table`）、祖母绿节点时间轴（`make_timeline_list`）、自适应原比例单图（`make_clean_image`，不拉糊小图且无图注不留空行）、三圆点浏览器真机框（`make_browser_card`）、横滑百分比标尺图谱（`make_hscroll_gallery`）、浅纸鼠标点击互动卡（`make_mouse_click_svg_card`）。
5. **CoreText 纯矢量错峰行内微动画 + 克制重点标注（P2）**：
   - 需要行内微动画时，严禁在 `<svg>` 里写 `<text>`（防安卓字体回退错位），统一用 `<SKILL_DIR>/scripts/glyph_to_svg_path.swift` 导出 macOS `PingFangSC-Semibold` 纯贝塞尔 `<path fill="currentColor">`；错峰 `begin` 且文字常驻占 64%、图标快闪占 34%。
   - 普通英文与命令参数用裸排 `Menlo`（`bare_code`）；重点标注 `dot_hl` + `ul_hl` + `contrast_ul` 全文合计严格 **`<= 10` 处**；旧习惯划除可用 `strike_old`。
6. **耐读字排印与微信双通道卫生（P2）**：
   - 外层 `max-width: 677px;`，每块套 `<section style="padding: 0px 12px;">`；正文 `<p>` 统一 `15px / 400 / 1.9 / #2C3440`，单段 1~3 句，全靠 `margin-bottom` 控距，`0` 个 `<p><br></p>`，`0` 处内联 `white-space: pre`，单 `<p>` 内不混写多级字号；
   - 不强塞正文顶部目录栏、不画四边虚线标题盒、不放"求三连"文末卡片，用 `make_emerald_divider` + 可选 `make_colophon_stamp` 干净收尾。

---

## 二、标准五步生产流水线

脚本目录：`<SKILL_DIR>/scripts/`

### Step 0：体裁判定、组件配方选型与按内容自主定调开篇动图
先阅读 `<SKILL_DIR>/references/editorial-recipes-and-act2.md`，在开工前由 AI 自主定下三件事（不中途打断用户选模板）：
1. 本篇属于 6 大体裁中的哪一类，拟选用哪 2~3 项核心组件与哪些明确省略项；
2. 是否需要行内微动画（`0~5` 枚）及暗黑终端框（`0~1` 处）；
3. 提炼本篇真实工具名、核心冲突或流程节点，自主决定是用 `compose_runway_hero` 为本文定制专属下层舞台，还是走 `build_content_driven_hero` / 跑道预设 / 紧凑双幕引擎直出。

### Step 1：按需为行内微动画导出 CoreText 纯矢量 `<path>` 轮廓
若本篇选配了行内微动画（数量 `> 0`），运行：
```bash
swift <SKILL_DIR>/scripts/glyph_to_svg_path.swift \
  --out ./assets/inline_glyphs.json \
  --size 15.0 \
  "关键词一" "关键词二" "关键词三"
```
若本篇为随笔或无需行内动效（`0` 枚），直接跳过 Step 1。

### Step 2：调用 `hero_two_act_kit.py` 与 `editorial_v2_kit.py` 组装文章、跑断言并生成预览台
在文章构建脚本中将 `<SKILL_DIR>/scripts` 加入 `sys.path` 后导入：
- `import hero_two_act_kit as hero_kit`：按 Step 0 判断直接调用 `compose_runway_hero(...)`（自由拼装专属下层动效 + 选配 `pass_through` / `inspect_stop` / `leap_in` 小人动作）或 `build_content_driven_hero(...)` / 跑道预设（自动从本机 `~/.config/wechat-editorial-craft/brand_profile.json` 载入品牌招牌与像素奔跑/站定形象，未配置时走开源默认像素探索小人）；
- `import editorial_v2_kit as kit`：按 Step 0 配方组合行内组件、轻纸卡片、按需交互载体与极简尾签；
- 调用 `kit.lint_v2_article(inner_html)` 自动断言禁语 `0` 命中、隐私词表 `0` 命中、`br=0`、`style=0`、`white-space: pre=0`、`h1-h6=0`、`strong=0`、透明底 SVG `0` 处 `#111827`、行内微动画 `0` `<text>` 且全错峰、重点标注 `<= 10`、暗黑框 `<= 1`；
- 调用 `kit.build_preview_shell(...)` 输出本地自包含 `图文预览.html`。

### Step 3：Playwright 三态（桌面 / 手机 / 微信深色模式）截屏与目视复核
```bash
python3 <SKILL_DIR>/scripts/qa_verify.py \
  --preview ./图文预览.html \
  --out-dir ./qa_shots
```
逐张目视检查 `qa_shots/` 截图，确认零横向溢出、跑道头图上层品牌天幕与下层小人/工具卡片无遮挡截断、表格在 `390px` 手机屏折行自然、微信深色模式下 SVG 与所有轻纸组件清晰反白。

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
- 如需原地更新已有草稿而不产生副本，追加 `--update-media-id "<已有草稿media_id>"`；
- 强制使用 `urllib.request.ProxyHandler({})` 绕过本地代理直连 `api.weixin.qq.com`，自动上传全部正文图件至 `mmbiz.qpic.cn`，提交后立刻调用 `cgi-bin/draft/get` 核验云端保留的 `<svg>`、`<animate>`、`<animateTransform>`、`currentColor` 与 `0` 处 `base64` 残留。

---

## 三、本地个人品牌私密配置（不入 Git 仓库）

个人作者如需在每篇文章开篇自动挂载自己的可动矢量形象与品牌天幕，可将私密资产放在仓库外的 `~/.config/wechat-editorial-craft/`（权限 `600`）：

```json
{
  "author": "你的署名",
  "led_left": "左段主词",
  "led_right": "右段绿词",
  "runner_svg_path": "~/.config/wechat-editorial-craft/vector_mascot_runner.svg",
  "standing_svg_path": "~/.config/wechat-editorial-craft/vector_mascot_standing.svg",
  "mascot_svg_path": "~/.config/wechat-editorial-craft/vector_mascot_fragment.svg",
  "colophon_right": "你的尾签"
}
```

`hero_two_act_kit.py` 运行时自动载入这些路径；公开开源仓库中不保留任何个人私密素材。

---

## 四、常见问题与硬避坑

- **浏览器卡片地址栏在 390px 手机端超长**：`url_text` 控制在 24 个中文宽度以内，避免窄屏省略截断。
- **外部知识库与微信草稿箱分工**：标准 Markdown 知识库接口会清洗定制 `<section>` 与 SMIL `<svg>`；正文母稿与静态原图归档到笔记库，定制排版富文本通过本技能直推微信官方草稿箱或交付本地交互预览页。
- **遇到微信接口 `40125`（AppSecret 失效）或 `40164`（公网 IP 变动未进白名单）**：停止重试，提示用户刷新 `~/.config/wechat-editorial-craft/.env` 中的 `WECHAT_APP_SECRET` 或把报错里提示的直连公网 IP 加入微信开发者平台白名单后再推。
