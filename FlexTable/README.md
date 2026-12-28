# FlexTable for Resonite

Resonite内で使う表計算アイテムの開発用ソースです。列ごとの型指定（`Text` と `Check`）、セルの編集と値の持ち出し、行・列の追加・削除・並べ替え・リサイズ、合計、CSVの取り込みに対応しています。

操作方法と挙動は [SPEC.md](SPEC.md)、配布用の表の生成方針は[共通ルール](../AGENTS.md#配布とレビュー)を参照してください。以下の既存アイテムへの反映手順は開発用です。

## 開発環境

Windows、PowerShell 7、Python 3.10以降、.NET 11 SDK、Resoniteを用意します。Pythonは標準ライブラリだけを使います。このリポジトリのルートで、固定したバージョンのツールを導入します。

```powershell
dotnet tool install ResoLoop --version 0.2.0 --tool-path ./.tools/bin
dotnet tool install Papaltine.FluxSDK --version 1.10.3 --tool-path ./.tools/bin
```

[ResoLoopの配布ページ](https://www.nuget.org/packages/ResoLoop/0.2.0) · [Flux-SDKのセットアップ](https://flux-sdk.samsmucny.com/ProtoGraph/Getting-Started.html) · [.NET SDK](https://dotnet.microsoft.com/download)

## ワールドを開く前にビルドする

```powershell
.\Deploy-FlexTable.ps1 -BuildOnly -ResonitePath 'C:\Program Files (x86)\Steam\steamapps\common\Resonite'
```

UI定義と画像を再生成し、7つのProtoFluxモジュールを `build/` に出力します。現行のResoniteのDLLを読めるよう、スクリプト内でFlux-SDKを.NET 11上で実行します。ResoLoopがFlux-SDKを検証対象バージョン外と表示する場合は、このビルド結果でコンパイルを確認できます。

## Gitから取得したソースで生成する

開発者ごとにテスト用ワールドを開き、Dashboardの Session → Settings で ResoniteLink を有効にします。以下のポートとインストール先は各自の環境に合わせてください。インストール先はSteamの「ローカルファイルを閲覧」で開くResoniteフォルダーです。

```powershell
$config = @{
    Port = 12345
    ResonitePath = 'C:\Program Files (x86)\Steam\steamapps\common\Resonite'
    Version = '2.4-dev'
}

# 接続、定義、既存ワールドとの差分を確認
.\Deploy-FlexTable.ps1 @config

# 確認した内容をワールドに配置
.\Deploy-FlexTable.ps1 @config -Apply
```

スクリプトはUI定義を再生成し、入力と表の処理を設定します。初回は3列×3行で、タイトルの初期値は `null` です。`-Python` にPython実行ファイルのパスも指定できます。

開発・検証用の表でも `DV/ToolName` は `FlexTable` に固定します。区別する場合は `-Version` で `DV/Version` を指定します。先頭の `V` は自動で付くため、上の例でタイトルが空欄のときは `FlexTable V2.4-dev` と表示されます。

`-Version` を省略すると `build_content.py` の `VERSION` を使います。リリース時はこの値を変更して再生成します。

差分確認と配置の際には、リポジトリ直下の `.work/FlexTable/` に配置用の `.spreadsheet-deploy.json` と参照画像を自動生成します。Gitで管理する `content/spreadsheet.json` には配置時のバージョン指定は反映されません。

差分確認と配置は同じバージョン指定・ワールドで行います。再配置するときはタイトル欄を空にして、ルート名が既定の表示に戻ったことを確認してください。バージョンを変更すると、配置記録にある表をそのまま更新します。ワールドや開発用アイテムを切り替える場合は別のチェックアウトを使うと、配置先を記録する `.resoloop/` のチェックポイントを混同せずに済みます。

ワールドから表を削除した場合も、同じ手順で差分を確認し、`-Apply` で最新のコードから再生成できます。新しい表は空の3列×3行で始まります。接続に失敗した場合や、配置記録の対象が見つからず同名のアイテムが別にある場合は、重複作成を避けるため処理を停止します。

### UIXの退避と表示の復旧

開発中にセルを退避するときは表のルートごと複製し、元のセルはCanvas内に残します。Canvas配下のUIXスロットをCanvas外の非アクティブなスロットへ移すと、Resoniteの `RectTransform.UnregisterParent()` で例外が起き、Canvasが無効になる場合があります。CSV取り込み時の移動は一時領域からCanvas内への一方向です。

表示が消えたときは `Canvas.Enabled` を確認します。再度有効にしても古い表示が残る場合は、有効にした状態で表のルートごと複製します。複製先でラベルの描画、セル値、列幅の参照、合計を確認してから切り替えます。複製でSlotのIDが変わるため、配置記録や外部からの参照も確認してください。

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
| `content/spreadsheet-assets/` | 表の描画に使う画像と、生成したReceivableアイコン |

背面の `Logo` と上部バーの `Grab`、`Setting`、`Edit` にはワールドに置かれた画像のResDB URLを使います。`build_content.py` の `LOGO_URL` にロゴの参照先を、`TOOLBAR_ICONS` に各アイコンの参照先をまとめています。

Receivableアイコン、角丸背景、編集枠、行・列の追加ボタンの円は、ビルド時に `write_white_mask` で白単色の画像として生成します。形や濃淡はアルファ値で表し、表示色は `UIX.Image.Tint` で指定します。追加ボタンの円は `Button.BaseColor` に基準色を設定し、`ColorDrivers` で操作に応じて `Tint` を変えます。

UIや接続を変更したときは、上記の `-BuildOnly` または `py -3 flux/spreadsheet/build_content.py` で `content/spreadsheet.json`、モジュールマニフェスト、画像を再生成します。[生成物のコミット方法](../AGENTS.md#作業ファイルとコミット)は各ツールで共通です。

テスト用の表での検証には、[変更時の確認項目](SPEC.md#変更時の確認項目)を使います。


