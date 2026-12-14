# Agent 开发从入门到精通

> 面向零基础到进阶开发者的 Agent 开发知识站。当前为**多文件静态站**：原生 HTML / CSS / JavaScript，无框架、无依赖、无构建步骤，可直接用 GitHub Pages 托管。

- 目标读者：想系统入门 AI Agent 的开发者，以及准备转向 Agent 方向的后端 / 前端工程师。
- 内容主线：代码入门 → 概念 → 流程 → 选型 → 上下文 → 记忆 → 工具 → 评测 → 治理 → 案例 → 成长，另附排错手册、资料指南与工程化实操案例，共 15 章 + 代码与环境快速入门 + 术语表。
- 数据来源与时间：站点侧边栏标注「行业实践与公开资料 · 更新于 2026.12」；示意数字已在正文标注口径，见「核心概念」章的数据说明。

## 快速开始

```bash
# 方式一：直接打开首页（file:// 可用）
open index.html

# 方式二：本地静态服务器
python3 -m http.server 8000   # 访问 http://localhost:8000
```

部署到 GitHub 仓库并开启 Pages（分支 `main`，目录 `/ (root)`）后，访问：

`https://minosie.github.io/agent-guide/`

每章都有独立 URL，例如 `https://minosie.github.io/agent-guide/chapters/p7.html`，刷新与浏览器前进 / 后退都正常。

## 目录结构

```
agent-guide/
├── index.html              # 第 1 章：核心概念（站点首页）
├── favicon.ico             # 浏览器标签图标（16–256 多尺寸）
├── favicon.png             # 256×256 图标（Apple Touch）
├── chapters/
│   ├── quickstart.html     # 代码与环境快速入门（Python/Shell/JSON/HTTP/前端）
│   ├── p2.html … p15.html  # 第 2–15 章独立页面
│   └── glossary.html       # 术语表
├── assets/
│   ├── css/style.css       # 全站样式（含暗色令牌、Lucide 尺寸、高亮配色）
│   ├── js/
│   │   ├── site.js         # 导航渲染、主题切换、搜索交互、图标/高亮初始化、快速入门引导
│   │   ├── search-index.js # 站内搜索索引
│   │   └── p15-demo.js     # p15 三端闭环浏览器内演示
│   ├── vendor/
│   │   ├── highlight.min.js # 本地 highlight.js（代码高亮）
│   │   └── lucide.min.js    # 本地 Lucide（SVG 图标库）
│   └── favicon-source.png  # 主题色大写 A 字标源图（1024×1024）
├── examples/customer-agent/ # p15 配套零依赖标准库 HTTP 项目（三端页面、测试与 eval）
├── readme.md               # 本文件：内容地图与维护说明
└── Agent.md                # 面向 AI Agent 的开发指南
```

交互提示：侧栏「搜索全站」或按 `/` 打开搜索，按 `T` 切换深色模式，输入 `Esc` 关闭弹层。

代码演示用本地 highlight.js 做语法高亮（`<code class="language-python">`）；图标统一用本地 Lucide，不依赖外网 CDN。

favicon 采用站点主题色（`#4f46e5` / `#eef0ff`）的大写 A 字标：浅靛底 + 靛蓝圆头笔画 + 顶点节点，用 Pillow 按色值绘制，源图在 `assets/favicon-source.png`。

## 内容地图（已实现）

| # | 章节 | 路径 | 已覆盖小节 |
|---|---|---|---|
| 入 | 💻 代码与环境快速入门 | `chapters/quickstart.html` | Python、Shell、JSON、HTTP、HTML/CSS/JS、目录树/Markdown/Dockerfile 速查，逐行拆解真片段 |
| 01 | 🎯 核心概念 | `index.html` | 定义、四大支柱、最小可运行 Agent 循环、数据口径说明 |
| 02 | 🔄 开发全流程（ADLC） | `chapters/p2.html` | 八阶段闭环、五个关键阶段产出与准入门槛 |
| 03 | 🧰 技术栈与选型 | `chapters/p3.html` | 四层技能栈、技术到场景映射、服务分层架构与层间交互、框架对比与决策三问法 |
| 04 | 🚀 六个月学习路线 | `chapters/p4.html` | 六个月、五个阶段、核心学习资源 |
| 05 | 🛡️ 实战与避坑 | `chapters/p5.html` | Demo vs 生产、安全权限治理、新手五大误区 |
| 06 | 💼 职业发展 | `chapters/p6.html` | 三阶段职业阶梯、不同背景切入点 |
| 07 | ✍️ 提示词与上下文工程 | `chapters/p7.html` | 系统提示三层结构、上下文窗口预算、压缩与摘要 |
| 08 | 🧠 记忆与检索 | `chapters/p8.html` | 短期/长期记忆、RAG 六步链路、向量库选型、召回评估 |
| 09 | 🛠️ 工具调用与多 Agent 协作 | `chapters/p9.html` | 调用协议、失败四道防线、四种编排模式 |
| 10 | 📊 评测与可观测性 | `chapters/p10.html` | 三层评测、LLM-as-judge、Tracing、反馈闭环 |
| 11 | ⚖️ 成本、延迟与安全治理 | `chapters/p11.html` | 成本归因、延迟杠杆、权限边界与提示注入防护 |
| 12 | 🧪 生产案例拆解 | `chapters/p12.html` | 客服知识助手、研发助手、数据分析 Agent、共性经验 |
| 13 | 🩺 常见问题与排错 | `chapters/p13.html` | 通用排查顺序；行为类 / 工程类 / 安全类问题速查表 |
| 14 | 🎓 学习资料指南 | `chapters/p14.html` | 分阶段文档/论文/练习项目清单与资料收集误区 |
| 15 | 🔨 实操案例：客服知识助手 | `chapters/p15.html` | 工程交付物、响应契约、检索阈值、权限状态机、回归与发布清单；PRD 与功能设计弹窗、v5 端到端链路与三端闭环演示、完整可运行项目 `examples/customer-agent/` |
| 附 | 📖 术语表 | `chapters/glossary.html` | 14 条高频术语，正文链接到对应锚点 |

## 内容规划执行情况

- [x] **P0 · 补强现有 6 章**：每章加跨章跳转与术语链接；核心概念章加可运行 Python 示例；术语表已建。
- [x] **P0 · 数据来源说明**：已为示意数字加口径说明与厂商文档链接；`+244%` / `+15~30%` 仍为示意口径，**发布前需用权威报告替换**并标注统计范围与时间窗。
- [x] **P1 · 新增 6 章**：上下文工程、记忆检索、工具协作、评测可观测、成本安全、生产案例，已按上表全部落地。
- [x] **P2 · 形态升级**：每章独立 URL（深链、前进/后退天然可用）、站内搜索、深色模式、拆分为多文件，全部完成。

后续可选：把示意数字替换为可核实来源；为每章补充更多可运行示例；接入自动化链接检查。

## 如何新增一页

1. 在 `chapters/` 新建 `pN.html`，复制现有章节的 `<head>` 与收尾脚本结构，保持 `window.SITE_BASE = '../'` 和 `../assets/...` 路径。
2. 在 `assets/js/site.js` 的 `NAV` 中追加一项（分组、`id`、`icon`、`label`、`num`）。
3. 在 `assets/js/search-index.js` 的 `SEARCH_INDEX` 中追加同名 `id` 的条目。
4. 更新本文件「内容地图」与 `Agent.md` §1.2 / §5。漏掉第 2 或第 3 步会导致导航里看不到或搜不到新页。

维护约定：架构、页面 URL、导航分组或交互约定变更时，同步更新 `readme.md` 与 `Agent.md`。
