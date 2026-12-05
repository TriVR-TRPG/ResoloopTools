# 構造の観察例

2026年11月14日に同一のResoniteワールドで2つのアイテムのSlot、Component、参照を観察した。以下は当時の構造上の記録。動作や性能を評価するには対象環境で検証する。

## Info Card Gen ver 1.5.3

- 生成パネルと補助処理、生成される実体と原型が大きな機能の境界だった。各領域の内側にDynamic Variable（DV）、表示、処理、アセットが配置されていた。機能上の境界はRoot直下のSlot数と区別する。
- 非アクティブな `template` 親の下に原型を置き、`GrabInstancer.Template` が原型を参照していた。保管元を非表示にしつつ、必要な範囲で複製する例。
- `Driver.Invert` と `Func.UndoableDestroy` は、処理の役割をSlot名で示す例。

## StatusSheet V3.1.0 by yoshi1123_

- `Style` にCanvasや色のアセット、`DV` に `Config`・`State`・`Static`、`System` に `Driver.*` と `Func.*`、`Pref` に繰り返す要素の原型があった。
- `Driver.Count` は子の数を表示値へ導き、`Func.AddStatus` は要求を受けて実体と状態を変更していた。`Trigger.*` は今回の観察範囲では確認されていない。
- 画像入力部品を再利用する場合は、[TextureRefEditorの観察例](texture-ref-editor.md)も参照する。

Slot名や階層から配線を推測する場合は、実作業時に外部参照とセッション内IDを読み直して確かめる。
