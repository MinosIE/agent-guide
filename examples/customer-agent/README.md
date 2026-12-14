# 客服知识助手 · 可运行工程化示例

配套《Agent 开发从入门到精通》p15 实操案例。页面里讲的是核心片段，这里是能独立跑起来的完整项目。

流程：输入校验 → 意图分流 → 检索或工具执行 → 响应组装 → trace 落盘。三端（用户 / 坐席 / 管理员）共用同一条链路。

## 5 分钟上手

### 1. 确认 Python

终端里执行：

```bash
python3 --version
```

看到 `Python 3.9` 或更高版本即可。如果提示找不到命令：

- macOS：`brew install python`
- Windows：到 python.org 下载安装包，安装时勾选 "Add Python to PATH"
- Linux：`sudo apt install python3`

### 2. 启动服务

```bash
cd examples/customer-agent
python3 app/main.py
```

终端打印出 `客服知识助手已启动：http://localhost:8000` 就是启动成功了。

### 3. 打开页面

浏览器访问 http://localhost:8000 ，看到用户对话页即正常。页面顶部可切换三个角色。

Windows 下如果 `python3` 不可用，改用 `python`。也可执行 `./start.sh`（Windows 用 `bash start.sh`）。停止服务：在终端按 Ctrl+C。

## 三端入口

页面顶部导航切换：

| 端 | 地址 | 能做什么 |
|---|---|---|
| 终端用户 | `/index.html` | 政策问答、订单查询、转人工；答案带来源与 trace_id |
| 客服坐席 | `/agent.html` | 按会话回放 trace、人工接管 |
| 运营管理员 | `/admin.html` | 发布 / 下线文档，下次提问立即生效 |

## 闭环验证（按顺序点）

1. 用户端点「退款政策」→ 返回带 `policy-v3@2026-01` 的答案。
2. 点「查订单」→ 追问单号；再点「A100」→ 返回 `refunded`。
3. 点「星座运势」→ 返回 `E_NO_SOURCE`，不硬答。
4. 切到坐席端 → 看到上述每步 span；点「人工接管」→ 新增 `escalate` span。
5. 切到管理端 → 下线 `policy-v3`；回用户端再问「退款政策」→ 变 `E_NO_SOURCE`。
6. 管理端重新发布 → 再问 → 恢复答案。

这就是从需求到代码、界面、验证的闭环。

## 改完怎么验证

| 你改了什么 | 需要做什么 | 怎么看到效果 |
|---|---|---|
| `app/` 下的代码 | Ctrl+C 停服务，重新 `python3 app/main.py` | 刷新浏览器，重新提问 |
| `docs/` 下的文档 | 不用重启 | 回用户端再问，下次请求立即生效 |
| `web/` 下的页面 | 不用重启 | 浏览器按 Cmd/Ctrl + R 强制刷新 |
| `config/config.json` | Ctrl+C 停服务，重新启动 | 新阈值与预算生效 |

最容易踩的坑：改完代码没重启，以为改动没生效。

## 目录结构

```
customer-agent/
├── app/
│   ├── contract.py    # Reply 契约与错误码
│   ├── config.py      # 配置加载（JSON + 环境变量）
│   ├── retrieval.py   # 检索层：热加载、阈值、引用版本
│   ├── tools.py       # 工具层：权限、有限重试
│   ├── state.py       # 状态机
│   ├── tracing.py     # trace 落盘与回放
│   ├── service.py     # dispatch 总入口
│   └── main.py        # HTTP 服务（标准库）
├── web/               # 三端页面
├── config/config.json # 阈值、预算、trace 路径
├── docs/              # 知识文档：.md 上线 / .off 下线
├── tests/             # pytest 测试
├── eval/              # 回归集与发布准入
├── start.sh           # 一键启动
└── Dockerfile         # 容器构建
```

## 小白阅读路线

别从 `main.py` 开始读。按顺序走，每步只回答一个问题：

1. `web/index.html` — 用户看到什么？点按钮后发了什么请求？
2. `app/main.py` — `/chat` 交给谁处理？
3. `app/service.py` — 主干怎么走？看 `dispatch()` 里的 ①②③④。
4. `app/contract.py` — 为什么所有分支都返回同一个 `Reply`？
5. `app/retrieval.py` — 「退款政策」为什么能查到带版本的答案？
6. `app/tools.py` + `app/state.py` — 查订单为什么先追问单号？为什么 u1 查不了 B200？
7. `app/tracing.py` — 坐席凭什么看到每一步？
8. `eval/run_eval.py` — 发布前程序怎么判定能不能发？

读完这八步，就走完了一条完整链路。

## 验证

```bash
python3 eval/run_eval.py   # 发布准入：回归集全过，零依赖
python3 -m pytest -q       # 单元测试（可选，需装 pytest）
```

`eval/run_eval.py` 零依赖，随时可跑；`pytest` 是可选开发工具，不装不影响启动。

## 与页面的对应关系

| 页面版本 | 项目文件 |
|---|---|
| v1 契约 | `app/contract.py` |
| v2 检索阈值与引用 | `app/retrieval.py` |
| v3 权限、预留重试、状态机 | `app/tools.py`、`app/state.py` |
| v4 回归、Tracing、发布准入 | `app/tracing.py`、`eval/` |
| v5 总入口与三端调用 | `app/service.py`、`app/main.py`、`web/` |

## 工程边界

- 意图分流与检索打分是规则桩；生产换分类器与向量库，流程结构不变。
- 订单库是内存字典；生产换业务 API，权限仍由代码侧判定。只读工具的重试封装已预留，当前未启用。
- 会话状态存在进程内存；生产换 Redis，重启不丢会话。
- trace 写本地 jsonl；生产换日志系统或消息队列。
- 教学示例未实现鉴权、限流与审计，上线前需补齐。

## 小白 FAQ

**Q：启动报 `Address already in use` / 端口被占用？**
A：8000 被别的程序占了。把 `app/main.py` 里 `ThreadingHTTPServer(("0.0.0.0", 8000), Handler)` 的 `8000` 改成 `8001`，浏览器也改访问 `http://localhost:8001`。

**Q：`python3` 提示找不到？**
A：Windows 用 `python` 代替；macOS / Linux 按「5 分钟上手」里的步骤装 Python。

**Q：文档下线了怎么恢复？**
A：管理端找到那份文档点「发布」；或手动把 `docs/xxx.md.off` 改回 `docs/xxx.md`。

**Q：trace 文件在哪？怎么看？**
A：项目根目录的 `traces.jsonl`，每行一个 span。更直观的是切到坐席端页面看列表。

**Q：为什么问「星座运势」会拒答？**
A：知识库没有匹配文档，检索分数低于阈值（默认 0.3）。设计上就让它说「不确定」，而不是编答案。

**Q：为什么问「查订单」要聊两轮？**
A：第一轮缺订单号，状态进入 `ask_id`；第二轮输入 `A100` 才真正查库。状态由程序持有，不靠模型记忆。

**Q：没装 `pytest` 能跑吗？**
A：能。启动和 `eval/run_eval.py` 都零依赖，`pytest` 只是可选的开发工具。
