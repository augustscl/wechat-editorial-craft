# WeChat Editorial Craft（公众号代码级精修排版与草稿箱直推 Skill · v2.1）

**[简体中文](./README.md)** | [English](./README.en.md)

**按体裁灵活选配组件配方 · 双幕「一文一景」非阶梯纯矢量动态片头 · 80% 浅纸呼吸感与 14 枚轻纸组件 · CoreText 纯矢量错峰微动画 · `currentColor` 微信深色模式全兼容 · 绕代理直推公众号草稿箱并云端回读**

这是一个兼容 **Claude Code / Google Antigravity / OpenAI Codex / Cursor** 的开源 Agent Skill。写完 Markdown 稿件后，告别第三方排版器手动调空行与反复粘贴：AI 会先按文章体裁挑出最匹配的轻纸组件配方与开篇第二幕专属场景，生成 100% 内联富文本、跑完桌面与手机深色模式截屏验图，再走微信官方接口直推草稿箱。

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
   （需要 Python 3.10+、`Pillow` 与 `numpy`；三态截屏质检需要 `playwright`；行内汉字矢量轮廓导出需要 macOS `swift`。）
3. 询问用户是否需要：
   - 在全局 `AGENTS.md` 或 `GEMINI.md` 加上默认路由规则（写个人公众号或推微信草稿箱时按 `wechat-editorial-craft` 执行）；
   - 配置 `~/.config/wechat-editorial-craft/.env`（写入 `WECHAT_APP_ID` 与 `WECHAT_APP_SECRET`）开启官方草稿箱直推；
   - 按需配置 `~/.config/wechat-editorial-craft/brand_profile.json` 挂载自己的开篇点阵招牌与矢量形象。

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

## v2.1 七大核心能力

- **按文章体裁选配，告别千篇一律的零件表**：内置六大体裁配方（实操教程、商业观点、实战复盘、工具横评、数据调研、一线随笔），每篇只选 2~3 项核心组件 + 至多 2 项点缀。文章没有长提示词就 `0` 滚动仓，没有安装口令就 `0` 复制卡，纯观点与随笔保持 `0` 暗黑框。
- **双幕「一文一景」纯矢量动态片头（`hero_two_act_kit.py`）**：`1246×220` 零 JS 纯矢量双幕开篇，第一幕展示点阵品牌招牌与镜面渐隐倒影并经 CRT 收束，第二幕彻底告别重复"爬阶梯"，内置 5 套非阶梯参考样板（光束扫排波浪、便签分拣工作台、噪声与绿核天平、多节点接力电路、镜片剥层透视）及低阶编排原语，按本篇具体场景自由定制。
- **14 枚浅纸呼吸感组件与单一暗黑焦点**：在浏览器壳、横滑标尺、互动点击卡、滚动仓、复制卡和唯一 1 处 `#0F1115` 暗黑监视器框之外，v2.1 新增左竖条引用金句卡、编号步骤卡、浅纸对比表、祖母绿节点时间轴、自适应原比例单图、旧习惯划除与纠偏红细线。
- **治好微信夜间深色模式黑字隐身**：所有透明底 SVG 统一 `style="color: rgb(17, 24, 39);"` + `fill="currentColor"` / `stroke="currentColor"`，玻璃底衬改用 `fill-opacity="0.06"` 同色继承，微信深色反白零隐身；内置断言强制检查 `0` 处 `white-space: pre` 与 `0` 处透明底 `#111827`。
- **macOS CoreText 纯矢量错峰行内微动画**：15 行 Swift 脚本将关键词转为零字体依赖纯贝塞尔 `<path>`，规避安卓微信 `<text>` 字体回退错位；64% 时长常驻文字、34% 时长快闪图标，可按文章调性弹性选用 `0~5` 枚。
- **Playwright 桌面 + 手机 + 微信深色三态验收**：内置 `qa_verify.py` 自动验证桌面 `677px` 与手机 `390px` 零异常横向溢出，拼出手机日间与模拟微信深色模式的对照长图。
- **绕过代理直推官方草稿箱 + 云端回读点数**：`push_wechat_draft.py` 强制 `ProxyHandler({})` 直连微信接口避开代理 IP 冲突，自动上传所有正文图件与 SVG 背景图到 `mmbiz.qpic.cn` 替换全部 `base64`，支持新建（`draft/add`）与原地更新（`draft/update`），推完立刻调用 `draft/get` 核验云端保留的 SVG、SMIL 动效节点与 `currentColor` 数量。

---

## 仓库目录结构

```text
wechat-editorial-craft/
├── SKILL.md                                   # Agent 核心执行规范与五步工作流（v2.1）
├── README.md                                  # 中文说明与 AI 自动安装指引
├── README.en.md                               # English documentation
├── LICENSE                                    # MIT License
├── references/
│   └── editorial-recipes-and-act2.md          # 六大体裁组件选配配方 + 第二幕一文一景定制指南
├── scripts/
│   ├── editorial_v2_kit.py                    # 14 枚深色兼容组件库 + 预览台 + DOM 与文风校验器
│   ├── hero_two_act_kit.py                    # 双幕 1246x220 纯矢量动态片头引擎（5 套非阶梯样板）
│   ├── glyph_to_svg_path.swift                # macOS CoreText 导出纯贝塞尔 SVG <path> 轮廓
│   ├── qa_verify.py                           # Playwright 桌面 / 手机 / 微信深色三态截屏质检
│   └── push_wechat_draft.py                   # 绕代理直连微信 API：uploadimg + draft/add|update + draft/get
└── examples/
    └── minimal_demo.py                        # 开箱即跑的 v2.1 最小示例脚本
```

---

## 本地私密配置说明（均存于仓库外 `~/.config/wechat-editorial-craft/`，权限 `600`）

1. **微信公众号 API 直推密钥（仅直推草稿箱时需要）**：创建 `~/.config/wechat-editorial-craft/.env`（也兼容环境变量与 `~/.baoyu-skills/.env`）：
   ```dotenv
   WECHAT_APP_ID=你的公众号AppID
   WECHAT_APP_SECRET=你的公众号AppSecret
   WECHAT_AUTHOR=你的默认作者署名
   ```
   并将本机不走代理的直连宽带公网 IP 加入微信公众平台 API IP 白名单。
2. **个人双幕片头品牌资产（可选）**：创建 `~/.config/wechat-editorial-craft/brand_profile.json` 指向本地纯矢量形象与点阵招牌文字，`hero_two_act_kit.py` 会自动载入，不污染开源仓库。
3. **本机隐私脱敏词表（可选）**：创建 `~/.config/wechat-editorial-craft/privacy_rules.json`（含 `tokens` 与 `price_regex`），让 `lint_v2_article()` 自动拦截未授权客户名或内部报价。

---

## 本地 10 秒快速体验

```bash
# 1. 运行组件库与双幕 5 场景断言自检
python3 scripts/editorial_v2_kit.py --self-test
python3 scripts/hero_two_act_kit.py --self-test

# 2. 生成一份含双幕动态片头与新增轻纸组件的示例预览页
python3 examples/minimal_demo.py --out demo_preview.html

# 3. 导出 5 套非阶梯第二幕动态场景总览页
python3 scripts/hero_two_act_kit.py --render-gallery scenes_gallery.html
```

打开生成的 `demo_preview.html` 或 `scenes_gallery.html`，点击顶部工具栏即可测试桌面 `677px`、手机 `390px`、模拟微信深色模式和一键复制富文本。

---

## License

[MIT](./LICENSE)
