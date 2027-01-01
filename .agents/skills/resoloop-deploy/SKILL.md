---
name: resoloop-deploy
description: ResoloopTools の FlexTable、TRPGItemPacker、SoundDeck を ResoLoop でワールドに生成・再配置し、差分と実物を検証する。「確認用に置いて」「もう一度生成して」、リリース用個体の生成、配置記録の照合、SoundDeck の保存保護の移植に使う。
---

# ResoLoopでの生成と配置

[バージョン規則](../../../AGENTS.md#バージョン管理)と依頼内容から対象の版を決める。ビルドだけなら下表のビルドで終了する。公開用個体の生成と外部への公開は別の操作として扱う。

## 接続先と対象を照合する

1. 接続先が不明なときは `resoloop discover --json` でワールド名・セッションID・URLを確認し、対象の `RESONITE_LINK_URL` または配置スクリプトのポートを指定する。再接続時は同じポートでも照合し直す。
2. `resoloop find --name <ツール名> --json` と、ツール直下や `.work/` 内の作業コピーの配置記録を調べる。記録に `worldSessionId` があれば discover の `sessionId` と照合する。配置記録の `sessionId` や接続ごとの `connectionId` をワールドの識別に使わない。
3. 配置記録や検索で得た本体IDを `resoloop inspect <ID> --depth 2 --members --json` で読み、親、子の構成、`DV/Static.ToolName` と `DV/Static.Version` を照合する。改名・Grab・追従で検索や元の親から外れることがある。接続失敗、同名候補、IDの不一致は原因を調べ、対象が確定するまで書き込まない。

## 作業先を選ぶ

- **開発中の個体を更新する場合**は照合した作業先を使う。UIとFluxに別々の配置記録がある場合は対で維持する。独立したコピーでは、生成元と共通画像も対象の版に合わせる。不在を確認した場合は新規生成する。
- **新規生成・比較・PR検証**には[独立した作業コピー](../../../AGENTS.md#配布とレビュー)と新しい配置記録を使う。既存の個体や利用者データを残し、同名の本体と衝突する場合はツールが対応する別の親や検証用の版名で区別する。確認用には通常の本体を生成する。既定の親が使えるなら確認用だけの親を増やさない。
- **公開用**は対象版のソースと画像、版ごとの専用の配置記録を使う。`Static.PublishedAt` は新規生成時にだけ設定されるため、開発版の記録を流用しない。

## ツール別の入口

各ツールのディレクトリから実行する。ポート、Resoniteのパスなどの引数はリンク先の手順に従う。

| ツール | ビルド | 差分確認と反映 | 配置記録の本体ID |
| --- | --- | --- | --- |
| [FlexTable](../../../FlexTable/README.md#gitから取得したソースで生成する) | `./Deploy-FlexTable.ps1 -BuildOnly` | `./Deploy-FlexTable.ps1` で確認後、同じ引数に `-Apply` を付ける | `.resoloop/state/spreadsheet.json` の `slots.item.id` |
| [TRPGItemPacker](../../../TRPGItemPacker/README.md#resoloop-からワールドに生成する) | `./Build.ps1 -RecordOnly` | `./Deploy.ps1` で確認後、同じ引数に `-Apply` を付ける | `.resoloop/packer-<キー>.json` の `slots.packer.id` と対応する `-record.json` の `id` |
| [SoundDeck](../../../SoundDeck/README.md#ビルドと開発用ワールドへの配置) | `node deploy.mjs build` | [保存保護の参照元](#sounddeckの作業先と保存保護)を確認し、`node deploy.mjs diff` → `node deploy.mjs apply` | `.resoloop/state/sounddeck.json` の `slots.item.id` |

- FlexTable の検証用識別子には配置時の `-Version` を使える。`Static.ToolName` は維持する。
- TRPGItemPacker の `live.json` は部分定義。通常の配置には本体を組み立てる `Deploy.ps1` を使う。配置済みの同一ビルドは検査のみ。別ビルドを並べる場合は `-Parent` で分ける。[リリース用の生成](../../../TRPGItemPacker/README.md#リリース用アイテムを生成する)もワールドに直接行う。

## 差分と実物を検証する

1. 定義を検証し、差分の対象・件数・操作を確認する。新規なら作成のみ。更新で削除が含まれる場合は、配下のSlotとComponentも配置記録と照合し、管理外の子を巻き込まない。
2. 意図した差分だけになったら反映する。本体が見えてからもFluxや参照の組み込みが続くため、処理終了まで待つ。中断時は同じ作業先で現物と記録を照合して差分を取り直す。確認用の複数個体は視点、各ルートの原点、パネル実寸を見て重ならない位置に残す。
3. 生成されたID、親、版、`Static.PublishedAt`、変更した接続先と初期状態を読み戻す。同じ配置用定義と記録で再度差分を取り、意図しない変更がないことを確かめる。次回のために作業先と本体IDを対応付けておく。
4. Fluxの生成方法を変えた場合は、モジュール内のノードと代表操作の結果も確かめる。成功表示でも空のグラフなら、プロジェクト起点の `module` と `source` の相対パスを照合する。例えば [ItemPackerの検証用マニフェスト](../../../TRPGItemPacker/DEVELOPMENT.md#変更箇所の目安)では `build/PackerEditorFixture.pg` に対し `module` は `build/PackerEditorFixture`。全選択の件数と選択解除時のパネル更新回数を調べる。

## SoundDeckの作業先と保存保護

- 新しい開発用コピーはリポジトリ直下で `node .agents/skills/resoloop-deploy/scripts/prepare-sounddeck-dev.mjs` を実行する。[準備スクリプト](scripts/prepare-sounddeck-dev.mjs) は生成元と `shared/images.json` をコピーし、再生成した定義と管理対象のJSONを比較する。出力先を作業先にする。公開用は[公開用の生成](../../../SoundDeck/AGENTS.md#公開用の生成)に従う。
- 新規配置では[保存保護ボタンの接続](../../../SoundDeck/README.md#保存保護ボタンの組み込み)を同じワールドの旧版から移植する。接続済みの本体の更新には移植元は不要。旧版がなければ代替を使える場合もユーザーに知らせる。代替もなければ保護ボタン付きの旧版を1台取り出すよう案内し、配置前に止める。移植元は接続確認が済むまで残す。
- 複数候補や自動検出に対応しない版では、照合した `System/Save protection/Binding` のSlot IDを `SOUNDDECK_PROTECTION_SOURCE` に指定する。詳細差分を取るときは実行中の版の配置用定義を使う。現行版は `build/sounddeck-deploy.json`。
- 配置後は保護ボタンの接続、Deck、両出力の参照、`$slot:rows` の中身を確認する。新規なら空・未保護、更新なら変更対象外の行と保護が保たれることを確認する。
- 保護の動作確認には未保護の検証用コピーを使う。空のリストで保護し、ルートの `SimpleAvatarProtection` が1個、所有者が押した人、処理後の `SceneInspector.ComponentView` が空であることを照合する。音源追加後の表示と再操作も確認する。通常のコンポーネント削除で保護を外すと本体を失うおそれがある。
