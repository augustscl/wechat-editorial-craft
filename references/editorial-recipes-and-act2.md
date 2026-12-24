# 文章体裁选配配方与按内容自主生成动态片头规范（v2.3）

写完一篇公众号草稿后，动笔拼装 HTML 之前先停十秒，看清这篇稿子属于哪类体裁、手里有哪些真实素材、文中提到了哪些工具与核心概念，再按需挑选组件与片头模式。排版组件要替内容让路，不能为了炫技把同一套零件表往每篇文章里硬塞。

---

## 一、六大文章体裁与组件按需选配配方表

每篇文章只选 **2~3 项核心组件** 撑起骨架，外加 **至多 2 项点缀组件** 调节阅读节奏；其余无关零件一律省略。

| 文章体裁 | 核心组件（选 2~3 项） | 可选点缀（至多 2 项） | 明确省略项 |
| :--- | :--- | :--- | :--- |
| **实操教程与工程折腾** | `make_badge_heading`、`make_browser_card`、`make_numbered_steps` | 唯一 1 处 `make_dark_terminal_card`；确有 `>= 10` 行长配置时加 `make_scrollable_drawer`；确有安装口令时加 `make_prompt_copy_card`；`3~5` 枚行内纯矢量微动画 | 严禁为了凑数硬造假提示词塞进滚动仓 |
| **商业观点与行业判断** | `wrap_p` 浅纸短段、`make_lead_quote_card`、`make_badge_heading` | `dot_hl` + `ul_hl` + `contrast_ul` 克制标注；`strike_old` 旧习惯划除；`0~3` 枚行内微动画 | `0` 滚动仓、`0` 暗黑终端框、`0` 复制卡、`0` 横滑长图 |
| **B2B 实战复盘与案例拆解** | `make_timeline_list`、`make_comparison_table`、`make_clean_image` 或 `make_browser_card` | `make_lead_quote_card` 提炼关键取舍；`make_numbered_steps` 沉淀可执行动作；确有真实命令行回显时留 `1` 处 `make_dark_terminal_card` | 不插无关提示词复制卡；严肃复盘时行内微动画可降为 `0~3` 枚 |
| **工具横评与方案选型** | `make_comparison_table`、`make_browser_card`、`make_hscroll_gallery` | `make_mouse_click_svg_card` 演示关键交互点；`contrast_ul` 标出踩坑红线；`make_numbered_steps` 放选型建议 | 无长脚本或配置清单时 `0` 滚动仓；不强行堆叠暗黑面板 |
| **数据账单与调研报告** | `make_comparison_table`、`make_clean_image`（高清图谱）、`make_lead_quote_card` | `make_hscroll_gallery` 展示宽表或多联对比；`make_mouse_click_svg_card` 聚焦账单关键行 | `0` 暗黑终端框、`0` 复制卡、`0~2` 枚行内微动画 |
| **一线随笔与人物观察** | `wrap_p` 浅纸顺读、`make_lead_quote_card`、`make_clean_image` | `make_emerald_divider` 轻巧分段；少量 `dot_hl` 或 `ul_hl` | `0` 暗黑框、`0` 滚动仓、`0` 复制卡、`0` 行内微动画（保持纯粹手记质感） |

---

## 二、五条反套路编排硬约束

1. **无长内容则零滚动仓**：`make_scrollable_drawer` 只留给正文里确实存在的 `>= 10` 行长提示词、完整配置文件或接口回显。正文没有这类素材，本篇滚动仓数量就是 `0`。
2. **无复制口令则零复制卡**：`make_prompt_copy_card` 只留给读者在手机上确实需要长按带走的单句安装指令、开源仓库地址或实操口令。普通观点文、案例复盘与随笔一律省略。
3. **非命令行现场则零暗黑框**：`make_dark_terminal_card` 全文上限为 `1` 处，且仅用于真实终端日志、报错截图或脚本核验现场。商业分析、人物访谈与日常随笔保持纯浅纸画布（`0` 处暗黑框）。
4. **点缀组件克制与行内微动画降噪**：
   - 全文半色调波点（`dot_hl`）、`1px` 细下划线（`ul_hl`）与纠偏红细线（`contrast_ul`）三者合计严格控制在 `<= 10` 处，拒绝每段涂成彩色荧光笔；
   - 单篇启用辅助卡片（引用卡、步骤卡、对比表、时间轴、互动点击卡等）的种类控制在 `<= 3` 种，避免页面像组件展销会；
   - 行内纯矢量微动画（`make_inline_vector_svg`）按文章语气在 `0~5` 枚之间弹性浮动，工具实测可用 `3~5` 枚，严肃复盘或随笔可降为 `0~3` 枚。
5. **剔除冗余装饰与低质营销块**：
   - 正文顶部不强塞冗余目录导航栏（中长文靠 2~4 个清晰 `make_badge_heading` 锚定结构即可）；
   - 不画四边虚线包围的大标题盒子，改用 `make_badge_heading` 或纯白留白标题；
   - 图片没有必要说明时，直接传空字符串省略图注，不留空行或凑字数图注；
   - 文末用 `make_emerald_divider` + 可选 `make_colophon_stamp` 干净收口，绝不塞"点赞在看转发三连"弹窗卡片。

---

## 三、按正文内容自主生成开篇动图（v2.3 主力范式 · 免中途询问）

`scripts/hero_two_act_kit.py` 主力提供 `1200×330` 纯矢量、零 JS、零 `<text>`、100% `currentColor` 微信深色兼容的**双层跑道可动小人片头**（周期 `6.4s`）。默认由 AI 读完文章正文后直接自主设计并生成，不在中途停下来让作者挑选固定模板：

- **固定视觉底座（保证账号辨识度与排版端正度）**：
  - **上层常驻圆点阵 LED 品牌招牌（`y=12..124`）**：`17px` 灰度采样均匀圆点阵 LED 灯珠（左段 `currentColor` 自动夜间反白、右段 `#0DA77D` 祖母绿与闪烁竖光标 `|`）+ 极淡点阵背板 + 6 行渐隐镜面倒影，端正醒目、零歪斜锯齿；
  - **下层跑道与 `32×48` 像素可动小人（`y=136..312`）**：脚底紧贴 `y=302` 跑道线与 16 段绿虚线刻度，小人自身局部挂 `shape-rendering="crispEdges"` 并采用 `calcMode="discrete"` 8 帧离散步态；本地配置了 `runner_svg_path` / `standing_svg_path` 时自动载入作者专属像素形象，否则走开源默认像素探索小人；
  - **工具名与核心概念走 CoreText 平滑纯矢量 `<path>`**：通过 `glyph_to_svg_path.swift` 导出平滑贝塞尔轮廓，零 `<text>`、零 1-bit 锯齿歪斜、100% 微信深色反白。

### 按正文内容自主生成决策树（优先贴合本文机制，不锁死三选一）

| 正文核心特征 | AI 自主生成策略与调用入口 | 下层舞台结构与小人动作 |
| :--- | :--- | :--- |
| **文章有鲜明的专属机制**（多智能体分发、分流漏斗、账单天平、双轨架构、流程拆解） | **首选 `compose_runway_hero(...)` 现场定制**，组合公开积木 `stage_card_box`、`draw_runway_path`、`pop_in_group`、`pulsing_chevrons`、`vector_text_group`、`vector_pill_badge` | 在 `x=36..1164, y=104..268` 内直接画出本文专属微缩动效；按剧情自选 `runner_mode`：`inspect_stop`（中场驻足调度，注意给站定位置留空位防遮字）、`pass_through`（全场跟跑）或 `leap_in`（跃入终点屏幕） |
| **单一重磅工具实测 / 专题拆解 / 调研账单** | `build_content_driven_hero(...)` 或 `build_runway_spotlight_hero` + 自动匹配 `STAGE_MOTIFS`（`shield_gate` / `agent_graph` / `data_chart` / `doc_editorial` / `prism_camera`） | 小人跑过左中右三区，依次弹起工具大字招牌与概念胶囊 → 贴合主题的中部动态实操台 → 右侧成果监视屏 |
| **旧痛点 vs 新方案 / 安全护栏 / 观点选型对比** | `build_content_driven_hero(..., old_way=..., new_way=...)` 或 `build_runway_switch_enter_hero` | 小人顺 `>>>` 箭头跑向右侧笔记本并腾空跃入屏幕站定（旁浮绿勾卡片），左侧概念条由 `[旧方式] → 旧痛点` 实时切为 `[新工具/概念] → 新收益` |
| **三步工程流水线 / 自动化直推实战** | `build_content_driven_hero(..., pipeline_steps=(...))` 或 `build_runway_pipeline_hero(..., right_visual="auto")` | 左站终端 `>_` 敲代码 `>>>` 中站自绘线框与工具名徽章 `>>>` 右站按主题自动匹配的成果屏（排版文章显示文章卡片、视频/视觉文章显示画面播放器、其余显示指标看板），小人全程跟跑 |
| **纯观点短随笔 / 极简手记（适合紧凑横幅）** | `build_content_driven_hero(..., layout="two_act")` 或 `build_two_act_hero`（`1246×220`） | 左侧常驻形象 + 右侧点阵 CRT 切入自动匹配的 `SCENE_BUILDERS` 场景（`editorial_scan_wave` / `chaos_to_bento` / `balance_tradeoff` / `agent_relay_network` / `lens_layer_peel`） |

### 自由定制下层舞台的安全红线

1. **留足站定呼吸位防遮字**：使用 `runner_mode="inspect_stop"` 时，`32×48` 像素小人站定在 `(stop_x, 272)` 约占 `x ∈ [stop_x - 48, stop_x + 48], y ∈ [136, 272]`，左右卡片与文字须避开该站定区。
2. **严格遵守深色反白契约**：定制 SVG 内部严禁出现 `#111827` 与 `<text>` 标签，深色线框与常规文字统一写 `currentColor`，浅色卡片底衬写 `fill="currentColor" fill-opacity="0.05"`，高亮强调统一用祖母绿 `#0DA77D`（风险阻断用珊瑚红 `#EF4444`）。
3. **禁止复用老套路**：严禁回退到反复爬阶梯的模板动效，且文字一律走 CoreText 平滑矢量，禁止压回 1-bit 锯齿位图。

---

## 四、微信后台粘贴与官方 API 双通道兼容卫生细则

1. **禁止内联 `white-space: pre`**：微信编辑器在粘贴或转码时容易破坏 `white-space: pre` 导致文字强撑横滚或吞掉换行。多行代码、配置或提示词一律拆成逐行 `<p>`，行首缩进在生成阶段替换为全角空格 `　`。
2. **单个 `<p>` 内保持单一字号**：正文中不要在同一个 `<p>` 里混套 `12px` 与 `20px` 多级 `font-size`，避免手机端行距忽高忽低；标题与副注分成上下两个独立 `<p>`。
3. **独立单图自适应不强拉发虚**：截图或配图不套浏览器壳时，使用 `make_clean_image`（`max-width: 100%; height: auto`）。小尺寸原图按真实像素居中显示，无图注时不留空白占位。
4. **双通道无损一致**：无论是从本地 `图文预览.html` 点击「一键复制富文本」粘贴进微信后台，还是走 `push_wechat_draft.py` 直推草稿箱，全部样式均为纯内联属性、`0` 个 `<style>` 标签、`0` 个 `<br>` 空行、`0` 处透明底 `#111827`，保证两边呈现完全一致。
