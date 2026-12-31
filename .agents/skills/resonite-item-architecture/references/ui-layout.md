# UIXのレイアウト設計と表示確認

## パネルと行の寸法を決める

[共通ルール](../../../../AGENTS.md#uixのレイアウト入力欄ボタン)に沿って、幅と高さをそれぞれ親Layout、子のContentFit、固定値、Driverのどれで決めるか整理する。

- 見出しと操作行を `VerticalLayout` に並べる。高さを保つ行は `LayoutElement` の `PreferredHeight` と必要な `MinHeight` を指定する。横並びの操作を等幅にする場合は `HorizontalLayout` の子の基準幅を揃え、各子の `FlexibleWidth` を同じ値にする。
- 行が下の説明文まで伸びたら、親の `ForceExpandHeight` と子の `FlexibleHeight` を確認する。[TRPGItemPackerの色設定](../../../../TRPGItemPacker/scripts/Pack.cs)では、縦列を上揃えにして縦方向の強制拡張を切り、読込・保存ボタンの `FlexibleHeight` を `-1` に戻した。横方向は均等に伸ばしている。
- 背景や背面ロゴは行を並べるSlotの外に置く。枠やアイコン、サブパネルへの接続線は基準になるボタンの子に置き、その矩形に追従させる。

## 同じ形式の項目をGridLayoutで並べる

セルにするSlotを表示順に `GridLayout` の直下へ置く。行ごとの親を残すと、その親が1セルとして扱われる。セル寸法をGridが決める場合は、以前の行で使っていた子ボタンの幅指定や不要な `LayoutElement` を外す。Grid全体の高さは親のレイアウトに伝える。

[TRPGItemPackerのPC選択](../../../../TRPGItemPacker/content/packer-editor/subpanel-responsive.cjs)では、[パネルの最小幅](../../../../TRPGItemPacker/content/packer-editor/subpanel-layout.json) 280から左右の余白12ずつと列間隔12を引き、2列で割る。セルの基準幅は122、4行分の高さは `4 × 64 + 3 × 12 = 292` になる。

```json
{
  "CellSize": [122, 64],
  "Spacing": [12, 12],
  "HorizontalAlign": "Center",
  "VerticalAlign": "Top",
  "ExpandWidthToFit": true,
  "PreserveAspectOnExpand": false
}
```

この例では幅280と320で2列4行を保ち、横幅だけを伸ばす。さらに幅を変えられる場合は、列数が変わる境界の前後で折り返しと必要な高さを確認する。アイコンの寸法を固定する場合は、[FlexTableのモードボタン](../../../../FlexTable/flux/spreadsheet/build_content.py)のように `ExpandWidthToFit` を切る選択肢もある。

## 折りたたみと既存UIの移動

- 一緒に表示する項目は親Slotにまとめ、親の `IsActive` を切り替える。再表示を制御するDriverはその親の外に置く。上端を固定して下に展開する場合は、開閉の前後で上端の位置、空行の有無、選択状態を確かめる。個別の操作可否を決める `Enabled` の配線は維持する。
- 既存ボタンを移すときは、先に同じCanvas内に移動先の `RectTransform` とLayoutを用意する。移動前後でボタンのID、イベントの送信先、`Checkbox.TargetState` と `CheckVisual`、背景の `ColorDrive` を照合する。
- 新旧のSlotが混在する場合は、読み戻した兄弟順と実際の表示順を確認する。必要に応じて `OrderOffset` を指定し、ローカル位置・回転・スケールも確認する。旧行を削除する前に、子や外部からの参照が残っていないか調べる。[移動後にCanvasが消えた場合](ui-reuse.md#slotの移動後にcanvasが消える)も参照する。

## ワールド内で描画を確認する

検証用個体で最小幅と通常幅、展開と折りたたみを切り替える。文字切れ、ボタンと説明文の重なり、列間と外周の余白、背景の描画順を確認する。先頭・末尾の項目を目印に並びを確かめ、複製後は片方だけを操作して表示と設定値の両方を照合する。

平面Canvasを撮影する例。PowerShellで `TRPGItemPacker/` を作業ディレクトリとし、接続先を `RESONITE_LINK_URL` に、同じセッションで確認した公開範囲のCanvasのSlot IDを `$canvasId` に設定する。画像の出力先はリポジトリの作業用フォルダーにする。

```powershell
.\.tools\bin\resoloop.exe capture content/packer.json --frame $canvasId --view front `
  --width 410 --height 820 --margin 1.08 `
  --output ../.work/TRPGItemPacker/public-320.jpg --json
```

背面は `--view rear`、複数パネルの境界は両方が収まるカメラを定義して `--camera` で確認する。撮影がタイムアウトしたら、Resoniteが実際に画像を書き出した場所と形式を確認する。月別フォルダーなどに出力されている場合は、そのフォルダーを `--screenshots-dir` で指定し、`--output` の拡張子を実際の形式に合わせる。撮影で確認した表示と、実際に押して確認した操作は分けて報告する。
