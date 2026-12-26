# TRPGDataStore

Resonite 内の TRPG セッション向け汎用データ保持・同期システム（Model / View 分離アーキテクチャ）。
データ本体を保持する `TRPGDataStore`、複数人 GM/PL 対応の `TRPGPlayerConfig`、全体共有のキャラクター管理パネル `TRPGCharacterPanel`、および連携サンプル View 群で構成されます。

仕様の詳細は [`docs/design.md`](docs/design.md)、`World` DynamicVariable の規約・実装パターンは [`docs/world-dv.md`](docs/world-dv.md) を参照してください。

## アイテム一覧

| アイテム | マニフェスト / Flux | 役割 |
| --- | --- | --- |
| `TRPGDataStore` | `content/store.json` + `flux/StoreCore.pg`, `flux/VariantEvaluator.pg` (`flux/store.flux.json`) | **Data Store (Model)**。ワールドに 1 つ配置。4 階層データ（`ChrGroup → Chr → StatGroup → Stat`）、分割チャットパレット（`Chr → ChrCmd`）、**見た目差分セット（`Chr → ChrVariant`、全 16 演算子による Host 一括自動評価＋優先度カスケード解決＋新規キャラ作成時の HP プリセット 3 種自動付与）**、手番状態（`TurnState`）、二重パス WorldDV（不変 `ById` + 名前パス）、`ByIdMap` 逆引き辞書、CRUD コマンド受付を担当。UIX ゼロ。 |
| `TRPGPlayerConfig` | `content/player-config.json` + `flux/PlayerConfigCore.pg` (`flux/player-config.flux.json`) | **プレイヤー設定パネル**。複数人同時参加対応の GM / 動的 PL 枠管理、セッション内ユーザーピッカー、クライアントローカル編集モード、上端固定の動的縦幅伸縮、`World/TRPG.*` 公開（既存テンプレートワールド規約と後方互換）。 |
| `TRPGCharacterPanel` | `content/panel.json` + `flux/PanelCore.pg`, `flux/FigureCapture.pg`, `flux/FigureOffsetEditor.pg`, `flux/FigureTransfer.pg`, `flux/VariantUI.pg`, `flux/IconCropEditor.pg` (`flux/panel.flux.json`) | **全体共有 2 ペインキャラクター管理パネル (View)**。TopBar アイコンボタン（`Grabbable` ON/OFF・編集モード・ロック）による 3 段階切替、左リスト＆ヘッダへのアクティブ差分アイコン自動反映、キャラヘッダのコマ呼び出しボタン・コマ頭上 HUD 表示切替ボタン（`HUD:ON`/`HUD:OFF`）・**手番サイクルボタン**（`手番:-/未/番/済`）、5 型ステータス、個別ステータス／グループ単位の GM 限定設定＆バッジ、GM 限定のキャラ名 `???` マスク（`HideName`）、スクロール対応メモ、チャットパレット、**「外見」タブ（デフォルト＋優先度順の見た目差分セット選択・16 演算子単一条件編集・セット別アイコン＆正面立ち絵からの任意正方形アイコン切り抜き・10 色状態カラーパレット・4 面図立ち絵 2×2・編集モード限定のセット別 3D アバターフィギュア撮影／プレビュー／XZ ドラッグ＋上下ボタン対応の位置調整エディタ／オフセット反映＆土台上切抜き 4 面図生成／オーブ形式エクスポート＆スナップ式インポート／削除）**、コンパクト `DV` タブ、GM 限定・PL 限定可視性制御。 |
| `TRPGCharacterSheet` | `content/character-sheet.json` + `flux/CharacterSheetCore.pg`, `flux/FigureCapture.pg`, `flux/FigureOffsetEditor.pg`, `flux/FigureTransfer.pg`, `flux/VariantUI.pg`, `flux/IconCropEditor.pg` (`flux/character-sheet.flux.json`) | **手元キャラシ (1 キャラ専用 View)**。`TRPGCharacterPanel` の右ペイン相当（`Grabbable`・編集・ロックアイコン、アクティブアイコン表示、コマ呼び出し・HUD 切替・手番サイクルボタン、5 型ステータス、メモ、チャットパレット、差分セット＋アイコン切り抜き＋4 面図＋3D フィギュア撮影・位置調整・オーブ出力／読込対応の「外見」タブ、`DV` タブ。キャラ複製・削除は除外）を単体パネル化。ヘッダに所属グループ名・色を表示し、`キャラ選択` ピッカー（内に `自分` 自動接続ボタンを搭載）でキャラを切り替え可能。 |
| `TRPGCharacterToken` | `content/token.json` + `flux/TokenCore.pg`, `flux/TokenShapeCollider.pg`, `flux/TokenFigureSync.pg` (`flux/token.flux.json`) | **連携コマ（アクリルスタンド風＋3Dフィギュア＆差分セット自動同期対応）**。ワールドに配置したテンプレート（`World/TRPG.Token.Template`）をパネル／手元キャラシから複製生成（配置先 `World/TRPG.Token.SpawnRoot` = `Root/TRPGTools/Tokens`）。**3 層同心円台座**（グループ色外枠リング＋透過 50% **状態リング**＋透過 50% **手番サークル**[なし:非表示(既定) / 未行動:青 / 手番:緑 / 行動済:黒]）を備え、`EffIconId` / `EffStandingId` / `EffFigureId` の ID ルーティングでアクティブな差分セットを 0-RTT 表示。4 面図立ち絵優先（任意アス比・透過シルエット形状コライダー＆絵の上端 `ShapeTopFrac` 自動検出による頭上 HUD 高さ最適化・90° スナップ・状態カラー乗算ティント）＆アイコンフォールバック・3D フィギュア自動複製同期（土台上面〜上端の円柱コライダー）・頭上 HUD（手番 `番`/`済` バッジ・主要 2 数値ゲージ・中立状態ピル・シート側 `HUD:ON/OFF` 切替）・GM/PL 限定可視性同期・HUD 真上に展開するクイック操作ポップオーバー（`⚙`、手番 4 ボタン含む）を搭載。 |
| `TRPGInitiativeTracker` | `content/initiative.json` + `flux/InitiativeCore.pg` (`flux/initiative.flux.json`) | **イニシアチブ表 (サンプル View)**。`World/TRPG.Chr.List` を走査して指定ステータス名（既定 `イニシアチブ`）で降順ソート表示し、ラウンド／手番送りに連動して各キャラの `TRPGChr/TurnState`（未行動[青]・手番[緑]・行動済[黒]）を自動更新するトラッカー。 |
| `TRPGDesktopHud` | `content/desktop-hud.json` + `flux/DesktopHud.pg`, `flux/HudCardVisual.pg`, `flux/HudBarVisual.pg`, `flux/HudTextVisual.pg`, `flux/HudBadgeVisual.pg` (`flux/desktop-hud*.flux.json`) | **デスクトップ画面固定 HUD ＋ ワールド設置設定パネル (View)**。デスクトップ視点（`PositionAtUser` + `RenderTransformOverride`）上に複数キャラクターの半透明 HUD カードを縦並びで常時オーバーレイ表示。設定パネルから共有の表示キャラ・キャラ別表示項目一覧・項目別カスタマイズ（バー／テキスト／バッジ・色・サイズ・ラベル表示・空/0/偽で非表示・状態カラー上書き・Bool 表示文字）を設定でき、表示位置（2×2 コーナー＋非表示、既定：左上）・全体スケール・右下操作説明パネル表示はユーザーローカル設定。非フォーカス時のカーソルホバー直接操作（F6／自由カーソル）および `Ctrl+Shift+左クリック` フォーカス操作（`空白をCtrl+左クリック` で解除）、キャラアイコン＋ユーザーアイコン/名前表示、手番サイクル＆数値 ±1 直接操作に対応。 |

## ディレクトリ構成

| パス | 用途 |
| --- | --- |
| `scripts/uix_helpers.py` | 共通 UIX ビルダー（ダークネイビー配色、ホバー `ColorDrivers`、自動縮小 + `UIX.Mask` クリップ、スクロール対応メモ欄） |
| `scripts/chr_detail_builders.py` | `TRPGCharacterPanel` / `TRPGCharacterSheet` 共通のキャラクター詳細ペイン・状態・テンプレートビルダー |
| `scripts/gen_workspace.py` | 開発・配置用親スロット `Root/TRPGTools/<Item>` を作成する `content/workspace.json` の生成スクリプト |
| `scripts/gen_*.py` | 各アイテムの `content/*.json` マニフェスト生成スクリプト（Python 3.10+ 標準ライブラリのみ） |
| `scripts/deploy_all.py` | 全アイテムの `apply`・`clean_text_editors.py`・`flux deploy-manifest` を依存順に並列実行する一括デプロイツール（`--clean` / `--jobs` / `--regenerate` / `--items` 対応） |
| `scripts/clean_text_editors.py` | `UIX.TextField.OnAttach()` で自動付与される重複未使用 `TextEditor` の除去と `Undo` / `FinishHandling` 統一（Python 3.10+ + Node.js 22+ ネイティブ `WebSocket`、一括ツリー取得＋`dataModelOperationBatch` 対応） |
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
python3 scripts/gen_desktop_hud.py

resoloop flux check flux/StoreCore.pg --project flux
resoloop flux check flux/VariantEvaluator.pg --project flux
resoloop flux check flux/PlayerConfigCore.pg --project flux
resoloop flux check flux/PanelCore.pg --project flux
resoloop flux check flux/CharacterSheetCore.pg --project flux
resoloop flux check flux/FigureCapture.pg --project flux
resoloop flux check flux/FigureOffsetEditor.pg --project flux
resoloop flux check flux/FigureTransfer.pg --project flux
resoloop flux check flux/VariantUI.pg --project flux
resoloop flux check flux/IconCropEditor.pg --project flux
resoloop flux check flux/TokenCore.pg --project flux
resoloop flux check flux/TokenShapeCollider.pg --project flux
resoloop flux check flux/TokenFigureSync.pg --project flux
resoloop flux check flux/InitiativeCore.pg --project flux
resoloop flux check flux/DesktopHud.pg --project flux
resoloop flux check flux/HudCardVisual.pg --project flux
resoloop flux check flux/HudBarVisual.pg --project flux
resoloop flux check flux/HudTextVisual.pg --project flux
resoloop flux check flux/HudBadgeVisual.pg --project flux

# 2. 一括並列デプロイ（推奨）
#    workspace -> 各アイテム apply (並列) -> clean_text_editors -> Flux deploy-manifest (並列) -> clean_text_editors
python3 scripts/deploy_all.py --jobs 3
# 既存 Root/TRPGTools とローカル state を初期化してクリーン再デプロイする場合:
# python3 scripts/deploy_all.py --clean --jobs 3
# マニフェスト再生成込み・特定アイテムのみの場合:
# python3 scripts/deploy_all.py --regenerate --items panel,character-sheet

# （参考）個別・手動で順番にデプロイする場合:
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
resoloop apply content/desktop-hud.json --brief --json

# TextField.OnAttach() 由来の重複 TextEditor をクローン前に除去
python3 scripts/clean_text_editors.py

resoloop flux deploy-manifest flux/panel.flux.json --json
resoloop flux deploy-manifest flux/character-sheet.flux.json --json
resoloop flux deploy-manifest flux/token.flux.json --json
resoloop flux deploy-manifest flux/initiative.flux.json --json
resoloop flux deploy-manifest flux/desktop-hud-card.flux.json --json
resoloop flux deploy-manifest flux/desktop-hud-bar.flux.json --json
resoloop flux deploy-manifest flux/desktop-hud-text.flux.json --json
resoloop flux deploy-manifest flux/desktop-hud-badge.flux.json --json
resoloop flux deploy-manifest flux/desktop-hud.flux.json --json

# クローン済み行も含めて最終確認
python3 scripts/clean_text_editors.py
```

## 設計・運用上の重要ポイント

- **テンプレート隔離 (`Staging` / `Templates`)**: `TRPGDataStore/Templates`・`Staging` や各 View の `Templates` 親スロットは `ValueCopy<bool>` ドライブで常時非アクティブ（`IsActive = false`）にし、`World` に加えて各アイテムのローカルスペース（`Panel` / `PlayerCfg`）のダミー `DynamicVariableSpace(OnlyDirectBinding=true)` を併設して未複製テンプレートによる汚染・誤バインドを防止しています。
- **インベントリ保存・別ワールド再スポーン耐性**: セッション／UI 一時状態用の `ValueUserOverride` / `ReferenceUserOverride` / `BooleanUserOverrideGather` はすべて `PersistentOverrides: false` とし、`TRPGPlayerConfig` 起動時の不在ユーザー自動掃除・参照再構築および `TRPGCharacterPanel` / `TRPGCharacterSheet` 未接続時のクリア処理を実装しています。
- **Headless と実ユーザーの分離**:
  - 共有ツリーのスロット生成・削除および更新系リクエストは `OnlyForUser = HostUser` に集約し重複生成を防止します。
  - 各クライアント固有の反応（権限同期・`AllowedPLs` 評価・編集モード等）は `FireOnLocalValueChange` / `FireOnLocalObjectChange` または連続 `out` ドライブを使用し、`World/TRPG.LocalRolesRev` でモジュール間の実行順を保証しています。
