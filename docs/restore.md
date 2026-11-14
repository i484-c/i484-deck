# 別のMacでの復元手順

この文書は、リポジトリを読んだエージェントが利用者と一緒に環境を再構築するための手順です。既存の設定、Skill、認証情報、プロジェクトの変更を上書きしないでください。作業前に対象と差分を調べ、衝突がある場合は選択肢を示してください。パスは新しいMacのホームディレクトリに合わせます。

## 1. リポジトリと前提

1. Git、Python 3、必要なエージェントとネットワークを確認します。GitHubへの認証やブラウザーでの同意は利用者が行います。
2. `i484-deck` を作業場所にクローンします。現行Macのフォルダ名は `agent-environment` ですが、新しいMacで同名にする必要はありません。
3. `AGENTS.md`、`skills.json`、[環境の構成](architecture.md)、[Skillの独自調整](skill-adjustments.md)、`UPDATE_CHECKS.md` と対象エージェントの現行設定を読みます。既存の指示と食い違う場合は調査し、上書きしません。
4. 共通環境に含まれるものと含まれないものを利用者に示します。APIキー、認証、個別MCP、各プロジェクトのコードと設定、会話履歴はこのリポジトリからは復元されません。

## 2. 共通指示

1. `~/.agents/AGENTS.md`、`~/.codex/AGENTS.md`、`~/.gemini/AGENTS.md`、`~/.dsh/AGENTS.md` の存在、内容、リンク先を確認します。
2. 競合がなければ `~/.agents/AGENTS.md` を、このリポジトリ内の `AGENTS.md` にリンクします。各エージェントの3つのパスを `~/.agents/AGENTS.md` にリンクします。親ディレクトリがなければ作成します。
3. 既存ファイルがある場合は勝手に置き換えず、内容と適用範囲を確認します。リンクを作った後は、解決先がこのクローンの `AGENTS.md` であることを確かめます。

## 3. 共通Skill

1. `skills.json` の各項目について、`repository`、`path`、`installed_revision` を確認します。記録されたリビジョンの上流から、該当するSkillディレクトリを `~/.agents/skills/<name>/` に配置します。`name` と上流ディレクトリ名が異なる場合があります。
2. 既存Skillがある場合はファイル全体の差を確認し、勝手に上書きしません。導入元のライセンスと著作者表示を含め、Skillが参照するファイルも揃えます。上流リビジョンが取得できない場合は未復元と報告します。
3. [独自調整](skill-adjustments.md)を確認し、記載された変更を再現します。ローカルに追加されていた出典・ライセンス情報も確認します。この文書は調整の意図を記録したもので、ファイルの完全な複製ではありません。
4. `playwright-cli` はSkillと実行コマンドが別です。必要に応じて `@playwright/cli` と対応するブラウザーを導入し、実際のブラウザー操作で確認します。旧Macで確認したCLIは `0.1.24` です。`modern-web-guidance` は別途 `npx` でCLIを取得するため、SkillのリビジョンだけではCLIの版は固定されません。
5. 比較中の `hallmark` でブラウザー検査を行う場合は、対応するNode.js、ChromeまたはChromium、および `puppeteer-core` が必要です。現行MacではNode.js 22とグローバルの `puppeteer-core` を使用しています。新しい環境では既存の依存関係を確認し、公式の手順を確認したうえで導入し、実際にブラウザー検査が動くか確かめてください。
6. `impeccable` は上流の `LICENSE` と `NOTICE.md` もSkillディレクトリに置きます。Skillの導入とHookの有効化は別で、共通常駐Hookは設定していません。Live機能を使う際は、その時点の起動設定と権限を確認してください。

## 4. 各エージェントとの接続

1. Codex、Antigravity、DSHのそれぞれについて、その時点のバージョンと設定方法を確認します。各ツールのプラグイン、MCP、権限やログインは共通Skillとは別に扱います。
2. Antigravityでは、現行Macの `~/.gemini/config/skills.json` が `~/.agents/skills` を `entries` で参照し、`include_only` に `skills.json` のSkill名を列挙しています。新しいMacでは既存の設定を保持しながら、対応する項目を追加します。
3. 共通指示とSkillを参照するよう各エージェントを設定し、新しいセッションを開始します。設定ファイルやリンクがあることと、実際に読み込まれることは別に確認します。

## 5. 定期更新

1. `UPDATE_CHECKS.md` と `auto_update_skills.py` を確認します。現行MacはLaunchAgentがログイン時と1時間ごとに起動し、成功した確認から72時間が経過していれば更新を試みます。失敗後の再試行間隔は6時間以上です。
2. 新しいMac用の `~/Library/LaunchAgents/local.shared-skill-updates.plist` を作成します。`Label` は `local.shared-skill-updates`、`ProgramArguments` は `/usr/bin/python3` と、このクローン内の `auto_update_skills.py` の絶対パスです。`RunAtLoad` は true、`StartInterval` は3600秒です。標準出力・標準エラーは `~/Library/Logs/` の書き込み可能なログに設定します。既存の同名設定があれば差分を確認します。
3. 更新スクリプトはSkill一覧のハッシュと、各Skillの内容・権限のフィンガープリントを `~/Library/Application Support/SharedSkillUpdates/update-state.json` と照合します。新しいMacにはこの状態ファイルがないため、そのままでは更新を開始できません。復元したSkillの内容、独自調整、ライセンスと一覧を人が確認した後、リポジトリで `python3 initialize_update_state.py --confirm-reviewed` を実行します。このコマンドは既存の状態ファイルを上書きしません。既存の状態ファイルを消したり、未確認のファイルを信頼済みにしたりしないでください。
4. 初期状態を整えた後、利用者の許可した範囲でLaunchAgentを登録し、実行結果、レポートとmacOSの通知設定を確認します。確認できるまでは定期更新が有効だと報告しません。

## 6. 確認と報告

1. このリポジトリで `python3 check_environment.py` を実行し、リンク、Skillファイル、Antigravityの設定を確認します。これは構成検査であり、実行時の証明ではありません。
2. `evaluation.md` に沿って各エージェントで新しいセッションを開き、共通指示とプロジェクト指示の読み込み、関連Skillの利用を小さなテストで確認します。実施したエージェント・バージョン・結果を記録します。
3. 復元済み、未復元、追加の認証や判断が必要なものを分けて報告します。Skill一覧を変更した場合は、確認済みの内容だけをこのリポジトリに記録します。

## エージェントへの依頼例

> このリポジトリの `README.md` と `docs/restore.md` を読み、現在の設定を調査して共通エージェント環境を復元してください。既存の設定は上書きせず、差分や判断が必要な箇所を示してください。最後に各エージェントの実際の読み込みを確認し、できなかったことも報告してください。
