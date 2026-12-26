# TRPGDataStore 開発メモ

- UIX・マニフェストの生成元は `scripts/gen_*.py`（共通ヘルパーは `scripts/uix_helpers.py`、キャラ詳細ペイン共通ビルダーは `scripts/chr_detail_builders.py`）、ProtoFlux のソースは `flux/*.pg`。
- 生成物のコミットとワールドへの反映は [共通ルール](../AGENTS.md) に従う。生成スクリプトに対応する管理対象は `content/*.json`。
- `content/workspace.json` で作成する `Root/TRPGTools/<Item>` 配下に各アイテムを配置し、`Root` 全体のスキャンによるタイムアウトと他アイテムとの干渉を防ぐ。
- `resoloop apply` で `UIX.TextField` を持つアイテムを適用した後は、テンプレート複製前に `python3 scripts/clean_text_editors.py` を実行して `TextField.OnAttach()` が自動追加する重複未使用 `TextEditor` を除去する。
- Headless（ResoniteLink 接続先）は実クライアントと `LocalUser`・`BooleanUserOverrideGather`・`ValueUserOverride` の評価が異なるため、必ず実ユーザー視点の動作を基準に設計・検証する。
- クライアントローカルの反応トリガーには `FireOnValueChange` ではなく `FireOnLocalValueChange` / `FireOnLocalObjectChange`（または連続 `out` ドライブ）を使用する。
