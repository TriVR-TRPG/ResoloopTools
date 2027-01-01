# ResoloopTools

主に ResoLoop で作られた Resonite アイテムのソース管理リポジトリです。

開発時の手順や作業ファイルの置き場所は[共通の作業ルール](AGENTS.md)を参照してください。

## 収録ツール

| ディレクトリ | 概要 |
| --- | --- |
| [`FlexTable/`](FlexTable/README.md) | Resonite 内で使う表計算アイテム |
| [`SoundDeck/`](SoundDeck/README.md) | 動画・音源をリストに登録し、BGM と SE を各1曲まで再生するアイテム |
| [`TRPGItemPacker/`](TRPGItemPacker/README.md) | TRPGのアイテムをパネルにまとめ、矩形選択・一括移動・整列・公開範囲の設定ができるツール |

リポジトリ全体を取得し、各ツールのディレクトリで README の手順を実行してください。TRPGItemPacker の[開発版](TRPGItemPacker/README.md#resoloop-からワールドに生成する)と[リリース用アイテム](TRPGItemPacker/README.md#リリース用アイテムを生成する)は、どちらも ResoLoop でワールドに直接生成します。

## 共通画像

[shared/images.json](shared/images.json) で、背面ロゴと配置設定を `trivrLogo`、ResDB アイコンを `icons`、PNG の相対パスを `masks` にまとめています。歯車は FlexTable の設定と SoundDeck の編集の両方で `icons.settings` を使います。各ツールでは操作と画像キーの対応、色、表示サイズを決めます。

PNG は [shared/images/](shared/images/) のファイルを直接参照します。追加するときは画像と `images.json` からの相対パスを一緒にコミットします。ビルドで画像は生成しません。[背面ロゴの配置](AGENTS.md#背面ロゴと画像)と[バージョン管理](AGENTS.md#バージョン管理)は全ツール共通です。
