# 環境の構成

## 目的

複数のエージェントとプロジェクトで、共通の指示とSkillを利用します。各プロジェクト固有の判断、コード、設定は、そのプロジェクトに残します。作業は各プロジェクトなど任意の場所から始めます。

```mermaid
flowchart TD
    Repo["i484-deck<br/>共通指示・一覧・復元手順"]
    Shared["~/.agents/AGENTS.md<br/>共通指示へのリンク"]
    Skills["~/.agents/skills/<br/>共通Skillの実体"]
    Codex[Codex]
    Gemini["Antigravity / Gemini"]
    DSH[DSH]
    Project["各プロジェクト<br/>固有のAGENTS.md・設定・コード"]
    Timer["macOS LaunchAgent<br/>定期更新"]
    Upstream["各Skillの導入元"]
    Repo --> Shared
    Shared --> Codex
    Shared --> Gemini
    Shared --> DSH
    Skills --> Codex
    Skills --> Gemini
    Skills --> DSH
    Repo --> Timer
    Timer --> Upstream
    Timer --> Skills
    Codex --> Project
    Gemini --> Project
    DSH --> Project
```

図の矢印は参照・利用関係を表します。実際の読み込み経路はエージェントのバージョンや設定に依存します。

## 現在の保存場所

| 項目 | 保存場所と役割 |
| --- | --- |
| 共通指示 | このリポジトリの `AGENTS.md` が編集元。`~/.agents/AGENTS.md` がそこを参照し、`~/.codex/AGENTS.md`、`~/.gemini/AGENTS.md`、`~/.dsh/AGENTS.md` がさらに参照する |
| 共通Skill | `~/.agents/skills/`。このリポジトリの `skills.json` に導入元、リポジトリ内のパス、確認済みリビジョンを記録する |
| AntigravityのSkill設定 | `~/.gemini/config/skills.json` で共通Skillのディレクトリと対象を指定する |
| 自動更新 | このリポジトリの `auto_update_skills.py` を、`~/Library/LaunchAgents/local.shared-skill-updates.plist` から起動する |
| 更新状態 | `~/Library/Application Support/SharedSkillUpdates/`。導入済みファイルの照合情報やレポートを保持する |
| プロジェクト固有情報 | 各プロジェクトの指示、Skill、技術選定、MCP・権限設定など。必要なものを共通設定に移さない |

現在の共通指示は、UI設計時の `design-taste-frontend` と `learn-taste`、日本語UIでのBudouX、新規個人React製品でのBase UI、プロジェクト固有の `AGENTS.md` などの方針を定めています。詳細は [AGENTS.md](../AGENTS.md) を参照してください。

## Gitと持ち運び

共通指示・一覧・確認用スクリプトはこのリポジトリで管理します。Skill本体やMac側の設定は含まれないため、クローンだけでは環境は復元されません。[復元手順](restore.md)に従い、導入元と独自調整を確認します。外部リポジトリの削除や更新により、記録した版が取得できなくなる可能性があります。
