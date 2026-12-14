"""从 JSON 与环境变量加载配置，阈值、预算不写死。"""
import json  # 标准库解析配置
import os  # 读取环境变量


def load_config(path="config/config.json"):  # 加载配置，返回字典
    with open(path, encoding="utf-8") as f:  # 以 UTF-8 打开配置文件
        cfg = json.load(f)  # 解析成字典
    cfg["agent"]["max_retry"] = int(  # 重试次数可用环境变量覆盖
        os.getenv("MAX_RETRY", cfg["agent"]["max_retry"])  # 默认取 JSON 里的值
    )  # 转成整数
    cfg["tracing"]["sink"] = os.getenv(  # trace 路径可用环境变量覆盖
        "TRACE_SINK", cfg["tracing"]["sink"]  # 默认取 JSON 里的值
    )  # 覆盖完成
    return cfg  # 返回最终配置
