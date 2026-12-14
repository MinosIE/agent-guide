"""核心链路测试：契约、检索、权限、状态机、多轮。"""
import os  # 拼接路径
import sys  # 调整模块搜索路径

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 项目根目录
sys.path.insert(0, ROOT)  # 让测试能导入 app 包

from app import config, service  # noqa: E402  配置与总入口
from app.tracing import Tracer  # noqa: E402  追踪器

CFG = config.load_config(os.path.join(ROOT, "config", "config.json"))  # 加载配置
SINK = os.path.join(ROOT, "test-traces.jsonl")  # 测试用 trace 文件


def make_session():  # 构造干净会话
    return {"id": "test", "step": "new"}  # 初始状态


def run(q, user="u1", session=None):  # 调用总入口的辅助函数
    session = session or make_session()  # 没传就新建会话
    tracer = Tracer(SINK)  # 追踪器
    return service.dispatch(q, user, session, CFG, tracer), session  # 返回回复与会话


def teardown_module():  # 测试结束清理 trace
    if os.path.exists(SINK):  # 文件存在
        os.remove(SINK)  # 删除


def test_contract():  # 成功响应带来源与 trace_id
    r, _ = run("退款政策")  # 走知识路径
    assert r.code == "OK" and r.sources and r.trace_id  # 三个字段齐全


def test_empty():  # 空输入走校验失败
    r, _ = run("")  # 空字符串
    assert r.code == "E_EMPTY"  # 结构化错误


def test_no_source():  # 无资料时拒答
    r, _ = run("星座运势")  # 无关问题
    assert r.code == "E_NO_SOURCE"  # 不硬答


def test_multiturn_order():  # 多轮订单查询
    session = make_session()  # 一个会话
    r1, _ = run("查订单", session=session)  # 第一轮追问
    r2, _ = run("A100", session=session)  # 第二轮给单号
    assert r1.code == "E_NEED_PARAM"  # 缺参数
    assert r2.code == "OK" and "refunded" in r2.answer  # 查到订单


def test_forbidden():  # 越权访问被拦截
    session = make_session()  # 一个会话
    run("查订单", session=session)  # 先进入追问
    r, _ = run("B200", user="u1", session=session)  # u1 查 u2 的订单
    assert r.code == "E_FORBIDDEN"  # 安全优先


def test_escalated():  # 转人工分支
    r, _ = run("转人工")  # 主动要求人工
    assert r.code == "E_ESCALATED"  # 明确状态码
