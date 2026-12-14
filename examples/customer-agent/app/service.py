"""总入口：串起校验 → 分流 → 检索或工具 → 响应组装 → trace 落盘。"""
from app import retrieval, state, tools  # 各层模块
from app.contract import ERRORS, Reply  # 契约


def validate(question):  # 输入校验：脏数据在入口拦住
    return bool(question and question.strip())  # 只接受非空字符串


def route(question):  # 意图分流：规则桩，生产换成分类器
    if "人工" in question or "取消" in question:  # 用户主动要求人工或取消
        return "human"  # 转人工意图
    if "订单" in question or "查" in question:  # 订单关键词
        return "order"  # 订单意图
    return "knowledge"  # 其余按知识问答


def dispatch(question, user, session, cfg, tracer):  # 总入口：走完整流程
    sid = session.get("id", "")  # 会话 id，串联 span
    ok = validate(question)  # 先算一次校验结果
    tracer.span("validate", session_id=sid, ok=ok)  # ① 记录输入校验
    if not ok:  # 校验失败
        session["step"] = state.advance(session["step"], "failed")  # 收口到结束
        return Reply(ERRORS["empty"], "E_EMPTY", [], tracer.trace_id)  # 结构化错误

    intent = route(question)  # ② 意图分流
    tracer.span("route", session_id=sid, intent=intent)  # 记录分流结果

    if intent == "human":  # 转人工分支：设计文档里的 ESCALATED
        session["step"] = state.advance(session["step"], "human")  # 推进到人工接管
        tracer.span("respond", session_id=sid, code="E_ESCALATED")  # ④ 记录结果
        return Reply(ERRORS["escalated"], "E_ESCALATED", [], tracer.trace_id)  # 明确告知

    if intent == "order" or session.get("step") == state.ASK_ID:  # 订单意图或已在追问单号
        if session.get("step") != state.ASK_ID:  # 还没有追问过单号
            session["step"] = state.advance(session["step"], "need_param")  # 推进到追问
            tracer.span("tool", session_id=sid, code="E_NEED_PARAM")  # ③ 记录缺参数
            return Reply(ERRORS["need_param"], "E_NEED_PARAM", [], tracer.trace_id)  # 追问单号
        order_id = question.strip()  # 用户输入即订单号
        order = tools.get_order(order_id)  # ③ 执行：查订单
        session["step"] = state.advance(session["step"], "got_id")  # 推进到工具调用
        if not order:  # 查不到
            session["step"] = state.advance(session["step"], "failed")  # 转人工
            tracer.span("tool", session_id=sid, code="E_NOT_FOUND")  # 记录失败
            return Reply(ERRORS["not_found"], "E_NOT_FOUND", [], tracer.trace_id)  # 明确失败
        if not tools.check_permission(user, order):  # 越权
            session["step"] = state.advance(session["step"], "forbidden")  # 结束
            tracer.span("tool", session_id=sid, code="E_FORBIDDEN")  # 记录越权
            return Reply(ERRORS["forbidden"], "E_FORBIDDEN", [], tracer.trace_id)  # 安全优先
        session["step"] = state.advance(session["step"], "success")  # 成功结束
        tracer.span("tool", session_id=sid, code="OK")  # ③ 记录成功
        return Reply(order["status"], "OK", [order_id], tracer.trace_id)  # ③ 响应组装

    hits = retrieval.retrieve(  # ③ 执行：检索知识
        question, cfg["retrieval"]["top_k"], cfg["retrieval"]["threshold"]  # 用配置参数
    )  # 检索完成
    if not hits:  # 无资料
        session["step"] = state.advance(session["step"], "failed")  # 转人工
        tracer.span("retrieve", session_id=sid, code="E_NO_SOURCE")  # 记录拒答
        return Reply(ERRORS["no_source"], "E_NO_SOURCE", [], tracer.trace_id)  # 不硬答
    answer = "；".join(d["text"] for d in hits)  # ③ 响应组装：拼接答案
    sources = [d["id"] + "@" + d["version"] for d in hits]  # 引用带版本
    session["step"] = state.advance(session["step"], "knowledge")  # 结束
    tracer.span("retrieve", session_id=sid, code="OK", count=len(hits))  # ④ 记录命中数
    return Reply(answer, "OK", sources, tracer.trace_id)  # 统一返回
