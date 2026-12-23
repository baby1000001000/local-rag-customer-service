"""
RAG 核心：向量化、切块、检索、生成。ingest 和客服服务共用这里的函数。

拜读顺序建议（这就是一条完整 RAG 流水线）：
1. embed()    把文字变成向量 —— 入库和提问都要用
2. chunk()    把长资料切成小块 —— 只在入库时用
3. retrieve() 按问题检索最相关的资料块 —— 提问时用
4. answer()   检索 + 拼提示词 + 模型生成 —— 提问时用，客服的主入口
"""
import requests
import chromadb

from app.config import (OLLAMA_URL, CHAT_MODEL, EMBED_MODEL, CHUNK_SIZE,
                        CHUNK_OVERLAP, TOP_K, TEMPERATURE, DB_DIR)


def embed(text: str) -> list[float]:
    """
    把一段文字变成向量（一串数字，例如 1024 个小数）。

    原理：意思相近的文字，向量在空间里也靠得近。
    “能退货吗”和“退换货政策”字面不同，但向量接近，所以能被检索到。
    这就是 RAG 比关键词搜索强的地方。

    调用的是 Ollama 的 /api/embeddings 接口，模型在 config.EMBED_MODEL。
    """
    r = requests.post(f"{OLLAMA_URL}/api/embeddings",
                      json={"model": EMBED_MODEL, "prompt": text}, timeout=60)
    r.raise_for_status()          # 接口报错就抛异常，不让错误悄悄溜过去
    return r.json()["embedding"]


def chunk(text: str, size: int = CHUNK_SIZE,
          overlap: int = CHUNK_OVERLAP) -> list[str]:
    """
    把长文切成小块，相邻块重叠一部分。

    例：size=500、overlap=80 时，
    第 1 块取第 0~500 字，第 2 块取第 420~920 字……
    重叠是为了防止关键句被切在边界上、两边都不完整。

    调优：块大小和重叠在 config.py 改；这里的切法是最朴素的按字数切，
    进阶可按段落/标题切（LangChain 的文本切分器就是干这个的）。
    """
    pieces, start = [], 0
    while start < len(text):
        pieces.append(text[start:start + size])
        start += size - overlap   # 下一块起点往回退 overlap 字，形成重叠
    # 去掉纯空白块，避免空块进向量库占位置
    return [p.strip() for p in pieces if p.strip()]


def get_collection():
    """
    打开本地向量库 Chroma，返回名为 knowledge_base 的集合（相当于一张表）。

    数据存在项目根目录 chroma_db/ 文件夹里，重启不丢。
    前提：先跑过 python -m scripts.ingest 建好索引，否则这里会报错。
    """
    return chromadb.PersistentClient(path=DB_DIR).get_collection("knowledge_base")


def retrieve(question: str, top_k: int = TOP_K) -> tuple[list[str], list[str]]:
    """
    检索：把问题向量化，在向量库里找最相近的 top_k 块资料。

    返回 (资料块列表, 出处文件名列表)。
    出处很重要：客服回答要能标明依据，出了问题能追溯到哪份资料。

    调优：top_k 在 config.py 改。召回差加大，精度差减小或加 rerank。
    排查问题时先看这里返回的资料块对不对——检索错了，模型再强也白搭。
    """
    hits = get_collection().query(
        query_embeddings=[embed(question)], n_results=top_k)
    docs = hits["documents"][0]                       # 资料块原文
    sources = sorted({m["source"] for m in hits["metadatas"][0]})  # 出处去重
    return docs, sources


def answer(question: str) -> dict:
    """
    完整问答：检索资料 → 拼提示词 → 本地大模型生成回答。

    这是客服的主入口。提示词里写死了客服的三条底线：
    1. 只能根据资料回答，不许编造（保忠实度 Faithfulness）
    2. 资料没有就说转人工（宁可不答，不可乱答）
    3. 先直接回答再补充、标出处（保相关性 Answer Relevancy）

    返回字典：answer 回答文本 / sources 出处 / contexts 检索到的资料块。
    contexts 留着是给评估用的：RAGAS 四项指标要拿它和回答对照打分。
    """
    docs, sources = retrieve(question)
    context = "\n\n---\n\n".join(docs)   # 多块资料用分隔线拼起来给模型看
    prompt = f"""你是客服助手。只能根据下面资料回答，不要编造。
资料里没有答案时，明确回复：这个问题资料里没有，建议转人工客服。
先一句话直接回答问题，再补充细节，简短友好。
最后单独一行写出处文件名。

资料：
{context}

客户问题：{question}"""
    # 调用 Ollama 的聊天接口；stream=False 表示等模型说完再一次返回，
    # 客服场景简单够用；要打字机效果可改流式输出（进阶）。
    r = requests.post(f"{OLLAMA_URL}/api/chat", json={
        "model": CHAT_MODEL, "stream": False,
        "options": {"temperature": TEMPERATURE},   # 温度在 config.py 调
        "messages": [{"role": "user", "content": prompt}],
    }, timeout=300)   # 本地模型生成慢，超时给足 5 分钟
    r.raise_for_status()
    return {"answer": r.json()["message"]["content"],
            "sources": sources, "contexts": docs}
