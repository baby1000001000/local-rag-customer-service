"""集中配置：换模型、调参数只改这里。"""
import os

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
CHAT_MODEL = os.getenv("CHAT_MODEL", "qwen2.5:7b")      # 内存小改 qwen2.5:3b
EMBED_MODEL = os.getenv("EMBED_MODEL", "bge-m3")
CHUNK_SIZE = 500        # 切块字数，召回差可试 300
CHUNK_OVERLAP = 80      # 相邻块重叠字数，防止一句话被切断
TOP_K = 4               # 检索块数，召回差加到 6~8，精度差往回收
TEMPERATURE = 0.2       # 客服要稳，0~0.3
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(BASE_DIR, "docs")
DB_DIR = os.path.join(BASE_DIR, "chroma_db")
