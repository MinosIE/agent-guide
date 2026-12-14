"""检索层：从 docs/ 加载文档，阈值过滤，引用带版本。"""
import os  # 拼接文档目录路径

DOCS_DIR = os.path.join(os.path.dirname(__file__), "..", "docs")  # 文档目录


def load_docs():  # 读取 docs/ 下所有 .md 文件
    docs = []  # 收集结果
    for name in sorted(os.listdir(DOCS_DIR)):  # 排序保证结果稳定
        if not name.endswith(".md"):  # 跳过非文档文件
            continue  # 进入下一个
        with open(os.path.join(DOCS_DIR, name), encoding="utf-8") as f:  # 打开文档
            lines = f.read().splitlines()  # 按行读取
        doc_id = name[:-3]  # 文件名即文档 id
        version = "unknown"  # 默认版本
        body = []  # 正文行
        for line in lines:  # 逐行解析
            if line.startswith("# version:"):  # 版本头
                version = line.split(":", 1)[1].strip()  # 取版本号
            elif line.strip() and not line.startswith("#"):  # 正文行
                body.append(line.strip())  # 收进正文
        docs.append({"id": doc_id, "text": " ".join(body), "version": version})  # 组装文档
    return docs  # 返回文档列表


def score(text, query):  # 打分桩：真实项目换成 embedding + rerank
    return sum(1 for w in query if w in text) / max(len(query), 1)  # 命中比例当分数


def retrieve(query, top_k=2, threshold=0.3):  # 检索函数：返回带阈值的候选
    ranked = [(d, score(d["text"], query)) for d in load_docs()]  # 先给每条打分
    hits = [d for d, s in ranked if s >= threshold]  # 低于阈值直接丢弃
    return hits[:top_k]  # 只保留最相关的几条
