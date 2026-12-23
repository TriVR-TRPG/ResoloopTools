# WorldDV（DynamicVariable）設計・実装リファレンス

TRPG テンプレートワールド（`trpg base 3.0` 系）で標準的に使われている `World` スペースの DynamicVariable 規約、`TRPGPlayerConfig` の内部構造、GM 限定表示スイッチ、および `TRPGCS/5ERPG` × `ステータスシート` による動的 DV 名・数値双方向同期パターンをまとめた資料。

本ツール群の新しい汎用データ基盤（`TRPGDataStore`）および複数人 GM/PL 対応版 `TRPGPlayerConfig` の追加変数・API 仕様については [`design.md`](design.md) を参照してください。

> [!IMPORTANT]
> **Headless と実ユーザーの挙動差に常に注意すること**
> Headless（ResoniteLink 接続先）は、`BooleanUserOverrideGather` / `ValueUserOverride` によるユーザー別評価、`LocalUser`、および `FireOnChange` の `OnlyForUser` などで実クライアントと挙動が大きく異なる。
> 設計・実装・テストでは Headless 視点の値だけで判断せず、**必ず実ユーザー（GM / PL 各クライアント）でどう評価・同期されるかを基準に考えること**。

---

## 1. `World` スペースの基本構造

- `Root` スロットに `DynamicVariableSpace` が配置されている：
  - `SpaceName`: `"World"`
  - `OnlyDirectBinding`: `true`
- **`OnlyDirectBinding: true` のため、参照・定義とも必ず `World/<変数名>` とスペース名を明示すること。**
- `Root` 配下であればどのスロットに置かれた `Dynamic*Variable` / `DynamicField` / `DynamicReference` でも `World/` プレフィックスを付ければ同じ `World` スペースに共有される（実際に `Root`、`Root/WorldDV`、`TRPGPlayerConfig v1.1/System/WorldDV`、`BCDiceManager`、各キャラシ／ステータスシート等に分散配置されている）。

---

## 2. `TRPGPlayerConfig v1.1` が提供する `World/TRPG.*` 変数

配置場所: `Root/trpg base 3.0/Tool/TRPGPlayerConfig v1.1`

### 変数一覧

| 変数名 | 型 | 値のスコープ | 駆動方式・意味 |
| --- | --- | --- | --- |
| `World/TRPG.IsGM` | `bool` | **ユーザーごと（ローカル）** | `BooleanUserOverrideGather`（`Default: false`, `ExcludeHeadless: true`, `CreateOverrideOnWrite: true`）で駆動。ローカルユーザーが GM のときだけ `true` |
| `World/TRPG.IsGM.Any` | `bool` | ワールド共通 | `BooleanUserOverrideGather.Any` を `ValueCopy<bool>`。ワールド内に GM が 1 人以上いるか |
| `World/TRPG.GM` | `User` (`DynamicReferenceVariable<User>`) | ワールド共通 | GM ユーザーへの参照 |
| `World/TRPG.GM.Id` | `string` | ワールド共通 | GM の `UserId`（`CloudUserInfo` 経由） |
| `World/TRPG.GM.Name` | `string` | ワールド共通 | GM の `Username`（`CloudUserInfo` 経由） |
| `World/TRPG.GM.IconUri` | `Uri` | ワールド共通 | GM のアイコン URI（`CloudUserInfo` 経由） |
| `World/TRPG.IsPL` | `bool` | **ユーザーごと（ローカル）** | `ValueUserOverride<bool>`（`Default: false`）。ローカルユーザーが PL かどうか |
| `World/TRPG.IsPL.{n}` | `bool` | **ユーザーごと（ローカル）** | `ValueUserOverride<bool>`（`n = 1, 2, ...`、`PLList` の子順で自動生成）。ローカルユーザーが PL{n} かどうか |
| `World/TRPG.PL.{n}` | `User` | ワールド共通 | PL{n} ユーザーへの参照 |
| `World/TRPG.PL.{n}.Id` | `string` | ワールド共通 | PL{n} の `UserId` |
| `World/TRPG.PL.{n}.Name` | `string` | ワールド共通 | PL{n} の `Username` |
| `World/TRPG.PL.{n}.IconUri` | `Uri` | ワールド共通 | PL{n} のアイコン URI |

### 設計上のポイント
- **ユーザー別フラグの正体**: `DynamicValueVariable<bool>` の `Value` を **`BooleanUserOverrideGather`** / **`ValueUserOverride<bool>`** でドライブすることで、参照側がユーザー比較を書かなくても各クライアント上で自分の権限値（`true`/`false`）として評価される。
- **PL 枠の動的増減**: `PLList` 配下の各スロット（`PL1`, `PL2`, ...）は `CalcNumber`（`IndexOfChild + 1`）と `MultiValueTextFormatDriver` で `World/TRPG.IsPL.{0}` や `World/TRPG.PL.{0}.Name` の `VariableName` を自動生成している。
- **Headless 視点の注意**: `World/TRPG.IsGM` は `ExcludeHeadless: true`, `Default: false` のため、Headless（ResoniteLink）から読んだ生値は常に `false` になる（実ユーザーの GM 設定有無は `World/TRPG.IsGM.Any` や `World/TRPG.GM.Name` 等で確認する）。

---

## 3. GM 限定表示スイッチの実装パターン（`TRPGコマサンプル` 解析）

参照元: `TRPGコマサンプル`（GM 限定表示スイッチ付きコマの実装例）

**ProtoFlux を使わず、コンポーネントのみ**で「GM にだけ見えるコマ」「GM にだけ見える操作スイッチ」「非公開中の見た目変化」を実現している。

### 構成とデータフロー

1. **`TRPGコマサンプル/Visual`（表示対象の親スロット）**
   - `ValueField<bool>`（ローカル GM 判定の受け皿）
   - `DynamicValueVariableDriver<bool>`:
     - `VariableName`: `"World/TRPG.IsGM"`
     - `DefaultValue`: `false`（`TRPGPlayerConfig` 不在ワールドでも非 GM 側＝安全側に倒す）
     - `Target`: 上記 `ValueField<bool>.Value`
   - `MultiBoolConditionDriver`:
     - `Mode`: `"Any"`（論理和: `IsGM || isPublic`）
     - `Target`: `Visual.isActive`
     - `Conditions[0]`: 上記 `ValueField<bool>.Value`（`Invert: false`）
     - `Conditions[1]`: 公開フラグ（`Checkbox2` の状態、`Invert: false`）
2. **`TRPGコマサンプル/Visual/Checkbox2`（`"OnlyGM"` スイッチ UI）**
   - `DynamicValueVariableDriver<bool>`:
     - `VariableName`: `"World/TRPG.IsGM"`, `DefaultValue`: `false`, `Target`: `Checkbox2.isActive`
     - → **スイッチ UI 自体が GM にしか表示されない**（PL から存在が見えず誤操作も防げる）。
   - `UIX.Checkbox.TargetState` が公開フラグ（`true` = 全員公開 / `false` = GM のみ表示）を保持。
3. **GM 向けの視覚フィードバック（台座の切替）**
   - `ValueMultiDriver<bool>`（公開フラグそのまま）→ `Visual/Base/Model/base.isActive`（通常の不透明 `XiexeToonMaterial` 台座）
   - `BooleanValueDriver<bool>`（`TrueValue: false`, `FalseValue: true` で反転）→ `Visual/Base/Model/base-hide.isActive`（半透明グリーンの `UnlitMaterial` 台座）
   - → 非公開中 (`false`) でも GM からはコマが見えるうえ、台座が半透明に変わるため「いま PL から隠れている状態」が一目で分かる。

### 真理値表

| 公開フラグ (`Checkbox2`) | 閲覧者 (`World/TRPG.IsGM`) | `Visual.isActive` | 表示される台座 | `OnlyGM` スイッチ |
| --- | --- | --- | --- | --- |
| `true`（公開） | GM (`true`) | `true` | `base`（通常） | 表示 |
| `true`（公開） | PL (`false`) | `true` | `base`（通常） | 非表示 |
| `false`（GM のみ） | GM (`true`) | `true` | `base-hide`（半透明緑） | 表示 |
| `false`（GM のみ） | PL (`false`) | `false`（完全非表示） | — | 非表示 |

---

## 4. 動的 DV 名と数値双方向同期パターン（`TRPGCS/5ERPG` × `ステータスシート V2.1` 解析）

参照元（パブリックフォルダ `TriVR TRPG/Tool/5E RPG`）:
- `TRPGCS/5ERPG` (`resdb:///a83f75dd34ecec7d199073693c4937efd721f24cbf3e1fe1e34553da82a490a3.brson`)
- `ステータスシート by yoshi1123_ with hamadori V2.1` (`resdb:///a3d4fb43db9d1d47ccdb40663bc730252147bd3efc17e0a47b9d8bb1cca0a8eb.brson`)

複数のキャラクターシートと外部アイテム（ステータスシート等）が同じワールドに複数存在しても衝突せず、かつリアルタイムに数値・文字列・画像を同期できる設計パターン。

### 4.1 動的プレフィックスの命名規約
```text
World/TRPGCSWorldDV.<System>.<PLNameForDV>.<PCNameForDV>.<Tag>.<FieldPath>
例: World/TRPGCSWorldDV.5E.<PL名>.<PC名>.0000.PCStatus.Base.HitPoints.Current
```
- **プレフィックスの構築**:
  - キャラシ側: `MultiValueTextFormatDriver` で `Format: "5E.{0}.{1}.{2}"` → `TRPGCS/Config.WorldDVSettings.Prefix` を作り、さらに `Format: "World/TRPGCSWorldDV.{0}"` → `TRPGCSWorldDV/Prefix` を生成。
  - ステータスシート側: `SyncedTRPGCS` スペース上で `MultiValueTextFormatDriver`（`Format: "World/TRPGCSWorldDV.5E.{0}.{1}.{2}"`）を使い、`Data.PLNameForDV` / `Data.PCNameForDV` / `State.Tag` から `SyncedTRPGCS/State.Prefix` を生成。
- **DV 名サニタイズ（`*NameForDV` の生成）**:
  - 自由入力の PL 名・PC 名には `/`・空白・記号・改行・RichText タグが入り得るため、そのまま DV 名に使うと壊れる。
  - 両アイテムとも ProtoFlux で `StripRTF_Tags` → `ReplaceSubstring(NewLine, "")` → `For` ループで 1 文字ずつ `!(IsSymbol || IsWhiteSpace || IsPunctuation)` の文字のみ抽出・連結して `*NameForDV` に書き込んでいる。
  - 連打対策として `LocalLeakyImpulseBucket` を挟み、実行ユーザー（`FireOnChange.OnlyForUser`）は `IsUserPresent(targetUser) ? targetUser : HostUser` として実ユーザー優先＋不在時フォールバックを実装している。

### 4.2 `VariableName` を動的にドライブする手法
- **`MultiValueTextFormatDriver.Text` で `DynamicField<T>.VariableName` / `DynamicValueVariable<T>.VariableName` / `DynamicReferenceVariableDriver<T>.VariableName` を直接ドライブする**。
  - PL 名・PC 名・Tag のいずれかが変わると、全同期項目の `VariableName` が一斉に書き換わり、自動的に新しい `World/...` 変数へ再バインドされる。
- **スロット階層名からの自動生成（量産テクニック）**:
  - キャラシ側の `DV/World/TRPGCSWorldDV/PCStatus/Ability/Strength/TotalScore` では、`MultiValueTextFormatDriver` の `Sources` に「`TRPGCSWorldDV/Prefix` + 親〜自スロットの `.Name` フィールド群」を接続し、`Format: "{0}.{1}.{2}.{3}.{4}"` で公開側 `DynamicField<int>.VariableName` を生成している。
  - 同じスロット名群から `Format: "TRPGCS/State.PCStatus.5E.{0}.{1}.{2}"` で内部側の `DynamicValueVariable<int>.VariableName` も生成しているため、**スロットを複製して名前を変えるだけで内部変数 ↔ WorldDV のブリッジが自動生成される**。

### 4.3 数値・文字・画像の同期方式（双方向 vs 参照専用）

| 用途 | キャラシ側（公開元） | ステータスシート側（連携先） | 挙動 |
| --- | --- | --- | --- |
| **双方向編集する数値**（HP 現在値・AC） | 内部 `DynamicValueVariable<int>.Value` に対し `DynamicField<int>`（`OverrideOnLink: false`）で `World/...` へ紐づけ | 内部 `DynamicValueVariable<int>("Value").Value`（`PrimitiveMemberEditor` と `ButtonValueShift<int>` ±1 が操作）に対し `DynamicField<int>`（`OverrideOnLink: false`）で同じ `World/...` へ紐づけ | **どちらの UI から編集してもリアルタイムに双方向同期** |
| **参照・表示加工する数値**（HP 最大値・イニシアチブ） | 同上（`DynamicField<int>`） | `DynamicValueVariable<int>`（`VariableName` を動的ドライブ、`OverrideOnLink: false`）で値を受け取り、`MultiValueTextFormatDriver`（`"HP/{0}"` / `"イニシアチブ+{0}"`）でラベル文字列へ整形 | キャラシ側の変更に追従して表示自動更新 |
| **アセット参照**（立ち絵 `PCImage`） | `DynamicReference<IAssetProvider<ITexture2D>>`（`OverrideOnLink: false`） | `DynamicReferenceVariableDriver<IAssetProvider<ITexture2D>>`（`VariableName` を `"{0}.Data.PCImage"` で動的ドライブ）→ UI のテクスチャ参照へ直接ドライブ | キャラシ側の立ち絵変更が即座に反映 |

#### `OverrideOnLink: false` が必須な理由
- `DynamicField<T>` / `DynamicValueVariable<T>` の `OverrideOnLink` を **`false`** に統一しておくことで、**後からステータスシート側でプレフィックスを入力してリンクした瞬間、ステータスシート側の初期値 `0` でキャラシ側の現在値を上書きしてしまう事故を防げる**（既存の `World` スペース側の値を受け取ってから双方向同期が始まる）。

### 4.4 `TRPGCS/5ERPG` が公開している `World/TRPGCSWorldDV.5E.*` 変数（全 29 項目）
- **基本情報**: `Data.PCName` (`string`), `Data.PLName` (`string`), `Data.PCImage` (`IAssetProvider<ITexture2D>`)
- **能力値（各 `TotalScore` / `Modifier`, `int`）**: `PCStatus.Ability.{Strength,Dexterity,Constitution,Intelligence,Wisdom,Charisma}.{TotalScore,Modifier}`（12 項目）
- **基本ステータス**:
  - `string`: `PCStatus.Base.{Race,Class,Gender}`
  - `int`: `PCStatus.Base.{Level,ProficiencyBonus,ArmorClass,Initiative}`, `PCStatus.Base.HitPoints.{Current,Max,Temp}`
  - `float`: `PCStatus.Base.Speed.{Meter,Feet,Square}`
  - `bool`: `PCStatus.Base.Inspiration`

---

## 5. その他のワールド標準 `World/*` 変数（`trpg base 3.0` 確認済み）

| 変数名 | 型 | 定義場所 | 用途 |
| --- | --- | --- | --- |
| `World/TemplateSetSlot` | `Slot` | `Root/WorldDV` | ワールドテンプレート配置先スロット |
| `World/UserSpace` | `Slot` | `Root/WorldDV` | ユーザー空間スロット参照 |
| `World/AudioConfInjectSlot` | `Slot` | `Root/WorldDV` | 音声設定注入先スロット |
| `World/BCDice.Manager` | `Slot` | `Root` / `BCDiceManager` | BCDiceManager スロット参照 |
| `World/DefaultAvatar.Stencil` | `string` | `Root` | デフォルトアバター用ステンシル設定 |
| `World/AudioClientData` | `Slot` | `trpg base 3.0/Tool/AudioClientData` | 音声クライアントデータ連携 |
| `World/DiceRootLogixSlot` | `Slot` | `MultiPhysDicePot` | 物理ダイスルート参照 |
| `World/sun_azimuth_cosine` | `float` | `Besnye Sky` | スカイボックス連動ライティング用 |
