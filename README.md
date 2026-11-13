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

![共通Skillの役割と関係図](docs/skills-map.png)

図には比較中の `hallmark` はまだ含まれていません。図の矢印は組み合わせの例であり、必須の作業順序ではありません。例えば、`design-taste-frontend`で画面を設計し、必要に応じて`animate`で動きを実装した後、`playwright-cli`で表示や操作を確認できます。デザインの修正から得た好みは`learn-taste`で記録できます。[図のHTML版](docs/skills-map.html)も参照してください。

| 用途 | 共通Skill |
| --- | --- |
| UIの設計・レビューと好みの記録 | `design-taste-frontend`、`hallmark`（比較中）、`learn-taste`、`web-design-guidelines` |
| アニメーションの制作・レビュー・用語 | `animate`、`review-animations`、`animation-vocabulary` |
| 開発方針の検討 | `grilling` |
| Web標準・ブラウザー・拡張機能 | `modern-web-guidance`、`playwright-cli`、`chrome-extensions` |
| セキュリティ監査 | `security-audit` |
| 品質・文章・構成図 | `ultracite`、`yomiyasu`、`stack-diagram` |

一覧の追加・更新や個別のリビジョンは `skills.json` を正とします。Skillのファイルには独自調整があるため、移行する際は上流を取得した後に[独自調整](docs/skill-adjustments.md)を確認します。

## 構成の確認

```bash
python3 check_environment.py
```

これは設定とファイルの存在を確認するコマンドです。実際に各エージェントが指示やSkillを読み込み、使えるかは別に確認してください。定期更新はMacにログインしているオンライン時に行われ、詳細は [UPDATE_CHECKS.md](UPDATE_CHECKS.md) にあります。

現在のMacでは、このリポジトリのローカルフォルダ名は `~/Workspace/Projects/agent-environment` です。GitHub上のリポジトリ名 `i484-deck` とは異なります。名前を変更する場合は、リンクとLaunchAgentの参照先も確認してください。

## 復元の範囲

別のMacでは、このリポジトリをクローンして [復元手順](docs/restore.md) をエージェントに読ませます。導入元からSkillを再取得し、共通指示のリンク、各エージェントの接続、定期更新を順に確認します。既存の設定がある場合は差分を調査し、勝手に上書きしません。

このリポジトリは環境の設計図です。外部リポジトリの削除や上流の変更があれば、完全に同じファイルを取得できない場合があります。定期更新の信頼済み状態は、復元した内容を確認してから初期化します。復元後の実行確認を終えるまでは、すべてが使えるとは判断しません。
