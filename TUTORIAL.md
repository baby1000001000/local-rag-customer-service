# 本地智能客服搭建教程（从零到能用）

目标：在自己 Mac 上跑一个带资料库的智能客服。数据不出本机，不用云服务器，不用 API Key，零费用。

## 一、先理解原理（5 分钟）

RAG（检索增强生成）分两半：

- 离线：资料 → 切块 → 向量化（embedding，把文字变成数字）→ 存向量库
- 在线：客户提问 → 检索最相关的资料块 → 拼进提示词 → 大模型照着资料回答并标出处

资料里没有的问题，模型必须说“建议转人工”，这是客服场景的底线。

本项目四层：

| 层 | 用什么 | 干什么 |
|---|---|---|
| 模型 | Ollama + Qwen2.5 7B + bge-m3 | 本地大模型回答，embedding 模型向量化 |
| 资料 | docs/ 文件夹 + Chroma | 资料切块后存本地向量库 |
| 服务 | FastAPI（app/main.py） | 收问题、检索、拼提示词、返回回答 |
| 界面 | 简单网页聊天框 | 浏览器打开就能聊 |

## 二、准备环境（一次性，约 20 分钟）

### 1. 装 Ollama 并拉模型

到 https://ollama.com 下载 Mac 版安装，然后终端执行：

```bash
ollama pull qwen2.5:7b
ollama pull bge-m3
```

内存参考：16GB 用 7B；8GB 把 qwen2.5:7b 换成 qwen2.5:3b，并把 app/config.py 里的 CHAT_MODEL 改成一样的名字。

验证：`ollama list` 能看到两个模型。

### 2. 装 Python 依赖

```bash
cd local-rag-customer-service
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 三、放入你的资料

把资料整理成 .md 或 .txt 放进 docs/，一份主题一个文件，例如：

- 产品介绍.md
- 退换货政策.md
- 常见问题.md

整理原则：一句话说清一件事；数字、时限、价格写明确；过期资料删掉。资料质量决定客服上限，模型救不了烂资料。

先用自带 docs/示例资料.md 试通全流程，再换自己的。

## 四、建索引并启动

```bash
python -m scripts.ingest   # 资料切块入库，看到“共 N 个资料块已入库”
python -m app.main      # 启动服务
```

浏览器打开 http://127.0.0.1:8000，问一句“能退货吗”，能答出 7 天并标出处，就跑通了。

资料更新后重跑 `python -m scripts.ingest` 即可，不用重启模型。

## 五、自测达标

```bash
python -m scripts.eval
```

把 scripts/eval.py 里的 QUESTIONS 换成 20 个真实客户问题。达标：答对 17 题以上、编造 0 次、资料外问题老实转人工。

## 六、效果不好怎么调（RAGAS 四项）

顺序：先召回 → 再精度 → 再忠实度 → 最后相关性。一次只改一个变量（都在 app/config.py），改完重跑 scripts/eval.py 对比。

- 召回低（资料没找全）：查资料是否入库；CHUNK_SIZE 500→300；TOP_K 4→6~8；加关键词混合检索
- 精度低（无关块多）：加 rerank 重排；TOP_K 往回收；资料按分类拆文件
- 忠实度低（模型编造）：提示词已写死只按资料答；TEMPERATURE 保持 0~0.3；换更强的生成模型
- 相关性低（答偏/啰嗦）：提示词要求先直接回答；问题模糊时先反问澄清

正式评估可用 RAGAS 库测四项分数，目标 Recall、Faithfulness ≥ 0.85，Precision ≥ 0.8。

## 七、常见问题

- 连接 Ollama 失败：确认 Ollama 已启动，`ollama list` 有模型
- 回答很慢：换小模型（3B），或关掉占内存的软件
- 答非所问：多半是资料没整理好或切块问题，先查检索到的资料块对不对
- 端口被占：app/main.py 里把 8000 改成 8001

## 八、升级路线

1. 资料变多：Chroma 换 pgvector（PostgreSQL），或加 rerank
2. 接真实渠道：把 /ask 接口接到网站客服、微信等渠道
3. Java 版：同一流水线换 Spring AI + pgvector，适合接现有 Spring Boot 系统
4. 上云：把 Ollama 换成云端模型 API，app/config.py 改地址即可
