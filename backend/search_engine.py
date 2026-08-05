import math
import jieba
from typing import List
from models.document import Document

STOP_WORDS = set("的 了 在 是 我 有 和 就 不 人 都 一 一个 上 也 很 到 说 要 去 你 会 着 没有 看 好 自己 这个 我们 他们 它 它们 吧 吗 呢 啊 哦 嗯 还 又 能 可以 把 被 让 从 对 与 但 而 或 所以 因为 虽然 如果 之 等 些 这个 那个 什么 哪 怎么 怎样 怎样 这样 那样 太 非常 比较 可能 应该 已经 曾 正在 将 要 必须 一定 一起".split())

def tokenize(text: str) -> List[str]:
    if not text:
        return []
    words = jieba.lcut(text)
    return [w.strip() for w in words if len(w.strip()) > 1 and w.strip() not in STOP_WORDS]


def search_documents(query: str, documents: List[Document], top_k: int = 10) -> List[Document]:
    if not documents or not query.strip():
        return documents[:top_k]

    query_tokens = tokenize(query.lower())
    if not query_tokens:
        return documents[:top_k]

    doc_texts = []
    for d in documents:
        text = f"{d.title or ''} {d.content_text or ''}"
        doc_texts.append(tokenize(text.lower()))

    doc_freq = {}
    for tokens in doc_texts:
        for token in set(tokens):
            doc_freq[token] = doc_freq.get(token, 0) + 1

    total = len(documents)
    avg_len = sum(len(t) for t in doc_texts) / max(total, 1)
    k1, b = 1.5, 0.75

    def bm25(doc_tokens):
        doc_len = len(doc_tokens)
        score = 0.0
        for token in set(query_tokens):
            tf = doc_tokens.count(token)
            df = doc_freq.get(token, 0)
            if df == 0:
                continue
            idf = math.log((total - df + 0.5) / (df + 0.5) + 1.0)
            score += idf * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * doc_len / avg_len))
        return score

    scored = []
    for i, t in enumerate(doc_texts):
        s = bm25(t)
        if s > 0:
            scored.append((s, i))
    scored.sort(key=lambda x: x[0], reverse=True)

    result = [documents[i] for _, i in scored[:top_k]]
    if not result:
        return documents[:top_k]
    return result
