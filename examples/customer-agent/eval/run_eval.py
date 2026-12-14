"""发布准入：回归集全过才放行。"""
import json  # 读取回归集
import os  # 拼接路径
import sys  # 控制退出码

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 项目根目录
sys.path.insert(0, ROOT)  # 让脚本能导入 app 包

from app import config, service  # noqa: E402  配置与总入口
from app.tracing import Tracer  # noqa: E402  追踪器

CFG = config.load_config(os.path.join(ROOT, "config", "config.json"))  # 加载配置
SINK = os.path.join(ROOT, "eval-traces.jsonl")  # 评测 trace 文件


def main():  # 评测入口
    with open(os.path.join(ROOT, "eval", "cases.json"), encoding="utf-8") as f:  # 打开回归集
        cases = json.load(f)  # 解析成列表
    failed = []  # 收集失败样本
    for case in cases:  # 逐条执行
        session = {"id": "eval", "step": "new"}  # 每条独立会话
        tracer = Tracer(SINK)  # 追踪器
        reply = service.dispatch(case["q"], "u1", session, CFG, tracer)  # 调用被测实现
        ok = reply.code == case["code"] and case["kw"] in reply.answer  # 程序判定
        print(case["q"] or "<empty>", "PASS" if ok else "FAIL", reply.code)  # 打印结果
        if not ok:  # 失败
            failed.append(case["q"])  # 留作下一轮修复目标
    if os.path.exists(SINK):  # 清理 trace
        os.remove(SINK)  # 删除
    print("发布准入：", "通过" if not failed else "失败 " + str(failed))  # 结论
    return 0 if not failed else 1  # 退出码供 CI 判定


if __name__ == "__main__":  # 直接运行时
    sys.exit(main())  # 执行评测
