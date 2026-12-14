# Agent.md

> 面向 AI Agent 的项目开发指南（不是 README）。最后更新：2026-12-11 · 适用版本：多文件静态站 v0.2。
> 维护约定：改动架构 / 页面 URL / 导航 / 搜索索引 / 交互约定后，必须同步更新本文件对应小节。
> 说明：按用户指定文件名为 `Agent.md`；若工具约定 `AGENTS.md`，内容可原样迁移。

## 0. 快速上手（30 秒版）

- 项目一句话：多文件静态知识站，15 章 + 代码与环境快速入门 + 术语表，介绍 Agent 开发全流程、排错、学习资料与工程化实操案例。
- 技术栈：原生 HTML + CSS + ES5 风格 JavaScript；17 个 HTML 页面、1 份 CSS、3 份 JS（含 p15 演示脚本）、2 份本地 vendor 库（highlight.js、Lucide）；无框架、无 CDN、无构建、无后端。
- 运行：`open index.html`（`file://` 可用）或 `python3 -m http.server 8000` → `http://localhost:8000`。
- 部署：GitHub Pages，分支 `main`，目录 `/ (root)`，站点根 `https://minosie.github.io/agent-guide/`。
- 改代码前必读：本文件 §3；改内容前先看 `readme.md`「内容地图」。

## 1. 项目全局认知

### 1.1 项目目标与定位

把 Agent 开发知识组织成可顺序阅读、也可按页直达的 15 章 + 代码与环境快速入门 + 术语表：代码入门 → 概念 → 流程 → 选型 → 上下文 → 记忆 → 工具 → 评测 → 治理 → 案例 → 成长，另附按现象检索的排错手册、分阶段资料指南与 v1–v5 工程化实操案例。产物是面向人的静态网页，不是给外部 Agent 消费的 DSL / schema。

### 1.2 整体架构

```
agent-guide/
├── index.html                 # p1 核心概念（首页）
├── favicon.ico                # 多尺寸浏览器图标
├── favicon.png                # 256×256 Apple Touch 图标
├── chapters/
│   ├── quickstart.html        # 代码与环境快速入门（Python/Shell/JSON/HTTP/前端）
│   ├── p2.html … p15.html     # 第 2–15 章独立页面
│   └── glossary.html          # 术语表
├── assets/css/style.css       # 全站样式；暗色令牌 + Lucide 尺寸 + 高亮配色
├── assets/js/site.js          # NAV + 侧栏 + 主题 + 搜索 + 图标/高亮初始化 + 快速入门引导
├── assets/js/search-index.js  # SEARCH_INDEX 数组，驱动站内搜索
├── assets/js/p15-demo.js      # p15 三端闭环浏览器内演示
├── assets/vendor/highlight.min.js  # 本地代码高亮库
├── assets/vendor/lucide.min.js     # 本地 SVG 图标库
├── assets/favicon-source.png       # 主题色大写 A 字标源图
├── examples/customer-agent/   # p15 配套零依赖标准库 HTTP 项目（含测试与 eval）
├── readme.md                  # 人读：内容地图与维护说明
└── Agent.md                   # Agent 读：本指南
```

每个 HTML 页结构相同：

```
<head>
  window.SITE_BASE = '' | '../'
  <link rel="stylesheet" href="{base}assets/css/style.css">
  内联脚本：读 localStorage('agent-theme') 设置 data-theme（防闪烁）
<body>
  <div class="layout">
    <div id="sidebar-root">     ← site.js 注入导航
    <main><section class="page active" id="pN">…正文…</section></main>
  </div>
  <div id="search-root">        ← site.js 注入搜索弹层
  <script src="{base}assets/vendor/highlight.min.js">
  <script src="{base}assets/vendor/lucide.min.js">
  <script src="{base}assets/js/search-index.js">
  <script src="{base}assets/js/site.js">
```

### 1.3 技术栈说明

| 项 | 实际值 |
|---|---|
| 语言 | HTML5 / CSS3 / ES5 风格语法 + 现代浏览器 DOM / Fetch API（无 TypeScript、无 ES Module、无构建） |
| 页面 | 17 个独立 HTML，共享 CSS 与 JS；无 SPA 框架 |
| 路由 | 真实页面 URL；章内锚点用 `#id`；浏览器前进 / 后退原生可用 |
| 样式 | CSS 自定义属性主题 + Flex / Grid + `@media`；`html[data-theme="dark"]` 覆盖令牌 |
| 依赖 / 构建 / 测试 | 站点本体无 `package.json`、无锁文件、无 CI、无自动化测试；示例项目提供可选 pytest 单测与零依赖 eval 脚本 |
| 数据 | 文案与统计数字内联在 HTML；搜索索引是本地 JS 数组，无 fetch |
| 本地库 | highlight.js 11.11.1（代码高亮）、Lucide 0.468.0（SVG 图标），均在 `assets/vendor/` |

### 1.4 核心模块职责

| 模块 | 位置 | 负责 | 不负责 |
|---|---|---|---|
| 章节页面 | `index.html`、`chapters/*.html` | 存放正文、卡片锚点、跨章链接 | 不渲染导航，不写主题逻辑 |
| 全站样式 | `assets/css/style.css` | 布局、组件、暗色令牌、响应式 | 不放业务文案 |
| 导航与交互 | `assets/js/site.js` | `NAV` 数据、侧栏渲染、当前页高亮、主题、搜索弹层 | 不加载章节内容 |
| 搜索索引 | `assets/js/search-index.js` | `SEARCH_INDEX` 标题 / 摘要 / 关键词 | 不执行搜索（由 site.js 过滤） |
| 本地库 | `assets/vendor/*.min.js` | 代码语法高亮与 SVG 图标渲染 | 不放业务逻辑 |
| 术语表 | `chapters/glossary.html` | 提供 `#g-*` 锚点供正文链接 | 不重复展开正文概念 |

### 1.5 数据流 / 业务流程

- 页面加载 → 前置脚本读 `localStorage('agent-theme')` 设 `data-theme` → CSS 应用主题 → `site.js` 用 `currentId()` 从 `location.pathname` 识别当前页 → 渲染侧栏并给对应项加 `.active`。
- 点击导航 → 浏览器直接跳转真实页面 URL（无 JS 拦截）。
- 按 `/` 或点搜索 → 打开弹层 → 对 `SEARCH_INDEX` 的 `title + summary + keywords` 做小写包含匹配 → 渲染结果链接 → `Esc` 或点遮罩关闭。
- 按 `T` 或点主题按钮 → 切换 `data-theme` → 写回 `localStorage`。

### 1.6 关键设计原则

- 真实多页，不做 SPA：深链、刷新、前进 / 后退交给浏览器，JS 只负责共享 UI。
- 所有页面必须设置正确的 `SITE_BASE` 与资源路径：根页 `''` + `assets/...`，章节页 `'../'` + `../assets/...`。
- 暗色主题只覆盖 `:root` 令牌，禁止在组件里重复写一套暗色样式。
- 正文统一范式：`.page-hero` → 若干带 `id` 的 card → 延伸 card（术语 + 跨章 + 口径说明）。不加本页目录。
- 新增页面必须同时登记 `NAV`、`SEARCH_INDEX`、`readme.md` 内容地图与本文件；四者是导航、搜索与文档一致性的数据源。

## 2. 开发规则

### 2.1 代码组织规范

- 每页 `<head>` / `<body>` 骨架从现有页面复制，保持脚本加载顺序：`search-index.js` 先于 `site.js`。
- 新章节文件名用 `pN.html`，按学习顺序追加；不要重排已有编号，否则所有外部链接失效。
- 大区块用 `<!-- ===== -->` 注释分隔；正文按 card 分块，每块一个明确主题。

### 2.2 命名规范

- 页面 id 与文件名：`p1`…`p15`、`quickstart`、`glossary`；全小写。
- 卡片锚点：`pN-<short>`（如 `p8-rag`）；术语锚点：`g-<term>`（如 `g-eval`）。
- class 用 kebab-case；CSS 变量用 `--name`；沿用 `.card` / `.table-wrap` / `.note` / `.tag` / `.stat` / `.cross-link` / `.glossary-grid`。

### 2.3 文件结构约定

单个 card 内：`.card-head`（tag + h3）→ `.desc` → 可选 `.table-wrap` / `pre` / `.grid-4` → 可选 `.note` → `.cross-link` → 可选 `.source-note`。演示代码块的**每一行**都要用 `#` 注释解释该行作用，面向新手读者；流程图也照此处理。

### 2.4 模块拆分原则

当前结构即目标结构，禁止再拆成按组件切分的模块。已拆出 CSS 与两份 JS；后续若加功能，优先扩展现有 `site.js`，不要引入构建工具。

### 2.5 API / 数据模型规范

- 站点本体无 API、无后端；`examples/customer-agent/` 是独立的零依赖标准库 HTTP 示例服务，使用 `fetch` 调用自身接口。搜索数据来自 `window.SEARCH_INDEX` 数组。
- 章节条目至少包含 `id`、`icon`、`title`、`summary`、`keywords`；`id` 必须与页面 id 一致。
- 统计数字为静态文案；示意数字必须在正文标注口径，见 `index.html#data-note`。

### 2.6 错误处理方式

- `pathOf(id)` 依赖 `SITE_BASE`；路径写错会导致资源 404 或链接跳错目录。
- `currentId()` 无法识别的文件名会回退到 `p1`，表现为侧栏高亮错误而非报错。
- 搜索索引缺 `id` 等必填字段时，条目会被 `site.js` 过滤；`SEARCH_INDEX` 未加载时搜索结果为空。

### 2.7 日志规范

不引入日志系统；调试用浏览器 DevTools Console，禁止向页面注入调试输出。

### 2.8 测试要求

站点本体无自动化测试；`examples/customer-agent/` 的可选测试见其 README。改动后按 §3.7 手工回归，至少覆盖首页、一个新章、术语表、搜索与主题。

## 3. AI Agent 开发指导（最高优先级）

### 3.1 改动前必须了解

- 先判断改的是「某章内容」「全局样式 / 交互」还是「导航 / 搜索数据」——三类改动的影响面完全不同。
- 改内容只读目标页面；改交互读 `site.js`；改配色读 `style.css` 的 `:root` 与 `html[data-theme="dark"]`。
- 先读 `readme.md`「内容地图」，避免与已有章节重复。

### 3.2 禁止随意修改的区域

无生成文件、无锁文件。以下区域改动需全站回归：

- `assets/css/style.css` 的 `:root` 与 `html[data-theme="dark"]`：全站令牌，改一处影响所有页面。
- `assets/js/site.js` 的 `NAV` 与 `pathOf()`：导航数据源与路径生成，改错会导致全站链接失效。
- 每页 `<head>` 的 `SITE_BASE` 与资源路径：根页与章节页不同，不能统一复制粘贴。
- 允许且仅允许本地 vendor 库（`highlight.min.js`、`lucide.min.js`）；禁止 CDN 外链、框架和构建工具——静态托管 + `file://` 可打开的约束不能破坏。

### 3.3 强依赖关系（改动联动表）

| 改什么 | 必须同步改 | 漏改后果 |
|---|---|---|
| 新增一章 | 新建 `chapters/pN.html` → `site.js` 的 `NAV` → `search-index.js` → `readme.md` 内容地图 → 本文件 §1.2 / §5（共 5 处） | 导航看不到、搜不到或文档过期 |
| 改章节 URL / 文件名 | 所有跨章 `<a href>`、`NAV`、`SEARCH_INDEX`、`readme.md` | 出现 404 链接 |
| 改主题色 | `:root` + `html[data-theme="dark"]` + 硬编码引用处 | 暗色模式配色错乱 |
| 改统计数字 | `index.html#data-note` 口径说明 + `readme.md` 状态说明 | 数字无出处、口径自相矛盾 |
| 加新组件样式 | 桌面样式 + `@media` 窄屏覆盖 | 窄屏溢出 |
| 改术语锚点 | 所有指向 `glossary.html#g-*` 的链接 | 正文链接落到空处 |

### 3.4 常见错误模式

| 现象 | 根因 | 正确做法 |
|---|---|---|
| 章节页样式或脚本 404 | 复制了根页的 `assets/...` 路径 | 章节页用 `SITE_BASE='../'` + `../assets/...` |
| 侧栏没有背景 / 宽度 / sticky | 样式仍写在 `aside` 选择器上，实际元素是 `#sidebar-root` | 侧栏样式一律用 `#sidebar-root` |
| 窄屏搜索 / 主题按钮消失 | 按钮被放进 `.sidebar-footer`，而它在 ≤1100px 被隐藏 | 按钮放在 `.side-actions`，作为侧栏直接子节点 |
| 图标显示为空 | Lucide 图标名拼错或该版本不存在 | 用 kebab-case 名称，新增前在 `lucide.min.js` 中确认 |
| 代码块没有高亮 | `<code>` 缺 `language-*` 类，或 vendor 脚本加载顺序错 | 补 `language-python` / `language-plaintext`，vendor 脚本先于 `site.js` |
| 新页导航不出现 | 只建了 HTML，没加 `NAV` | 按 §3.3 五处同步 |
| 搜索不到新页 | 没加 `SEARCH_INDEX` | 同上 |
| 侧栏高亮总是第一页 | `currentId()` 没识别当前文件名 | 文件命名为 `pN.html`、`quickstart.html` 或 `glossary.html` |
| 暗色模式部分区域不变色 | 组件里硬编码了颜色 | 只用 CSS 变量 |

### 3.5 推荐开发流程

1. 在 `readme.md` 确认章节归属，从现有页面复制骨架。
2. 只改目标文件或对应数据源，不全文重写其他页面。
3. 按 §3.3 逐项核对联动。
4. 按 §3.7 回归，并同步 `readme.md` 与本文件。

### 3.6 Debug 排查顺序

DevTools Console 报错 → 核对 `SITE_BASE` 与资源路径 → 核对 `NAV` / `SEARCH_INDEX` 是否与文件 id 一致 → 核对页面 `<section id>` 与章内锚点 → 核对 CSS 变量与 `data-theme` → 用 `python3 -m http.server 8000` 排除 `file://` 差异。

### 3.7 如何避免破坏已有功能（回归清单）

- [ ] 17 个页面逐个打开，内容非空、无 404。
- [ ] `examples/customer-agent/`：`python3 eval/run_eval.py` 通过；如运行 pytest，测试通过。
- [ ] 侧栏高亮与当前页面一致，所有跨章链接可达。
- [ ] 搜索 `/` 打开，输入关键词能命中，结果链接可达，`Esc` 可关闭。
- [ ] 主题切换生效，刷新后保持。
- [ ] 桌面与窄屏（约 < 760px）各检查一遍，无横向溢出。
- [ ] Console 无错误。
- [ ] `readme.md` 内容地图、本文件 §1.2 / §5 与页面数量一致。

## 4. 文档索引

| 文档 | 路径 | 用途 | 重要度 | 何时查看 |
|---|---|---|---|---|
| 章节页面 | `index.html`、`chapters/*.html` | 全部正文来源 | 🔴 必读 | 改内容前 |
| 样式 | `assets/css/style.css` | 主题、布局、组件、响应式 | 🟡 常用 | 改外观前 |
| 导航 / 交互 | `assets/js/site.js` | 导航、主题、搜索逻辑 | 🔴 必读 | 改交互前 |
| 搜索数据 | `assets/js/search-index.js` | 搜索索引 | 🟡 常用 | 新增页面时 |
| 本地库 | `assets/vendor/*.min.js` | highlight.js 与 Lucide 的版本来源 | 🟢 参考 | 换版本 / 确认图标名时 |
| 内容地图 | `readme.md` | 章节清单、规划状态、新增页步骤 | 🔴 必读 | 定范围 |
| 本指南 | `Agent.md` | 约束、联动、排查、回归 | 🔴 必读 | 改代码前 |

快捷路由

- 页面结构 / 文案 → 对应 `chapters/pN.html`
- 配色 / 布局 → `assets/css/style.css` 的 `:root` 与 `@media`
- 导航 / 搜索 / 主题 → `assets/js/site.js` + `search-index.js`
- 下一步写什么 → `readme.md`「内容地图」「内容规划执行情况」
- 改动会不会踩坑 → 本文件 §3.2 / §3.3

## 5. 当前项目状态

- 5.1 已完成：15 个正文章节 + 代码快速入门 + 术语表；多文件拆分、深链、站内搜索、深色模式、排错手册、学习资料指南、v1–v5 工程化实操案例（含端到端链路与三端闭环演示）、零依赖完整可运行项目 `examples/customer-agent/`、PRD 与功能设计弹窗、代码高亮、Lucide 图标与主题 favicon 全部落地。
- 5.2 开发中：无。
- 5.3 未完成计划：示意招聘 / 薪资数字待替换为权威来源；章节可运行示例仍可继续扩充。
- 5.4 技术债务：搜索索引需手工维护，与页面数量存在漂移风险；站点本体无自动化测试，示例项目测试需手动执行；示意数字未核实。
- 5.5 已知问题：无服务端搜索，索引随 JS 下载；术语表条目数量固定为 14 条。
- 5.6 后续规划：优先核实并替换统计数字，其次为每章补更多可运行示例，再考虑接入链接检查脚本。

## 6. 变更记录（本文件）

- 2026-12-11：初始化 `readme.md` 与 `Agent.md`，记录单文件站的内容地图与规则。
- 2026-12-11：执行 P0+P1+P2，站点拆为 13 页多文件结构，新增 6 章与术语表，加入深链、搜索、深色模式；同步重写两份文档。
- 2026-12-11：新增 p13 常见问题与排错手册（症状索引），同步导航、搜索索引、内容地图与回归清单；修复窄屏侧栏宽度与按钮隐藏问题。
- 2026-12-11：本地 vendor highlight.js 11.11.1 与 Lucide 0.468.0；代码块加语言类与高亮配色，页面图标统一改为 Lucide。
- 2026-12-11：9 个演示代码块全部改为逐行中文注释，并写入 §2.3 约定。
- 2026-12-11：调用本地 ComfyUI（SDXL，seed 20261211，25 步）生成机器人 favicon 源图，导出 favicon.ico / favicon.png 并注入全部页面。
- 2026-12-11：按反馈改为与站点主题色一致的扁平环形节点符号；ComfyUI 多次生成仍出现九宫格/具象机器人，最终取其构图用 Pillow 按 `#4f46e5`/`#6366f1`/`#a5b4fc`/`#eef0ff` 重绘并替换 favicon，候选图后续已清理。
- 2026-12-11：用户提供的大写 A 方向定稿：`A2` 浅靛底 + 靛蓝圆头 A + 顶点节点，替换 favicon；旧版与候选图已删除，仅保留定稿源图。
- 2026-12-11：新增 p14 学习资料指南，按六个月路线分阶段整理文档、论文、练习项目与资料误区；从 p4 加入口，同步导航/搜索/内容地图。
- 2026-12-13：新增 p15 实操案例「客服知识助手」；初版偏 Demo，按反馈重写为工程化案例，加入响应契约、检索阈值、权限状态机、回归集、Tracing 与发布准入；新增「实操案例」导航分组并同步搜索与文档。
- 2026-12-14：p15 补充工程化交付物表、项目脚手架与目录结构、Dockerfile 打包、CI 准入与灰度回滚流程；所有示例代码保持逐行注释。
- 2026-12-14：p15 新增需求文档（PRD）与功能设计两个点击弹窗，含 FR/NFR、状态机、接口契约、错误码、权限矩阵与降级观测；由 site.js 的共享弹窗组件从 `<template>` 注入，同步 readme 内容地图。
- 2026-12-14：修正文档与代码脱节——补 v5 `dispatch()` 串起校验/分流/检索或工具/响应组装/trace 全链路，新增转人工分支与 Tracer 落盘；加浏览器内三端闭环演示（用户对话/坐席接管/管理员发布文档）；功能设计补「各端使用入口」与 E_ESCALATED 错误码，代码、界面、文档对齐同一流程。
- 2026-12-14：新增 `examples/customer-agent/` 完整可运行项目：零第三方依赖的标准库 HTTP 服务、三端页面、契约/检索/工具/状态机/追踪/dispatch 全模块、pytest 测试与发布准入脚本；实测服务可启动、三端接口可调用、回归全过；页面 v5 代码改为标准库实现并与项目对齐，p15 加入完整项目入口卡片。
- 2026-12-14：优化 p15 结构——把 200 行内联演示脚本抽离为 `assets/js/p15-demo.js`（与站点其他 JS 同目录），HTML 从 794 行降到 591 行；修复演示 route 未识别「取消」导致与完整项目不一致的问题；为验收清单卡片补 id。
- 2026-12-14：精简 p15 至 526 行——顶部加入口卡片指向 `examples/customer-agent/`，移除脚手架、重复的项目介绍与已过时的部署卡片（FastAPI/YAML/pip 方案与零依赖项目不符）；修正配置名、发布件与上线提示；保留场景、架构、交付物、v1–v5 代码、三端演示与验收清单为核心主线。
- 2026-12-14：重做 p15 三端演示——补「闭环因果链」说明与三步操作剧本，加「一键走通」按钮自动切换三端并验证文档下线后的拒答；脚本加入步骤高亮、状态提示与重置，让跨端联动可见。
- 2026-12-14：按新手视角补齐引导——p15 加「读这一页前」术语速查（链接术语表与前置章节）、v1–v5 各补「不做会怎样」、演示区加「演示 ↔ 项目」对照表；项目 README 补 5 分钟上手、改完如何验证、代码阅读路线与小白 FAQ。
- 2026-12-14：调整左侧导航——删除单条目的「实操案例」分组，p15 并入「学习路径」并置于资料指南之后（路线 → 资料 → 实操 → 职业）；将 p5 前移到开发实践组内编号递增位置。15 章与 5 个分组均保留。
- 2026-12-14：p3 补两块通用架构内容——「技术 → 场景」映射表（13 项技术对应系统层与职责）、「服务分层与层间交互」五层架构图 + 交互表 + 可观测横切说明；与 p15 分工（p3 讲通用分层，p15 讲单进程最小实现），双向链接；样式兼容窄屏与深色模式，同步搜索索引与 readme。
- 2026-12-14：p3 加服务架构拓扑图（内联 SVG，零依赖）：三端 UI → 网关 → 编排服务 → LLM/检索/工具 → 数据层，可观测横切；实线主调用、虚线数据访问与观测上报，箭头与配色随主题切换。
- 2026-12-14：p3 数据层补 PostgreSQL + pgvector 与 Supabase 选型——PG 一个库兼顾业务数据与向量、中小规模不必单独上向量库；Supabase 作为基于 PG 的一站式快速原型方案一笔带过，不单独立项；同步架构图与搜索关键词，与 p8 的 pgvector 行呼应。
- 2026-12-14：新增 `chapters/quickstart.html` 代码快速入门页，只讲读懂本站示例必需的最小语法（Python 变量/函数/类/列表字典/分支缩进、shell/目录树/JSON/状态码），逐行拆解 p15 的 v1 片段；接入「基础认知」导航首位、站内搜索、readme 内容地图与 Agent.md，路径解析支持非 p 开头页面。
- 2026-12-14：site.js 加 `injectQuickstartHints()`，给除快速入门页外的每个页面底部自动注入一条「代码看不懂？→ 代码快速入门」引导，避免逐页手改遗漏；路径按 `SITE_BASE` 拼接，首页与章节页均正确，样式随主题切换。
- 2026-12-14：全站内容审查与修正——p15 的 v1–v5 片段按 `examples/customer-agent/` 重写（契约字段、状态机推进、dispatch 签名、Tracer、HTTP 入口与响应口径一致）；PRD/设计目标项标注实现状态；统一 p2/p3/p4/p8/p9/glossary/quickstart 的数字口径；p14 第 1 月改为标准库 HTTP 优先；补 p6 薪资口径；拆分多页重复数据说明。
- 2026-12-14：示例项目修正——下线文档合并进 `GET /docs` 供管理端重新发布；Dockerfile 注释移到独立行；静态文件与 `PUT /docs` 增加路径校验；JSON 解析失败返回 400；演示脚本绑定 DOM 前统一校验；资料不足文案改为「请转人工」。
- 2026-12-14：快速入门页从“只讲 Python”扩成全站代码与环境速查——新增 Shell、JSON、HTTP、HTML/CSS/JavaScript、目录树/Markdown/Dockerfile 卡片；Python 片段对齐 p15 v1 的四字段契约；表格补 caption/scope 与可滚动焦点样式；导航、全站引导、搜索标题/关键词、readme 内容地图同步为「代码与环境快速入门」。
