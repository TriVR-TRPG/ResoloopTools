# TRPGDataStore 設計書

ココフォリアやユドナリウムのような、TRPG システム非依存のキャラクター／ステータス／プレイヤー保持・同期基盤を Resonite 上で構築するための設計書。

## 1. 基本方針

- **Model / View 分離アーキテクチャ**:
  - **Data Store (`TRPGDataStore`)**: UIX ゼロの軽量データ保持アイテム（ワールドに 1 つ配置）。4 階層データ・二重パス WorldDV 公開・逆引き辞書・構造変更コマンド受付・永続化を担う。
  - **Player Config (`TRPGPlayerConfig`)**: 複数人同時参加に対応した独立プレイヤー設定パネル。`World/TRPG.*` 変数群（既存テンプレートワールド規約と後方互換）を公開する。
  - **View (`TRPGCharacterPanel` 他)**: `TRPGDataStore` および `World/TRPG.*` を参照・操作する独立アイテム（全体共有 2 ペイン管理パネル、手元ミニキャラシ、イニシアチブ表、コマなど用途別に複数配置可能）。
- **全体共有パネル方針**:
  - メインパネル `TRPGCharacterPanel` は全体共有パネルとし、GM 限定・PL 限定の可視性要素以外は全ユーザー共通（選択中キャラ・タブ・ロック状態・編集モードは全ユーザー共有）とする。
- **Headless vs 実ユーザーの設計原則**:
  - 構造変更・差分同期のスロット操作は `HostUser` 1 名のみで実行し重複生成を防ぐ。
  - 可視性判定（`World/TRPG.IsGM`, `World/TRPG.IsPL.{n}`）や `AllowedPLs` 判定は、各実クライアント上で `DynamicValueVariableDriver<bool>` および `FireOnLocal*` によりローカル評価する。
- **UIX スタイル・入力安全性**:
  - ダークネイビー基調の統一カラーパレット（`uix_helpers.STYLE`）を採用。
  - 全ボタンに `Button.ColorDrivers`（ホバー／プレス時の視覚変化）を付与。
  - テキスト入力の `TextEditor` は `Undo = true`、`FinishHandling = NullOnWhitespace` に統一し、数値パーサ付き入力（`IntTextEditorParser` / `FloatTextEditorParser`）はリモート更新による Undo 履歴汚染を防ぐため `Undo = false`、`FinishHandling = LeaveAsIs` とする。すべてのスロットで 1 スロット 1 `TextEditor` を維持する。
  - テキスト欄には 1 行縮小フィット＋`UIX.Mask` クリップ（数値入力欄は描画パス最適化のため `AutoSize` のみ）、複数行ステータスは折り返し＋縦縮小＋クリップ、メモ欄は `ScrollRect`＋クリップを適用し、長文による枠外はみ出しを防止する。

---

## 2. `TRPGDataStore`（Data Store / Model）仕様

### 2.1 ルート公開 WorldDV

| 変数名 | 型 | 用途 |
| --- | --- | --- |
| `World/TRPG.Chr.Root` | `Slot` | Data Store ルート（全コマンド `DynamicImpulse` 送信先） |
| `World/TRPG.Chr.List` | `Slot` | グループ一覧親スロット（子スロット＝各 `ChrGroup`） |
| `World/TRPG.Chr.Revision` | `int` | 構造変更（追加・削除・複製・並べ替え）ごとに +1 |
| `World/TRPG.Chr.ListRevision` | `int` | `AllowedPLs` 変更ごとに +1（複数パネル・トラッカー間同期用） |
| `World/TRPG.Chr.CmdRevision` | `int` | `Commands`（チャットパレット）変更ごとに +1（Host 単一ライター再構築用） |
| `World/TRPG.Chr.NextId` | `int` | 不変 ID 採番用カウンタ（永続化） |
| `World/TRPG.Chr.Map.ById` | `SyncRefDictionary<string, Slot>` | 不変 ID → Data スロットの O(1) 逆引き辞書（内部参照はローカル `TRPGChrStore/Map.ById` を使用） |

### 2.2 テンプレート隔離テクニック
- `TRPGDataStore/Templates` および `TRPGDataStore/Staging` は `ValueCopy<bool>` ドライブで常時非アクティブ（`IsActive = false`）とし、ダミーの `DynamicVariableSpace(SpaceName: "World", OnlyDirectBinding: true)` を配置する。
- 全エンティティの `WorldById` / `WorldByName` 公開 `DynamicField` / `DynamicReference` は `OverrideOnLink: false` かつ `HasId`（`Id != ""`）ゲート付きとし、未初期化時および `Staging` 中に本物の `World` スペースを汚染・上書きしない。
- `DuplicateChr` およびカスタム `ChrGroup/Template` からの `AddChr` は `HostUser` へ直列化されたビジーガード付き非同期ワーカーで処理し、`Staging` 内で全子要素の ID 再採番と `FormatDriver` 更新待機後に `Data/Groups` へ `SetParent` する（起動時は `OnStart(OnlyHost=true)` でビジーフラグをリセット）。

### 2.3 4 階層データモデルと二重パス WorldDV

4 階層: `ChrGroup` → `Chr` → `StatGroup` → `Stat`

各階層は自身のローカルスペース（`TRPGChrGroup` / `TRPGChr` / `TRPGChrStatGroup` / `TRPGChrStat`、`OnlyDirectBinding: true`）を持ち、`DynamicField<T>` / `DynamicReference<T>`（すべて `OverrideOnLink: false`）で二重パス公開する：
1. **不変 ID パス（View・安定参照用）**: `World/TRPG.Chr.ById.<Id>.<Field>`（全フィールド公開）
2. **名前パス（外部ツール・人間向け）**: `<Path>.<Field>`（大規模セッションの WorldDV 数削減のため、外部参照用の主要フィールドのみ公開し、内部管理・UI 専用設定フラグはローカル + `ById` のみとする）
   - `<Path>` は親の `Path` + `".List."` + 自身の `SafeName` を `MultiValueTextFormatDriver` で自動連鎖生成（グループ名・キャラ名変更で配下すべての名前パスが自動追従）。

#### 共通フィールド（全 4 階層）
- `Slot : Slot`（自身のスロット参照）
- `Id : string`（不変、`g1`, `c1`, `sg1`, `s1` 等）
- `Name : string`（表示名）
- `SafeName : string`（RTF・記号・空白・改行除去済み。空なら `Id` フォールバック）
- `Path : string`（自身の完全名前パス）
- `Order : long`（単調増加採番による並び順 → Data/View 双方の `OrderOffset` を駆動）
- `Color : colorX`（テーマカラー）

#### 階層別フィールド
- **`ChrGroup`**:
  - `List : Slot`（子 `Chr` 群の親）
  - `Template : Slot`（任意：新規キャラ作成時のテンプレート参照）
- **`Chr`**:
  - `List : Slot`（子 `StatGroup` 群の親）
  - `NameKana : string`, `Url : Uri`, `Image : IAssetProvider<ITexture2D>`, `Memo : string`
  - `Commands : SyncFieldList<string>`（`ValueList<string>.Values` 参照、チャットパレット）
  - `PLNumber : int`（`-1: NPC/未割当`, `0: GM`, `1..n: PLn`）
  - `IsGM : bool`（`PLNumber == 0`）、`IsPC : bool`（`PLNumber != -1 && PLNumber != 0` の自動計算）
  - `User : User`, `UserId : string`, `UserName : string`, `UserIconUrl : Uri`（`PLNumber >= 0` のときのみ `World/TRPG.GM.*` / `World/TRPG.PL.{n}.*` と自動連動。`-1` 時は未接続で `World/TRPG.PL.-1.*` を作らない）
  - `Visibility : int`（`0: Public`, `1: GMOnly`, `2: Restricted`）
  - `IsGMOnly : bool`（`Visibility == 1` の派生フラグ）
  - `AllowedPLs : SyncFieldList<int>`（`ValueList<int>.Values` 参照、`Restricted` 時に閲覧を許可する PL 番号リスト。GM は常に閲覧可）
- **`StatGroup`**:
  - `List : Slot`（子 `Stat` 群の親）
  - `IsGMOnly : bool`
- **`Stat`**（型別 5 テンプレート: `0:int`, `1:string(1行)`, `2:string(複数行)`, `3:bool`, `4:float`）:
  - `Type : int`, `Value : <T>`, `ValueText : string`（全型共通の文字列表現）, `IsGMOnly : bool`
  - 数値型 (`int`/`float`): `Min : <T>`, `Max : <T>`, `ShowMax : bool`, `IsStep10 : bool`, `IsMinStop : bool`, `IsMaxStop : bool`

### 2.4 コマンド API（`World/TRPG.Chr.Root` への `DynamicImpulse`）

| Tag | 引数 (`Slot`) | 動作 |
| --- | --- | --- |
| `TRPGChr/Cmd.AddGroup` | *(なし)* | `ChrGroup` テンプレートを複製・ID 採番・`ById` 登録・`Revision++` |
| `TRPGChr/Cmd.AddChr` | `groupSlot` | 対象グループへ `Chr` 追加（`Template` 設定時はそれを複製し配下 ID も再帰採番）・`Revision++` |
| `TRPGChr/Cmd.DuplicateChr` | `chrSlot` | 既存 `Chr` を丸ごと複製し全子要素の ID を再採番（ビジーガード付き）・`Revision++` |
| `TRPGChr/Cmd.AddStatGroup` | `chrSlot` | 対象キャラへ `StatGroup` 追加・`Revision++` |
| `TRPGChr/Cmd.AddStat.Int` / `.Float` / `.String` / `.Text` / `.Bool` | `statGroupSlot` | 指定型の `Stat` を追加・`Revision++` |
| `TRPGChr/Cmd.MoveUp` / `.MoveDown` | `targetSlot` | 同一親内の隣接スロットと `Order` をスワップ・`Revision++` |
| `TRPGChr/Cmd.Delete` | `targetSlot` | 対象スロットを `DestroySlot`・対象および配下子孫の `ById` キーを再帰掃除・`Revision++` |
| `TRPGChr/Cmd.Sanitize` | `targetSlot` | `Name` をサニタイズして `SafeName` が変化したときのみ更新（べき等、`Revision` は上げない） |
| `TRPGChr/Cmd.BumpListRev` | *(なし)* | `World/TRPG.Chr.ListRevision` を +1（`AllowedPLs` 変更の他 View 通知用） |
| `TRPGChr/Cmd.BumpCmdRev` | *(なし)* | `World/TRPG.Chr.CmdRevision` を +1（`Commands` 変更の Host 再構築通知用） |

---

## 3. `TRPGPlayerConfig`（独立プレイヤー設定パネル）仕様

従来の `TRPGPlayerConfig v1.1` を置き換える独立パネル。

- **複数人同時参加対応**: GM 枠および各 PL 枠（PL1〜PLn）それぞれに複数人が同時に所属可能（`World/TRPG.IsGM`・`World/TRPG.IsPL.{n}` は登録された全ユーザーに対して `true` となる）。1 人が複数枠を兼任することも可能で、退室時は `UserLeft(OnlyHost=true)` で自動解除、再スポーン起動時も `_initHost` でセッション不在ユーザーを自動掃除して `User` 参照・`IconUri`・サマリーを再構築する。
- **動的 PL 枠管理**: `+PL` / `-PL` で PL 枠数を増減可能。`World/TRPG.PL.Count` / `World/TRPG.PL.Revision` / `World/TRPG.LocalRolesRev` を公開し、`TRPGCharacterPanel` 側の PL チップ・`AllowedPLs` チップおよび `PL限定` 可視性が自動追従する。
- **セッション内ユーザーピッカー**: 各枠の `+追加` ボタンからセッション内の実ユーザー一覧（Headless 除外）を開き、任意のユーザーを追加／解除できる。`更新` は Host にシリアライズされる。
- **クライアントローカル編集モード**: TopBar の `編集` / `完了` トグル（`PlayerCfg/IsEditMode`, `ValueUserOverride<bool>`, `PersistentOverrides: false`）により、OFF 時は切替ボタン以外の全操作ボタンを非表示化し、変更系コマンドも `EditMode` でガードする。
- **上端固定・下方向のみの動的縦幅**: PL 枠数やピッカー表示ユーザー数に応じて、連続 `out CanvasSize` / `out CanvasPos` ドライブでパネル上端を固定したまま下方向にのみ伸縮する（横幅 `0.43m`）。
- **追加公開 WorldDV**: 既存規約（`World/TRPG.IsGM`, `IsGM.Any`, `GM.*`, `IsPL`, `IsPL.{n}`, `PL.{n}.*`）に加え、`GM.{Names,Count,UserIds}`, `PL.{n}.{Names,Count,UserIds}`, `PL.{Count,List,Revision}`, `LocalPLNumber`, `LocalRolesRev`（クライアントローカルロール同期完了リビジョン）, `PlayerConfig.Root` を公開。内部参照はローカル `PlayerCfg/GMUserIds`・`PlayerCfg/GMUserNames` を使用し `World` スペース非存在時にも自己完結する。

### 3.1 コマンド API（`World/TRPG.PlayerConfig.Root` への `DynamicImpulse`）

| Tag | 条件 | 動作 |
| --- | --- | --- |
| `TRPGPl/Cmd.AddPL` / `.RemovePL` | `EditMode` | PL 枠の追加／末尾削除（最小 1 枠、`HostUser` に直列化） |
| `TRPGPl/Cmd.ToggleGM` / `.ClearGM` | `EditMode` | ローカルユーザーの GM 参加・離脱／GM 枠クリア |
| `TRPGPl/Cmd.TogglePL` / `.ClearPL` | `EditMode` | `ActionInt` 番の PL 枠へローカルユーザー参加・離脱／クリア |
| `TRPGPl/Cmd.TogglePickedUser` | `EditMode` | 選択中ピッカー対象枠へ任意ユーザー（`ActionUid` / `ActionUname`）を追加・解除 |
| `TRPGPl/Cmd.RefreshUsers` | — | セッション内ユーザー一覧を Host で再構築 |
| `TRPGPl/Cmd.RebuildAll` | — | GM および全 PL 枠のサマリー・`User` 参照を手動再構築 |

---

## 4. View アイテム群

1. **`TRPGCharacterPanel`（全体共有 2 ペイン管理パネル）**
   - **3 段階モード（全員共有）**:
     - **ロック中（ロックボタン ON / `Panel/IsUnlocked = false`）**: 値変更・編集系をすべて停止・非表示にし、キャラ選択・タブ切替・スクロール・グループ折りたたみ・メモ閲覧のみ許可（編集モードは自動で OFF に戻る）。
     - **通常運用 (`IsLocked = false, IsEditMode = false`)**: セッション中の値操作（数値 `±1`/`±10`・現在値および最大値の直接入力・テキスト値・Bool `ON/OFF`・メモ編集）と閲覧操作のみに絞り込み、構造編集系 UI を非表示・読み取り専用化。キャラヘッダもコンパクト表示（`92px`）になる。
     - **編集モード (`IsLocked = false, IsEditMode = true`)**: グループ・キャラ・ステータスグループ・ステータスの追加／並べ替え／クライアント別 0.5 秒ダブルクリック保護付き削除／名称変更（入力変更で自動サニタイズ）／色パレット／アイコン D&D／PL 割当（7 枠以上は水平スクロール対応）／GM 限定の公開設定（`公開` / `GM限定` / `PL限定` + `許可PL` 点灯チップ）／チャットパレット編集が可能。
   - **左リスト＋右ペインの可視性ガード**:
     - `GM限定` / `PL限定` の閲覧制限は左キャラリストだけでなく右ペイン（`DetailRoot`）にも fail-closed 既定値で適用され、キャラ切替時は即座に `SelLocalAllowed` をクリアし権限外クライアントには非公開プレースホルダ（`HiddenPlaceholder`）を表示する。
     - Host の左リスト同期完了後に `LeftViewRev` を進め、`TRPGPlayerConfig` のローカルロール同期完了後に `World/TRPG.LocalRolesRev` を進めることで、`WorldRev` / `PLRev` の順序レースを解消している。
   - **ステータス行 UI**:
     - 3 層カード構造（グループ外枠 → 行カード → 凹み入力枠）で全型の縦列を統一。
     - 数値・小数行は `項目名 → [-1/-10] → 現在値 → [+1/+10] → / 最大値` の並びとし、`±10` ON 時は左右の増減枠を上下 2 分割する。小数の `±1`/`±10` は `PanelCore` で倍精度丸め（小数第 3 位）を行い浮動小数点誤差を防止。
     - 追加ボタンの型カラーは Resonite 標準に準拠（`+数値`: 緑、`+小数`: 青、`+1行`: 赤、`+複数行`: オレンジ、`+真偽`: 紫）。
2. **`TRPGMiniSheet`（手元ミニキャラシ・サンプル）**
   - 対象キャラのグループ名／キャラ名／ステータスグループ名を入力するだけで `World/TRPG.Chr.List.*` に接続し（空入力時は未バインドを維持）、アイコン・名前・主要 3 ステータスとスクロール対応メモを手元で操作できる軽量カード（ProtoFlux ゼロ）。
3. **`TRPGInitiativeTracker`（イニシアチブ表・サンプル）**
   - `World/TRPG.Chr.List` を走査して各キャラの指定ステータス名（既定 `イニシアチブ`、空入力時は自動フォールバック）を読み出し、降順ソート表示＋ラウンド／現在手番の「次へ」送りができる軽量トラッカー。`GM限定` に加え `PL限定`（`AllowedPLs`）のローカル可視性フィルタにも対応。
   - コマンド（`ini_root` 宛 `DynamicImpulse`）: `Init/Cmd.Rebuild`（Host 集約再構築）、`Init/Cmd.Reset`（Round 1 / Turn 0 へリセット＋再構築）、`Init/Cmd.NextTurn`（手番送り）。
