"""HTTP 入口：Python 标准库实现，零第三方依赖，三端共用 dispatch。"""
import json  # 解析请求与返回响应
import os  # 拼接路径
import sys  # 调整模块搜索路径
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer  # 标准库 HTTP 服务
from urllib.parse import urlparse, parse_qs  # 解析路径与查询串

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 项目根目录
sys.path.insert(0, ROOT)  # 支持直接运行本文件，无需设置 PYTHONPATH

from app import config, retrieval, service, state  # 配置、检索、总入口、状态机
from app.tracing import Tracer  # 追踪器

cfg = config.load_config(os.path.join(ROOT, "config", "config.json"))  # 启动时加载配置
WEB_DIR = os.path.join(ROOT, "web")  # 页面目录
DOCS_DIR = os.path.join(ROOT, "docs")  # 文档目录
TRACE_SINK = os.path.join(ROOT, cfg["tracing"]["sink"])  # trace 落盘绝对路径
SESSIONS = {}  # 会话状态表：真实项目换成 Redis


def handle_chat(body):  # 对话接口：走完整流程
    sid = body.get("session_id", "anonymous")  # 会话 id
    session = SESSIONS.setdefault(sid, {"id": sid, "step": "new"})  # 取或建会话
    tracer = Tracer(TRACE_SINK)  # 每次请求一个追踪器
    reply = service.dispatch(  # 总入口
        body.get("question", ""), body.get("user", "u1"), session, cfg, tracer  # 参数
    )  # dispatch 结束
    return {  # 统一返回结构
        "answer": reply.answer,  # 答案
        "code": reply.code,  # 状态码
        "sources": reply.sources,  # 来源
        "trace_id": reply.trace_id,  # 追踪 id
        "step": session["step"],  # 当前状态
    }  # 返回完成


class Handler(BaseHTTPRequestHandler):  # 请求处理器
    def _json(self, data, status=200):  # 返回 JSON 响应
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")  # 序列化
        self.send_response(status)  # 状态码
        self.send_header("Content-Type", "application/json; charset=utf-8")  # 类型
        self.send_header("Content-Length", str(len(payload)))  # 长度
        self.end_headers()  # 头结束
        self.wfile.write(payload)  # 写响应体

    def do_POST(self):  # 处理 POST 请求
        path = urlparse(self.path).path  # 取路径
        length = int(self.headers.get("Content-Length", 0))  # 请求体长度
        body = json.loads(self.rfile.read(length)) if length else {}  # 解析请求体
        if path == "/chat":  # 对话接口
            self._json(handle_chat(body))  # 返回结果
        elif path == "/escalate":  # 坐席人工接管
            sid = body.get("session_id", "anonymous")  # 会话 id
            session = SESSIONS.setdefault(sid, {"id": sid, "step": "new"})  # 取或建会话
            session["step"] = state.ESCALATED  # 推进到人工接管
            tracer = Tracer(TRACE_SINK)  # 追踪器
            tracer.span("escalate", session_id=sid, code="E_ESCALATED", by="agent")  # 记录接管
            self._json({"ok": True, "step": session["step"]})  # 返回结果
        else:  # 未知接口
            self._json({"error": "not found"}, 404)  # 404

    def do_GET(self):  # 处理 GET 请求
        parsed = urlparse(self.path)  # 解析 URL
        if parsed.path == "/docs":  # 管理端：列出文档与下线状态
            offline = [f[:-4] for f in os.listdir(DOCS_DIR) if f.endswith(".off")]  # 下线文档 id
            self._json({"docs": retrieval.load_docs(), "offline": offline})  # 返回列表
            return  # 结束
        if parsed.path == "/traces":  # 查追踪
            sid = parse_qs(parsed.query).get("session_id", [""])[0]  # 会话 id
            self._json(Tracer.load(sid, TRACE_SINK))  # 返回 span
            return  # 结束
        name = "index.html" if parsed.path == "/" else parsed.path.lstrip("/")  # 默认首页
        file = os.path.join(WEB_DIR, name)  # 文件路径
        if not os.path.isfile(file):  # 文件不存在
            self._json({"error": "not found"}, 404)  # 404
            return  # 结束
        with open(file, "rb") as f:  # 读取文件
            data = f.read()  # 内容
        ctype = "text/html; charset=utf-8" if name.endswith(".html") else "text/plain; charset=utf-8"  # 类型
        self.send_response(200)  # 状态
        self.send_header("Content-Type", ctype)  # 类型头
        self.send_header("Content-Length", str(len(data)))  # 长度
        self.end_headers()  # 头结束
        self.wfile.write(data)  # 写响应

    def do_PUT(self):  # 处理 PUT：发布或下线文档
        if urlparse(self.path).path != "/docs":  # 不是文档接口
            self._json({"error": "not found"}, 404)  # 404
            return  # 结束
        length = int(self.headers.get("Content-Length", 0))  # 请求体长度
        body = json.loads(self.rfile.read(length) or b"{}")  # 解析请求体
        doc_id = body.get("id", "")  # 文档 id
        version = body.get("version", "")  # 版本
        text = body.get("text", "")  # 正文
        online = body.get("online", True)  # 是否发布
        fpath = os.path.join(DOCS_DIR, doc_id + ".md")  # 文档路径
        off_path = fpath + ".off"  # 下线标记
        if online:  # 发布
            with open(fpath, "w", encoding="utf-8") as f:  # 写入
                f.write("# version: " + version + "\n\n" + text + "\n")  # 版本头与正文
            if os.path.exists(off_path):  # 有下线标记
                os.remove(off_path)  # 删除标记
        elif os.path.exists(fpath):  # 下线
            os.rename(fpath, off_path)  # 改名，检索不再命中
        self._json({"id": doc_id, "version": version, "online": online})  # 返回结果


def main():  # 启动入口
    server = ThreadingHTTPServer(("0.0.0.0", 8000), Handler)  # 创建服务器
    print("客服知识助手已启动：http://localhost:8000")  # 提示
    print("用户端 / 坐席端 / 管理端入口见页面顶部导航")  # 提示
    server.serve_forever()  # 阻塞运行


if __name__ == "__main__":  # 直接运行时
    main()  # 启动
