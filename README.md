# WeChat Editorial Craft（公众号代码级精修排版与草稿箱直推 Skill）

**[简体中文](./README.md)** | [English](./README.en.md)

**80% 浅纸呼吸感 · CoreText 纯矢量错峰微动画 · `currentColor` 微信深色模式全兼容 · Playwright 三态验图 · 绕代理直推公众号草稿箱并云端回读**

这是一个兼容 **Claude Code / Google Antigravity / OpenAI Codex / Cursor** 的开源 Agent Skill。装好以后，写完 Markdown 稿件不用再去第三方网页排版器手动调空行或复制粘贴，直接让 AI 生成 100% 内联富文本、跑完桌面与手机深色模式截屏核验，再走微信官方接口直推草稿箱。

---

## 最省心的安装方式：直接把这句话发给你的 AI 助手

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
2. 运行自检命令确认依赖就绪：`python3 <SKILL_DIR>/scripts/editorial_v2_kit.py --self-test`（需要 Python 3.10+ 与 `Pillow`；三态截屏质检需要 `playwright`；行内汉字矢量轮廓导出需要 macOS `swift`）。
3. 询问用户是否需要：
   - 在其全局 `AGENTS.md` 或 `GEMINI.md` 加上一行默认路由规则（写个人公众号或推微信草稿箱时默认按 `wechat-editorial-craft` 执行）；
   - 配置 `~/.config/wechat-editorial-craft/.env`（写入 `WECHAT_APP_ID` 与 `WECHAT_APP_SECRET`）以开启官方草稿箱直推。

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

## 六大核心能力（v2 精修标准）

- **治好微信夜间深色模式黑字隐身**：所有透明底 SVG（开篇头图、行内矢量词、窗口三圆点、横滑标尺、文末分割线）统一用 `style="color: rgb(17, 24, 39);"` + `fill="currentColor"` / `stroke="currentColor"`，玻璃底衬改用 `fill-opacity="0.06"` 同色继承，微信夜间反色零隐身。
- **80% 浅纸呼吸感与单一暗黑焦点**：全篇只留唯一 1 处 `#0F1115` 暗黑终端监视器框给命令行实录或核心核验，其余图件用三圆点浅色浏览器壳、横滑百分比刻度尺和浅纸互动点击卡承接，阅读不闷不重。
- **macOS CoreText 纯矢量错峰行内微动画**：用 15 行 `CoreText` Swift 脚本将关键词实时转为零字体依赖的纯贝塞尔 `<path>` 轮廓，规避安卓微信 `<text>` 字体回退错位；多枚微动画错峰起跳，64% 时长常驻文字、34% 时长快闪图标，顺读不卡眼。
- **中长文耐读排印与零 `<br>` 空行**：正文固定 `15px` 常规字重、`1.9` 行高、全靠 `margin` 控距；普通英文与参数裸排 `Menlo` 去掉繁琐灰框；波点底纹加 `1px` 细下划线全文死卡在 10 处以内；长配置收进 `280px` 固定高滚动仓，单句提示词放进防窄屏溢出的复制卡。
- **Playwright 桌面 + 手机 + 微信深色三态验收**：内置 `qa_verify.py` 自动检查桌面 `677px` 与手机 `390px` 零异常横向溢出，并拼出手机日间与模拟微信深色模式的真机对照长图。
- **绕过代理直推官方草稿箱 + 云端回读点数**：`push_wechat_draft.py` 强制 `ProxyHandler({})` 直连微信官方接口避开代理三路 IP 冲突，自动把正文图件和 SVG 背景图上传至 `mmbiz.qpic.cn` 替换全部 `base64`，支持新建草稿（`draft/add`）与原地更新（`draft/update`），推完立刻调 `draft/get` 核验云端保留的 SVG、SMIL 动效节点与 `currentColor` 数量。

---

## 仓库目录结构

```text
wechat-editorial-craft/
├── SKILL.md                           # Agent 核心执行规范与四步工作流
├── README.md                          # 中文说明与 AI 自动安装指引
├── README.en.md                       # English documentation
├── LICENSE                            # MIT License
├── scripts/
│   ├── glyph_to_svg_path.swift        # macOS CoreText 导出纯贝塞尔 SVG <path> 轮廓
│   ├── editorial_v2_kit.py            # 深色兼容组件库 + 预览台壳子 + DOM 与文风校验器
│   ├── qa_verify.py                   # Playwright 桌面 / 手机 / 微信深色三态截屏质检
│   └── push_wechat_draft.py           # 绕代理直连微信 API：uploadimg + draft/add|update + draft/get
└── examples/
    └── minimal_demo.py                # 开箱即跑的最小示例脚本
```

---

## 微信公众号 API 配置说明（仅直推草稿箱时需要）

如果只生成本地 `图文预览.html` 手动复制，无需配置密钥。需要一键直推微信公众号草稿箱时，按以下两步配置：

1. 创建 `~/.config/wechat-editorial-craft/.env`（权限设为 `600`）：
   ```dotenv
   WECHAT_APP_ID=你的公众号AppID
   WECHAT_APP_SECRET=你的公众号AppSecret
   WECHAT_AUTHOR=你的默认作者署名
   ```
   （脚本也兼容直接读取同名环境变量或 `~/.baoyu-skills/.env`。）
2. 将本机**不走代理的直连宽带公网 IP** 加入微信公众号后台的 API IP 白名单。

### 可选：本机个人隐私脱敏词表

如希望 `lint_v2_article()` 自动拦截自己的客户名称、内部代号或敏感报价，可在仓库外创建 `~/.config/wechat-editorial-craft/privacy_rules.json`（权限 `600`）：

```json
{
  "tokens": ["内部项目代号A", "未授权客户名B"],
  "price_regex": ""
}
```

---

## 本地 10 秒快速体验

```bash
# 1. 运行内置组件与深色模式断言自检
python3 scripts/editorial_v2_kit.py --self-test

# 2. 生成一份可切换桌面 / 手机 / 微信深色模式的示例预览页
python3 examples/minimal_demo.py --out demo_preview.html
```

打开生成的 `demo_preview.html`，点击顶部工具栏即可测试桌面 `677px`、手机 `390px`、模拟微信深色模式和一键复制富文本。

---

## License

[MIT](./LICENSE)
