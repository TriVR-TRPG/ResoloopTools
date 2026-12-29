# ResoloopTools

主に ResoLoop で作られた Resonite アイテムのソース管理リポジトリです。

開発時の手順や作業ファイルの置き場所は[共通の作業ルール](AGENTS.md)を参照してください。

## 収録ツール

| ディレクトリ | 概要 |
| --- | --- |
| [`FlexTable/`](FlexTable/README.md) | Resonite 内で使う表計算アイテム |
| [`SoundDeck/`](SoundDeck/README.md) | 動画・音源をリストに登録し、BGM と SE を各1曲まで再生するアイテム |

## 共通画像

[shared/images.json](shared/images.json) で、背面ロゴと配置設定を `rearLogo`、ResDB アイコンを `icons`、生成するPNGのファイル名を `masks` にまとめています。歯車は FlexTable の設定と SoundDeck の編集の両方で `icons.settings` を使います。各ツールでは操作と画像キーの対応、色、表示サイズを決めます。

PNG は [shared/ui_masks.py](shared/ui_masks.py) の `write_masks` に出力先と必要なキーを渡して生成します。共通画像を更新したら、利用するツールの生成物も更新します。[背面ロゴの配置](AGENTS.md#背面ロゴと画像)と[バージョン管理](AGENTS.md#バージョン管理)は全ツール共通です。
