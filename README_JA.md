# Open Agent Memory Benchmark

[English](README.md) | [简体中文](README_CN.md) | 日本語

## 概要

Open Agent Memory Benchmark（OAMB）は、Open Agent Memory（OAM）の独立した評価リポジトリで、LME-500 と BEAM-10M の評価手順を公開しています。データセットの準備、実行、レポートを扱います。[ViDoRe V3 Finance English](eval_results/vidore-v3-finance-en-20261129/report.md) での文書検索結果も公開しています。

## OAM の評価結果

![LongMemEval S、BEAM-10M、LegalBench-RAG mini、ViDoRe V3 Finance English の評価スコアと、最初の 3 件の平均コンテキストトークン数](docs/assets/memory-performance.svg)

OAM は同じ問題と評価指標で、LongMemEval S と BEAM-10M の両方で図に示した比較対象を上回りました。最も低価格な部類に入る視覚言語モデルを 2 つ使用しました。両ベンチマークのインデックス構築時に **DeepSeek Flash** が記憶に残す事実を抽出し、**MiniMax M3.1 Flash** が両評価の回答と判定を行いました。

### LongMemEval S

**OAM は LME-500 で 476/500 問（95.2%）に正解し、コンテキスト上限は 8,000 トークン、平均は 7,990 トークンでした。** Fast 検索は PostgreSQL の全文検索（FTS）で候補を抽出し、BM25 と検索語の近接度（cover density）で順位付けします。以前の 18k 評価より平均コンテキストが **29.8%** 減少しました。[評価と各問のスコア](eval_results/lme500-20261122/README.md)

| LongMemEval S、全 500 問 | OAM Fast FTS+BM25（8k） | Hindsight（AMB の記録済み結果） |
| --- | --- | --- |
| 正解と判定された回答 | **476/500（95.2%）** | 473/500（94.6%） |
| 保存済み整形コンテキストの平均、`o200k_base` | **7,990 トークン** | 43,125 トークン |
| 回答モデル | MiniMax M3.1 Flash | Gemini 3.1 Pro Preview |
| 判定モデル | MiniMax M3.1 Flash | Gemini 2.5 Flash Lite |

両評価は同じ 500 問と固定の参照回答を使用し、Agent Memory Benchmark（AMB）の回答・カテゴリー別判定テンプレートを使っています。OAM のスコアは **0.6 ポイント高く**、保存済み整形コンテキストのトークン数は **81.47% 少なく**なりました。回答・判定モデルとメモリ処理はそれぞれ異なります。Hindsight の公開データには計数に使った整形コンテキストがあり、回答テンプレートは利用可能な場合に検索結果の生 JSON を使用できます。[比較条件](eval_results/lme500-20261122/README.md#3-published-hindsight-comparison)

回答・判定モデルを再実行すると、スコアが変わることがあります。[同じ入力を使った MiniMax の実例](eval_results/model-variability-20261118/README.md)では、一方の回答は正解、もう一方は不正解でした。これは観測された変動の例であり、その発生頻度を示すものではありません。

8k の結果は保存済み OAM インデックスを使う評価用アダプターで得られました。下記のネイティブ実行手順は独自の採点テンプレートを使います。[評価設定](eval_results/lme500-20261122/README.md#1-retrieval-and-scoring)

### BEAM-10M

BEAM-10M は、1 件あたり約 1,000 万トークンの会話履歴 10 件に対する全 200 問で複雑な記憶能力を評価します。OAM は Normal 検索と評価専用の実験的な原文復元を使い、**平均ルーブリックスコア 85.24%、179/200 問通過**を記録しました。保存済み回答コンテキストは `o200k_base` で平均 **11,973 トークン**、上限は **12,000 トークン**でした。通常の Normal は 84.49%、178/200 問通過でした。[11 月 27 日の集計レポート](eval_results/beam10m-20261127/README.md)

Hindsight の過去の AMB 結果は **64.08%、147/200 問通過、平均コンテキスト 27,373 トークン**でした。OAM は平均スコアが **21.16 ポイント高く**、通過数が **32 問多く**、保存済みコンテキストが平均 **56.26% 少なく**なりました。両評価とも同じ 200 問を対象としています。[11 月 27 日の比較](eval_results/beam10m-20261127/README.md) · [11 月 19 日の評価と各問のスコア](eval_results/beam10m-20261119/README.md)

Past.dev は GPT-5.6 Luna で **85.03%、179/200 問通過**を公開しています。別のペア再評価では、双方に adaptive MiniMax M3.1 Flash と 12,000 トークンの上限を適用しました。OAM は **85.49%（180/200）**、上限を適用した Past.dev の保存済み検索結果は **80.54%（172/200）**でした。実測コンテキストの平均はそれぞれ **11,973** と **10,142 トークン**でした。[公開結果とペア再評価](eval_results/beam10m-20261127/README.md)

### ViDoRe V3 Finance English

**2,942 ページ**を対象に、各形式で全 **309 クエリ**を評価しました。OAM の **nDCG@10 / Recall@10** は、Markdown で **72.61% / 75.66%**、PDF で **74.77% / 79.10%** でした。2 指標の合計は、Hindsight の公開結果を Markdown で **0.609 ポイント**、PDF で **0.526 ポイント**上回りました。呼び出し側の p95 レイテンシーは、Markdown で **2.205 秒対 5.005 秒**、PDF で **4.631 秒対 6.206 秒**でした。OAM はページを順位付けするネイティブの Resource 検索を使用し、返却する根拠の上限を **8,000 トークン**に設定しました。各形式で開発セットに含まれない 293 クエリでは、2 指標の合計は Hindsight が上回り、p95 レイテンシーは OAM の方が低い結果でした。[ViDoRe V3 Finance English の評価方法と結果](eval_results/vidore-v3-finance-en-20261129/report.md)

### LegalBench-RAG mini

同じ 776 問と 714 文書で、**OAM の文字単位 Recall@5 は 88.45%**、Hindsight の公開結果は **87.22%** でした。同じ採点方式で、上位 5 件が注釈付きの根拠をどれだけ含むかを測定します。AMB 形式の平均検索コンテキストは、OAM が **3,702 トークン**、Hindsight が **3,821 トークン**でした。OAM は調整済みの Normal 検索とモデルによる再順位付けを使用し、回答モデルや判定モデルの呼び出しはありませんでした。[11 月 25 日の検索評価集計（UTC）](eval_results/legalbench-ragmini-20261125/README.md)

[ネイティブ OAM ワークフロー](docs/native-oam.md)は `./precheck.sh --oam` と `./run.sh --oam` で LME-500 と BEAM-10M を実行します。DeepSeek Flash の回答は **max** 推論、MiniMax M3.1 Flash の LME 回答は**ネイティブ adaptive** 推論、判定は high を使います。各実行に OAM の設定とモデルを記録します。イメージのリビジョンも実行記録とともに保管してください。新しいデプロイだけでは記録済みスコアの一致を証明できません。

会話評価のレポートは 5 つの指標を個別に示します。

- **回答精度**：検索されたメモリを使った回答の正しさ。
- **コンテキストトークン**：回答モデルに提示された検索エビデンスの量。
- **インデックス作成トークン**：メモリ構築に使った生成モデルについて提供元が報告したトークン数。埋め込みとプロバイダーのユーザー初期設定は除きます。
- **検索レイテンシ**：プロバイダーのメモリ検索リクエストの所要時間。
- **インデックス作成時間**：履歴の最初の書き込みから検索可能になるまでの時間。

OAMB は、実行前に質問、モデルの役割、回答/判定ポリシー、比較設定を決定します。各プロバイダーはネイティブのストレージおよびインデックス作成動作を維持します。再試行、失敗、部分的な取り込み、コスト、取得不能な測定値はすべて可視化され、普遍的な総合スコアは作りません。会話評価の検索ではクエリ埋め込みを許可しますが、生成的なクエリ書き換え、リフレクション、再ランキングは無効です。

## データセット

| データセット | 評価対象 | 実行ワークフロー | 採点 |
|---|---|---|---|
| LongMemEval S、全 LME-500 | 500 問 | [LME-500 設定](configs/oam-lme500.yml)によるネイティブ OAM | 質問カテゴリー別の正誤判定 |
| BEAM-10M | 完全な 10 会話、10 カテゴリーの 200 問 | [BEAM-10M 設定](configs/oam-beam10m.yml)によるネイティブ OAM | 各質問のルーブリック項目を平均し、全質問を等しく重み付けして平均 |

BEAM は、回答の差し控え、矛盾の解消、イベント順序、情報抽出、指示への準拠、知識更新、複数セッション推論、好みへの準拠、要約、時間推論を対象とします。平均ルーブリックスコアと、0.5 以上のスコアを得た質問の割合は異なる指標です。

`./scripts/download/longmemeval.sh` で LongMemEval S をダウンロードします。`./scripts/download/beam10m.sh` は、固定された公式 BEAM-10M Parquet シャードをダウンロードし、評価時と同じ JSON シリアライズと SHA-256 で `datasets/beam/10m.json` をエクスポートします。両ヘルパーは、既存ファイルが一致しなければ保持したまま拒否します。ダウンロードしたデータセットは Git に含めません。[データセットの出典](DATASETS.md)を参照してください。

[ネイティブ OAM ガイド](docs/native-oam.md)で隔離されたデプロイを準備し、`./precheck.sh --oam`、`./run.sh --oam` の順にいずれかの全データセットを実行します。両データセット用の合成診断設定もあります。[LME-500](eval_results/lme500-20261122/README.md) と [BEAM-10M](eval_results/beam10m-20261127/README.md) のレポートには公開スコアの測定に使用した設定を記載しています。

## プロバイダーのバージョン

次の OAM リビジョンはネイティブ評価で使う開発イメージ用です。

| プロバイダー | リリース | ソースコミット |
|---|---|---|
| Open Agent Memory（OAM） | **main ソース（製品メタデータ 0.2.1）** | `6861175c2a40a9792a5cd207c13351945cdc4acf` |

### OAM 開発イメージ

最終 main コミットを含む OAM チェックアウトから開発イメージをビルドします。

```bash
./provider-services/oam/build-image.sh /path/to/open-agent-memory 6861175c2a40a9792a5cd207c13351945cdc4acf
docker run --rm oamb/oam:source-6861175c2a40 --version
```

ビルドはコミット済みソースと OAM ロックファイルを使用し、ローカルの未コミットファイルを含めません。作成されるローカルイメージは開発スナップショットであり、公開リリースイメージではありません。動作する OAM デプロイには、隔離された PostgreSQL データベース、適切な認証情報、設定済みのモデルサービスも必要です。[ネイティブ OAM の設定・実行ガイド](docs/native-oam.md)で、隔離された PostgreSQL/API/worker の準備、入力とモデルのバインド確認、チェックポイント、再開手順を確認してください。

`provider-services/oam/` の評価用上書き設定は、LME-500 に共有 `small` ベクトルインデックス、BEAM-10M にユーザーごとの専用 `large` インデックスを設定します。両方とも Insights と Profile を無効にし、抽出の思考強度を low にします。評価器は LME に fast 検索、BEAM に normal 検索を要求します。これらはリクエストパラメーターであり、インデックス設定ではありません。その他の設定はイメージ内の OAM の正式設定に従います。過去の実行と一致すると主張する前に、記録されたプロトコルと照合してください。

過去の評価は、32K トークンの入力上限を持つ Qwen3 埋め込みと OAM の近似トークナイザーを使用しました。現在の Qwen3 設定では、埋め込み用の分割に同梱のモデルトークナイザーを使い、入力上限を 32,768 トークンに設定します。OAM の汎用カウントには `toktok-rs` の `o200k_base` を使います。

現在の OAM は、取り込み分割用の `tokenizer.type` として `o200k_base`、`cl100k_base`、従来の `oam-unicode-quarter-v1` カウンター、モデル固有の `tokenizer_json` アセットをサポートします。埋め込み入力の検証には別の `models.embedding.tokenizer` 設定があります。`auto` は認識された OpenAI と Qwen3-Embedding のモデル名に適合するトークナイザーを選び、`openai` は明示的に `cl100k_base`、`qwen` は同梱の Qwen3-Embedding トークナイザーを選びます。認識可能なモデル名では、適切なバリアントを選ぶため `auto` を優先してください。トークナイザーオブジェクトでカスタム `tokenizer_json` アセットを指定することもできます。

固定された開発イメージには、これらの自動埋め込みプロファイルと `openai`/`qwen` オプションが含まれます。サービスに合わせて `models.embedding.max_input_tokens`、`max_request_tokens`、`max_request_items` を設定し、埋め込み次元を確認してください。対応するカウンターがモデルに適合しなければ、近似値として余裕を持たせてください。提供元の入力上限内に収まる保証にはなりません。埋め込みモデルやトークナイザーの変更は分割、埋め込み、結果を変える可能性があるため、過去の評価と同一とせず、変更内容を報告してください。

ネイティブ BEAM ワークフローは、各会話の埋め込み済み検索単位が作成された後に専用インデックスを準備し、検索、回答、判定へ進みます。小規模な合成サンプルでは実際の取り込み、検索、回答、判定、オフライン HTML 閲覧を実施していますが、過去の結果や全データセットの結果とは別です。正確なコマンド、成果物の境界、現在の制約は[ワークフローガイド](docs/native-oam.md)を参照してください。

## LME-500、BEAM-10M、LegalBench-RAG mini で OAM を評価する

LegalBench-RAG mini には独立した文書検索手順を使用しました。[評価レポート](eval_results/legalbench-ragmini-20261125/README.md)と[データセットの準備](DATASETS.md#legalbench-rag-mini)を参照してください。

LME-500 と BEAM-10M の評価では、[ネイティブ OAM 設定ガイド](docs/native-oam.md)に従って OAM イメージをビルドし、非公開の `.env.oam` にモデルエンドポイントを設定します。データセットごとに隔離されたデプロイを起動します。製品イメージは OAM のソースからビルドし、評価はこのリポジトリから実行します。

LME 回答には [DeepSeek Flash max](configs/oam-lme500.yml) または [MiniMax M3.1 Flash ネイティブ adaptive](configs/oam-lme500-minimax-native-adaptive.yml) を選択します。両方とも DeepSeek Flash high 判定を使い、BEAM の回答も DeepSeek Flash max を使います。抽出は運用者が設定し low 推論を使います。記録されたクエリ埋め込みは Qwen3-Embedding-0.6B、1,024 次元です。[.env.oam.example](.env.oam.example) を非公開の `.env.oam` にコピーし、回答・判定で共有するエンドポイントとキー、および各役割のモデルを設定してください。エンドポイントは両方の選択モデルに対応する必要があります。モデル名は変更せず送信します。

入力と 2 つのデプロイを準備したら、以下の全データセット設定を実行します。これらのコマンドは課金対象の呼び出しを行います。クライアント環境のパスは、各デプロイが出力したものに置き換えてください。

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

各出力ディレクトリには `report.html`、`summary.json`、保持された質問ごとのエビデンスが含まれます。中断した評価は `./run.sh --oam <output-directory> --resume` で再開します。全データセットの実行前に、対応する `*-smoke.yml` 設定と新しい出力ディレクトリで小規模な合成診断を実行できます。

再開時は完了済みの回答と判定を再利用し、未完了の処理を続けます。有効な応答、失敗した試行、結果不明の試行を保持します。[設定と再開](docs/native-oam.md#3-full-datasets-and-resume)を参照してください。

[LME-60 比較評価](docs/lme60.md)の対象は Hindsight、Mem0、OpenViking です。

## 謝辞

評価ハーネス、方法論、プロンプト、結果を公開した Vectorize の [Agent Memory Benchmark（AMB）](https://github.com/vectorize-io/agent-memory-benchmark)とそのコントリビューターに感謝します。AMB は OAMB の評価フローと設計における重要な参考資料です。OAMB は独立して実装されています。

また、データセットと判定基準を提供した [LongMemEval の著者](https://github.com/xiaowu0162/LongMemEval)、およびオープンソースのメモリシステムを提供する [Hindsight](https://github.com/vectorize-io/hindsight)、[Mem0](https://github.com/mem0ai/mem0)、[OpenViking](https://github.com/volcengine/OpenViking) の各コミュニティにも感謝します。直接再利用したプロンプト素材には、[出典表記と通知](prompt-packs/README.md)を保持しています。

## プロジェクトポリシー

[セキュリティ](SECURITY.md)、[データセットの出典](DATASETS.md)、[サードパーティコンポーネント](THIRD_PARTY.md)を参照してください。

OAMB は [Apache-2.0](LICENSE) ライセンスで提供されます。データセットとサードパーティ成果物には、それぞれのライセンスが適用されます。
