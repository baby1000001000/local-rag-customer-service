"""把 docs/ 里的资料切块、向量化，存进本地向量库 Chroma。资料变了就重跑。"""
import os
import chromadb

from app.config import DOCS_DIR, DB_DIR
from app.rag import embed, chunk


def main() -> None:
    client = chromadb.PersistentClient(path=DB_DIR)
    try:
        client.delete_collection("kb")
    except Exception:
        pass
    col = client.create_collection("kb")

    total = 0
    for name in sorted(os.listdir(DOCS_DIR)):
        if not name.lower().endswith((".md", ".txt")):
            continue
        with open(os.path.join(DOCS_DIR, name), encoding="utf-8") as f:
            text = f.read()
        for i, piece in enumerate(chunk(text)):
            col.add(ids=[f"{name}-{i}"], documents=[piece],
                    embeddings=[embed(piece)], metadatas=[{"source": name}])
            total += 1
    print(f"完成：共 {total} 个资料块已入库。下一步运行 python -m app.main")


if __name__ == "__main__":
    main()
