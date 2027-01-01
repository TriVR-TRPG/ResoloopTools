# 開発ガイド

## ビルドの仕組み

`base/TRPGItemPacker-V2.1.brson` は **TRPGItemPacker by hamadori V2.1** の公開レコードから取得した、保存済み本体のテンプレートです。既存の GripSnap、色変更ボタンのイベント、公開判定、画面と各モジュールの接続を保持しています。ボード上のアイテムは空です。

- [Resonite の元レコード](https://api.resonite.com/users/G-1Nc5BgekFJQ/records/R-01a20e20-1dc2-7423-b736-5b9162288080)
- [本体の元データ](https://assets.resonite.com/33a77817addec0e918d6a762ea91cac593532433eaf8320b421f4478fd8f01a9)
- SHA-256 `33a77817addec0e918d6a762ea91cac593532433eaf8320b421f4478fd8f01a9`

1. `scripts/build.cjs` が UI とポートの定義を生成し、ResoLoop で検証します。Flux-SDK を使って本体の8モジュールを毎回コンパイルします。
2. `base/modules.json` は基準の .pg ファイルの SHA-256 一覧です。改行を LF に揃えて比較します。未変更のモジュールはノード名と型を照合して本体の配置とプロキシを保持します。変更したものは `scripts/Pack.cs` が SDK 出力の ID と型番号を割り当て直し、同名ポートに元の参照をつなぎます。パネル拡張用の直接接続も保持します。
3. `scripts/Record.ps1` が UI の寸法と配色の設定を反映して本体を保存し、`build/tree.json` に読み戻します。`scripts/verify.cjs` が ID の重複・参照切れ、各ポート、公開判定の参照、パネル拡張、アイコンを検査します。フォントなどは Resonite の公開 `resdb:///` 参照を維持するので、初回利用時にネットワークが必要になる場合があります。
4. `scripts/prepare.cjs` が ResoLoop 用に定義を変換します。`RedprintPack` の変数だけはスペースのスロットに直接置き、他の変数は各スコープの `DV/<変数名>` に集めます。固定パスの読み取りを動的変数入力に統一し、連続計算の出力は `ValueField` を介して `DynamicField` で公開します。モジュール、ポート、パックしたノードの同名変数は個別のスコープに保ちます。
5. `scripts/verify.cjs` が変換後の参照と UI を再検査し、Git 管理する `content/packer.json` と、配置用の中間データ `build/world-tree.json` を生成します。

## ResoLoop での新規生成

[開発版の配置](README.md#resoloop-からワールドに生成する)と[リリース用アイテムの生成](README.md#リリース用アイテムを生成する)には `Deploy.ps1` を使います。`Build.ps1 -RecordOnly` で上記のビルドを行い、`scripts/deploy.cjs` に接続先と親を渡します。

- `scripts/deploy.cjs` が `content/packer.json` のコピーに親と初期位置を設定し、画像の相対パスを調整して `../.work/TRPGItemPacker/packer-world-*.json` に書き出します。ResoLoop で型検証と差分確認を行い、`-Apply` 指定時に `resoloop apply` で生成します。基準データの外側の `Holder` は省きます。
- `scripts/link.cjs` で ResoniteLink の型定義を取得します。残りのスロット・コンポーネントと ProtoFlux は、相互参照を解決できるよう新しい ID を割り当て、1回のバッチで追加します。
- `packdb:///` の各参照には ResoLoop が取り込んだ PNG の URL を使い、フォントとパネル用テクスチャは `Assets` 内の定義を使います。Receive の画像は共通画像定義の `masks.receive-icon` を使います。Grab は `icons.grab`、追従は `icons.pin` から ResDB URL を参照します。
- Canvas 自身の RectTransform と BoxCollider はエンジンに作らせます。ボタンは Image より先に追加し、色制御の二重登録を防ぎます。`ColorPicker` の `ButtonEditColorX` から `Config.PanelColor.Main` を直接編集します。
- 初回はバッチの参照先を読み戻して照合し、バージョン・アイコン・ポート・色選択・パネル拡張と ResoLoop の再差分を検査します。`.resoloop/packer-*.json` に接続先と親ごとの配置記録を保存します。再実行では同じ本体の構成を確認し、バッチを再送しません。改名や同名の複製でパスを一意に特定できないときは ID による読み取り検査だけを行います。
- 配置は途中で失敗しても自動で巻き戻りません。再実行で同名の未完了個体を検出したら、階層と ID を照合し、別の親を指定して新規生成できます。各 JSON は本体の一部を定義しているため、配置には必ず `Deploy.ps1` を使います。

## 変更箇所の目安

本体のバージョンは生成元の [VERSION](VERSION) から読み取ります。`DV/Static.ToolName` と `DV/Static.Version` に元の変数を移し、既存の名前生成処理に接続したまま使います。タイトルは未入力時の文言だけを更新します。操作パネルの背面には [共通画像定義](../shared/images.json) の `trivrLogo` を配置します。ビルド後の検査には変数、既定タイトル、ロゴの位置・マテリアル・入力判定も含まれます。

公開版では、レコード生成時の日時を UTC の ISO 8601 形式で `DV/Static.PublishedAt` に記録します。`Deploy.ps1` はワールドに生成した本体から版番号と日時を読み戻します。再実行時のビルド照合からはこの日時だけを除き、既存の本体は初回配置記録の日時と照合します。開発版は空文字です。

| ファイル | 担当 |
| --- | --- |
| PackerEditor.pg | 2点選択、選択解除、選択枠、移動、整列、Undo |
| PackerPointer.pg | レーザーの押下とプレビュー |
| PackerHandle.pg | 円形メニュー中央の移動ハンドル |
| PackerInitialize.pg | 初期化 |
| PackerPlacementScale.pg | 配置時の等倍化 |
| PackerPanelRefresh.pg | 選択解除後のパネル拡張 |
| PackerUI.pg | サブメニュー、公開設定、追従、ラベル |
| PackerUIStyle.pg | 色とコントラスト、公開欄の開閉と表示 |

ワールドに生成する本体は `PackerEditor` を使い、移動・整列を操作した利用者の標準 Undo 履歴に記録します。`-Fixture -RecordOnly` では利用者の履歴を変更せずにテストするため、`PackerEditor.pg` の標準 Undo 部分を `PackerUndoFixture.pginc` に差し替えた `build/PackerEditorFixture.pg` もコンパイルします。テスト用の `Packer/Undo` は直前の位置を復元します。`PackerProbe.pg` と `PackerPanelRefreshFixture.pg` もテスト専用です。

検証用マニフェストの `core.module` にはプロジェクトからの相対パス `build/PackerEditorFixture` を指定します。検証用の盤面で `Packer/EditPanel`、`Packer/All` を順に送ると、選択と上下限オフセットの各リストに19件が入ります。`Packer/Clear` で3つのリストが空になり、`Packer/RefreshPanel` を直接受ける `PackerPanelRefreshFixture` の `Calls` が1増えることを確認します。

## 本体直下の編集機能

`scripts/Pack.cs` は基準レコードの `Astra` を生成時に取り除き、各機能を本体直下に配置します。空の `CV` と、参照がなく無効のままの `GRSSystem/Visual/TargetQuad` は取り除きます。実際の受け取り面は `Panel/OpenPanel/Surface/Quad` です。

| Slot | 役割 |
| --- | --- |
| `UI` | 操作パネル、色設定・公開範囲・配置編集のサブメニュー、選択枠、円形メニュー、GM 不在時の警告 |
| `DV` | 変数ごとのスロット。選択、移動前の状態、公開設定、表示やレイアウトの値 |
| `System` | 本体と配置編集の ProtoFlux、公開判定、カラーの読込・保存、追従用のひな型と後片付け |
| `Assets` | 本体と編集機能の画像、フォント、マテリアル |

基準レコードの `Flux` 配下の処理は `System` 直下にまとめます。表示を制御する `PackerUIStyle` は、常に有効な `UI` 直下に置きます。

各 UI 要素の `DynamicValueVariableDriver<colorX>` は、背景には `Config.PanelColor.Main`、見出しには `State.PanelColor.TextMain` を使います。たとえば PL1 のボタンの背景では、`Config.PanelColor.LightInk` と `Config.PanelColor.DarkInk` をそれぞれ `BooleanValueDriver<colorX>` の `FalseValue` と `TrueValue` に渡します。

操作パネルやボードのタイトル、警告を含むすべての文字は `Assets/Fonts/UI font chain` を参照します。メイン書体と5つの代替書体をこの順に検索します。残る3枚のテクスチャは、それぞれ対応する `Assets/QuadCrossMaterial`、`Assets/CollapseToggle`、`Assets/SliderMaterial` に置きます。参照のない旧UI素材は取り除き、`Record assets` は生成しません。

操作ボタンと編集モジュールの `Root` 入力は `System` を参照します。これで `Packer/*` のImpulseの送信範囲が `System` 配下に限られ、`Panel/Nodes` の中身には届きません。モジュールは `GetParentSlot(Root)` で本体を取得します。

## 操作パネルのレイアウト

本体直下の各Slotのローカル位置は原点です。`Panel/Nodes`、`Panel/OpenPanel/Surface`、`Panel/OpenPanel/CollapseToggle` も同じ原点を使います。受け取り面の `Quad` と枠の `Border` は `State.PanelCenterPosition` で中央に配置します。`UI` のTransformは固定で、本体と一緒に動きます。生成後にインスペクターで `Panel` や `Panel/Nodes` だけを動かしても `UI` は追従しません。

完成品では `PackerEditor` の `FrameVisible`、`FramePosition`、`FrameScale`、`MenuVisible` を対象Slotに直結します。`Active` は `UI/操作パネル/Controls/uix-button--pe-edit-open` の `ValueMultiDriver<bool>` に接続し、受け取り面の `TouchButton.Enabled` と配置編集ボタンの配色を切り替えます。`PackerUI.EditingActive` は同じ値を読みます。単体用のFluxマニフェストは `$slot-member:` を出力先に指定できないため、単体の定義だけ `ValueField` と `ValueDriver` でSlotのフィールドに接続します。

全Canvasの `Size` は整数にします。操作パネル、公開範囲、配置編集、色設定は `Scale = (0.001, 0.001, 0.001)` です。生成時に設計寸法を0.65倍して丸めます。操作パネルは `[208, 556]` で、接続線の中心位置を維持するために下余白を調整しています。配置編集のサイズは `[208, 47]`、位置は `[-0.35, 0.06535, -0.03]` に固定します。

色設定は `UI/ColorSubMenu` の1枚の Canvas を使います。生成時に [color-layout.json](content/packer-editor/color-layout.json) の設計寸法から `Canvas.Size` を `[208, 130]` に、スロットの `Position` を `[-0.35, 0.5145, -0.03]` に設定します。どちらも固定値で、実行時の配線はありません。開閉はスロットの `Active` で切り替えます。Canvas の子孫はすべて位置ゼロ、回転なし、スケール等倍です。

[subpanel-responsive.cjs](content/packer-editor/subpanel-responsive.cjs) で、操作パネルと公開範囲の `Controls` を `VerticalLayout` で構成します。行高は `LayoutElement`、横並びのボタンは `HorizontalLayout` と `FlexibleWidth` で指定します。配置編集の `Selection actions` も同じ2列の構成です。背景と背面ロゴはレイアウトの外に置き、接続線は対応するボタンに追従させます。

`Controls/Panel actions` は2列2行の `GridLayout` で、上段が Grab と Receive、下段が追従と Reset Scale です。`Checkbox.TargetState` はそれぞれ本体の `Grabbable.Enabled` と `Grabbable.Receivable` に直接接続します。

各ボタンの `Checkbox.CheckVisual` は、同じスロットの `ValueMultiDriver<bool>.Value` に接続します。これがボタンの背景色とラベルの文字色、ON/OFF 表記を切り替えます。背景用の `BooleanValueDriver<colorX>` は `Button.BaseColor` を駆動し、ホバーと押下はボタンの `ColorDrivers` に任せます。

文字色と表記のドライバーはラベルのスロットに置きます。PL1〜8 は `BooleanValueDriver<colorX>` から `UIX.Text.Color` に直結します。アイコンや補足を同時に着色する場合だけ `ValueMultiDriver<colorX>` で分配します。配置時等倍のラベルは `PackerPlacementScale` が生成します。配置編集の背景の描画順は `Backdrop.OrderOffset` に直接設定します。

サブパネルの表示を切り替える `ValueMultiDriver<bool>` は、`UI/操作パネル/Controls` 内の開閉ボタンに置きます。`PackerUI` の各出力をドライバーの `Value` に直接接続します。配置編集では、ボタン本体が編集状態を扱うため、サブメニュー用のドライバーは常時表示する矢印に置きます。

| 出力 | ボタンの相対パス | 表示対象 |
|---|---|---|
| `ColorVisible` | `Appearance/uix-button--pe-color` | 色設定、接続線、ボタンの配色 |
| `PublicVisible` | `uix-button--pe-public` | 公開範囲、接続線、ボタンの配色 |
| `EditVisible` | `uix-button--pe-edit-open/Submenu arrow` | 配置編集、接続線 |

色設定の開閉は `UI/ColorSubMenu.Active` で背景と操作部を一緒に切り替えます。公開範囲の開閉は公開設定を変更しません。3つのメニューは排他で、同じボタンを再度押すと閉じます。色設定または公開範囲への切り替え時には `Packer/StopEdit` が `PackerEditor` の終了処理を呼び、操作中のジェスチャーと選択を解除します。配置編集ボタンは `SubMenu` を0に戻してから編集モードを切り替えます。

### 公開設定と表示判定

[公開範囲と操作パネルの一覧](README.md#公開範囲と操作パネル) に対応する判定を次の順に行います。撮影除外は `State.IsHiddenFromCamera`、Snap は操作パネルの `uix-button--pe-snap` にある `ValueField<bool>` を操作します。

1. `PackerUI` が `TRPGItemPacker/State.CanViewOnlyGM` を更新します。true は公開制限中を表し、GM に加えて PL も指定できます。`PackerUIStyle.PublicGM` が `UI/公開範囲/Controls/uix-button--pe-public-gm` を通して公開制限ボタンの配色と PL 欄の表示を切り替えます。
2. `DV/State.Show.PL.n` の `ValueField<bool>` が PL ごとのチェックを保存します。公開範囲の各 PL ボタンの `Checkbox.TargetState` は、このフィールドを参照します。`System/WorldDVControl/n` がこの値と `World/TRPG.IsPL.n` の論理積を、同じスロットの `TRPGItemPacker/State.Show.PL.n` に出力します。例えば PL1 を指定すると、チェックは全員に対してオンのまま、判定結果は PL1 の閲覧者だけが true になります。旧 `Audience.PL.n` は廃止しました。
3. `System/WorldDVControl` は、全員公開、`World/TRPG.IsGM`、8個の `TRPGItemPacker/State.Show.PL.n` のいずれかが true のときに `Panel.Active` を有効にします。
4. `PackerEditor.Visible` は閲覧者の盤面が表示され、開いていて、`Panel/Nodes` が存在するときに有効です。この出力を `UI/操作パネル` の `Active` に直接つなぎます。`PackerUI` は `sync SubMenu: int` で開閉状態を個体ごとに同期します。0 は通常表示（編集中は配置編集）、1 は色設定、2 は公開範囲です。どの場合も閲覧者ごとに操作パネルの表示判定を通します。
5. 親の `UI` は常に有効にし、`PackerEditor.NoGMAlert` が `UI/NoGMAlert` を独立して駆動します。公開制限中に PL の指定がなく、`World/TRPG.IsGM.Any` が false または未定義のときは、警告だけが全員に表示されます。`State.HasSelectedPL` は保存済みチェック8個の論理和で、指定 PL が不在でも有効です。公開範囲のラベルにもこの値を使います。

公開範囲を制限したときは `Controls/Audience` を表示し、上端を固定したまま下方向へ展開します。`PackerUIStyle` は幅208、X = −0.35、Z = −0.03 を保ち、折りたたみ時は高さ104、Y = 0.41895、展開時は高さ370、Y = 0.28595 に切り替えます。`Audience/PL grid` の `GridLayout` 直下に PL1〜8 を番号順に2列4行で配置します。

色設定の `ColorSubMenu/Controls` は `VerticalLayout` で色選択ボタン、読込・保存行、説明文を並べます。上2行の高さは `LayoutElement` で指定し、残りの高さは説明文に割り当てます。`Color actions` は `HorizontalLayout` で `CVRead` と `CVWrite` を等幅にします。背景と背面ロゴは `Backdrop` に置きます。

### パネル色とクラウド変数

パネルの基準色は `TRPGItemPacker/Config.PanelColor.Main` です。カラーピッカーで選んだ色とクラウドから読み込んだ色は、どちらもこの設定に反映します。操作パネルと3つのサブメニューは、表裏ともにこの値をそのまま背景色に使います。基準色から計算する色は `State.PanelColor.*` に置きます。

- `System/UIColorList` の `Drive.UIColors` は `Main` から格子、枠、文字の輪郭などの色を作ります。格子は `ColorXSetAlpha` でアルファを 0.26 に固定し、`Assets/QuadCrossMaterial` の `UnlitMaterial.TintColor` に直接渡します。開閉時の盤面と取っ手はこのマテリアルを共有します。
- `UI/PackerUIStyle` はホストで起動時と `Main`、`Config.PanelColor.DarkInk`、`Config.PanelColor.LightInk` の変更時に `TextMain` を更新します。背景の相対輝度が0.179を超えれば暗色、それ以外は明色を選びます。
- 盤面のタイトル（展開時・折りたたみ時）と GM 不在時の警告（`UI/NoGMAlert`）は、同じ `Assets/TitleColor` を使います。`Drive.UIColors` が基準色の RGB とアルファを半分にして塗りに直接渡し、輪郭には `TextOutline` を使います。加算合成で背景が透けるため、背景が明るいほど文字は淡く見えます。
- `TextOutline` は基準色の色相と彩度を保ち、HSV の明度を 1 にした色です。`Assets/TitleColor` ではタイトルと警告の輪郭に、`Assets/SliderMaterial` では盤面サイズ変更スライダーの本体に使います。
- 操作パネルの見出し、説明文、接続線には `TextMain` を使います。区切り線は同じ色に `Assets/Dividers` の不透明度22%を掛けます。ボタン内の文字色はボタンの ON/OFF に合わせて切り替えます。

操作パネルとサブメニューでは、OFF は `LightInk` の背景に `DarkInk` の文字とアイコン、ON はその逆です。19個の切り替えボタンでは、各ボタンとラベルの `DynamicValueVariableDriver<colorX>` が `BooleanValueDriver<colorX>` の `FalseValue` と `TrueValue` にこの2色を渡します。パネル色を変えてもボタンの配色は変わりません。円形メニューは独自の配色を維持します。

初期値には `PlatformColorPalette.Neutrals` の Dark（`#11151D`）と Light（`#E1E1E0`）を sRGB で使います。生成後はワールドのパレットに依存せず、Inspector で `DV/Config.PanelColor.DarkInk` と `DV/Config.PanelColor.LightInk` を編集できます。

| 背景色 | 使用箇所 |
|---|---|
| 状態で切り替え（操作パネルの9個） | 色設定、撮影除外、公開範囲、Grab、Receive、追従、Snap、配置時等倍、配置編集 |
| 状態で切り替え（公開範囲の10個） | 全員に公開、公開範囲を制限する、PL 1〜8 |
| `LightInk`（6個） | Reset Scale、全選択、解除、パネル色変更、読込、保存の `Button.BaseColor` |
| `DarkInk`（1個） | 公開範囲の GM 固定行の `Image.Tint` |

クラウド変数のパスは `G-1Nc5BgekFJQ.userUIColor`、型は `colorX` です。所有者には `LocalUser` から `UserUserID` で得た ID を渡します。処理は本体直下の `System` にあり、`CV` スロットやワールドに置いた別のアイテムには依存しません。

- **読込** は `System/Func.CV_userUIColorReadWrite` が `CVRead` の押下を受け、`StartAsyncTask` で `ReadValueCloudVariable<colorX>` を実行します。`OnDone` から `WriteDynamicValueVariable<colorX>` を呼び、取得した色を `TRPGItemPacker/Config.PanelColor.Main` に書き込みます。
- **保存** は `CVWrite` の押下で同じ DV の現在値を `WriteValueCloudVariable<colorX>` に渡します。同じユーザーの保存色は各個体で共通です。
- **自動読込** は `System/OnLoaded.WriteuserUIColor` が `Static.NodesSlot` の親を確認し、`Panel/Nodes` の子が0件のときだけ実行します。親がまだ取得できない間は10更新ごとに再確認し、経過時間が2秒を超えたら打ち切ります。

## 配置編集中の更新頻度

- `PackerEditor`、`PackerHandle`、`PackerPointer`、`PackerPlacementScale` は `Static.NodesSlot` からこの個体の `Panel/Nodes` を取得します。
- `PackerEditor` のタイマーは編集中で、選択またはドラッグがある間だけホストで0.2秒ごとに動きます。ドラッグ中は操作ユーザーの退出を確認します。それ以外は選択リストを末尾から1回走査し、親から外れた要素の除去と選択枠の再計算を行います。ホスト側で見えないだけの要素は除去しません。
- `PackerHandle` の毎フレーム更新は操作可能なハンドルを握っている間だけです。静止中も対象が外れていないかを確認します。座標が変わったときだけ移動と枠の再計算を行います。
- 選択枠の追従には保存済みの境界オフセットを使います。各アイテムの境界を測り直すのは選択時、移動開始時、整列時です。整列用のセルの幅・高さは整列時だけ計算します。

## DV の配置と書き込み先

`RedprintPack` では `Color`、`ParentRedprint`、`Name`、`PackTitle` の4つをそれぞれの `DynamicVariableSpace` と同じスロットに置きます。このスペースには `DV` スロットを作りません。

`WriteDynamicValueVariable` と `WriteDynamicObjectVariable` は、ノードから変数名だけで書き込める場合に `Target` を空にします。公開範囲の切り替え、パネルの開閉、GripSnap のサイズ更新、パネル色の手動・自動読み込み、UI の配色更新が該当します。追従時の `PackerFollow/State.Anchor` には、開始時に `Pending`、解除時に `FollowProxy` を指定して複製先を区別します。

## ルートの DV

生成するすべての `DynamicVariableSpace` で `OnlyDirectBinding = true` を使います。例えば `DV/State.PanelSize` の読み書きには `TRPGItemPacker/State.PanelSize` を指定します。`State.` は実行時の状態や計算結果、`Static.` は固定値・固定参照、`Config.` は Inspector や色設定で調整する設定です。外部の参照は playerConfig が提供する `World/TRPG.IsGM`、`World/TRPG.IsGM.Any`、`World/TRPG.IsPL.1` ～ `World/TRPG.IsPL.8` です。未設定の PL の所属判定には既定値の false を使います。

本体の `DV/` 直下には `TRPGItemPacker/` の35定義（Config 3、Static 5、State 27）があります。本体と追従用テンプレートでは `Config` → `Static` → `State` の順に並べ、各グループ内は名前順にします。Inspector でもこの順に表示するため、子スロットの `OrderOffset` を先頭から 0、1、2… と設定します。

色の設定は `Config.PanelColor.*`、計算した色は `State.PanelColor.*` にまとめます。以下の表では `TRPGItemPacker/` を省略しています。

| 変数 | 役割 |
| --- | --- |
| `Config.PanelColor.DarkInk`、`Config.PanelColor.LightInk` | ボタンと GM 固定行の背景・文字・アイコンに使う暗色と明色。パネルの背景に応じて `TextMain` にもどちらかを使用 |
| `Config.PanelColor.Main` | カラーピッカーとクラウド変数の読み書き、4枚の Canvas の表裏の背景色 |
| `Static.NodesSlot`、`Static.RootSlot` | 配置編集と受け取り時の座標基準、GripSnap の境界計算、サムネイル用カメラ |
| `Static.ToolName`、`Static.Version`、`Static.PublishedAt` | 既定名の組み立てと公開版の生成日時 |
| `State.NameFullText`、`State.Title` | `DV/State.NameFullText` の `MultiValueTextFormatDriver` が組み立てた既定名と、利用者が入力したタイトル |
| `State.ResetPlacement`、`State.IsShow` | 受け取ったアイテムの等倍化、GRS の配置ガイドの表示 |
| `State.Camera.RenderAllowed` | 保存時の撮影除外判定の結果 |
| `State.PanelSize`、`State.PanelCenterPosition` | 盤面、枠、カメラの位置や大きさ |
| `State.IsPanelOpen`、`State.IsHiddenFromCamera` | 盤面の開閉と撮影除外 |
| `State.CanViewOnlyGM`、`State.HasSelectedPL` | 公開制限のオン・オフと、PL を一つ以上指定しているか |
| `State.PanelColor.EmissiveColor` | 盤面と取っ手の枠、物体との交差部分の発光色 |
| `State.PanelColor.TextMain` | UI の見出し・説明文、サブメニューへの接続線と区切り線の共通色 |
| `State.PanelColor.TextOutline` | 盤面のタイトルと警告の輪郭色、サイズ変更用スライダーの色 |
| `State.Selection`、`State.Selection.MinOffsets`、`State.Selection.MaxOffsets` | 選択中のアイテムとその境界 |
| `State.MoveSnapshot.Items`、`State.MoveSnapshot.Positions` | 移動前のアイテムと座標の組 |
| `State.Show.PL.1` ～ `State.Show.PL.8` | PL ごとの公開設定と現在の閲覧者の所属を組み合わせた結果 |

選択と移動前の状態は5つのリストを `DynamicReferenceVariable` で公開し、`PackerEditor` が `DynamicVariableObjectInput` で取得します。各リストの実体は同じ DV スロットにあります。旧 `State/` のうち、位置の中継だけを行っていた4つのドライバーは出力先のスロットに直接接続して省きました。

`State.PanelSize` の書き込み先は `Panel/OpenPanel/ScaleSlider.Position` に統一します。盤面と枠の SwizzleDriver もこのフィールドを直接参照します。`Autor` は既定名の書式に含まれないため、変数と書式用の第3引数を省いています。

## 編集時の注意点

- 通常の変更では `base/` を更新しません。ハッシュだけを更新すると編集したモジュールが未変更扱いになります。基準版を変更するときは本体、SHA-256、ソース一覧、配線の対応をセットで見直してください。
- 現在のビルドは既存のモジュール境界を使います。ポート名や型の変更、モジュール新設には本体との接続も更新してください。公開範囲の表示は PL です。playerConfig から所属を読むキーは `World/TRPG.IsPL.n`、判定結果は本体内の `TRPGItemPacker/State.Show.PL.n` です。
- `scripts/build.cjs` が操作パネルとサブパネルの行構成、寸法、Rect を `build/plan.json` に出力します。`scripts/Record.ps1` と `scripts/Pack.cs` が本体の既存ボタンと参照を保って行に配置します。ResoLoop で生成する階層は `build/world-tree.json` で確認できます。
- `content/packer-editor/controls.cjs` でボタンの背景、チェックボックス、背面ロゴを定義します。背景はそのボタンの `ColorDrivers` だけで駆動します。新規配置の検証では配置記録を分け、同名の本体と並べる場合は[別の親を指定](README.md#resoloop-からワールドに生成する)します。生成元と一緒に [共通定義3ファイル](README.md#git-で共有するもの) の再生成結果もコミットします。
- 生成時とワールド再検査時に、操作ボタンごとの `ButtonDynamicImpulseTrigger.PressedTag` と送信先を確認します。「全員に公開」は `Packer/PublicAll`、公開制限は `Packer/PublicRestricted` を同じ個体の `System` へ送信します。
- 接続先や権限が異なるグループへ移すときは[パネル色とクラウド変数](#パネル色とクラウド変数)の保存先を確認してください。

## 変更後にワールドで確認する項目

- 別の検証用個体で `TRPGItemPacker/State.IsPanelOpen` の書き込みによる開閉を確認する。スペース名を省いた `State.IsPanelOpen` の書き込みでは本体が開閉しないこと、複製に書き込んでも元の個体に影響しないことを確認する。
- 追従 ON のまま本体を Grab し、離した位置で元の中継スロットに戻ることを確認する。`PackerUI` の `BodyGrab` は本体の `Grabbable` を参照し、Grab 中は中継スロットを維持する。復帰には `ReparentOnRelease` を使う。Grab を伴わず別の親に移した場合は追従を終了する。
- Root 以外の親から追従を開始し、Grab 中に OFF にする。`StopRequested` が有効な間も中継スロットが残り、手を離すとワールド座標を保って元の親に戻ることを確認する。離す前に ON に戻した場合は同じ中継スロットで追従が続く。
- 追従中の本体を同じ中継スロットの直下に複製する。複製の初期化時に実際の親の `PackerFollow/Static.Owner` を確認し、複製だけが中継スロットの外に出る。追従先を動かしても複製の位置が変わらず、元の本体は追従を続けることを確認する。
- 新規生成した本体と子孫の `Slot.Tag` がすべて `null` であることを確認する。`Pack.cs` で保存前にスロットのタグを消し、操作に使うコンポーネントの `Tag` は維持する。

- ResoLoop で新規生成し、左側の各サブパネルと色変更を確認する。公開範囲は展開時にPLが2列に並び、折りたたんでも幅と上端が変わらないことを確認する。配置編集は2ボタンが等幅で、色設定は説明文とボタンが重ならず、どちらも開閉前後でサイズと位置が変わらないことを確認する。
- 操作パネルの背面にロゴが正しい向きで表示され、表側の操作に干渉しないことを確認する。タイトルを変更し、開閉しても保持されることを確認する。
- 1点目の後にレーザーが一度アイテムに当たっても最後の選択枠が残り、2点目に円形メニューが出る。余白のクリックで選択が解除される。
- 中央の移動、横・縦・Grid 整列、Undo、解除後のパネル拡張を確認する。19個の Grid は 5 列で下段に空きを残す。形状のないSlotだけを選択して解除した場合は、`GripSnap` が空の境界を検出し、`ScaleSlider.Position` を変更しないことも確認する。
- 高さが1未満の盤面で左端のカードを解除しても幅が縮まず、高さが1を超える盤面で右端をはみ出すカードを解除しても高さが縮まないことを確認する。受け取りと配置編集のどちらも、現在値を超えた軸だけを拡張する。
- 幅 10 cm のカードを2枚選択し、片方だけ横幅を3倍にして横整列する。再選択せずに中心間隔が 32.5 cm になることを確認する。移動・整列の開始時に境界を再取得し、ホストのタイマーやドラッグ中はキャッシュを使う。
- GM が選択したカードの一部を指定 PL で非表示にする。PL の移動・整列で非表示のカードが動かず、表示中のカードだけが選択に残ることを確認する。全件非表示なら移動を開始せず、ドラッグ中に非表示になったカードは再表示されてもその操作には復帰しない。
- 2枚を移動中にハンドルを止め、片方だけを非表示にするか、いったん盤外へ出す。同じ座標の `Packer/Drag` を受けた後に再表示または置き直しを行い、移動を再開しても残りの1枚だけが動くことを確認する。
- A が配置編集を開始し、B が全選択・解除・範囲選択・移動・横整列・縦整列・Grid 整列・終了を操作する。A が編集中に色設定や公開範囲を開くと両者の選択が解除され、配置編集が終了し、同じメニューに切り替わることを確認する。B が同じボタンを押すと全メニューが閉じる。複製した個体ではメニューの開閉が独立する。設定サイドバーの表示条件と GM・PL の公開判定は維持する。
- `PackerEditor` の `GestureUser` は範囲選択中のプレビューと移動中の連続入力を区別する。操作終了後に参照が消え、他の利用者の操作が可能なことを確認する。途中で操作者が退出した場合はホストが操作中の状態を解除し、編集モードと確定済みの選択を残す。標準の Undo は操作した利用者の履歴を使う。
- `Panel/OpenPanel/Surface/Quad` の `MeshCollider` を受け取りと範囲選択で共有する。配置編集で `TouchButton.Enabled` だけが切り替わり、余白からは範囲選択、カード上からは直接掴む操作ができることを確認する。
- Receive を OFF、ON と切り替え、本体の `Grabbable.Receivable` と表示が連動し、Grab と Snap の状態が変わらないことを確認する。複製後は元の個体と別々に操作する。
- Snap を OFF、ON と切り替え、同じ Quad の `GrabbableReceiverSurface.Enabled` が連動することを確認する。`MultiBoolConditionDriver` の最初の条件は `uix-button--pe-snap` の `Checkbox.TargetState` と同じ値を参照する。複製でも元の個体と独立して切り替わることを確認する。
- 配置時の等倍化と Snap を切り替える。複製元は非アクティブな `System/Templates` の下に置き、複製元自身の `Active` はオンに保つ。追従開始時は `Follow template` の複製が元の親の下で有効になり、`VirtualParent` の3つの駆動先が複製自身の位置・回転・スケールになっていることを確認する。ユーザーが移動しても本体がユーザー階層に入らず、追従停止・切断後は本体が残り、一時スロットが片付くことを確認する。
- `PackerFollow/State.Anchor` は複製の `OverrideParent` を参照する。`PackerFollow/Static.Owner` は本体直下の `System` を指す。実行時に作った複製の所有者を確認してから、親の復元と一時スロットの削除を行う。追従中に本体を複製し、複製側の追従操作が元の個体に干渉しないことを確認する。
- `PackerFollow/Static.Cleanup` が複製自身の `DV` を指すことを確認する。中継スロット直下の先頭に別の `DV` を追加し、追従 OFF と本体削除の両方で追加した `DV` とその子が残ることを確認する。
- 追従中に中継スロット直下へ別の親を作り、その下へ本体を移す。新しい親子関係を保ったまま追従が止まり、元の `DV` と `VirtualParent` が消えることを確認する。最後の子を取り出すと中継も消える。元の `DV` 内へ本体を移した場合は、削除前に本体が追従開始前の親へ戻ることを確認する。
- ユーザールート配下で追従を開始しても中継スロットが生成されないことを確認する。ワールド側で追従を開始し、検証用の本体だけを削除する。`System` の `DestroyProxy` は自分の中継スロットの `DV` を削除し、`DV` の `DestroyProxy` はその中継スロットの `VirtualParent` を削除する。`DestroyWithoutChildren` により中継スロットは空になった時点で消える。別の子を入れた場合はその子が残り、追従が止まることも確認する。
- 移動中のユーザーを公開対象から外し、移動が終了して確定済みの選択と編集モードが残ることを確認する。ホストの表示が変わっても同様に確認する。共有パネルを閉じた場合は編集を終了する。
- チェックボックスの操作先と表示先を生成時とワールド読み戻し時の両方で照合する。`node --test scripts/world.test.cjs` では PL 1 の接続を PL 2 に差し替えた場合の検出も確認する。
- 公開制限中に PL 指定がなく、GM が不在の場合と PlayerConfig が未配置の場合に、同じ警告だけが表示されることを確認する。盤面、操作パネル、開いていたサブメニューはすべて非表示になり、配置編集も無効になる。GM が戻ると警告が消え、GM だけが操作できる。
- 公開設定の実地確認にはテスト用の playerConfig と対象者を用意する。全員公開、GM のみ、GM と指定 PL を切り替え、対象・対象外それぞれの表示を確認する。指定 PL は GM 在席中にも公開範囲を開閉し、配置編集できることを確認する。対象外の人には GM が退出しても操作パネルが表示されないこと、設定欄を閉じても結果が変わらないことを確認する。
- 公開範囲を制限したときだけ、GM の固定表示が「公開範囲を制限する」の選択時と同じ背景色・前景色で出る。パネルの色を変えても両者の配色が揃い、GM 行はホバーや押下に反応しないことを確認する。全員公開を経て制限に戻しても PL の指定と表示が一致することを確認する。
- 保存して再度取り出し、配線が維持されていることを確認する。
