# TRPGItemPacker for Resonite

TRPGItemPacker by hamadori V2.1 をベースに、編集した ProtoGraph、UI 設定、アイコンを組み込んだ Resonite パッケージを生成します。通常のビルドはワールドへの接続も、元アイテムの手動配置も不要です。

## 最初のビルド

Windows で Resonite、.NET 11 SDK、PowerShell 7.7、Node.js 24 を用意します。PowerShell 7.7 以降の .NET 11 で実行してください。Resonite のインストール済み DLL をローカルで読みます。npm パッケージは不要です。

リポジトリ全体を取得し、ルートを PowerShell で開きます。次のコマンドで作業ディレクトリに移動し、初回だけツールをインストールします。

```powershell
Set-Location ./TRPGItemPacker
dotnet tool install ResoLoop --version 0.2.0 --tool-path ./.tools/bin
dotnet tool install Papaltine.FluxSDK --version 1.10.3 --tool-path ./.tools/bin
```

Steam の「ローカルファイルを閲覧」で開くフォルダーを指定してください。標準の Steam ライブラリを使っていればパス指定を省略できます。

```powershell
./Build.ps1 -ResonitePath 'C:\Program Files (x86)\Steam\steamapps\common\Resonite'
```

最後の `OK` と **`build/TRPGItemPacker.resonitepackage`** を確認してください。テスト用ワールドにこのファイルをドラッグしてインポートし、アイテムを取り出します。アイコンを同梱するため、単体の中間ファイル `.brson` は配布用に使いません。

## 開発する

[共通ルール](../AGENTS.md) に沿って [VERSION](VERSION) で開発版を管理します。V2.1 の基準ファイルは維持し、通常のビルドでは `TRPGItemPacker V2.1.0-dev` のように開発版の番号を付けます。

- ロジックは `flux/packer-editor/*.pg` を編集します。例として `PackerUI.pg` の `FollowLabel` を変更し、再ビルドすると追従ボタンの文言が変わります。
- 公開範囲と配置編集の幅・余白は `content/packer-editor/subpanel-layout.json`、色設定は `color-layout.json`、説明文は `color-help-node.cjs` で調整します。
- アイコンは [共通画像一覧](../shared/images.json) の `packer-*` に対応する [PNG](../shared/images/packer/) を使います。図形から作り直す場合だけ `content/packer-editor/` の `make-icons.ps1` と `make-toolbar-icons.ps1` を実行してください。これらは既存 PNG を上書きします。
- 変更後は同じ `Build.ps1` を実行します。ビルドスクリプトの C# を編集した場合は新しい PowerShell プロセスで再実行してください。

[構成、編集できる範囲、動作確認の手順](DEVELOPMENT.md) も参照してください。

## 追加の検証

```powershell
# UI と接続定義の検査のみ
./Build.ps1 -ValidateOnly

# 必要な場合だけ、起動中のワールドの ResoniteLink ポートで型を検証
./Build.ps1 -ValidateOnly -Port 12345

# テスト用の2モジュールもコンパイル。配布用パッケージには入らない
./Build.ps1 -Fixture -ResonitePath 'C:\Program Files (x86)\Steam\steamapps\common\Resonite'
```

`-Port` は読み取り検証用です。ワールドの既存アイテムは変更しません。ビルド時に `FrooxEngine.dll` が見つからない場合はインストール先を確認し、`System.Runtime` の読み込みに失敗した場合は `[Environment]::Version` と `dotnet --list-runtimes` で .NET 11 を確認してください。

## Git で共有するもの

作業コピーには `TRPGItemPacker/` と同じ階層に `shared/` が必要です。基準ファイル **`base/TRPGItemPacker-V2.1.brson`** は Git で管理しています。生成物、導入したツール、セッションの状態は除外します。

本体の原作者表記と出典は [DEVELOPMENT.md](DEVELOPMENT.md) に記載しています。公開範囲や再配布条件はグループで確認してください。
