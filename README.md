# i484-deck

Codex、Antigravity、DSHで使う共通のエージェント環境を記録するリポジトリです。共通の指示とSkillを複数のプロジェクトから利用し、プロジェクト固有の判断や設定はそれぞれに残します。

![共通エージェント環境の構成図](docs/architecture.png)

図のGitHubはこのリポジトリの保存先、Mac側の共通Skillは実際にインストールするファイルです。矢印は設定の参照や利用を表します。すべてのエージェントでの読み込みを保証するものではありません。[構成の詳細](docs/architecture.md)と[図のHTML版](docs/architecture.html)も参照してください。

## はじめに

| やりたいこと | 読むもの |
| --- | --- |
| 環境の方針と構成を把握する | [環境の構成](docs/architecture.md)、[共通指示](AGENTS.md) |
| 別のMacで復元する | [復元手順](docs/restore.md) |
| 共通Skillと導入元を確認する | [Skill一覧](skills.json)、[Skillの独自調整](docs/skill-adjustments.md) |
| 定期更新の仕組みを確認する | [更新の仕様](UPDATE_CHECKS.md) |
| 実際にエージェントが利用できるか確認する | [実行時の確認項目](evaluation.md) |

## 設計の考え方

- 共通の指示は一つにまとめ、各エージェントから参照します。Codexなどの設定ファイルを別々に編集しません。
- 共通Skillは `~/.agents/skills/` に置きます。`skills.json` はその一覧と導入元を記録します。
- エージェントは各プロジェクトから起動できます。リポジトリ固有の `AGENTS.md`、技術選定、MCPや権限設定は必要に応じて各環境に残します。
- Skillは必要な場面で選びます。共通指示、利用者の依頼、プロジェクトの要件を優先し、Skillだけに作業全体を任せません。
- 環境設計を変更したら、関係する文書や一覧を更新し、確認済みの変更をこのリポジトリにコミット・プッシュします。認証情報や関係のない変更は含めません。

これはHome Repoのように共通情報を持ちますが、作業を必ずこのリポジトリから始める方式ではありません。

## このリポジトリで管理するもの

| ファイル | 役割 |
| --- | --- |
| `AGENTS.md` | 共通指示の編集元。各エージェント用のリンクから参照する |
| `skills.json` | 共通Skillの名前、用途、導入元、導入元内のパス、確認済みリビジョン |
| `docs/` | 構成図、復元手順、Skillの独自調整 |
| `check_environment.py` | 指示ファイルのリンク、Skillファイル、Antigravityの設定を確認する |
| `check_skill_updates.py` | Skillの導入元を確認する |
| `auto_update_skills.py` | 条件を満たしたSkillを定期更新する |
| `UPDATE_CHECKS.md` | macOSでの更新間隔、競合時の扱い、確認先 |
| `evaluation.md` | エージェントの実行時確認に使う項目 |

共通Skillの本体はこのリポジトリには含まれません。実体は `~/.agents/skills/` にあり、導入元のライセンスと著作者表示を維持します。認証情報、会話履歴、各プロジェクトのコード、エージェントごとのプラグインやMCPの設定も含まれません。

## Skillの役割

以下は共通環境に導入した46件です。用途に合うSkillを選び、すべてを毎回実行する必要はありません。UI全体の改善には `impeccable`、動きや操作感にはEmilのSkillを優先します。利用者の指示とプロジェクト固有の要件はSkillより優先します。

### UI・デザイン

| Skill | 達成したいこと |
| --- | --- |
| `impeccable` | UI全体の構成、視覚的な品質、操作性を設計・レビュー・改善する |
| `hallmark` | デザインの方向性や生成AIらしい表現を検討する。比較中 |
| `learn-taste` | デザイン修正の理由を整理し、承認された好みを適切な範囲に記録する |
| `web-design-guidelines` | UIコードをWeb Interface Guidelinesと照らして確認する |
| `emil-design-eng` | ホバーや押下など、UIの細部と操作感を整える |
| `apple-design` | Appleの設計思想を参考に操作感や画面を検討する |
| `break-ui` | 長い文字、空データ、極端な数値などによる表示崩れを探す |
| `mobile-native` | モバイルWebのタップ、画面端、入力などの操作感を改善する |
| `pick-ui-library` | 要件に合うUIライブラリを選ぶ。既存のBase UI方針を尊重する |
| `prototype` | 異なるUI案を作り、切り替えて比較する。Emil版 |

### 動き・インタラクション

| Skill | 達成したいこと |
| --- | --- |
| `animate` | Web UIの動きを設計・実装する |
| `animate-expo` | Expo・React Nativeの動きやジェスチャーを実装する |
| `animation-performance` | アニメーションのカクつきや処理負荷を調べる |
| `animation-vocabulary` | イメージに合う動きの用語を探す |
| `choreograph` | 複数要素の動く順序や重なりを設計する |
| `find-animation-opportunities` | 動きを加えると有効な場所を提案する |
| `gestures` | ドラッグやスワイプなどの操作を実装する |
| `improve-animations` | 動きを広く調査し、改善案と優先順位を示す |
| `remove-animations` | 不要な動きを取り除き、操作を軽快にする |
| `review-animations` | 既存の動きの品質と問題点をレビューする |

### 開発・調査

| Skill | 達成したいこと |
| --- | --- |
| `codebase-design` | モジュールの境界やインターフェースを検討する |
| `diagnosing-bugs` | 難しい不具合や性能低下の原因を調べる |
| `code-review` | 変更を要件やプロジェクトの基準に照らしてレビューする |
| `improve-codebase-architecture` | コード構造の改善候補を調査する |
| `tdd` | 選択した作業でテスト駆動開発を進める |
| `pr` | 変更内容と検証結果が伝わるPR本文を書く |
| `retro` | 作業を振り返り、エージェント環境の改善候補を提示する |
| `grilling` | 重要な計画や判断を質問で深掘りする |
| `chief-of-staff` | 目的に合う長期作業の調整を支援する。開発中 |
| `setup-ts-deep-modules` | 必要に応じてTypeScriptのモジュール境界を整備する。開発中 |
| `setup-pre-commit` | 依頼に応じてコミット前のチェックを設定する |
| `ultracite` | プロジェクトのlint・整形設定を尊重しながら品質を確認する |
| `security-audit` | コードを中心にセキュリティ上の問題を調査する |
| `write-swift` | Swiftのコード設計、並行処理、性能などを検討する |

### Web・ツール

| Skill | 達成したいこと |
| --- | --- |
| `modern-web-guidance` | 最新のWeb標準やブラウザー実装を調べる |
| `playwright-cli` | ブラウザーを操作し、画面と操作を確認する |
| `chrome-extensions` | Chrome拡張機能を設計・開発する |
| `ask-sonner` | ReactのSonner通知を導入・調整する |
| `wizard` | 人間が行う必要のある設定操作を案内する |
| `stack-diagram` | システムや技術スタックの構成を図にする |

### 対話・文章

| Skill | 達成したいこと |
| --- | --- |
| `teach` | 作業環境やプロジェクトの文脈に沿って概念を説明する |
| `wait-what` | 伝わらなかった説明を組み立て直す |
| `writing-for-agents` | エージェントが使う指示やSkillを書く |
| `handoff` | 必要なときに作業内容を別のエージェントへ引き継ぐ |
| `to-questionnaire` | 判断に必要な質問票を作る |
| `yomiyasu` | 日本語の文章を読みやすく整える |

`prototype` はEmil版のみを導入しています。上流が明示的な呼び出しを前提とするSkillもあり、各エージェントで自動選択されることは保証されません。実際に使われたかは各セッションで確認します。旧[Skill関係図](docs/skills-map.html)は追加前の14件を示す参考資料です。

導入元と個別のリビジョンは `skills.json` を参照してください。Skillのファイルには独自調整があるため、移行する際は上流を取得した後に[独自調整](docs/skill-adjustments.md)を確認します。

## 構成の確認

```bash
python3 check_environment.py
```

これは設定とファイルの存在を確認するコマンドです。実際に各エージェントが指示やSkillを読み込み、使えるかは別に確認してください。定期更新はMacにログインしているオンライン時に行われ、詳細は [UPDATE_CHECKS.md](UPDATE_CHECKS.md) にあります。

現在のMacでは、このリポジトリのローカルフォルダ名は `~/Workspace/Projects/agent-environment` です。GitHub上のリポジトリ名 `i484-deck` とは異なります。名前を変更する場合は、リンクとLaunchAgentの参照先も確認してください。

## 復元の範囲

別のMacでは、このリポジトリをクローンして [復元手順](docs/restore.md) をエージェントに読ませます。導入元からSkillを再取得し、共通指示のリンク、各エージェントの接続、定期更新を順に確認します。既存の設定がある場合は差分を調査し、勝手に上書きしません。

このリポジトリは環境の設計図です。外部リポジトリの削除や上流の変更があれば、完全に同じファイルを取得できない場合があります。定期更新の信頼済み状態は、復元した内容を確認してから初期化します。復元後の実行確認を終えるまでは、すべてが使えるとは判断しません。
