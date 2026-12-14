"""工具层：权限在代码侧校验；只读工具预留有限重试封装。"""
ORDERS = {  # 模拟订单库，真实项目换成业务 API
    "A100": {"status": "refunded", "owner": "u1"},  # 用户 u1 的已退款订单
    "B200": {"status": "shipped", "owner": "u2"},  # 用户 u2 的已发货订单
}  # 订单库结束


def check_permission(user, order):  # 权限判断只在代码里做
    return user == order["owner"]  # 简化为归属比对，不交给模型决定


def get_order(order_id):  # 查询订单，不存在返回 None
    return ORDERS.get(order_id)  # 不抛异常，由上层决定状态码


def call_with_retry(fn, max_retry=3, **kwargs):  # 只读工具的重试封装
    for i in range(max_retry):  # 最多重试 max_retry 次，防止无限循环
        try:  # 捕获异常，不让一次失败拖垮整轮
            return fn(**kwargs)  # 调用工具函数
        except TimeoutError:  # 只对超时重试，写操作不能盲目重来
            if i == max_retry - 1:  # 最后一次仍失败
                raise  # 向上抛出，由上层转人工
