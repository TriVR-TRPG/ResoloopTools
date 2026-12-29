---
name: sounddeck-deploy
description: ResoloopTools の SoundDeck を生成・再生成し、ResoniteLink 経由で開発ワールドへ配置・検証する。既存の配置記録の照合、公開用ビルドの切り分け、保存保護ボタンの組み込みを扱う。SoundDeck の「もう一度生成して」にも使う。
---

# SoundDeck の生成と配置

[共通のバージョン規則](../../../AGENTS.md#バージョン管理)、[公開用の生成](../../../SoundDeck/AGENTS.md#公開用の生成)と [ビルド環境](../../../SoundDeck/README.md#ビルドと開発用ワールドへの配置)を確認する。ビルドだけの依頼なら `node deploy.mjs build` まで。開発ワールドに置いてきた本体の再生成では、配置と読み戻しまで行う。公開用の生成と外部への公開は別の操作として扱う。

## 対象を決める

1. 前回の接続先が使えないときやポートが不明なときは `resoloop discover --json` で探す。対象を特定できたら `RESONITE_LINK_URL` にその接続先を設定する。`resoloop status --json` の `connectionId` は接続ごとに変わる。ポートや接続成功だけでワールドを決めない。
2. `resoloop find --name SoundDeck --json` で版と階層を調べる。前回の作業先は `SoundDeck/` または `.work/SoundDeck/` 内の作業コピー。各 `.resoloop/state/sounddeck.json` の `worldSessionId` を発見した接続先の `sessionId` と照合し、`slots.item.id` を使って `resoloop inspect <ID> --depth 0 --json` で現物を確認する。検索失敗やIDの不一致だけで不在と判断しない。
3. 同名候補が複数ある、配置記録と現物が矛盾するなど、対象が確定しなければ書き込まずに調べる。既存の音源・保護・公開版を消して新規配置の条件を作らない。

## 作業先を選ぶ

- **開発版を更新する場合**は照合できた作業先を使う。独立した作業コピーなら、最新の生成元に加えてリポジトリの `shared/images.json` を作業先の `shared/images.json` に反映してからビルドする。UIとFluxの配置記録を対で維持する。
- **開発版が不在の場合**はリポジトリ直下で `node .agents/skills/sounddeck-deploy/scripts/prepare-dev.mjs` を実行する。[準備スクリプト](scripts/prepare-dev.mjs)は最新の開発ソースだけを一意の作業先へコピーし、定義を再生成して元のJSONと照合する。差異があれば生成元と管理対象の生成物を確認する。出力されたディレクトリを今回の作業先にする。新規生成では前回の登録内容は復元されない。
- **公開用の場合**は `SoundDeck/build/releases/` で指定版のソースと画像を確認する。同じ番号の候補が複数ある場合は対象コミットと照合する。公開版のフォルダーを作業先にし、専用の配置記録で下記の配置と読み戻しまで行う。ZIPは作成しない。

## 配置と読み戻し

1. 再生成時は [保存保護の接続](../../../SoundDeck/README.md#保存保護ボタンの組み込み) を同じワールドの旧版 SoundDeck から移植する。接続済みの本体を更新する場合は外部の参照元は不要。旧版は保護ボタン付きであれば未保護でもよい。接続記録だけでは移植できないため、旧版を残しておく。
   - 使用できる旧版がなければ、サンプルがある場合もユーザーに警告する。`Recursive Avatar Protector` v0.1.1 があれば代用し、どちらもなければ旧版を1台取り出すよう案内して書き込み前に止める。
   - 候補が複数ある場合や、自動検出に対応していない公開版を再生成する場合は、現物を照合した上で `System/Save protection/Binding` のSlot IDを `SOUNDDECK_PROTECTION_SOURCE` に指定する。以前のセッションのIDを引き継がない。
2. 作業先で `node deploy.mjs diff` を実行し、対象の名前、生成・更新・改名・削除の内容を確認する。新規なら生成のみ。更新なら必要に応じて `resoloop diff content/sounddeck.json --state .resoloop/state/sounddeck.json --json` で対象を絞る。意図しない変更を解消してから `node deploy.mjs apply` を実行する。
3. 本体は保存保護や再生処理の組み込みより先に現れる。プロセスの終了まで待ち、保護ボタンの接続、Deckの配置、両出力の参照、再適用の差分ゼロを確認する。中断時は同じ配置記録と現物を照合し、差分を取り直してから再開する。
4. 作業先の配置記録を使い、`resoloop inspect '$slot:item' --state .resoloop/state/sounddeck.json --depth 0 --members --json` でルートを、同様に `'$slot:rows'` を深さ1で読み戻す。新規なら空・未保護、更新なら変更対象外の登録行と既存の保護が維持されていることを確認する。次回用に作業先とルートIDを対応付けておく。

保護の動作確認には検証用の未保護コピーを使う。空のリストで保護し、ルートの `SimpleAvatarProtection` が1個、所有者が押した人、処理後の `SceneInspector.ComponentView` が空であることを照合する。音源追加後の表示と再操作も確認する。表示用DVだけで保存権限の検証を済ませない。通常のコンポーネント削除で保護を外すと本体を失うおそれがある。
