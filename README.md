# i484-deck

Codex、Antigravity、DSH で共有する共通エージェント環境（`AGENTS.md` と共通 Skill 台帳）を管理するリポジトリです。

## 設計方針
- **Thin Harness, Curated Weapons**: モデル性能向上で解決する汎用コーディング補助は増やさず、モデルが素で持たない固有の武器（個人資産・審美基準・実操作ツール）だけを共通層に置きます。
- **フラット構成（上限 20 本・現在 19 本）**: 2 層ハブや上流 Skill への手作業パッチ・自動 3-way merge は持ちません。上限を超える場合は 1-in, 1-out で入れ替えます。
- **上流の再現性とライセンス保護**: GitHub Skill はコミット SHA でピン留めし、`deck.py sync` 時にリポジトリルートの `LICENSE*` / `NOTICE*` も自動コピーします。上流に `disable-model-invocation: true` があり自動発火させたい Skill（`learn-taste` / `review-animations`）のみ、`skills.json` の `"allow_model_invocation": true` で宣言的に解除します。
- **特定スタックはプロジェクト層へ**: GSAP、Expo、Swift、Chrome 拡張、重量級セキュリティ監査などは必要なリポジトリの `.agents/skills/` に配置します（`i484-deck` 自身のメンテ用に `.agents/skills/writing-for-agents/` を配置しています）。

## コマンド

```bash
# 新 Mac 復元・一括同期（シンボリックリンク作成＋未登録 Skill 整理＋Antigravity include_only 同期）
python3 deck.py sync --link --clean

# 環境の整合性チェック（リンク・19/20上限・SKILL.md・Antigravity 設定確認）
python3 deck.py doctor

# 上流の更新確認（読み取り専用・自動書き換えなし）
python3 deck.py check-updates

# ユニットテスト
python3 -m unittest discover -s tests -v
```

## ファイル構成
- `AGENTS.md`: 各エージェントからシンボリックリンクで参照する共通指示（日本語原本）
- `skills.json`: 共通 Skill の唯一の台帳（`source: "local"` は手動管理、`source: "github"` は SHA ピン留め）
- `deck.py`: 標準ライブラリ完結の管理 CLI
- `evaluation.md`: モデル刷新や構成変更時のスモークテスト項目
- `.agents/skills/writing-for-agents/`: `i484-deck` 自身のメンテ専用ローカル Skill
