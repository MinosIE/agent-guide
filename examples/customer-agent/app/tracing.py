"""保障层：trace 落盘与按会话回放。"""
import json  # 序列化 span
import os  # 判断文件是否存在
import time  # 记录时间戳
import uuid  # 生成 trace_id


class Tracer:  # 全链路追踪器
    def __init__(self, sink="traces.jsonl"):  # 默认写本地文件
        self.sink = sink  # 落盘路径
        self.trace_id = uuid.uuid4().hex[:8]  # 每次请求一个 trace_id
        self.spans = []  # 内存副本，供请求内回传

    def span(self, step, **kw):  # 记录一个步骤
        row = {  # 组装 span
            "ts": round(time.time(), 3),  # 时间戳
            "trace_id": self.trace_id,  # 串联同一请求
            "step": step,  # 步骤名
        }  # 基础字段结束
        row.update(kw)  # 合并调用方传入的字段
        self.spans.append(row)  # 放进内存副本
        with open(self.sink, "a", encoding="utf-8") as f:  # 追加写入
            f.write(json.dumps(row, ensure_ascii=False) + "\n")  # 一行一个 span

    @staticmethod  # 不依赖实例
    def load(session_id="", sink="traces.jsonl"):  # 按会话回放
        if not os.path.exists(sink):  # 文件还不存在
            return []  # 返回空列表
        rows = []  # 收集结果
        with open(sink, encoding="utf-8") as f:  # 打开文件
            for line in f:  # 逐行读取
                try:  # 跳过坏行
                    row = json.loads(line)  # 反序列化
                except ValueError:  # 非法 JSON
                    continue  # 忽略
                if not session_id or row.get("session_id") == session_id:  # 按会话过滤
                    rows.append(row)  # 收进结果
        return rows  # 返回 span 列表
