"""状态机：会话状态由程序持有，刷新后可恢复。"""
NEW = "new"  # 初始状态
ASK_ID = "ask_id"  # 等待用户输入订单号
TOOL_CALL = "tool_call"  # 正在执行工具
ESCALATED = "escalated"  # 已转人工
DONE = "done"  # 本轮结束


def advance(current, event):  # 按当前状态与事件推进到下一状态
    table = {  # 状态转移表：只在这里定义合法流转
        (NEW, "need_param"): ASK_ID,  # 缺订单号 → 追问
        (DONE, "need_param"): ASK_ID,  # 新一轮订单查询 → 追问
        (ESCALATED, "need_param"): ASK_ID,  # 转人工后重新查询 → 追问
        (NEW, "knowledge"): DONE,  # 知识问答 → 结束
        (NEW, "human"): ESCALATED,  # 用户要人工 → 转人工
        (ASK_ID, "got_id"): TOOL_CALL,  # 收到订单号 → 执行工具
        (ASK_ID, "human"): ESCALATED,  # 追问中改要人工 → 转人工
        (TOOL_CALL, "forbidden"): DONE,  # 越权 → 结束
        (TOOL_CALL, "success"): DONE,  # 成功 → 结束
        (TOOL_CALL, "failed"): ESCALATED,  # 失败 → 转人工
    }  # 转移表结束
    return table.get((current, event), DONE)  # 未定义的组合统一收口到结束
