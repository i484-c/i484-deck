# i484-deck

Codex、Antigravity、DSH で共有する共通エージェント環境を管理するリポジトリです。共通の指示ファイル（`AGENTS.md`）、共通 Skill の一覧（`skills.json`）、同期と検証を行う CLI（`deck.py`）、実行時確認の項目（`evaluation.md`）を置いています。各プロジェクト固有の設計判断、コード、設定はそれぞれのリポジトリに残します。

## 全体構成

![i484-deck v2 全体構成図](docs/architecture.png)

図の矢印は参照と同期の関係を示しています。実際の読み込み挙動は各エージェントのバージョンや設定に依存します。拡大表示やオフライン閲覧には [HTML版（docs/architecture.html）](docs/architecture.html) を利用できます。

## 設計方針

- 共通層を薄く保つ: モデル本体の性能で補える汎用的な補助 Skill は増やさず、個人のデザイン参考帳、審美・品質基準、実ブラウザー操作のように固有の役割を持つ Skill だけを共通層に置きます。
- フラット構成で上限 30 本にする: 2 層ハブや手動パッチ、自動 3-way merge は持ちません。現在は 25 本を配置しており、上限 30 本を超える場合は既存の 1 本を外してから追加します。i484 系 Skill は再編後の役割分担（`i484-ui` / `i484-svg-art` / `i484-slides` / `i484-docs`）に合わせています。
- 上流はコミット SHA で固定する: GitHub から取得する 24 本は 40 桁のコミット SHA でピン留めし、`deck.py sync` 実行時にリポジトリルートの `LICENSE*` と `NOTICE*` もあわせてコピーします。上流に `disable-model-invocation: true` があり自動起動させたい Skill（`learn-taste` と `review-animations`）だけ、`skills.json` に `"allow_model_invocation": true` を書いて同期時に該当行を除去します。ローカル手動管理は `design-suji` の 1 本だけです。
- 更新確認は手動で行う: macOS の定期実行（LaunchAgent）による自動更新は使わず、必要なタイミングで `deck.py check-updates` を実行して上流の差分を確認します。
- 特定技術はプロジェクト層へ分ける: GSAP、Expo、Swift、Chrome 拡張、重量級のセキュリティ監査などは使うリポジトリの `.agents/skills/` に配置します。`i484-deck` 自身のメンテ用にも `.agents/skills/writing-for-agents/` を置いています。

## 共通指示（`AGENTS.md`）の主な方針

詳細は [AGENTS.md](AGENTS.md) を参照してください。主な運用ルールは次のとおりです。

- **原則**: 「ユーザー依頼 > プロジェクト固有 `AGENTS.md`・既存スタック > 共通方針・Skill」の順で優先し、特定のモデル・IDE・フレームワーク・PM を必須にしません。確認済みの事実のみを報告します。
- **品質と lint / format**: 実装・修正後はリポジトリ定義の検証コマンド（`lint` / `typecheck` / `test` 等）を無断の `skip` やルール無効化なしにエラーゼロで通します。新規 JS/TS プロジェクトは `oxlint` + `oxfmt`（`-E` 厳密固定、`lint` / `lint:fix`、React 17+ では `react/react-in-jsx-scope: "off"`）を既定候補とします。
- **デザイン・UI**: 新規プロジェクトでは `@i484patch/i484-ui` を外部ライブラリと並列検討し、`design-suji` を確認したうえで書体を選定します。意味のある UI 変更はデスクトップ／モバイル幅の実ブラウザーで確認します。
- **安全と Git 運用**: 秘密情報を露出せず、不可逆操作・本番デプロイ・課金リソース・横断ルール書き込みは事前許可を得ます。GitHub アカウントは `i484patch` を既定とし、自分所有かつ本番デプロイに直結しないリポジトリの既存作業ブランチのみ検証後コミット・プッシュ可（`main`/`master`・履歴書き換え・force push は事前確認）。新規プロジェクトは `~/Workspace/Projects/` 配下に配置します。

## 共通 Skill 一覧（25 / 30 本）

### デザイン・UI

| Skill | 取得元 | 役割 |
| --- | --- | --- |
| `design-suji` | ローカル手動管理 | 個人のデザイン参考帳から参考事例・ルール・フォントを段階取得し記録する |
| `learn-taste` | `emilkowalski/skills` | 承認されたデザイン修正の理由を整理し、好みをルールとして記録する（`allow_model_invocation`） |
| `frontend-design` | `anthropics/skills` | ゼロからの新規 UI 立ち上げと既定テンプレートに頼らないデザイン設計 |
| `impeccable` | `pbakaus/impeccable` | 既存 UI の視覚品質・構成・操作性のレビューと磨き込み |
| `pick-ui-library` | `emilkowalski/skills` | プロダクト要件に合う UI 基盤の選定（`@i484patch/i484-ui` と並列比較） |
| `ui-research` | `emilkowalski/skills` | 実装前に優れたプロダクト・OSS・仕様を実測調査し、1つの推奨案と具体値にまとめる |
| `i484-ui` | `i484patch/i484-ui` | 硬いナタデココ原則に基づく `@i484patch/i484-ui` の設計・実装（12 和顔料・4 面濃度イメージ・ハウス書体・5 語彙モーション・監査） |

### React 設計

| Skill | 取得元 | 役割 |
| --- | --- | --- |
| `composition-patterns` | `vercel-labs/agent-skills` | boolean props の肥大化を防ぐ React コンポーネント合成設計 |
| `react-best-practices` | `vercel-labs/agent-skills` | React・バンドル・レンダリングのパフォーマンス最適化 |

### 動き・表示検証

| Skill | 取得元 | 役割 |
| --- | --- | --- |
| `animate` | `emilkowalski/skills` | 軽量な実装手段を優先する Web UI アニメーションの 7 ステップ実装 |
| `gestures` | `emilkowalski/skills` | Base UI Drawer 優先・ドラッグやスワイプの物理的な操作感実装 |
| `choreograph` | `emilkowalski/skills` | 複数要素が連動する画面の配役・順序・オーバーラップ設計 |
| `review-animations` | `emilkowalski/skills` | 既存アニメーションや差分の厳格レビュー（`allow_model_invocation`） |
| `break-ui` | `emilkowalski/skills` | 長文・空データ・極端な数値による UI 表示崩れの検証 |
| `mobile-native` | `emilkowalski/skills` | Web アプリをスマホ実機でネイティブ品質に仕上げる CSS・メタタグ・タッチ層修正 |
| `playwright-cli` | `microsoft/playwright-cli` | 実ブラウザーの操作・スクリーンショット・PDF 書き出し検証 |

### Web 標準・品質

| Skill | 取得元 | 役割 |
| --- | --- | --- |
| `modern-web-guidance` | `GoogleChrome/modern-web-guidance` | 最新 Web 標準とブラウザー互換データの段階取得 |
| `web-quality-audit` | `addyosmani/web-quality-skills` | Core Web Vitals・アクセシビリティ・SEO・ヘッダーの実測ベース総合監査 |

### 文章・計画・スライド・図解

| Skill | 取得元 | 役割 |
| --- | --- | --- |
| `yomiyasu` | `nanaism/yomiyasu` | 不自然な表現を整え、自然な日本語文書・UI 文言へ推敲する |
| `grilling` | `mattpocock/skills` | 曖昧な計画・仕様の前提を質問で深掘りする |
| `frontend-slides-editable` | `archlizheng/frontend-slides-editable` | アニメーション付き HTML スライド生成とブラウザー上の GUI 編集 |
| `i484-slides` | `i484patch/i484-slides` | Slidev ベースの 16:9 プレゼン／配布資料を i484 ハウスデザインで制作・PDF 出力・Playwright 視覚 QA |
| `i484-svg-art` | `i484patch/i484-svg-art` | i484 の SVG ビジュアル基盤（図解・チャートの決定的生成、イラストのビジョン反復、トークン追従、構造リント／Playwright 視覚 QA） |
| `i484-docs` | `i484patch/i484-docs` | 共有 JSON モデルから A4 調査・分析レポートの HTML／PDF とネイティブ DOCX を生成する i484 紙面スキル |
| `stack-diagram` | `caru-ini/stack-diagram` | システムや技術スタックの全体構成図を HTML と PNG で生成する |

注記: `composition-patterns` と `react-best-practices` は上流の `SKILL.md` の記載に合わせて、実行時はそれぞれ `vercel-composition-patterns`、`vercel-react-best-practices` として認識されます。各 Skill のピン留め先コミット SHA は [skills.json](skills.json) を参照してください。

## セットアップとコマンド

前提: macOS に `python3`（標準ライブラリのみ使用）と `git` が入っていること。

### 新しい Mac での復元手順

1. このリポジトリをクローンします。
2. ローカル管理の `~/.agents/skills/design-suji/` を配置します。`source: "local"` の `design-suji` は `deck.py sync` では取得も上書きも行いません。
3. 次のコマンドでシンボリックリンク作成、24 本の GitHub Skill 取得、Antigravity の `include_only` 同期をまとめて実行します。

```bash
python3 deck.py sync --link --clean
```

4. 整合性を確認します。

```bash
python3 deck.py doctor
```

### 日常コマンド

```bash
# 環境の整合性チェック（skills.json・上限・シンボリックリンク・SKILL.md・Antigravity 設定）
python3 deck.py doctor

# 上流の新しいコミット有無を確認（読み取り専用・ローカルは変更しない）
python3 deck.py check-updates

# ピン留めした SHA で再同期（未登録 Skill を消さない通常実行）
python3 deck.py sync

# 未登録 Skill の整理とシンボリックリンク作成を含めて同期
python3 deck.py sync --link --clean

# ユニットテスト
python3 -m unittest discover -s tests -v
```

### Skill の更新・入れ替え手順

1. `python3 deck.py check-updates` で更新があるリポジトリを確認します。
2. 更新または入れ替えたいエントリの `revision`（必要に応じて `path`）を [skills.json](skills.json) で書き換えます。30 本を超える場合は既存の 1 本を先に外します。
3. `python3 deck.py sync --clean`（新規や削除がなければ `python3 deck.py sync`）を実行します。
4. `python3 deck.py doctor` と `python3 -m unittest discover -s tests -v` を通し、問題がなければコミットしてプッシュします。
5. Codex、Antigravity、DSH で新しいセッションを開き、[evaluation.md](evaluation.md) の項目で読み込みと動作を確認します。

## リポジトリのファイル構成

| パス | 役割 |
| --- | --- |
| [AGENTS.md](AGENTS.md) | 各エージェントからシンボリックリンクで参照する共通指示（日本語原本） |
| [skills.json](skills.json) | 共通 Skill の一覧とピン留め先コミット SHA、上限数（`max_skills: 30`） |
| [deck.py](deck.py) | `doctor` / `sync` / `check-updates` を提供する管理 CLI |
| [evaluation.md](evaluation.md) | モデル刷新や構成変更時に使う実行時スモークテスト項目 |
| [docs/architecture.html](docs/architecture.html) / [docs/architecture.png](docs/architecture.png) | `stack-diagram` で生成した v2 全体構成図（HTML 原本と PNG） |
| [tests/test_deck.py](tests/test_deck.py) | `deck.py` のユニットテスト |
| `.agents/skills/writing-for-agents/` | `i484-deck` 自身のメンテ時だけ参照するプロジェクトローカル Skill |

このリポジトリには共通 Skill の本体、認証情報、会話履歴、各プロジェクトのコードは含めません。

## 運用上の注意

- `deck.py doctor` は設定とファイル存在の検証です。各エージェントが実際に指示や Skill を読み込んで動作するかは、[evaluation.md](evaluation.md) に沿って新規セッションで確認します。
- `deck.py sync --link` は、リンク先にシンボリックリンクではない通常ファイルがある場合は上書きせず停止します。
- 更新後の `AGENTS.md` や Skill を反映するには、Codex、Antigravity、DSH で新しいセッションを開始します。
- 移行前の旧構成（v1: 56 本・2 層ハブ・LaunchAgent 自動更新）は Git タグ `v1-archive` に残しています。
