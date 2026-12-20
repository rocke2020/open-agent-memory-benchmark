# Open Agent Memory Benchmark

[English](README.md) | 简体中文 | [日本語](README_JA.md)

## 概览

Open Agent Memory Benchmark（OAMB）是 Open Agent Memory（OAM）的独立评测仓库，提供公开的 LME-500 和 BEAM-10M 评测流程。仓库涵盖数据集准备、执行和报告。OAMB 发布了 [ViDoRe V3 Finance English](eval_results/vidore-v3-finance-en-20261129/report.md) 的文档检索结果。

## OAM 评测结果

![LongMemEval S、BEAM-10M 和 LegalBench-RAG mini 的得分与上下文大小，中文 Chat Memory Benchmark 1.0 的整题通过率和检索耗时，以及 ViDoRe V3 Finance English 的 PDF 检索指标](docs/assets/memory-performance.svg)

**DeepSeek Flash** 负责在 LongMemEval S 和 BEAM-10M 构建索引时提取记忆事实。**MiniMax M3.1 Flash** 负责两项评测的回答和评判。

### LongMemEval S

**OAM 在 LME-500 上答对 476/500 题（95.2%），上下文上限为 8,000 tokens，平均为 7,990 tokens。** Fast 召回使用 PostgreSQL 全文搜索（FTS）匹配，并用 BM25 与词项邻近度（cover density）排序。相比早期 18k 运行，平均上下文减少 **29.8%**。[评测与逐题得分](eval_results/lme500-20261122/README.md)

| LongMemEval S，完整 500 题 | OAM Fast FTS+BM25（8k） | Hindsight（AMB 已记录结果） |
| --- | --- | --- |
| 判定正确的回答 | **476/500（95.2%）** | 473/500（94.6%） |
| 已保存格式化上下文均值，`o200k_base` | **7,990 tokens** | 43,125 tokens |
| 回答模型 | MiniMax M3.1 Flash | Gemini 3.1 Pro Preview |
| 评判模型 | MiniMax M3.1 Flash | Gemini 2.5 Flash Lite |

两次运行使用相同的 500 道题、固定参考答案，以及 Agent Memory Benchmark（AMB）的回答和分类评判提示词模板。OAM 的记录得分高 **0.6 个百分点**，已保存格式化上下文少 **81.47%**。两者的回答模型、评判模型和记忆流程不同。Hindsight 归档提供用于计数的格式化上下文，其回答模板在可用时可使用原始召回 JSON。[比较详情](eval_results/lme500-20261122/README.md#3-published-hindsight-comparison)

重新运行回答与评判模型时，评分可能变化；公布结果描述的是已记录的运行。

8k 结果来自使用保留 OAM 索引的评测适配器。下文的原生工作流使用自己的评分模板。[评测设置](eval_results/lme500-20261122/README.md#1-retrieval-and-scoring)

### Chat Memory Benchmark 1.0（中文）

这套评测围绕 6 位模拟用户的中文对话设计了 714 道题。原始答卷补齐两题判分后，OAM 的整题通过率为 **93.00%（664/714）**。在同一组题目上，OpenViking 0.5.2.1 的通过率为 **77.73%**，Hindsight 1.2.0 为 **71.85%**。OAM 的回答由 DeepSeek Flash 评分，另外两个系统采用 Codex 初评结果。 [12 月 18 日报告](eval_results/chat-memory-20261218/README.md) · [计分方法](eval_results/chat-memory-20261218/README.md#1-scoring-method) · [逐题成绩](eval_results/chat-memory-20261218/scores.csv)

评测期间，我们修复了 4 个检索问题。为节省成本，修复后只对部分题目重新作答和判分，增量统计结果为 **668/714（93.56%）**。由于没有全量重跑 714 题，我们仍采用原始答卷的成绩 **664/714（93.00%）**。

### BEAM-10M

BEAM-10M 用 200 道题评估十段各约千万 token 的会话历史。在 **12,000 个 token** 的检索上下文上限下，**OAM 按评分细则计算的平均得分为 84.49%，通过了 178/200 题**。保存的作答上下文平均为 **11,973 个 token**。 [11 月 27 日汇总报告](eval_results/beam10m-20261127/README.md)

Hindsight 的历史 AMB 结果为 **64.08%，通过 147/200 题**。在相同的题目上，OAM 的平均得分高 **20.41 个百分点**，多通过 **31 道题**。两项评测使用的作答和评分模型不同。 [11 月 27 日对比](eval_results/beam10m-20261127/README.md)

Past.dev 使用 GPT-5.6 Luna 公布的结果为 **85.03%，通过 179/200 题**。为了公平比较，我们另行重放了全部 200 道题，使用 Past.dev 保存的检索结果，将上下文上限设为 12,000 个 token，并用 MiniMax M3.1 Flash 的自适应模式作答和评分。此次重放的平均得分为 **80.54%，通过 172/200 题**。OAM 的得分比此次重放高 **3.95 个百分点**。 [公布基线与配对回放](eval_results/beam10m-20261127/README.md)

### ViDoRe V3 Finance English

这项评测包含 **309 条查询**，检索范围是 **2,942 页 PDF**。OAM 的 **nDCG@10 为 74.77%**，**Recall@10 为 79.10%**。Hindsight 公布的 PDF 检索成绩分别为 **74.78%** 和 **78.56%**。OAM 和 Hindsight 的第 95 百分位检索耗时分别为 **4.63 秒**和 **6.21 秒**。 OAM 返回证据的上限为 **8,000 个 token**。在开发集以外的 293 条查询上，Hindsight 的 nDCG@10 与 Recall@10 之和较高，OAM 的 p95 延迟较低。 [ViDoRe V3 Finance English 评测方法与结果](eval_results/vidore-v3-finance-en-20261129/report.md)

### LegalBench-RAG mini

在相同的 776 道题和 714 份文档上，**OAM 的字符级 Recall@5 为 88.45%**，Hindsight 的公布结果为 **87.22%**。两者按同一规则计算前五条结果覆盖的标注证据比例。按 AMB 格式统计的平均召回上下文分别为 **3,702** 和 **3,821 tokens**。OAM 使用调优后的 Normal 召回和模型重排，评分不调用回答或评判模型。[11 月 25 日召回评测汇总（UTC）](eval_results/legalbench-ragmini-20261125/README.md)

[原生 OAM 工作流](docs/native-oam.md)通过 `./precheck.sh --oam` 和 `./run.sh --oam` 运行 LME-500 和 BEAM-10M。DeepSeek Flash 回答配置使用 **max** 推理强度，MiniMax M3.1 Flash 的 LME 回答配置使用**原生 adaptive** 推理，评判使用 high 强度。每次运行记录 OAM 配置和模型绑定。请随运行证据保留镜像对应的提交。这些测量属于记录的评测流程，新部署不能自行证明分数一致。

对话评测报告分别呈现五项指标：

- **答案准确率**：使用检索到的记忆回答问题的正确程度。
- **上下文 tokens**：展示给答案模型的检索证据量。
- **索引 tokens**：提供方报告的记忆构建生成式模型 tokens；不包含嵌入和提供方用户初始化。
- **检索延迟**：提供方记忆查询请求的耗时。
- **索引耗时**：从首次写入历史到可查询就绪的耗时。

OAMB 在执行前确定问题、模型角色、回答/评判策略和比较设置。各提供方保留其原生存储和索引行为。重试、失败、部分摄取、成本和不可用的测量值均保持可见；OAMB 不生成通用综合分数。对话评测的检索允许查询嵌入，但禁用生成式查询改写、反思和重排。

## 数据集

| 数据集 | 评测覆盖 | 执行工作流 | 评分 |
|---|---|---|---|
| LongMemEval S，完整 LME-500 | 500 题 | 原生 OAM，使用 [LME-500 配置](configs/oam-lme500.yml) | 按问题类别判定正确性 |
| Chat Memory Benchmark 1.0（中文） | 6 位模拟用户，714 道题 | [复算已公布的结果](eval_results/chat-memory-20261218/README.md#4-recompute-the-results) | 整题通过数除以 714 |
| BEAM-10M | 10 段完整对话，十种类别共 200 题 | 原生 OAM，使用 [BEAM-10M 配置](configs/oam-beam10m.yml) | 先计算每题评分项的均值，再对所有问题等权平均 |

BEAM 覆盖拒答、矛盾消解、事件排序、信息提取、指令遵循、知识更新、多会话推理、偏好遵循、总结和时间推理。平均评分与得分至少为 0.5 的问题比例是两个不同指标。

运行 `./scripts/download/longmemeval.sh` 下载 LongMemEval S。运行 `./scripts/download/beam10m.sh` 下载固定版本的官方 BEAM-10M Parquet 分片，并按评测使用的精确 JSON 序列化和 SHA-256 导出 `datasets/beam/10m.json`。两个工具都会保留并拒绝现有的不匹配文件。下载的数据集不进入 Git；参见[数据集来源](DATASETS.md)。

使用[原生 OAM 指南](docs/native-oam.md)准备隔离部署，再依次执行 `./precheck.sh --oam` 和 `./run.sh --oam` 运行 LME-500 或 BEAM-10M。两个数据集均提供合成诊断配置。[LME-500](eval_results/lme500-20261122/README.md) 和 [BEAM-10M](eval_results/beam10m-20261127/README.md) 报告列出了公布成绩所用的设置。

## 提供方版本

下表的 OAM 固定版本用于构建原生评测的开发镜像。

| 提供方 | 发布版本 | 源码提交 |
|---|---|---|
| Open Agent Memory（OAM） | **main 源码（产品元数据 0.2.1）** | `6861175c2a40a9792a5cd207c13351945cdc4acf` |

### OAM 开发镜像

从包含最终 main 提交的 OAM 检出目录构建开发镜像：

```bash
./provider-services/oam/build-image.sh /path/to/open-agent-memory 6861175c2a40a9792a5cd207c13351945cdc4acf
docker run --rm oamb/oam:source-6861175c2a40 --version
```

构建使用已提交源码和 OAM 锁文件，不包含本地未提交文件。生成的本地镜像是开发快照，并非正式发布镜像。可用的 OAM 部署还需要隔离的 PostgreSQL 数据库、相应凭据和已配置的模型服务。参见[原生 OAM 设置与执行指南](docs/native-oam.md)，准备隔离的 PostgreSQL/API/worker，并了解输入与模型绑定检查、检查点和续跑。

`provider-services/oam/` 中的评测覆盖配置为 LME-500 选择共享 `small` 向量索引，为 BEAM-10M 选择 `large` 用户专属索引。两者均禁用 Insights 和 Profile，并使用 low 抽取思考强度。评测器须对 LME 请求 fast 召回，对 BEAM 请求 normal 召回；这些模式是请求参数，不是索引设置。其余设置来自镜像中的 OAM 权威配置；宣称与历史流程匹配前，须对照历史协议检查。

历史评测使用输入上限为 32K tokens 的 Qwen3 嵌入和 OAM 的近似 tokenizer。当前 Qwen3 配置使用内置的模型 tokenizer 为嵌入分块计数，输入上限为 32,768 tokens。OAM 的通用计数使用 `toktok-rs` 的 `o200k_base`。

当前 OAM 通过 `tokenizer.type` 支持摄取打包所需的 `o200k_base`、`cl100k_base`、旧版 `oam-unicode-quarter-v1` 计数器和模型专用 `tokenizer_json` 资源。嵌入输入校验另有 `models.embedding.tokenizer` 设置：`auto` 为已识别的 OpenAI 和 Qwen3-Embedding 模型名称选择匹配的 tokenizer；`openai` 显式选择 `cl100k_base`，`qwen` 选择内置 Qwen3-Embedding tokenizer。优先为可识别的模型名称使用 `auto`，以选择正确变体。也可用 tokenizer 对象指定自定义 `tokenizer_json` 资源。

固定的开发镜像包含这些自动嵌入配置及 `openai`/`qwen` 选项。应按服务要求配置 `models.embedding.max_input_tokens`、`max_request_tokens` 和 `max_request_items`，并验证嵌入维度。如果没有支持的计数器匹配模型，应将计数视为近似值并预留余量；它不能保证输入符合提供方限制。更换嵌入模型或 tokenizer 可能改变分块、嵌入和结果，应披露这些变化，不能称为与历史评测完全相同。

原生 BEAM 工作流在每段对话的嵌入检索单元生成后创建专属索引，再执行检索、回答和评判。小规模合成样本已覆盖真实摄取、召回、回答、评判和离线 HTML 检查；这些诊断与历史结果及完整数据集结果分别记录。具体命令、制品边界和当前限制见[工作流指南](docs/native-oam.md)。

## 在 LME-500、BEAM-10M 和 LegalBench-RAG mini 上评测 OAM

LegalBench-RAG mini 使用独立的文档检索流程。详见[评测报告](eval_results/legalbench-ragmini-20261125/README.md)和[数据集准备](DATASETS.md#legalbench-rag-mini)。

评测 LME-500 和 BEAM-10M 时，按[原生 OAM 设置指南](docs/native-oam.md)构建 OAM 镜像，在私有 `.env.oam` 中配置模型端点，并为两个数据集分别启动隔离部署。产品镜像从 OAM 源码构建，评测在本仓库运行。

LME 回答可选择 [DeepSeek Flash max](configs/oam-lme500.yml) 或 [MiniMax M3.1 Flash 原生 adaptive](configs/oam-lme500-minimax-native-adaptive.yml)，两者均使用 DeepSeek Flash high 评判。BEAM 回答也使用 DeepSeek Flash max。抽取由操作方配置并使用 low 推理；记录的查询嵌入为 Qwen3-Embedding-0.6B、1,024 维。将 [.env.oam.example](.env.oam.example) 复制为私有 `.env.oam`，配置回答与评判共享的端点、密钥和各自的模型。该端点必须支持两种所选模型。模型名原样传递。

准备好输入和两个部署后，运行以下完整配置。这些命令会产生收费调用。请将客户端环境路径替换为各部署输出的路径。

```bash
./precheck.sh --oam configs/oam-lme500-minimax-native-adaptive.yml \
  --env-file outputs/oam-services/lme-example/client.env \
  --output outputs/oam-lme500
./run.sh --oam outputs/oam-lme500

./precheck.sh --oam configs/oam-beam10m.yml \
  --env-file outputs/oam-services/beam-example/client.env \
  --output outputs/oam-beam10m
./run.sh --oam outputs/oam-beam10m
```

每个输出目录包含 `report.html`、`summary.json` 和保留的逐题证据。使用 `./run.sh --oam <output-directory> --resume` 继续中断的评测。完整运行前，可用对应的 `*-smoke.yml` 配置和全新输出目录执行小规模合成诊断。

续跑复用已完成的回答和评判，并继续未完成的工作。有效响应及失败或结果不明的尝试均保留。详见[配置与续跑](docs/native-oam.md#3-full-datasets-and-resume)。

[LME-60 对比评测](docs/lme60.md)涵盖 Hindsight、Mem0 和 OpenViking。

## 致谢

感谢 Vectorize 的 [Agent Memory Benchmark（AMB）](https://github.com/vectorize-io/agent-memory-benchmark)及其贡献者公开评测工具、方法、提示词和结果。AMB 是 OAMB 评测流程和设计的重要参考；OAMB 为独立实现。

感谢 [Ornn8 和 Chat Memory Benchmark 的贡献者](https://github.com/Ornn8/chat-memory-benchmark/tree/bf16944da69146644d87984f2772f1256a974354)公开中文对话、评分标准和对照结果。

我们也感谢 [LongMemEval 作者](https://github.com/xiaowu0162/LongMemEval)提供数据集和评判标准，感谢 [Hindsight](https://github.com/vectorize-io/hindsight)、[Mem0](https://github.com/mem0ai/mem0) 和 [OpenViking](https://github.com/volcengine/OpenViking) 社区提供开源记忆系统。直接复用的提示词材料保留其[来源归属和声明](prompt-packs/README.md)。

## 项目规范

请参阅[安全说明](SECURITY.md)、[数据集来源](DATASETS.md)和[第三方组件](THIRD_PARTY.md)。

OAMB 采用 [Apache-2.0](LICENSE) 许可。数据集和第三方制品各自遵循其原有许可证。
