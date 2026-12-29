# SoundDeck

Resonite 内で動画と音声の音を管理するパネルです。動画の映像は表示しません。登録と再生に Inspector や外部サーバーは不要です。

## 使い方

1. MP3、MP4、WAV などを Resonite に取り込み、標準プレイヤーを出します。元のプレイヤーの音は止めておきます。
2. そのプレイヤーを1つだけ手に持ったまま、パネルの **＋ リストに追加** を押します。追加時は **BGM** です。効果音を登録したら行の左端の **BGM** を押して **SE** に変更します。元のプレイヤーは自動で削除・停止されません。
3. 行の **再生** を押します。BGM はループ、SE は1回です。同じ種別は先に再生していた曲から切り替わり、同じ曲をもう一度押すと先頭から再生します。もう一方の種別はそのままです。
4. 上部の **停止** は種別ごとに止めます。行の **停止** はその行が再生中のときだけ効きます。
5. **編集モード** をオンにすると各行に **削除** が表示されます。削除はリスト内のその行だけに作用します。再生中の行の種別を変更したり削除したりすると、その音も止まります。

5件を超えたらリスト内をスクロールします。保存するときは SoundDeck 本体を保存します。ローカル素材はアップロードが完了するまで他ユーザーや別セッションで利用できないことがあります。

## 対応する入力と負荷

| 標準プレイヤーが公開する変数 | 登録するデータ |
| --- | --- |
| `UserVideoPlayer/asset_uri` | 動画や MP3 の URI |
| `UserAudioPlayer/audio_clip` | WAV などの `StaticAudioClip` の複製 |

拡張子で判定しません。上記の変数を公開しない独自プレイヤー、空のプレイヤー、複数を同時に持った状態には対応していません。

各種別に `AudioOutput` を1つ配置し、動画用の `VideoTextureProvider` と音声用の `AudioClipPlayer` を切り替えます。切り替え前に両方を停止し、前の URL とクリップ参照を解除します。動画用は合計2個で固定し、音声優先で読み込みます。各プレイヤーの `AssetLoader<VideoTexture>` で動画アセットの読み込みを維持します。`AudioOutput.Source` だけでは MP3 の URL を設定して再生を開始してもデータが読み込まれません。各行にはプレイヤーも毎フレーム実行する処理も追加しません。行数に応じて UI と登録データの容量は増えます。

## 名前と外観

ルートの `DV/ToolName` と `DV/Version` からスロット名と見出しを組み立てます。バージョンは `V` を除いて指定します。初期表示は `SoundDeck V1.1` です。`build.mjs` 冒頭でツール名、バージョン、背面ロゴの URL を設定します。ロゴは FlexTable と共通です。前面と背面の背景は深度を書き込み、後ろにあるプレイヤーの UI を隠します。

## ビルドと開発用ワールドへの配置

Node.js 22 以降、.NET 11 SDK、ResoLoop CLI、Flux-SDK を使用します。動作確認環境は Node.js 24、ResoLoop 0.2.1-dev、Flux-SDK 1.11.0、Resonite 2026.12.24.1224 です。以下は `SoundDeck` ディレクトリで実行します。

```powershell
dotnet tool install ResoLoop --tool-path .tools/bin
dotnet tool install Papaltine.FluxSDK --version 1.11.0 --tool-path .tools/bin
$env:PATH = (Resolve-Path .tools/bin).Path + ';' + $env:PATH
$env:RESOLOOP_FLUX_EXECUTABLE = (Get-Command flux-sdk).Source
$env:RESONITE_MANAGED_DATA_PATH = Split-Path (Get-Process Resonite).Path
node deploy.mjs build

# 開発用ワールドで ResoniteLink を有効にして、ポート番号を合わせます。
$env:RESONITE_LINK_URL = 'ws://localhost:12345/'
node deploy.mjs diff
node deploy.mjs apply
```

`build.mjs` から UI 定義と接続定義を再生成します。`flux/Deck.pg` に登録・再生の処理があります。`apply` は配置後に再度差分を取り、出力の参照先を確認します。配置記録は `.resoloop/` にあります。別ワールドで新規生成する場合は別の作業コピーを使い、配置記録を混ぜないでください。

## 確認手順

- 空の手で追加しても行が増えず、案内が表示されることを確認します。
- MP3、MP4、WAV を追加し、すべて BGM になることを確認してから WAV を SE に変更します。元のプレイヤーを止め、各行の表示と再生を確認します。
- BGM 再生中に SE を鳴らし、別の BGM と切り替えます。ループ、SE の自然終了、連打、各種別の停止を確認します。
- 再生していない行の停止で別の曲が止まらないこと、編集モードを往復して削除ボタンの表示と操作可否が連動することを確認します。
- 標準プレイヤーの手前に置き、前面の文字と背面ロゴの向き、背景の遮蔽を確認します。
- 登録行を増やし、スクロール後のボタンの反応、種別変更と削除が対象の行だけに効くことを確認します。
- 保存・再読込と本体の複製後に、元のプレイヤーなしで再生できること、片方の操作が別の個体に影響しないことを確認します。
