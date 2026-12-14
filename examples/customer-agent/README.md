# 客服知识助手 · 可运行工程化示例

配套《Agent 开发从入门到精通》p15 实操案例。页面里讲的是核心片段，这里是能独立跑起来的完整项目。

流程：输入校验 → 意图分流 → 检索或工具执行 → 响应组装 → trace 落盘。三端（用户 / 坐席 / 管理员）共用同一条链路。

## 一键启动

需要 Python 3.9+，**零第三方依赖**，无需 pip install。

```bash
cd examples/customer-agent
python3 app/main.py
```

浏览器打开 http://localhost:8000 。也可以执行 `./start.sh`。停止服务用 Ctrl+C。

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
| v3 权限、重试、状态机 | `app/tools.py`、`app/state.py` |
| v4 回归、Tracing、发布准入 | `app/tracing.py`、`eval/` |
| v5 总入口与三端调用 | `app/service.py`、`app/main.py`、`web/` |

## 工程边界

- 意图分流与检索打分是规则桩；生产换分类器与向量库，流程结构不变。
- 订单库是内存字典；生产换业务 API，权限仍由代码侧判定。
- 会话状态存在进程内存；生产换 Redis，重启不丢会话。
- trace 写本地 jsonl；生产换日志系统或消息队列。
- 教学示例未实现鉴权、限流与审计，上线前需补齐。
