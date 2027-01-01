# TRPGItemPacker for Resonite

TRPGItemPacker by hamadori V2.1 をベースに、編集した ProtoGraph、UI 設定、アイコンを組み込んだ本体を **ResoLoop でワールドに直接生成** します。開発版も[リリース用アイテム](#リリース用アイテムを生成する)も `Deploy.ps1` を使います。

## 初回の準備

Windows で Resonite、.NET 11 SDK、PowerShell 7.7、Node.js 24 を用意します。PowerShell 7.7 以降の .NET 11 で実行してください。Resonite のインストール済み DLL をローカルで読みます。`npm install` は不要です。

リポジトリ全体を取得し、ルートを PowerShell で開きます。次のコマンドで作業ディレクトリに移動し、初回だけツールをインストールします。

```powershell
Set-Location ./TRPGItemPacker
dotnet tool install ResoLoop --version 0.2.0 --tool-path ./.tools/bin
dotnet tool install Papaltine.FluxSDK --version 1.10.3 --tool-path ./.tools/bin
```

以下のコマンドは `TRPGItemPacker/` で実行します。標準以外の Steam ライブラリを使っている場合は、`Deploy.ps1` と `Build.ps1` の引数に `-ResonitePath` で Resonite のインストール先を指定します。

## ResoLoop からワールドに生成する

生成先のワールドの Session → Settings で ResoniteLink を有効にし、例のポート番号を置き換えます。

```powershell
# ビルド、型検証、配置先と差分の確認。ワールドへの書き込みは行わない
./Deploy.ps1 -Port 12345

# 同じ接続先に生成し、参照と差分を読み戻す
./Deploy.ps1 -Port 12345 -Apply
```

既定の配置先は `Root` 直下で、左下の位置は `(-0.55, 0.9, 1.5)`、スケールは等倍です。配置先を変えるときは両方のコマンドに `-Parent Reso_ABC -Position 0,1,2` のように親スロットの ID とローカル座標を指定してください。確認したい場合は `resoloop hierarchy --url ws://localhost:12345/ --depth 1 --summary` で親の名前と ID を照合できます。

成功すると `OK` と本体の ID が表示されます。同じポート・親・ソースで再実行すると、配置済みの個体を検査します。位置の指定は新規生成時だけ使います。タイトル変更や同名の複製があっても、配置記録と ID が一致する本体を読み取れます。配置記録のない同名の本体や別のビルドを検出した場合は停止します。新しい個体を作るときは別の親スロットを指定できます。既存のパネルや利用者データは置換しません。

記録した本体が元の親スロットから移動している場合は、二重生成を防ぐために停止します。再検査するときは Grab や追従を解除し、本体を元の親スロットに戻してください。

## リリース用アイテムを生成する

配布するのは、公開対象のソースから **ResoLoop でワールドに新規生成した本体** です。

1. 公開用の作業コピーに `TRPGItemPacker/` と `shared/` を並べ、[初回の準備](#初回の準備)を行います。開発版の `.resoloop/` はコピーせず、公開用の配置記録を分けます。
2. [バージョン規則](../AGENTS.md#バージョン管理)に従い、コピーの `TRPGItemPacker/VERSION` に公開番号を設定します。新規公開では指定がなければ PATCH を1つ上げ、末尾の `-dev` を外します。同じ公開版の再生成では、その版のソース・画像・番号を使います。
3. 生成先のワールドで ResoniteLink を有効にし、例のポート番号と親スロット ID を置き換えます。公開用コピーの `TRPGItemPacker/` で最初のコマンドを実行します。配置先が正しく、差分が新規作成のみであることを確認してから、同じ引数に `-Apply` を付けて実行します。

   ```powershell
   ./Deploy.ps1 -Port 12345 -Parent Reso_ABC
   ./Deploy.ps1 -Port 12345 -Parent Reso_ABC -Apply
   ```

4. `OK` と本体の ID を確認します。ワールドで本体の `DV/Static.Version` が公開番号、`DV/Static.PublishedAt` が生成時の UTC 日時になっていることを確かめ、複製を使って[動作確認](DEVELOPMENT.md#変更後にワールドで確認する項目)を行います。
5. 新しい公開版の生成に成功したら、開発側の `VERSION` を同じ番号に `-dev` を付けた値に更新します。開発側で `./Build.ps1 -RecordOnly` を実行し、再生成した定義と `VERSION` を一緒にコミットします。

## パネル操作

「パネル操作」の Grab の右にある **Receive** で、本体をほかのレシーバーに置けるかどうかを切り替えます。初期値は ON です。本体を掴めるかは Grab、パネルにアイテムを置けるかは「アイテム操作」の Snap で個別に設定できます。

## 色設定

「パネル色変更」で本体の色を変更できます。「保存」は現在の色を操作したユーザーのクラウド変数に記録し、「読込」はそのユーザーの保存色をこの本体に反映します。保存先は同じユーザーの別の ItemPacker と共通です。空のパネルを取り出したときにも保存色を自動で読み込みます。カードが入ったパネルを取り出したときは、そのパネルの色を維持します。

## 配置編集と追従

配置編集を開始すると、パネルの利用者は選択を共有できます。選択した人と別の人が中央のハンドルで移動したり、横・縦・Grid に整列したりできます。移動中に操作者が公開対象から外れると移動が止まり、他の利用者は確定済みの選択を引き継げます。色設定・公開範囲・配置編集のメニューは、同じ個体の操作パネルを使える全員に同期されます。同時に開けるメニューは1つです。開いているメニューのボタンをもう一度押すと閉じます。

**配置編集中に色設定や公開範囲を開くと、全員の配置編集が終了し、選択が解除されます。** 変更済みの配置はそのまま残ります。編集を再開するには「配置編集」を押します。Undo は操作した人の履歴に記録されます。

移動・整列を始めると、操作者に表示されていないカードは共有選択から外れます。移動中に非表示になったカードはその場に残り、同じ操作中に再表示されても動きません。選択後にカードを拡大・縮小した場合も、整列時に現在の大きさで間隔を計算します。

ピンのアイコンが付いた「追従」は `System/Templates/Follow template` の `VirtualParent` を使います。ひな型は非アクティブな `Templates` の下に置きます。[PackerUI.pg](flux/packer-editor/PackerUI.pg) の `Packer/Follow` がひな型を直接参照し、本体と同じ親の下に複製してユーザールートを `OverrideParent` に設定します。追従中の本体はこの複製の子になります。追従を OFF にすると、本体はワールド上の位置を保って元の親に戻ります。再配置の前に追従を OFF にしてください。

追従 ON のまま本体を Grab して位置を調整できます。手を離すと、その位置で同じ中継スロットに戻り、追従が続きます。Grab 中に追従を OFF にすると、手を離した位置で追従開始前の親に戻ります。離す前に ON に戻すと、追従を続けられます。

追従中の本体を同じ親の下に複製すると、複製はその場で追従 OFF になり、元の本体だけが追従を続けます。本体が誰かのユーザールート配下にある間は、新たに追従を開始できません。

追従中に本体を削除すると中継スロットも片付きます。別の物が中継スロット内にある場合は追従だけが止まり、最後の物を取り出したときに中継スロットが消えます。

## 公開範囲と操作パネル

表は盤面を開いたときに、それぞれの項目が誰に見えるかを示します。「指定 PL」は、公開範囲で選んだ番号（PL1〜PL8）に PlayerConfig で割り当てられたユーザーです。

| 公開範囲 | PL の指定 | GM | 盤面・カード | 操作パネル・サブメニュー | 警告（`NoGMAlert`） |
| --- | --- | --- | --- | --- | --- |
| 全員に公開 | 問わない | 問わない | 全員 | 全員 | 非表示 |
| 公開制限 | あり | 在席 | GM と指定 PL | GM と指定 PL | 非表示 |
| 公開制限 | あり | 不在 | 指定 PL のみ | 指定 PL のみ | 非表示 |
| 公開制限 | なし | 在席 | GM のみ | GM のみ | 非表示 |
| 公開制限 | なし | 不在 | 非表示 | 非表示 | 全員 |

**公開制限中に PL の指定がなく、GM が不在のときは、全員に警告だけが表示されます。** PlayerConfig が未配置の場合も同じです。PlayerConfig で GM を設定すると、警告が消え、GM が操作パネルから公開範囲を変更できます。

PL に一つでもチェックがあれば、担当者が不在でも「指定あり」として扱います。全員に公開している間もチェックは保存され、再び制限すると同じ指定が有効になります。

盤面を閉じると、操作パネルとサブメニューも非表示になります。警告の表示は盤面の開閉に関係なく、表の条件に従います。

## 開発する

[共通ルール](../AGENTS.md) に沿って [VERSION](VERSION) で開発版を管理します。V2.1 の基準ファイルは維持し、通常のビルドでは `TRPGItemPacker V2.1.0-dev` のように開発版の番号を付けます。

- ロジックは `flux/packer-editor/*.pg` を編集します。例として `PackerUI.pg` の `FollowLabel` を変更し、再ビルドすると追従ボタンの文言が変わります。
- サブメニューの設計寸法と余白は `content/packer-editor/subpanel-layout.json`、色設定は `color-layout.json`、説明文は `color-help-node.cjs` で調整します。公開範囲の寸法を変更する場合は `PackerUIStyle.pg` の展開時と折りたたみ時の値も合わせてください。
- アイコンは [共通画像一覧](../shared/images.json) に定義しています。追従と Grab は `icons.pin` と `icons.grab` の ResDB URL を使い、ほかのアイコンは `masks` の [PNG](../shared/images/) を使います。図形から作り直す場合だけ `content/packer-editor/` の `make-icons.ps1` と `make-toolbar-icons.ps1` を実行してください。これらは既存 PNG を上書きします。
- 変更後は `./Build.ps1 -RecordOnly` で定義を再生成し、ワールドで確認する場合は [配置手順](#resoloop-からワールドに生成する)に従います。ビルドスクリプトの C# を編集した場合は新しい PowerShell プロセスで再実行してください。

[構成、編集できる範囲、動作確認の手順](DEVELOPMENT.md) も参照してください。

## 追加の検証

```powershell
# 直接生成用の型変換、参照、Canvas の検査をオフラインでテスト
node --test scripts/world.test.cjs

# UI と接続定義の検査のみ
./Build.ps1 -ValidateOnly

# 必要な場合だけ、起動中のワールドの ResoniteLink ポートで型を検証
./Build.ps1 -ValidateOnly -Port 12345

# 検証用の編集モジュールとプローブもコンパイル
./Build.ps1 -Fixture -RecordOnly
```

`-ValidateOnly` は読み取り検証用です。ワールドへの書き込みは `Deploy.ps1` に `-Apply` を付けて行います。ビルド時に `FrooxEngine.dll` が見つからない場合はインストール先を確認し、`System.Runtime` の読み込みに失敗した場合は `[Environment]::Version` と `dotnet --list-runtimes` で .NET 11 を確認してください。

## Git で共有するもの

作業コピーには `TRPGItemPacker/` と同じ階層に `shared/` が必要です。ResoLoop 版の生成元、基準ファイル `base/TRPGItemPacker-V2.1.brson`、次の共通定義を Git で管理します。

| 定義 | 内容 |
| --- | --- |
| [content/packer.json](content/packer.json) | 本体のルート、主要スロット、画像 |
| [content/packer-editor/live.json](content/packer-editor/live.json) | 本体直下の `UI`、`DV`、`System`、`Assets` の部分定義 |
| [flux/packer-editor/live.json](flux/packer-editor/live.json) | 8 モジュールとポートの接続 |

生成元を編集したら `./Build.ps1 -RecordOnly` で再生成し、定義の差分も同じコミットに含めます。ワールドに生成する際は、これらの定義と本体の内部参照をまとめて処理する `Deploy.ps1` を使います。個別の JSON の直接適用は避けてください。

接続先ごとの配置用 JSON はリポジトリ直下の `.work/TRPGItemPacker/` に置きます。`.resoloop/`、`.tools/`、`build/`、テスト用の `fixture.json` は Git 管理から除外します。

本体の原作者表記と出典は [DEVELOPMENT.md](DEVELOPMENT.md) に記載しています。公開範囲や再配布条件はグループで確認してください。
