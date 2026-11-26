# Skillの独自調整

`skills.json` に記録されたリビジョンのSkillディレクトリと、このMacの共通Skillとの差を記録しています。リビジョンは `skills.json` を参照してください。ここには調整方針を記し、Skill本体のコピーは置きません。復元時は導入元のライセンスと著作者表示を維持してください。

| Skill | 記録済みの導入元との差 |
| --- | --- |
| GSAPの8 Skill | 上流の `LICENSE` を追加。descriptionをGSAPに関係する作業に絞り、`gsap-core`、`gsap-react`、`gsap-scrolltrigger` の無条件のGSAP推奨を、要件と既存の技術選定を尊重する方針に調整。`ui-motion-hub` 経由で自動起動するため `disable-model-invocation: true` を追加 |
| ハブ配下の25 Skill | 常時コンテキスト負荷を抑えつつ名前指定なしで自動発火させるため、ローカルの `disable-model-invocation: true` を追加し、`ui-motion-hub`（Emil派生10件＋GSAP 8件）または `specialty-tools-hub`（`chrome-extensions`, `animate-expo`, `write-swift`, `ask-sonner`, `stack-diagram`, `wizard`, `setup-pre-commit`）から自動読み込みする |
| `impeccable` | 上流の `.agents/skills/impeccable` を配置。上流の `LICENSE` と `NOTICE.md` を追加。常駐Hookは導入せず、必要な機能をエージェントが選ぶ |
| `ultracite` | `SKILL.md` のOxlint推奨表記を2か所から外し、既存のlint・パッケージマネージャー・バックエンドを尊重する `Local usage guidance` を追加。`init`、`upgrade`、`fix` の影響を先に確認する。`LICENSE` を追加 |
| `learn-taste` | `disable-model-invocation: true` を外し、約3回の意味のあるデザイン修正後や大きなUI作業の区切りでの利用をdescriptionと `Local use` に追加。候補は根拠と文脈を保ち、ユーザーが承認した内容のみ記録。既存の文書を優先し、新規 `DESIGN.md` は有用性と承認を条件とする。既存ルールが守られなかった場合も自動的に厳格化せず、根拠を調査する。`LICENSE` を追加 |
| Emilの全Skill | 上流リポジトリの `LICENSE` を追加。`learn-taste` と `review-animations` の調整は個別に確認する |
| `review-animations` | 自動選択を許可するため、上流の `disable-model-invocation: true` を削除 |
| Matt Pocockの全Skill | 上流リポジトリの `LICENSE` を追加。以下の個別調整を確認する |
| `teach`、`wait-what` | 自動選択を許可するため、上流の `disable-model-invocation: true` と `agents/openai.yaml` の自動呼び出し禁止設定を削除 |
| `code-review` | Issue管理先がない場合も依頼・差分・既存指示からレビューできるよう、ローカルの利用指針を追加 |
| `improve-codebase-architecture` | 既存文書を必要に応じて使い、用語集やADRの新規作成を求めないローカルの利用指針を追加。`domain-modeling` は導入しない |
| `chief-of-staff` | Wiki・Issue・定期実行・除外したSkillを必須にしないローカルの利用指針を追加。サブエージェントの利用は実行環境とユーザーの指示に従う |
| `chrome-extensions`、`modern-web-guidance` | `LICENSE` と `UPSTREAM-README.md` を追加。記録した上流ディレクトリ内の既存ファイルに内容差は見つからなかった |
| `security-audit` | 上流リポジトリのMITライセンスを追加。隔離要件を満たせない場合は対象コードを実行せず、未検証として報告する |
| `stack-diagram`、`yomiyasu`、`playwright-cli` | 記録した上流ディレクトリとのファイル内容差は見つからなかった |

この比較はファイル内容を対象とし、将来の上流の取得可能性や実行時の動作を保証するものではありません。上記の説明から独自調整を再実装した場合も、元ファイルとバイト単位で一致するとは限りません。ローカル追加の `README.md`、`VERSION`、`UPSTREAM-README.md` は移行元の情報記録です。必要に応じて導入元から出典とライセンスを確認して再作成してください。

Skillを更新したら、この記録と `skills.json` のリビジョンが引き続き実態に合うか確認します。上流の更新で調整が不要になった場合や衝突した場合は、現在の要件を確認してから変更してください。
