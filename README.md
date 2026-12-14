# 本地智能客服（RAG 小项目）

在自己 Mac 上跑的最小智能客服：资料库问答，数据不出本机，不用云服务器，不用 API Key。

## 项目结构

```
local-rag-customer-service/
├── app/                  # 核心代码
│   ├── config.py         #   集中配置：模型、切块、检索参数
│   ├── rag.py            #   RAG 核心：向量化、切块、检索、生成
│   └── main.py           #   FastAPI 服务 + 网页聊天框
├── scripts/              # 工具脚本
│   ├── ingest.py         #   资料入库（切块 → 向量库）
│   └── eval.py           #   自测题库，达标检查
├── docs/                 # 资料库（放你的 .md/.txt 资料）
│   └── 示例资料.md
├── tests/                # 自测
│   └── test_chunk.py
├── TUTORIAL.md           # 详细搭建教程
├── README.md             # 本文件
└── requirements.txt      # Python 依赖
```

## 架构

```
资料（docs/ 里的 .md/.txt）
  → 切块 → 向量化（Ollama embedding 模型）
  → 向量库（Chroma，存本地文件夹 chroma_db/）
用户提问
  → 检索最相关的 4 块资料
  → 拼进提示词 → 本地大模型（Ollama）生成回答 + 出处
  → 资料里没有 → 明确说不知道，建议转人工
```

## 准备（Mac 上一次性）

1. 安装 Ollama（https://ollama.com），然后拉两个模型：
   ```bash
   ollama pull qwen2.5:7b
   ollama pull bge-m3
   ```
   内存 16GB 以下把 qwen2.5:7b 换成 qwen2.5:3b。
2. 安装 Python 依赖：
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

## 使用

1. 把你的资料放进 `docs/`（先用自带示例试通，再换成自己的）。
2. 建索引（资料变了就重跑）：
   ```bash
   python -m scripts.ingest
   ```
3. 启动客服：
   ```bash
   python -m app.main
   ```
   浏览器打开 http://127.0.0.1:8000 就能聊天。

## 达标自测

准备 20 个真实客户问题，逐个问，记录三件事：
- 答案对不对（对照资料原文）
- 出处引得对不对
- 资料里没有的问题，有没有老实说不知道（而不是编）

20 题里答对 17 题以上、编造 0 次，这个小客服就可以先内部试用了。

## RAGAS 四项调优清单

调优顺序：先召回 → 再精度 → 再忠实度 → 最后相关性。一次只改一个变量，改完用同一套题重测。

- Context Recall（召回）低：资料没找全。查资料是否入库、解析是否丢内容；切块改小（500→300 字）或加大重叠；检索块数 top-k 从 4 加到 6~8；加关键词混合检索；换更好的 embedding（如 bge-m3）。
- Context Precision（精度）低：找来了但排得乱、无关块多。加 rerank 重排模型；top-k 适当调小；切块别太大；给资料加标题/分类等元数据先过滤。
- Faithfulness（忠实度）低：模型在编。提示词写死“只能按资料答、没有就转人工、标出处”；温度 temperature 调到 0~0.3；换更强的生成模型；答案要求逐句带引用。
- Answer Relevancy（相关性）低：答偏或太啰嗦。提示词要求先直接回答问题再补充；限制回答长度；问题太模糊时先反问澄清；检查检索到的资料是不是跑题。

达标参考：Recall、Faithfulness ≥ 0.85，Precision ≥ 0.8，再看延迟和成本。用 50~100 道真实问题加标准答案测，不要只看感觉。

## 以后升级方向

- 资料多起来：Chroma 换 pgvector（PostgreSQL），或加 rerank 重排
- 要接微信/网页客服：把 app/main.py 的接口接到对应渠道
- 想用 Java：同一套思路换 Spring AI + pgvector，流水线不变
