"""统一响应契约与错误码：所有分支返回同一个 Reply 结构。"""
from dataclasses import dataclass, field  # 数据类与可变默认值


@dataclass  # 固定响应字段，调用方不因分支不同而崩
class Reply:
    answer: str  # 面向用户的答案文本
    code: str  # 程序可判定的状态码
    sources: list = field(default_factory=list)  # 引用来源，失败时为空
    trace_id: str = ""  # 串联本次请求的所有步骤


ERRORS = {  # 错误文案集中管理，改文案不改逻辑
    "empty": "问题不能为空",  # 输入校验失败
    "no_source": "资料不足，不确定，请转人工",  # 检索无命中
    "need_param": "请提供订单号",  # 订单查询缺参数
    "forbidden": "无权查看该订单",  # 越权访问
    "not_found": "未找到订单",  # 订单不存在
    "escalated": "已转人工，请稍候",  # 转人工
}
