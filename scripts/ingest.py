"""
资料入库：把 docs/ 里的资料切块、向量化，存进本地向量库 Chroma。

运行：python -m scripts.ingest
什么时候跑：第一次搭建、资料更新、换了向量模型或切块参数之后。
注意：每次运行都会清空旧索引重建，保证库里和 docs/ 完全一致，不留过期资料。
"""
import os
import chromadb

from app.config import DOCS_DIR, DB_DIR
from app.rag import embed, chunk


def main() -> None:
    # 打开向量库（数据落在项目根目录 chroma_db/）
    client = chromadb.PersistentClient(path=DB_DIR)
    # 先删旧集合再重建：简单粗暴但可靠，资料量小（几千块以内）完全够用；
    # 资料量大了再改增量更新（只处理变化的文件）。
    try:
        client.delete_collection("knowledge_base")
    except Exception:
        pass   # 第一次运行没有旧集合，报错忽略即可
    col = client.create_collection("knowledge_base")   # kb = knowledge base，知识库

    total = 0
    for name in sorted(os.listdir(DOCS_DIR)):
        # 只处理 .md 和 .txt；PDF/Word 要先转成文本（进阶可用 RAGFlow 解析）
        if not name.lower().endswith((".md", ".txt")):
            continue
        with open(os.path.join(DOCS_DIR, name), encoding="utf-8") as f:
            text = f.read()
        # 切块 → 逐块向量化 → 入库；metadatas 记出处文件名，回答时标依据
        for i, piece in enumerate(chunk(text)):
            col.add(ids=[f"{name}-{i}"], documents=[piece],
                    embeddings=[embed(piece)], metadatas=[{"source": name}])
            total += 1
    print(f"完成：共 {total} 个资料块已入库。下一步运行 python -m app.main")


if __name__ == "__main__":
    main()
