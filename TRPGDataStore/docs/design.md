# TRPGDataStore 設計書

ココフォリアやユドナリウムのような、TRPG システム非依存のキャラクター／ステータス／プレイヤー保持・同期基盤を Resonite 上で構築するための設計書。

## 1. 基本方針

- **Model / View 分離アーキテクチャ**:
  - **Data Store (`TRPGDataStore`)**: UIX ゼロの軽量データ保持アイテム（ワールドに 1 つ配置）。4 階層データ・二重パス WorldDV 公開・逆引き辞書・構造変更コマンド受付・永続化を担う。
  - **Player Config (`TRPGPlayerConfig`)**: 複数人同時参加に対応した独立プレイヤー設定パネル。`World/TRPG.*` 変数群（既存テンプレートワールド規約と後方互換）を公開する。
  - **View (`TRPGCharacterPanel` 他)**: `TRPGDataStore` および `World/TRPG.*` を参照・操作する独立アイテム（全体共有 2 ペイン管理パネル、手元キャラシ、イニシアチブ表、コマなど用途別に複数配置可能）。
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
| `World/TRPG.Chr.Revision` | `int` | 構造変更（追加・削除・複製・並べ替え、チャットパレット行含む）ごとに +1 |
| `World/TRPG.Chr.ListRevision` | `int` | `AllowedPLs` 変更ごとに +1（複数パネル・トラッカー間同期用） |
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
  - `NameKana : string`, `Url : Uri`, `Image : IAssetProvider<ITexture2D>`（正方形アイコン画像）, `StandingImage : IAssetProvider<ITexture2D>`（正面立ち絵）, `StandingImageBack : IAssetProvider<ITexture2D>`（背面立ち絵）, `StandingImageLeft : IAssetProvider<ITexture2D>`（キャラ左手側立ち絵）, `StandingImageRight : IAssetProvider<ITexture2D>`（キャラ右手側立ち絵）, `Memo : string`
  - `CommandList : Slot`（子 `ChrCmd` 群の親、チャットパレット）
  - `PLNumber : int`（`-1: NPC/未割当`, `0: GM`, `1..n: PLn`）
  - `IsGM : bool`（`PLNumber == 0`）、`IsPC : bool`（`PLNumber != -1 && PLNumber != 0` の自動計算）
  - `User : User`, `UserId : string`, `UserName : string`, `UserIconUrl : Uri`（`PLNumber >= 0` のときのみ `World/TRPG.GM.*` / `World/TRPG.PL.{n}.*` と自動連動。`-1` 時は未接続で `World/TRPG.PL.-1.*` を作らない）
  - `Visibility : int`（`0: Public`, `1: GMOnly`, `2: Restricted`）
  - `IsGMOnly : bool`（`Visibility == 1` の派生フラグ）
  - `HideName : bool`（`true` 時、非 GM ユーザーへキャラ名を `???` 表示しカナも隠蔽。GM には本名＋`???` バッジを表示）
  - `HideTokenHud : bool`（`true` 時、連携コマ `TRPGCharacterToken` の頭上パネル `OverheadPivot` を非表示にする。既定 `false`）
  - `AllowedPLs : SyncFieldList<int>`（`ValueList<int>.Values` 参照、`Restricted` 時に閲覧を許可する PL 番号リスト。GM は常に閲覧可）
- **`ChrCmd`**（チャットパレット行、ローカル空間 `TRPGChrCmd` + `ById` 公開のみ）:
  - `Slot : Slot`, `Id : string`（`cm1`, `cm2`, ...）, `Order : long`（`OrderOffset` 駆動）
  - `Command : string`（前半：ダイス式／コマンド本体）, `Label : string`（後半：`【〇〇】` 部分のラベル）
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
| `TRPGChr/Cmd.AddCommand` | `chrSlot` | 対象キャラの `CommandList` へ `ChrCmd` 追加・`ById` 登録・クライアント別 `TRPGChrStore/LastCreated` へ返却・`Revision++` |
| `TRPGChr/Cmd.AddStat.Int` / `.Float` / `.String` / `.Text` / `.Bool` | `statGroupSlot` | 指定型の `Stat` を追加・`Revision++` |
| `TRPGChr/Cmd.MoveUp` / `.MoveDown` | `targetSlot` | 同一親内の隣接スロットと `Order` をスワップ（`ChrGroup` / `Chr` / `StatGroup` / `Stat` / `ChrCmd` 共通）・`Revision++` |
| `TRPGChr/Cmd.Delete` | `targetSlot` | 対象スロットを `DestroySlot`・対象および配下子孫（`ChrCmd` 含む）の `ById` キーを再帰掃除・`Revision++` |
| `TRPGChr/Cmd.Sanitize` | `targetSlot` | `Name` をサニタイズして `SafeName` が変化したときのみ更新（べき等、`Revision` は上げない、`ChrCmd` は対象外） |
| `TRPGChr/Cmd.BumpListRev` | *(なし)* | `World/TRPG.Chr.ListRevision` を +1（`AllowedPLs` 変更の他 View 通知用） |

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
   - **TopBar アイコンボタン（両パネル共通）**: `Grabbable` ON/OFF（手／斜線付き手、ロック中も操作可）・編集モード（鉛筆）・ロック（開いた鍵／閉じた鍵）の正方形アイコンボタン（`assets/icons/*.png` をマニフェスト `assets` 経由でインポート）を配置。右ペインのキャラヘッダにはコマ呼び出しアイコンボタン（`BtnSpawnToken` → `Panel/Sel.SpawnToken`、ロック時は非表示）およびコマ頭上パネル表示切替ボタン（`BtnTokenHud`：`HUD:ON` / `HUD:OFF`、`HideTokenHud` を双方向同期、ロック解除中なら編集モード OFF でも操作可）を配置し、タブバーは `ステータス` / `メモ` / `チャットパレット` / `立ち絵`（`正面`・`背面`・`左`・`右` の 4 面図 2×2 グリッド、各枠任意アス比プレビュー＋編集モード時 D&D 登録・右上 `×` 削除ボタン、キャラ切替隔離 `StandingHost`） / コンパクト固定幅 `DV` の 5 タブ構成としている。
   - **3 段階モード（全員共有）**:
     - **ロック中（ロックボタン ON / `Panel/IsUnlocked = false`）**: 値変更・編集系をすべて停止・非表示にし、キャラ選択・タブ切替・スクロール・グループ折りたたみ・メモ閲覧のみ許可（編集モードは自動で OFF に戻る）。
     - **通常運用 (`IsLocked = false, IsEditMode = false`)**: セッション中の値操作（数値 `±1`/`±10`・現在値および最大値の直接入力・テキスト値・Bool `ON/OFF`・メモ編集・GM 限定のキャラ名 `???` トグル）と閲覧操作のみに絞り込み、構造編集系 UI を非表示・読み取り専用化。キャラヘッダもコンパクト表示（`92px`）になる。
     - **編集モード (`IsLocked = false, IsEditMode = true`)**: グループ・キャラ・ステータスグループ・ステータスの追加／並べ替え／クライアント別 0.5 秒ダブルクリック保護付き削除／名称変更（入力変更で自動サニタイズ）／色パレット／アイコン D&D／PL 割当（7 枠以上は水平スクロール対応）／GM 限定の公開設定（`公開` / `GM限定` / `PL限定` + `許可PL` 点灯チップ、個別ステータス／ステータスグループの `GM` 限定トグル。通常モードでも GM には `GM限定` バッジ、ロック中は `???` バッジを表示）／チャットパレット（コマンドと `【ラベル】` の 2 分割データ追加・インライン直接編集・並べ替え・0.5 秒保護削除）が可能。通常モードでは空ラベルの `【】` を自動で非表示化する。
   - **左リスト＋右ペインの可視性ガード**:
     - `GM限定` / `PL限定` の閲覧制限は左キャラリストだけでなく右ペイン（`DetailRoot`）にも fail-closed 既定値で適用され、キャラ切替時は即座に `SelLocalAllowed` をクリアし権限外クライアントには非公開プレースホルダ（`HiddenPlaceholder`）を表示する。
     - Host の左リスト同期完了後に `LeftViewRev` を進め、`TRPGPlayerConfig` のローカルロール同期完了後に `World/TRPG.LocalRolesRev` を進めることで、`WorldRev` / `PLRev` の順序レースを解消している。
   - **ステータス行 UI**:
     - 3 層カード構造（グループ外枠 → 行カード → 凹み入力枠）で全型の縦列を統一。
     - 数値・小数行は `項目名 → [-1/-10] → 現在値 → [+1/+10] → / 最大値` の並びとし、`±10` ON 時は左右の増減枠を上下 2 分割する。小数の `±1`/`±10` は `PanelCore` で倍精度丸め（小数第 3 位）を行い浮動小数点誤差を防止。
     - 追加ボタンの型カラーは Resonite 標準に準拠（`+数値`: 緑、`+小数`: 青、`+1行`: 赤、`+複数行`: オレンジ、`+真偽`: 紫）。
2. **`TRPGCharacterSheet`（手元キャラシ・1 キャラ専用 View）**
   - `TRPGCharacterPanel` の右ペイン相当（TopBar アイコン群：`Grabbable` ON/OFF・編集モード・ロック、ヘッダ・角丸マスク付きアイコン D&D／削除、PL 割当・公開設定・色変更、5 型ステータスとステータスグループの追加・並べ替え・削除、メモ、チャットパレット、任意アス比対応の「立ち絵」タブ、コンパクト `DV` タブ）を 1 キャラ用の単体パネル（幅 `0.74m` × 高さ `0.84m`）として切り出したアイテム。手元シートからの誤操作を防ぐため、キャラ単位の `複製` / `削除` ボタンは意図的に省略している。
   - **ヘッダ表示**: TopBar のタイトルおよび左アクセントバーには選択中キャラの所属グループ名（`ChrGroup/Name`）およびグループ色（`ChrGroup/Color`）を自動反映する（未選択時・権限外の非公開キャラ選択時は既定の「手元キャラシ」表示を維持）。
   - **キャラ選択手段**:
     - `キャラ選択` ボタン: 読み取り専用のグループ／キャラ一覧オーバーレイピッカーを開き、任意のキャラを選択すると即座にシートへ切り替えてピッカーを閉じる（`GM限定` / `PL限定` のローカル可視性フィルタ付き）。
     - ピッカー内の `自分` ボタン (`Panel/Cmd.SelectMyChr`): 押したクライアント自身の `World/TRPG.IsPL.{n}` / `World/TRPG.IsGM` と `TRPGChr/PLNumber` および閲覧権限（`Visibility` / `AllowedPLs`）を照合し、担当キャラへ自動接続してピッカーを閉じる（PC 担当優先、無ければ GM 担当へフォールバック、複数該当時は押すたびにサイクル）。
   - **シート単位の独立共有状態**: 各シートが `DynamicVariableSpace("Panel", OnlyDirectBinding=true)` で隔離されているため、ワールド内に複数枚配置しても互いに干渉せず、かつ 1 枚のシート内では選択中キャラ・タブ・ロック・編集モード・ピッカー開閉が共有される（他プレイヤーへ手渡して見せる用途に対応）。ロック ON 時は 0-RTT でピッカーと編集 UI を閉じ、Host 側でも `IsEditMode` と `IsPickerOpen` を自動解除して `キャラ選択` ボタンを非表示化する（`Grabbable` アイコンはロック中も操作可能）。
   - 削除されたキャラ ID を参照していた場合は他キャラへ勝手に切り替えず未選択状態へ戻す。
3. **`TRPGCharacterToken`（連携コマ・アクリルスタンド風）**
   - **配置・生成方式（`World/TRPG.Token.Template` / `World/TRPG.Token.SpawnRoot`）**:
     - `TRPGTools/CharacterToken/TRPGCharacterToken` は `Token/IsTemplate = true` のテンプレートとして `World/TRPG.Token.Template` を公開する（複製後の実体では `Token/IsTemplate = false` となり WorldDV 名を自動で空にして衝突を防止）。
     - `TRPGCharacterPanel` / `TRPGCharacterSheet` のキャラヘッダにあるコマ呼び出しボタン（`Panel/Sel.SpawnToken`、閲覧権限・ロック解除チェック付き）を押すと、`World/TRPG.Token.Template` を `World/TRPG.Token.SpawnRoot`（`Root/TRPGTools/Tokens`、未設定時は `RootSlot`）へ複製して `SetSlotActiveSelf(true)` で有効化し、パネル正面（ローカル `(0, -0.12, -0.35)`）へ配置して `Token/IsTemplate = false`・`Token/ChrId = SelectedChrId`・`Token/BillboardArt = false` を書き込む（立ち絵の有無に関わらず既定でビルボード OFF）。
   - **3D 形状・4 面図立ち絵優先＋アイコンフォールバック**:
     - 半透明ダークネイビーの円形ベース（径 `0.19m`、`PBS_Metallic` `BlendMode=Alpha`, `alpha=0.45`, `RenderQueue=2990` で足元の盤面やグリッドが透過）＋**所属グループ色（`ChrGroup/Color`）連動の半透明トーラスリング（`BlendMode=Alpha`, 通常 `alpha=0.75` / 非公開時 `0.42`, `RenderQueue=2995`）**＋表裏キャラクター画像クワッド（片面描画・Z-fighting 回避オフセット）。`Grabbable(Scalable=true)` により盤面上で掴んで移動・リサイズ可能。
     - **立ち絵あり (`StandingImage != null`)**: `AcrylicFrame` と `ArtBg` を非表示にし、`TextureSizeDriver(DriveMode=UnitHeight, Ratio=[0.28,0.28], MaxSize=[0.28,0.28])` で表示中の立ち絵の任意アス比に合わせて透過立ち絵をそのまま表示（高さ基準 `0.28m`・横幅上限 `0.28m`、表裏 Z 間隔 `±0.5mm`）。`StandeePivot`・頭上 HUD（`OverheadPivot`）の位置とサイズもすべて 0-RTT で自動追従し、HUD アクセントおよび立ち絵の色味でキャラ色／HP エフェクトを表現する。
     - **4 面図 90° スナップ表示（`BillboardArt == false` かつ 2 面以上設定時）**: `StandeeLookRef` のローカル回転から `LocalUser` への水平方向 `(vx, vz)` を 0-RTT でクライアントローカル計算し、板の向きを前後左右の 4 方向（`0°` / `-90°` / `180°` / `+90°`）に 90° 刻みでスナップして該当面の立ち絵へ切り替える（`BillboardArt == true` 時は常に正面をビルボード表示）。左右はキャラ視点基準（キャラの左手側＝`+X` で `左`、キャラの右手側＝`-X` で `右`）。左右のどちらか一方しか設定されていない場合は、反対側で `TextureScale.X = -1, TextureOffset.X = 1` により自動で左右反転表示する（背面未設定時は正面を反転表示）。各面のテクスチャは `ITexture2DAssetMetadata` で事前ロードし、切替時の白抜けを防止する。
     - **立ち絵の形状合わせコライダー (`TokenShapeCollider.pg`)**:
       - 立ち絵の透過余白で誤って掴んだりクリックしたりしないよう、独立 ProtoFlux モジュール `TokenShapeCollider` により画像の不透明シルエットに合わせた `BoxArrayMesh` + `MeshCollider`（`ArtShapeCollider`、スケールを `[ArtW, ArtH, 1.0]` に 0-RTT 追従・厚さ `0.012m`）を自動生成する。
       - 実クライアント（`UserHeadOutputDevice != Headless`）1 名が分散先着ロック（`BuilderUser` + 8 秒タイムアウト）を取得し、台座内部の不可視マイクロブース（`ProbeBooth`、`ValueUserOverride<bool>` で撮影クライアントのみ数フレーム有効・`SelectiveRender`・`Orthographic`・`ClearColor=(0,0,0,0)`）で `32×32` 透過 PNG（`Cutout`, `AlphaCutoff=0.08`）を撮影→`StaticTexture2D(Readable=true)` + `AssetLoader<Texture2D>` で読み込み→水平スキャンライン RLE 圧縮で連続不透明スパンを `BoxArrayMesh` の `Points`/`Sizes` へ格納して全クライアントに同期する（完了後に一時 URL・ブース・ロックを即時解放）。
       - 生成完了まで、または立ち絵クリア／未ロード／ヘッドレスのみ／全透明画像時は 0-RTT で通常の `BoxCollider`（`ArtCollider`）へ自動フォールバックし、立ち絵解除・テンプレート時は Host 側で配列を自動クリアして常に掴める状態を保証する（設定パネルの `更新` ボタンで手動再スキャンも可能）。
     - **立ち絵なし（アイコンフォールバック）**: 従来通り厚さ `4mm` アクリルフレーム（`0.164×0.164×0.004m`、キャラ色／HP エフェクト連動）＋暗背景パネル＋正方形アイコン画像（`0.152×0.152m`、表裏 Z 間隔 `±2.4mm`）および `BoxCollider` を表示する。
     - **3D アバターフィギュア同期表示（`TokenFigureSync.pg` / 撮影はパネル＆キャラシの立ち絵タブ）**:
       - **外部隔離＋キャラデータ同期（`World/TRPG.Figure.Root`）**: 撮影・位置調整・削除・4 面図生成 UI はコマには持たせず、`TRPGCharacterPanel` / `TRPGCharacterSheet` 共通の「立ち絵」タブ下部（`Figure3DBar`、ロック解除中かつ閲覧可能時に操作可）へ集約し、共通 ProtoFlux モジュール `FigureCapture.pg` / `FigureOffsetEditor.pg` で処理する。撮影した 3D フィギュア原本（非アクティブ・使い捨て `ObjectRoot` 隔離）は `TRPGDataStore` 外の専用コンテナ（`Root/TRPGTools/Figures` = `World/TRPG.Figure.Root`、未設定時は `RootSlot`）に格納し、`TRPGDataStore` 側の `Chr` には参照と正規化メタ情報（`FigureSlot`, `FigurePreview`, `FigureRev`, `FigureHeight`, `FigureBoxSize`, `FigureBoxCenter`, `FigureOffset`）および純粋 2D PNG 格納用の `GeneratedTex`（`TexPreview`, `TexIcon`, `TexFront`, `TexBack`, `TexLeft`, `TexRight`）を保持・同期する。これにより、他人の `SimpleAvatarProtection` が `TRPGDataStore` のインベントリ保存（`ItemHelper.CanSave`）を阻害せず、生成されたアイコン・4 面図立ち絵は 2D 画像として次回セッションへそのまま持ち越せる。
       - **パネル起動の専用 3D 位置調整エディタ（XZ 水平前後左右専用・上下 Y ロック）**:
         - コマには調整 UI を内蔵せず、管理パネル／手元キャラシの立ち絵タブ下部にある「`位置調整`」ボタン（`Panel/Cmd.ToggleOffsetEditor`、3D フィギュア設定済かつロック解除時のみ表示）から、パネル手前に独立した専用エディタ（`OffsetEditorTemplate` → `Root/TRPGTools/Figures` 配下に展開、`Grabbable` で自由に持ち運び・拡大可能）をポップアップ表示する。
         - エディタ上段にはコマと同デザインのプレビュー台座（中心十字ガイド＋正面 `-Z` マーカー＋キャラ色リング）と 3D フィギュア複製が載り、モデル自体に `Slider(Range=[0.40, 0.0, 0.40], DontDrive=true)` を付与して**VR／デスクトップから直接掴んで前後左右（XZ 平面のみ、上下 Y は完全ロック）へドラッグ**できる。下段の操作パネルでは現在オフセット値（`Float3ToFloat2SwizzleDriver` によるリアルタイム表示）・十字微調整ボタン（`↑ 奥` / `↓ 手前` / `← 左` / `→ 右`、5mm 刻み）・`中央 (0)` リセット・`×` 閉じるを提供する。
         - 調整結果は `DynamicField<float3>` 経由で `World/TRPG.Chr.ById.<id>.FigureOffset` へリアルタイム同期され、盤面上の同一キャラの全コマ（`FigureOffsetPivot` および `FigureCollider`）へ 0-RTT で即時反映される。新規撮影・3D 削除時は自動で `(0, 0, 0)` へリセットされ、キャラ切替・ロック・撮影開始・削除・セッション起動時にはエディタを自動クローズする。
       - **3D フィギュアプレビュー写真＆アイコン／4 面図立ち絵の自動・手動生成**:
         - 3D フィギュア撮影完了直後、地下オフスクリーン撮影ブース（`PhotoBoothTemplate`、平行投影透過 `Camera` + `SelectiveRender` + 3 灯ローカル `PointLight`）で `512×512` 透過 PNG の正面プレビュー写真を自動撮影し、立ち絵タブ下部の `84×84` サムネイル枠（`FigurePreview`）に表示する。
         - 撮影時点でそのキャラの立ち絵 4 面（`正面`/`背面`/`左`/`右`）がすべて未設定の場合は、続けて背面・左・右も自動撮影して 4 面図立ち絵へ自動登録する（1 面でも既存の立ち絵がある場合は上書きせずプレビューのみ更新）。
         - 撮影時点でそのキャラのアイコン画像（`TRPGChr/Image`）も未設定の場合は、`256×256` 透過 PNG のアイコンを自動撮影して登録する（縦長ヒューマノイド形状では胸〜頭頂のバストアップ顔寄り構図、横長・コンパクト形状では全体正面構図へ自動切替。既にアイコンが設定されている場合は上書きしない）。
         - 3D フィギュア設定済の状態で「`4面図生成`」（`Panel/Cmd.GenStandingFromFigure`）ボタンを押すと、保存済み 3D フィギュアから 4 面図立ち絵を手動で生成・上書きできる（アイコンは維持）。これにより、`3D削除` や保護付きアバター所有者の退室時にもコマが自動生成された 4 面図立ち絵の 2D アクスタへシームレスにフォールバックする。
       - **5 秒カウントダウン＆全身プレビューミラー・水平視点ガイド・撮影中パネル一時非表示**: 「`3D撮影 (5秒)`」を押すと、撮影者ローカルのみに表示される全身ミラー（`CameraPortal(Mode=Mirror)` + `RenderTextureProvider` + `ReflectionMaterial`、身長に合わせてサイズ・距離を自動調整）と、目線の高さにリアルタイム追従する半透明の水平視点・正面ガイドライン（黄色ライン＋中央レティクル）およびカウントダウンバナーがユーザー正面に 5 秒間出現する。また、ボタンを押したパネル自身の `pnl_canvas` をカウントダウン〜ベイク完了まで撮影者ローカルのみ自動で一時非表示（`PanelCanvasActive` → `ValueMultiDriver<bool>`）にし、ミラーが UIX パネルの向こう側へ隠れるのを防ぐ（完了後に自動再表示）。
       - **2 パス静止ベイクによるポーズ保持＋マテリアル独立化**:
         1. カウントダウン終了と同時にミラーを破棄し、撮影者アバター配下のシステム視覚要素（`Laser`・`Toolshelf Anchor`・`Badges`・`Icon Badges`・`Voice Range Visual`）を 0 フレーム一時非表示にしたうえで、生のアバターを直接 `BakeMeshes(DestroyOriginal=false)` して撮影瞬間の VRIK ポーズ・表情ブレンドシェイプ・揺れ物・手持ちアイテムを静止メッシュ化する（非ヒューマノイドアバターにも対応）。
         2. 0 フレーム同期で生アバターと一時合成複製してマテリアル・テクスチャ参照をリマップし、2 回目の `BakeMeshes(DestroyOriginal=true)`（`Slot.DestroyPreservingAssets`）で使用中マテリアル・テクスチャのみを抽出、`Assets`（`StaticMesh`）ごと自己完結した `BakedFigure` にまとめ、撮影時の `HeadSlot` 水平前方ベクトルを台座正面マーカー（`-Z`）へ自動整列・サイズ正規化（高さ最大 `0.28m`・XZ 幅最大 `0.36m`）・足元接地したうえで非アクティブ原本として格納する。これにより**撮影後に元アバターを着替え・削除してもコマのマテリアル・テクスチャが消えない**。
       - **複数コマ自動同期・退室／削除時 2D 自動復帰**: コマ側は軽量な同期専用モジュール `TokenFigureSync.pg` のみを持ち、`World/TRPG.Chr.ById.<id>.Figure*` をライブ購読する。Host が原本をコマの使い捨て `FigureIsolator`（`ObjectRoot` 付き）へ複製し原本の `LocalTransform` をコピーして表示するため、同一キャラの複数コマが一斉に同期更新され、`3D削除`・キャラ削除・保護付きアバター所有者の退室時には自動で 2D 立ち絵／アイコン表示へ復帰する（3D 表示中は 2D 立ち絵・フレーム・2D 形状コライダーを停止し、`FigureCollider`・頭上 HUD 高さ・台座正面マーカーを自動連動）。
   - **頭上 HUD（常時ビルボード・動的カード高・シート側表示切替）**: `LookAtUser(TargetAtLocalUser=true, Invert=true, AroundAxis=true, Axis=[0,1,0], PositionSource="View")` で常時ローカルユーザー正対。`ContentSizeFitter` により表示行（キャラ名／`HideName` 時 PL へ `???`＆GM へ本名＋`???` バッジ・`済`/`GM`/`PL` バッジ・`⚙` ボタン・中立色の状態ピル・主要 2 数値ゲージ `HP`/`MP` 等）に合わせて下端基準で自動伸縮する。また `World/TRPG.Chr.ById.<id>.HideTokenHud` を 0-RTT ライブ購読しており、管理パネル／手元キャラシの `HUD:ON` / `HUD:OFF` ボタンから `OverheadPivot`（頭上 HUD および設定ポップオーバー）自体を表示・非表示にできる（未接続／テンプレート時は常に表示）。
   - **個別ステータス／グループ `GM限定` 同期**: `Stat1`/`Stat2`/`行動済`/`状態` それぞれについて、自身または親 StatGroup の `IsGMOnly` を 0-RTT ライブ購読し、GM 限定時は PL 側のバー／状態行／行動済表示／クイック操作をすべて非表示＆ガードしつつ、GM には紫の `GM` 印付きで表示する。
   - **4 大ギミック**:
     1. **可視性同期（`Public` / `GM限定` / `PL限定`）**: 権限外ユーザーには `Visual.IsActive = false` で完全非表示（fail-closed）。GM や許可 PL に見えている非公開コマは、台座を**半透明グリーン**（`BaseHidden`）へ切り替え、アクスタ本体（立ち絵・背面パネル・フレーム）も半透明＋`GM`/`PL` バッジを表示して視覚的に識別できる。
     2. **ビルボード切替＆台座正面マーカー**: 頭上 HUD は常時ビルボード、アクスタ本体（`StandeePivot`）の回転は `StandeeLookRef` → `TokenCore.StandeeRot` → `ValueMultiDriver<floatQ>`（`tok_standee_rot_drv`）により設定パネルの `ビルボード: ON/OFF`（`Token/BillboardArt`）で切替可能（OFF 時は 1 面以下なら基準向き `[0,0,0,1]` へリセット、2 面以上の立ち絵設定時は前後左右 4 方向 90° スナップ表示となり、台座上面の内側 `-Z` 寄りに控えめな正面方向マーカー `FrontMarker` を表示）。
     3. **コマ上クイック操作・設定ポップオーバー（`⚙`）**: `ValueUserOverride<bool>` でユーザーローカル開閉。主要 2 数値の `-1`/`+1`（`int`/`float` 両対応・`Min`/`Max` クランプ＋小数第 3 位倍精度丸め、`GM限定` 時は PL 非表示＆ガード）、`行動済` トグル、参照ステータス名 4 枠（`1:`/`2:`/`済:`/`態:`）の直接編集、ステータス名変更後の手動再同期（`更新` → `Token/Cmd.Refresh`）、およびテンプレートでは非表示かつ 0.5 秒ダブルクリック保護付きの `コマを削除` を備える（公開／GM限定／名前 `???` の切替は管理パネル／手元キャラシ側へ集約）。
     4. **HP 残量割合エフェクト＆行動済エフェクト**:
        - **HP (`1:`) 残量割合エフェクト**（最大値表示 ON かつ `Max > 0` のときのみ有効。HP が `GM限定` でも PL にエフェクトのみ表示し、数値は秘匿しつつ負傷・瀕死を視覚伝達）: 50% 超＝キャラ色通常、50% 以下＝黄枠（立ち絵時は黄み＋黄色 HUD アクセント）、25% 以下＝赤枠＋立ち絵赤み、0%＝暗転グレー枠＋立ち絵暗転。
        - **行動済エフェクト**（HP エフェクトと独立して合成）: `行動済 == true`（閲覧可能時）で立ち絵をグレイアウト＋`済` バッジ点灯。
4. **`TRPGInitiativeTracker`（イニシアチブ表・サンプル）**
   - `World/TRPG.Chr.List` を走査して各キャラの指定ステータス名（既定 `イニシアチブ`、空入力時は自動フォールバック）を読み出し、降順ソート表示＋ラウンド／現在手番の「次へ」送りができる軽量トラッカー。`GM限定`・`PL限定`（`AllowedPLs`）のローカル可視性フィルタおよび `HideName`（PL へ `???`、GM へ本名＋`???` バッジ）にも対応。
   - コマンド（`ini_root` 宛 `DynamicImpulse`）: `Init/Cmd.Rebuild`（Host 集約再構築）、`Init/Cmd.Reset`（Round 1 / Turn 0 へリセット＋再構築）、`Init/Cmd.NextTurn`（手番送り）。
