"""RAG 核心：向量化、切块、检索、生成。ingest.py 和 app.py 共用。"""
import requests
import chromadb

from app.config import (OLLAMA_URL, CHAT_MODEL, EMBED_MODEL, CHUNK_SIZE,
                    CHUNK_OVERLAP, TOP_K, TEMPERATURE, DB_DIR)


def embed(text: str) -> list[float]:
    """把一段文字变成向量（数字列表），意思相近的文字向量也相近。"""
    r = requests.post(f"{OLLAMA_URL}/api/embeddings",
                      json={"model": EMBED_MODEL, "prompt": text}, timeout=60)
    r.raise_for_status()
    return r.json()["embedding"]


def chunk(text: str, size: int = CHUNK_SIZE,
          overlap: int = CHUNK_OVERLAP) -> list[str]:
    """把长文切成小块，相邻块重叠一部分，防止关键句被切断。"""
    pieces, start = [], 0
    while start < len(text):
        pieces.append(text[start:start + size])
        start += size - overlap
    return [p.strip() for p in pieces if p.strip()]


def get_collection():
    return chromadb.PersistentClient(path=DB_DIR).get_collection("kb")


def retrieve(question: str, top_k: int = TOP_K) -> tuple[list[str], list[str]]:
    """检索最相关的资料块，返回 (资料块列表, 出处文件名列表)。"""
    hits = get_collection().query(
        query_embeddings=[embed(question)], n_results=top_k)
    docs = hits["documents"][0]
    sources = sorted({m["source"] for m in hits["metadatas"][0]})
    return docs, sources


def answer(question: str) -> dict:
    """完整问答：检索 → 拼提示词 → 本地大模型生成。"""
    docs, sources = retrieve(question)
    context = "\n\n---\n\n".join(docs)
    prompt = f"""你是客服助手。只能根据下面资料回答，不要编造。
资料里没有答案时，明确回复：这个问题资料里没有，建议转人工客服。
先一句话直接回答问题，再补充细节，简短友好。
最后单独一行写出处文件名。

资料：
{context}

客户问题：{question}"""
    r = requests.post(f"{OLLAMA_URL}/api/chat", json={
        "model": CHAT_MODEL, "stream": False,
        "options": {"temperature": TEMPERATURE},
        "messages": [{"role": "user", "content": prompt}],
    }, timeout=300)
    r.raise_for_status()
    return {"answer": r.json()["message"]["content"],
            "sources": sources, "contexts": docs}
