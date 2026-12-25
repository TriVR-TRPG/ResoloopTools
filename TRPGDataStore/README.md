# TRPGDataStore

Resonite 内の TRPG セッション向け汎用データ保持・同期システム（Model / View 分離アーキテクチャ）。
データ本体を保持する `TRPGDataStore`、複数人 GM/PL 対応の `TRPGPlayerConfig`、全体共有のキャラクター管理パネル `TRPGCharacterPanel`、および連携サンプル View 群で構成されます。

仕様の詳細は [`docs/design.md`](docs/design.md)、`World` DynamicVariable の規約・実装パターンは [`docs/world-dv.md`](docs/world-dv.md) を参照してください。

## アイテム一覧

| アイテム | マニフェスト / Flux | 役割 |
| --- | --- | --- |
| `TRPGDataStore` | `content/store.json` + `flux/StoreCore.pg` (`flux/store.flux.json`) | **Data Store (Model)**。ワールドに 1 つ配置。4 階層データ（`ChrGroup → Chr → StatGroup → Stat`）および分割チャットパレット（`Chr → ChrCmd`）、二重パス WorldDV（不変 `ById` + 名前パス）、`ByIdMap` 逆引き辞書、CRUD コマンド受付を担当。UIX ゼロ。 |
| `TRPGPlayerConfig` | `content/player-config.json` + `flux/PlayerConfigCore.pg` (`flux/player-config.flux.json`) | **プレイヤー設定パネル**。複数人同時参加対応の GM / 動的 PL 枠管理、セッション内ユーザーピッカー、クライアントローカル編集モード、上端固定の動的縦幅伸縮、`World/TRPG.*` 公開（既存テンプレートワールド規約と後方互換）。 |
| `TRPGCharacterPanel` | `content/panel.json` + `flux/PanelCore.pg`, `flux/FigureCapture.pg`, `flux/FigureOffsetEditor.pg` (`flux/panel.flux.json`) | **全体共有 2 ペインキャラクター管理パネル (View)**。TopBar アイコンボタン（`Grabbable` ON/OFF・編集モード・ロック）による 3 段階切替、キャラヘッダのコマ呼び出しボタン（`Panel/Sel.SpawnToken`、既定でビルボード OFF 生成）＆コマ頭上 HUD 表示切替ボタン（`HUD:ON`/`HUD:OFF`、`HideTokenHud` 同期）、5 型ステータス（数値・小数・1行・複数行・真偽）、個別ステータス／グループ単位の GM 限定設定＆バッジ、GM 限定のキャラ名 `???` マスク（`HideName`）、スクロール対応メモ、チャットパレット、4 面図対応（`正面`/`背面`/`左`/`右` 2×2 グリッド・任意アス比）＋**3D アバターフィギュア撮影・プレビュー表示・専用 3D 位置調整エディタ（前後左右 XZ 専用ドラッグ＆十字ボタン、全コマ 0-RTT 同期）・アイコン／4 面図自動生成・手動 4 面図生成・削除（5 秒カウントダウン、撮影者ローカル全身プレビューミラー＆半透明水平視点ガイド、撮影中のボタン押下パネル一時非表示、正面自動合わせ、元アバター着替え・削除耐性、外部隔離 `World/TRPG.Figure.Root` 格納、立ち絵／アイコン未設定時の自動撮影）**の「立ち絵」タブ、コンパクト `DV` タブ、GM 限定・PL 限定可視性制御。 |
| `TRPGCharacterSheet` | `content/character-sheet.json` + `flux/CharacterSheetCore.pg`, `flux/FigureCapture.pg`, `flux/FigureOffsetEditor.pg` (`flux/character-sheet.flux.json`) | **手元キャラシ (1 キャラ専用 View)**。`TRPGCharacterPanel` の右ペイン相当（`Grabbable`・編集・ロックアイコン、コマ呼び出し＆コマ頭上 HUD 表示切替ボタン、5 型ステータス、個別ステータス GM 限定＆名前 `???` 同期、アイコン D&D・クリア、メモ、チャットパレット、4 面図＋3D アバターフィギュア撮影・専用 3D 位置調整エディタ対応の「立ち絵」タブ、`DV` タブ。キャラ複製・削除は除外）を単体パネル化。ヘッダに所属グループ名・色を表示し、`キャラ選択` ピッカー（内に `自分` 自動接続ボタンを搭載）でキャラを切り替え可能。 |
| `TRPGCharacterToken` | `content/token.json` + `flux/TokenCore.pg`, `flux/TokenShapeCollider.pg`, `flux/TokenFigureSync.pg` (`flux/token.flux.json`) | **連携コマ（アクリルスタンド風＋3Dフィギュア自動同期対応）**。ワールドに配置したテンプレート（`World/TRPG.Token.Template`）をパネル／手元キャラシから複製生成（配置先 `World/TRPG.Token.SpawnRoot` = `Root/TRPGTools/Tokens`）。半透明ダークネイビー円形台座＆所属グループ色連動の 75% 半透明外枠リング・4 面図立ち絵優先（任意アス比・枠なし透過・ビルボード OFF 時 90° スナップ切替・キャラ視点左右＆片方のみ自動左右反転・頭上 HUD 自動追従・透過シルエット合わせ `BoxArrayMesh`+`MeshCollider` 自動生成＆`BoxCollider` 自動フォールバック）＆アイコンフォールバック（正方形フレーム）・**キャラデータ同期 3D フィギュア表示**（`World/TRPG.Chr.ById.<id>.Figure*` を購読して同一キャラの全コマへ自動複製同期、削除・保護退室時はコマ無傷で 2D 自動復帰）・頭上 HUD（キャラ名／`???` マスク・主要 2 数値ゲージ・中立状態ピル・GM 限定ステータス表示・シートの `HUD:ON`/`HUD:OFF` でパネル自体の表示切替対応）・GM/PL 限定可視性同期（非公開時は半透明グリーン台座＋半透明アクスタ＋バッジ）・ビルボード切替（既定 OFF、OFF 時および 3D フィギュア時は台座正面マーカー表示）・コマ上クイック操作ポップオーバー（`⚙`）・HP 残量割合エフェクト（50%/25%/0%）＆行動済グレイアウトを搭載。 |
| `TRPGInitiativeTracker` | `content/initiative.json` + `flux/InitiativeCore.pg` (`flux/initiative.flux.json`) | **イニシアチブ表 (サンプル View)**。`World/TRPG.Chr.List` を走査して指定ステータス名（既定 `イニシアチブ`）で降順ソート表示し、ラウンド／手番送りを行うトラッカー。 |

## ディレクトリ構成

| パス | 用途 |
| --- | --- |
| `scripts/uix_helpers.py` | 共通 UIX ビルダー（ダークネイビー配色、ホバー `ColorDrivers`、自動縮小 + `UIX.Mask` クリップ、スクロール対応メモ欄） |
| `scripts/chr_detail_builders.py` | `TRPGCharacterPanel` / `TRPGCharacterSheet` 共通のキャラクター詳細ペイン・状態・テンプレートビルダー |
| `scripts/gen_workspace.py` | 開発・配置用親スロット `Root/TRPGTools/<Item>` を作成する `content/workspace.json` の生成スクリプト |
| `scripts/gen_*.py` | 各アイテムの `content/*.json` マニフェスト生成スクリプト（Python 3.10+ 標準ライブラリのみ） |
| `scripts/clean_text_editors.py` | `UIX.TextField.OnAttach()` で自動付与される重複未使用 `TextEditor` の除去と `Undo` / `FinishHandling` 統一（Python 3.10+ + Node.js 22+ ネイティブ `WebSocket`） |
| `assets/icons/*.png` | ボタン用透過 PNG アイコン（`edit` / `lock_open` / `lock_closed` / `grab_on` / `grab_off` / `token` / `settings`） |
| `content/*.json` | ResoLoop 宣言的マニフェスト |
| `flux/*.pg`, `flux/*.flux.json` | ProtoGraph ソースおよび Flux-SDK デプロイマニフェスト |
| `docs/` | 設計書（`design.md`）・WorldDV リファレンス（`world-dv.md`） |

## 開発環境・前提条件

- **Resonite ワールド前提**: ワールドの `Root` スロットに `DynamicVariableSpace`（`SpaceName: "World"`, `OnlyDirectBinding: true`）が配置されていること（`trpg base 3.0` 系テンプレートワールドには標準配置されています）。
- **ツール要件**:
  - **Python 3.10+**（`scripts/gen_*.py` の実行。Windows では `py -3`）
  - **Node.js 22+**（`scripts/clean_text_editors.py` が組み込み `WebSocket` で ResoniteLink へ接続するために使用）
  - **.NET SDK 11**（`DOTNET_ROLL_FORWARD=Major` を推奨）
  - **ResoLoop**（`ResoLoop` .NET ツール、`resoloop --version` で確認）
  - **Flux-SDK**（`Papaltine.FluxSDK` / `flux-sdk` .NET ツール、`resoloop flux status` で確認）
- **プロジェクト設定ファイル（新規クローン時は必須）**:
  - `TRPGDataStore/.resoloop.json`（gitignore 済み）を必ず配置してください。ResoLoop は `.resoloop.json` の位置をプロジェクトルートとして `.resoloop/state/*.json` を出力するため、未作成のまま `resoloop apply content/*.json` を実行すると `content/.resoloop/state/` に保存され、後続の `flux deploy-manifest` や `clean_text_editors.py` が state ファイルを参照できなくなります。
  - 接続先 URL・Managed パスは `.resoloop.json` または環境変数（`RESONITE_LINK_URL` / `RESONITE_MANAGED_DATA_PATH`）で指定します（`clean_text_editors.py` も `RESONITE_LINK_URL` 未設定時は `.resoloop.json` の `resoniteLinkUrl` を読み込みます）：

```json
{
  "resoniteLinkUrl": "ws://127.0.0.1:4242",
  "resoniteManagedDataPath": "/path/to/Resonite/Resonite_Data/Managed"
}
```

## 生成・デプロイ手順

`TRPGDataStore/` ディレクトリ内で実行します（Windows の場合は `python3` を `py -3` に読み替えてください）。

```bash
# 0. .resoloop.json を配置し、接続・環境チェック
export DOTNET_ROLL_FORWARD=Major
# 環境変数で上書きする場合:
# export RESONITE_LINK_URL="ws://127.0.0.1:4242"
# export RESONITE_MANAGED_DATA_PATH="/path/to/Resonite/Resonite_Data/Managed"
resoloop doctor

# 1. マニフェスト再生成 & Flux 構文チェック
python3 scripts/gen_workspace.py
python3 scripts/gen_store.py
python3 scripts/gen_player_config.py
python3 scripts/gen_panel.py
python3 scripts/gen_character_sheet.py
python3 scripts/gen_token.py
python3 scripts/gen_initiative.py

resoloop flux check flux/StoreCore.pg --project flux
resoloop flux check flux/PlayerConfigCore.pg --project flux
resoloop flux check flux/PanelCore.pg --project flux
resoloop flux check flux/CharacterSheetCore.pg --project flux
resoloop flux check flux/FigureCapture.pg --project flux
resoloop flux check flux/FigureOffsetEditor.pg --project flux
resoloop flux check flux/TokenCore.pg --project flux
resoloop flux check flux/TokenShapeCollider.pg --project flux
resoloop flux check flux/TokenFigureSync.pg --project flux
resoloop flux check flux/InitiativeCore.pg --project flux

# 2. 配置先親スロット (Root/TRPGTools/<Item>) と World/TRPG.Token.SpawnRoot を先に作成 → 各アイテムを適用
resoloop apply content/workspace.json --brief --json

resoloop diff content/store.json --brief
resoloop apply content/store.json --brief --json
resoloop flux deploy-manifest flux/store.flux.json --json

resoloop apply content/player-config.json --brief --json
resoloop flux deploy-manifest flux/player-config.flux.json --json

resoloop apply content/panel.json --brief --json
resoloop apply content/character-sheet.json --brief --json
resoloop apply content/token.json --brief --json
resoloop apply content/initiative.json --brief --json

# TextField.OnAttach() 由来の重複 TextEditor をクローン前に除去
python3 scripts/clean_text_editors.py

resoloop flux deploy-manifest flux/panel.flux.json --json
resoloop flux deploy-manifest flux/character-sheet.flux.json --json
resoloop flux deploy-manifest flux/token.flux.json --json
resoloop flux deploy-manifest flux/initiative.flux.json --json

# クローン済み行も含めて最終確認
python3 scripts/clean_text_editors.py
```

## 設計・運用上の重要ポイント

- **テンプレート隔離 (`Staging` / `Templates`)**: `TRPGDataStore/Templates`・`Staging` や各 View の `Templates` 親スロットは `ValueCopy<bool>` ドライブで常時非アクティブ（`IsActive = false`）にし、`World` に加えて各アイテムのローカルスペース（`Panel` / `PlayerCfg`）のダミー `DynamicVariableSpace(OnlyDirectBinding=true)` を併設して未複製テンプレートによる汚染・誤バインドを防止しています。
- **インベントリ保存・別ワールド再スポーン耐性**: セッション／UI 一時状態用の `ValueUserOverride` / `ReferenceUserOverride` / `BooleanUserOverrideGather` はすべて `PersistentOverrides: false` とし、`TRPGPlayerConfig` 起動時の不在ユーザー自動掃除・参照再構築および `TRPGCharacterPanel` / `TRPGCharacterSheet` 未接続時のクリア処理を実装しています。
- **Headless と実ユーザーの分離**:
  - 共有ツリーのスロット生成・削除および更新系リクエストは `OnlyForUser = HostUser` に集約し重複生成を防止します。
  - 各クライアント固有の反応（権限同期・`AllowedPLs` 評価・編集モード等）は `FireOnLocalValueChange` / `FireOnLocalObjectChange` または連続 `out` ドライブを使用し、`World/TRPG.LocalRolesRev` でモジュール間の実行順を保証しています。
