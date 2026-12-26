# FlexTable for Resonite

Resonite内で使う表計算アイテムの開発用ソースです。セルの編集と値の持ち出し、行・列の追加・削除・並べ替え・リサイズ、合計、CSVのプレビューと取り込みに対応しています。

操作方法と挙動の詳細は [SPEC.md](SPEC.md) を参照してください。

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

UI定義と画像を再生成し、6つのProtoFluxモジュールを `build/` に出力します。現行のResoniteのDLLを読めるよう、スクリプト内でFlux-SDKを.NET 11上で実行します。ResoLoopがFlux-SDKを検証対象バージョン外と表示する場合は、このビルド結果でコンパイルを確認できます。

## Gitから取得したソースで生成する

開発者ごとにテスト用ワールドを開き、Dashboardの Session → Settings で ResoniteLink を有効にします。以下のポートとインストール先は各自の環境に合わせてください。インストール先はSteamの「ローカルファイルを閲覧」で開くResoniteフォルダーです。

```powershell
$config = @{
    Port = 12345
    ResonitePath = 'C:\Program Files (x86)\Steam\steamapps\common\Resonite'
    Name = 'FlexTable Dev'
}

# 接続、定義、既存ワールドとの差分を確認
.\Deploy-FlexTable.ps1 @config

# 確認した内容をワールドに配置
.\Deploy-FlexTable.ps1 @config -Apply
```

スクリプトはUI定義を再生成し、セルの入力処理、表の処理、タイトルからRoot名へのDriveの順に設定します。初回は3列×3行です。`-Python` にPython実行ファイルのパスも指定できます。

差分確認と配置の際には、リポジトリ直下の `.work/FlexTable/` に配置用の `.spreadsheet-deploy.json` と参照画像を自動生成します。Gitで管理する `content/spreadsheet.json` には配置時に指定した名前は入りません。

差分確認と配置は同じ名前・ワールドで行います。このスクリプトを使って更新するときは、タイトルを最初に指定した `Name` に戻してから実行してください。ワールドや開発用アイテムを切り替える場合は別のチェックアウトを使うと、配置先を記録する `.resoloop/` のチェックポイントを混同せずに済みます。

ワールドから表を削除した場合も、同じ手順で差分を確認し、`-Apply` で最新のコードから再生成できます。新しい表は空の3列×3行で始まります。接続に失敗した場合や、配置記録の対象が見つからず同名のアイテムが別にある場合は、重複作成を避けるため処理を停止します。

## 変更する場所

| ファイル | 用途 |
| --- | --- |
| `flux/spreadsheet/build_content.py` | UIX、アセット参照、テンプレート、Fluxの接続定義 |
| `Table.pg` | モードと行・列・セルの生成や構造変更 |
| `TableLayout.pg` | Canvas・行列・セルの寸法と位置、操作状態 |
| `TablePointer.pg` | 設定モードのドラッグ、リサイズ、ガイド |
| `TableCsv.pg` | CSVプレビュー・確定 |
| `TableTotals.pg` と `CellInput.pg` | 合計と、セル編集後に再計算を起こす入力イベント |
| `content/spreadsheet-assets/` | 表の描画に使う画像 |

UIや接続を変更したときは、`py -3 flux/spreadsheet/build_content.py` を実行し、変更された `content/spreadsheet.json`、モジュールマニフェスト、生成画像もソースと一緒にコミットします。Canvasとセルの矩形は保持した寸法をDriveし、表の操作イベントで寸法を更新します。

開発時は、モード切り替え、途中への行・列の挿入、リサイズ、並べ替え、CSVのプレビューと確定、複製後のセルの値と配置をテスト用の表で確認します。ツールの実行ファイル、ワールドの接続・配置状態、個人のデータは `.gitignore` で管理対象から外します。


