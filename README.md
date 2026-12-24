# WeChat Editorial Craft（公众号代码级精修排版与草稿箱直推 Skill · v2.3）

**[简体中文](./README.md)** | [English](./README.en.md)

**按正文内容自主生成一文一景动态片头 · 上层圆点阵 LED 招牌 + CoreText 平滑矢量字 + 局部像素小人 · 按体裁灵活选配组件配方 · 80% 浅纸呼吸感与 14 枚轻纸组件 · `currentColor` 微信深色模式全兼容 · 绕代理直推公众号草稿箱并云端回读**

这是一个兼容 **Claude Code / Google Antigravity / OpenAI Codex / Cursor** 的开源 Agent Skill。写完 Markdown 稿件后，告别第三方排版器手动调空行与反复粘贴：AI 会先按文章体裁挑出最匹配的轻纸组件配方，再根据正文主题、工具名与核心冲突**自主生成专属开篇动图**（固定上层圆点阵 LED 招牌与下层像素小人，下层舞台按内容自由拼装或自动匹配），生成 100% 内联富文本、跑完桌面与手机深色模式截屏验图，再走微信官方接口直推草稿箱。

---

## 最省心的安装方式：把这句话直接发给你的 AI 助手

复制下面这一行，发给你常用的 AI 编程助手（Claude Code / Codex / Cursor / Antigravity）：

```text
请帮我安装 wechat-editorial-craft 这个技能：https://github.com/augustscl/wechat-editorial-craft
```

### 给 AI 智能体的自动安装指引（For AI Agents）

当你收到用户发来的安装指令时，按以下三步完成安装：

1. 将本仓库克隆到当前工具对应的技能目录（按实际客户端任选其一，或统一软链共享）：
   - 通用 `.agents` 目录：`git clone https://github.com/augustscl/wechat-editorial-craft.git ~/.agents/skills/wechat-editorial-craft`
   - Google Antigravity：`git clone https://github.com/augustscl/wechat-editorial-craft.git ~/.gemini/config/skills/wechat-editorial-craft`
   - Claude Code：`git clone https://github.com/augustscl/wechat-editorial-craft.git ~/.claude/skills/wechat-editorial-craft`
   - OpenAI Codex：`git clone https://github.com/augustscl/wechat-editorial-craft.git ~/.codex/skills/wechat-editorial-craft`
2. 运行自检命令确认依赖就绪：
   - `python3 <SKILL_DIR>/scripts/editorial_v2_kit.py --self-test`
   - `python3 <SKILL_DIR>/scripts/hero_two_act_kit.py --self-test`
   （需要 Python 3.10+、`Pillow` 与 `numpy`；三态截屏质检需要 `playwright`；CoreText 纯矢量汉字轮廓导出需要 macOS `swift`，非 macOS 环境自动回退 Pillow 矢量化。）
3. 询问用户是否需要：
   - 在全局 `AGENTS.md` 或 `GEMINI.md` 加上默认路由规则（写个人公众号或推微信草稿箱时按 `wechat-editorial-craft` 执行）；
   - 配置 `~/.config/wechat-editorial-craft/.env`（写入 `WECHAT_APP_ID` 与 `WECHAT_APP_SECRET`）开启官方草稿箱直推；
   - 按需配置 `~/.config/wechat-editorial-craft/brand_profile.json` 挂载自己的品牌天幕与骨骼奔跑/站定形象。

---

## 命令行手动安装

```bash
# 方式一：通过 skills CLI 一键安装
npx skills add augustscl/wechat-editorial-craft

# 方式二：Git Clone 安装到全局技能目录
git clone https://github.com/augustscl/wechat-editorial-craft.git \
  ~/.agents/skills/wechat-editorial-craft
```

---

## v2.3 七大核心能力

- **按正文内容自主生成开篇动图（`hero_two_act_kit.py`）**：`1200×330` 零 JS、零 `<text>` 纯矢量动态开篇，上层常驻均匀圆点阵 LED 品牌招牌与 6 行渐隐镜面倒影，下层工具名与概念词走 CoreText 平滑贝塞尔矢量 `<path>`、奔跑/站定角色采用局部 `crispEdges` 的 `32×48` 像素小人。提供自由舞台编排接口 `compose_runway_hero`（支持 `pass_through` 全场跑过 / `inspect_stop` 中场驻足操作 / `leap_in` 跃入屏幕站定）与内容感知自动合成器 `build_content_driven_hero`，内置 5 套主题微缩动效（`shield_gate` / `agent_graph` / `data_chart` / `doc_editorial` / `prism_camera`）、3 套跑道预设与 5 套紧凑双幕场景，免中途询问按文章内容直出专属片头。
- **按文章体裁选配，告别千篇一律的零件表**：内置六大体裁配方（实操教程、商业观点、实战复盘、工具横评、数据调研、一线随笔），每篇只选 2~3 项核心组件 + 至多 2 项点缀。没有长提示词就 `0` 滚动仓，没有安装口令就 `0` 复制卡，纯观点与随笔保持 `0` 暗黑框。
- **14 枚浅纸呼吸感组件与单一暗黑焦点**：涵盖左竖条引用金句卡、编号步骤卡、浅纸对比表、祖母绿节点时间轴、自适应原比例单图、旧习惯划除、纠偏红细线、浏览器真机壳、横滑标尺、互动点击卡、滚动仓、复制卡及唯一 1 处 `#0F1115` 暗黑终端框。
- **治好微信夜间深色模式黑字隐身**：所有透明底 SVG 统一 `currentColor` + `#0DA77D` 祖母绿，玻璃底衬用 `fill-opacity="0.06"` 同色继承；内置断言强制检查 `0` 处内联 `white-space: pre` 与 `0` 处透明底 `#111827`。
- **macOS CoreText 纯矢量错峰行内微动画**：Swift 脚本将关键词转为零字体依赖纯贝塞尔 `<path>`，规避安卓微信 `<text>` 字体回退错位；64% 时长常驻文字、34% 时长快闪图标，按语气弹性选用 `0~5` 枚。
- **Playwright 桌面 + 手机 + 微信深色三态验收**：`qa_verify.py` 自动验证桌面 `677px` 与手机 `390px` 零异常横向溢出，输出手机日间与模拟微信深色模式对照长图。
- **绕过代理直推官方草稿箱 + 云端回读点数**：`push_wechat_draft.py` 强制 `ProxyHandler({})` 直连微信接口避开代理 IP 冲突，自动上传正文图件至 `mmbiz.qpic.cn` 替换全部 `base64`，支持新建（`draft/add`）与原地更新（`draft/update`），推完立刻调用 `draft/get` 核验云端保留的 SVG、SMIL 动效节点与 `currentColor` 数量。

---

## 仓库目录结构

```text
wechat-editorial-craft/
├── SKILL.md                                   # Agent 核心执行规范与五步工作流（v2.3）
├── README.md                                  # 中文说明与 AI 自动安装指引
├── README.en.md                               # English documentation
├── LICENSE                                    # MIT License
├── references/
│   └── editorial-recipes-and-act2.md          # 六大体裁组件选配配方 + 按内容自主生成片头规范
├── scripts/
│   ├── editorial_v2_kit.py                    # 14 枚深色兼容组件库 + 预览台 + DOM 与文风校验器
│   ├── hero_two_act_kit.py                    # 自由舞台编排 + 按内容自生成片头引擎 + 兼容双幕场景库
│   ├── glyph_to_svg_path.swift                # macOS CoreText 导出纯贝塞尔 SVG <path> 轮廓
│   ├── qa_verify.py                           # Playwright 桌面 / 手机 / 微信深色三态截屏质检
│   └── push_wechat_draft.py                   # 绕代理直连微信 API：uploadimg + draft/add|update + draft/get
└── examples/
    └── minimal_demo.py                        # 开箱即跑的 v2.3 最小示例脚本
```

---

## 本地私密配置说明（均存于仓库外 `~/.config/wechat-editorial-craft/`，权限 `600`）

1. **微信公众号 API 直推密钥（仅直推草稿箱时需要）**：创建 `~/.config/wechat-editorial-craft/.env`（也兼容环境变量与 `~/.baoyu-skills/.env`），并将本机不走代理的直连宽带公网 IP 加入微信公众平台 API IP 白名单。
2. **个人品牌天幕与骨骼奔跑形象（可选）**：创建 `~/.config/wechat-editorial-craft/brand_profile.json` 指定 `led_left`、`led_right`、`runner_svg_path` 与 `standing_svg_path`，`hero_two_act_kit.py` 运行时自动载入，开源仓库保持完全通用。
3. **本机隐私脱敏词表（可选）**：创建 `~/.config/wechat-editorial-craft/privacy_rules.json`（含 `tokens` 与 `price_regex`），让 `lint_v2_article()` 自动拦截未授权客户名或内部报价。

---

## 本地 10 秒快速体验

```bash
# 1. 运行组件库与双层跑道三模式 + 双幕场景自检
python3 scripts/editorial_v2_kit.py --self-test
python3 scripts/hero_two_act_kit.py --self-test

# 2. 生成一份含双层跑道动态片头与轻纸组件的示例预览页
python3 examples/minimal_demo.py --out demo_preview.html

# 3. 导出三模式双层跑道小人动态片头总览页
python3 scripts/hero_two_act_kit.py --render-gallery runway_gallery.html
```

打开生成的 `demo_preview.html` 或 `runway_gallery.html`，点击顶部工具栏即可测试桌面 `677px`、手机 `390px`、模拟微信深色模式和一键复制富文本。

---

## License

[MIT](./LICENSE)
