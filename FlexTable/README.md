# FlexTable for Resonite

Resonite内で使う表計算アイテムの開発用ソースです。列ごとの型指定（`Text` と `Check`）、セルの編集と値の持ち出し、行・列の追加・削除・並べ替え・リサイズ、合計、CSVの取り込みに対応しています。

操作方法と挙動は [SPEC.md](SPEC.md)、配布用の表の生成方針は[共通ルール](../AGENTS.md#配布とレビュー)を参照してください。以下の既存アイテムへの反映手順は開発用です。

## 開発環境

Windows、PowerShell 7、Python 3.10以降、.NET 11 SDK、Resoniteを用意します。Pythonは標準ライブラリだけを使います。以下のコマンドはすべて `FlexTable/` で実行します。

```powershell
dotnet tool install ResoLoop --version 0.2.0 --tool-path ./.tools/bin
dotnet tool install Papaltine.FluxSDK --version 1.10.3 --tool-path ./.tools/bin
```

[ResoLoopの配布ページ](https://www.nuget.org/packages/ResoLoop/0.2.0) · [Flux-SDKのセットアップ](https://flux-sdk.samsmucny.com/ProtoGraph/Getting-Started.html) · [.NET SDK](https://dotnet.microsoft.com/download)

## ワールドを開く前にビルドする

```powershell
.\Deploy-FlexTable.ps1 -BuildOnly -ResonitePath 'C:\Program Files (x86)\Steam\steamapps\common\Resonite'
```

UI定義を再生成し、7つのProtoFluxモジュールを `build/` に出力します。現行のResoniteのDLLを読めるよう、スクリプト内でFlux-SDKを.NET 11上で実行します。ResoLoopがFlux-SDKを検証対象バージョン外と表示する場合は、このビルド結果でコンパイルを確認できます。

## Gitから取得したソースで生成する

開発者ごとにテスト用ワールドを開き、Dashboardの Session → Settings で ResoniteLink を有効にします。以下のポートとインストール先は各自の環境に合わせてください。インストール先はSteamの「ローカルファイルを閲覧」で開くResoniteフォルダーです。

```powershell
$config = @{
    Port = 12345
    ResonitePath = 'C:\Program Files (x86)\Steam\steamapps\common\Resonite'
}

# 接続、定義、既存ワールドとの差分を確認
.\Deploy-FlexTable.ps1 @config

# 確認した内容をワールドに配置
.\Deploy-FlexTable.ps1 @config -Apply
```

スクリプトはUI定義を再生成し、入力と表の処理を設定します。初回は3列×3行で、タイトルの初期値は `null` です。`-Python` にPython実行ファイルのパスも指定できます。

通常の開発では [VERSION](VERSION) の番号を使います。タイトルが空欄なら `FlexTable V2.5.0-dev` のように表示されます。検証用の表を区別する場合は `DV/Static.ToolName` を維持し、`-Version 2.5.0-dev.resoloop-test.1` のように指定します。

新しい公開版は[共通のバージョン規則](../AGENTS.md#バージョン管理)に従い、`FlexTable/` と `shared/` を並べた独立した作業コピーで生成します。コピーの `FlexTable/VERSION` に公開番号を書き、`-BuildOnly` で生成します。成功後に開発側の `VERSION` を同じ番号の `-dev` に更新して再生成します。

差分確認と配置の際には、リポジトリ直下の `.work/FlexTable/` に配置用の `.spreadsheet-deploy.json` を生成します。Gitで管理する `content/spreadsheet.json` には配置時のバージョン指定は反映されません。両方の定義から同じ `../../shared/images/` を参照します。

差分確認と配置は同じバージョン指定・ワールドで行います。再配置するときは、表を離して `Root` 直下に戻し、タイトル欄を空にして既定の名前に戻ったことを確認してください。開発版同士のバージョン変更は配置済みの表に反映できます。

公開日時を正しく記録するため、公開版はバージョンごとに独立した作業コピーと配置記録を使います。開発版や別の公開版の `.resoloop/` を引き継いで版を切り替えようとすると、配置前に停止します。

接頭辞を導入する前に生成した行・列・セルには旧名のDVと参照が残ります。配置スクリプトはそれらを自動移行しません。新規生成した表のDVを外部から参照する場合は、[変数名の規則](SPEC.md#データ保持と複製)に従い、`FlexTable/State.Edit` のように接頭辞を含めて指定します。

ワールドから表を削除した場合も、同じ手順で差分を確認し、`-Apply` で最新のコードから再生成できます。新しい表は空の3列×3行で始まります。接続に失敗した場合や、配置記録の対象が見つからず同名のアイテムが別にある場合は、重複作成を避けるため処理を停止します。

### UIXの退避と表示の復旧

セルを退避するときは表のルートごと複製し、元のセルはCanvas内に残します。CSV取り込みでは一時領域で新しい行・列を作り、Canvas内へ一方向に移します。既存セルを一時領域へ移すと、表が消える場合があります。

表示が消えたときは[Canvasの復旧手順](../.agents/skills/resonite-item-architecture/references/ui-reuse.md#slotの移動後にcanvasが消える)を参照してください。FlexTableでは、列の型ボタンに古いラベルが残った状態から、Canvasを再度有効にして表のルートごと複製すると表示が復旧しました。切り替え前にセル値、変換前の文字列、列幅の参照、合計とラベルの描画を確認します。

## 変更する場所

| ファイル | 用途 |
| --- | --- |
| `flux/spreadsheet/build_content.py` | UIXのLayout、編集・設定のDVとDriver、アセット参照、テンプレート、Fluxの接続定義 |
| `Table.pg` | 行・列・セルの生成や構造変更 |
| `TableLayout.pg` | タイトルのプレースホルダーとルート名、設定・合計の表示に応じた余白、合計見出しとCSV欄の表示 |
| `HandleInput.pg` | 行と列のテンプレートに配置し、ドラッグ中のCanvas内座標を表に渡す |
| `TablePointer.pg` | 表全体で共有するドラッグ、リサイズ、ガイドの処理 |
| `TableCsv.pg` | CSVの検証と作業用セルへの書き込み |
| `TableTotals.pg` と `CellInput.pg` | 列の型、セルの表示とチェック操作、入力イベント、合計の再計算 |
| [`../shared/images/`](../shared/images/) | 表の描画に使う画像とReceivableアイコン |

背面の `trivrLogo` と上部バーの `Grab`、`Setting`、`Edit` は [共通画像定義](../shared/images.json) を参照します。`build_content.py` の `TOOLBAR_ICONS` で表の各操作に画像を割り当てます。

Receivableアイコン、角丸背景、編集枠、行・列の追加ボタンの円は、Gitで管理する白単色のPNGです。形や濃淡はアルファ値で表し、表示色は `UIX.Image.Tint` で指定します。追加ボタンの円は `Button.BaseColor` に基準色を設定し、`ColorDrivers` で操作に応じて `Tint` を変えます。

UIや接続を変更したときは、上記の `-BuildOnly` または `py -3 flux/spreadsheet/build_content.py` で `content/spreadsheet.json` とモジュールマニフェストを再生成します。[生成物のコミット方法](../AGENTS.md#作業ファイルとコミット)は各ツールで共通です。

テスト用の表での検証には、[変更時の確認項目](SPEC.md#変更時の確認項目)を使います。


