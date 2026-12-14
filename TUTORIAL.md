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

### Chroma 什么时候升级：五条标准依据

不要凭感觉换库，出现下面任意一条再考虑升级：

1. 规模：资料块超过约 10 万块，或全量重建索引（ingest）慢到影响使用。10 万块以内 Chroma 完全够用。
2. 并发：多个进程/多台机器同时读写。Chroma 嵌入式模式多进程写容易出问题；单机单客服没事，对外提供服务、多人同时用就要换。
3. 检索能力：需要混合检索（向量+关键词）、复杂元数据过滤（如按租户/产品线/权限过滤）、量化省内存。Chroma 这方面弱。
4. 可靠性：需要备份恢复、高可用、权限控制、审计。Chroma 本地文件夹没有这些，企业生产环境不达标。
5. 延迟：实测检索延迟明显拖慢回答（先测再说，本地小库检索通常几十毫秒，慢多半是模型生成）。

升级去向：已有 PostgreSQL 选 pgvector（少维护一个系统，百万级够用）；
独立生产服务、复杂过滤选 Qdrant；千万级以上、要分布式选 Milvus。
迁移不难：向量可复用，换的是存取层，embedding 模型保持不变即可。

### Intel Mac（如 2018 款 15 寸 i7、16GB 内存、4GB 显存）注意事项

能跑，局限在速度不在容量：Ollama 在 Intel Mac 上基本靠 CPU 推理，
4GB 独显帮不上大忙。7B 模型约 3~8 token/秒，一条客服回答可能等 20~60 秒；
建议改用 qwen2.5:3b（app/config.py 改 CHAT_MODEL），速度约翻倍，客服问答够用。
embedding（bge-m3）和 Chroma 不受影响，照常跑。
其他建议：TOP_K 保持 3~4 别加大；回答限长；插电使用、注意散热；
不要同时开 Docker 等重型软件抢内存；只适合单人学习测试，不适合多人并发对外服务。

### Windows + RTX 4070 + 64GB 内存部署（推荐主力机）

这台机器跑本地客服很宽裕：4070 有 12GB 显存，7B 模型全进显存，
生成速度约 40~80 token/秒，接近云端体感；14B 也能跑；64GB 内存随便开。
步骤和 Mac 一样：装 Ollama for Windows、装 Python、pip install、
python -m scripts.ingest、python -m app.main。模型建议 qwen2.5:7b 起步，
想效果更好试 qwen2.5:14b（config.py 改 CHAT_MODEL，先 ollama pull）。

不用时一键暂停、释放显存：
- 启动：.\start.ps1（自动拉起 Ollama，首次自动建索引）
- 暂停：.\stop.ps1（停客服 + 停 Ollama，显存内存全释放）
暂停后资料库还在，下次启动不用重建索引。
注意：Ollama 默认只监听本机，不要把 11434 和 8000 端口暴露到公网。

