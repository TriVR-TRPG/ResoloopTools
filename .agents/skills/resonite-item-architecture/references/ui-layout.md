# UIXのレイアウト設計と表示確認

## パネルと行の寸法を決める

[共通ルール](../../../../AGENTS.md#uixのレイアウト入力欄ボタン)に沿って、幅と高さをそれぞれ親Layout、子のContentFit、固定値、Driverのどれで決めるか整理する。

- 見出しと操作行を `VerticalLayout` に並べる。高さを保つ行は `LayoutElement` の `PreferredHeight` と必要な `MinHeight` を指定する。横並びの操作を等幅にする場合は `HorizontalLayout` の子の基準幅を揃え、各子の `FlexibleWidth` を同じ値にする。
- 行が下の説明文まで伸びたら、親の `ForceExpandHeight` と子の `FlexibleHeight` を確認する。[TRPGItemPackerの色設定](../../../../TRPGItemPacker/scripts/Pack.cs)では、縦列を上揃えにして縦方向の強制拡張を切り、読込・保存ボタンの `FlexibleHeight` を `-1` に戻した。横方向は均等に伸ばしている。
- 背景や背面ロゴは行を並べるSlotの外に置く。枠やアイコン、サブパネルへの接続線は基準になるボタンの子に置き、その矩形に追従させる。
- `ContentSizeFitter` が寸法を決める場合、`Canvas.Size` の初期値がゼロでも表示領域はゼロとは限らない。[FlexTable](../../../../FlexTable/flux/spreadsheet/build_content.py)では、レイアウト確定後の `RectSizeDriver` の出力と `BoxCollider.Size` の幅・高さを照合する。文字切れや重なりは実際の描画で確認する。

## Canvasの倍率を変えて見た目を保つ

- 親のScaleと `Canvas.UnitScale` を変えずにCanvasのSlotを均等に拡大・縮小する場合は、Canvas内の長さに「変更前のSlotのScale ÷ 変更後のScale」を掛ける。対象は `Canvas.Size`、文字サイズ、余白、間隔、セル寸法、矩形のオフセットなど。アンカー、伸縮の重み、未指定を表す `-1` には倍率を掛けない。
- `Canvas.Size` を整数に揃える場合は、初期値と実行中のDriveの両方で丸める。右端を固定するなら、丸めた幅から中心位置を求める。最小幅と通常幅で、隣のパネルとの隙間、接続線、最終行、操作判定の範囲を確認する。

## 同じ形式の項目をGridLayoutで並べる

セルにするSlotを表示順に `GridLayout` の直下へ置く。行ごとの親を残すと、その親が1セルとして扱われる。セル寸法をGridが決める場合は、以前の行で使っていた子ボタンの幅指定や不要な `LayoutElement` を外す。Grid全体の高さは親のレイアウトに伝える。

[TRPGItemPackerのPL選択](../../../../TRPGItemPacker/content/packer-editor/subpanel-responsive.cjs)では、[パネルの固定幅](../../../../TRPGItemPacker/content/packer-editor/subpanel-layout.json) 320から左右の余白12ずつと列間隔12を引き、2列で割る。セルの基準幅は142、4行分の高さは `4 × 64 + 3 × 12 = 292` になる。

```json
{
  "CellSize": [142, 64],
  "Spacing": [12, 12],
  "HorizontalAlign": "Center",
  "VerticalAlign": "Top",
  "ExpandWidthToFit": true,
  "PreserveAspectOnExpand": false
}
```

上記は設計単位での値。生成時に長さを0.65倍するため、Canvasの幅は208、セルは `[92.3, 41.6]`、間隔は `[7.8, 7.8]` になる。公開制限を選ぶと、パネルの幅と上端を保ったまま高さが104から370に変わり、PLが2列4行で表示される。アイコンの寸法を固定する場合は、[FlexTableのモードボタン](../../../../FlexTable/flux/spreadsheet/build_content.py)のように `ExpandWidthToFit` を切る選択肢もある。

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

横長の小さなCanvasで背景しか写らないときは、画像の高さと `--margin` を増やして撮り直す。背面は `--view rear`、複数パネルの境界は両方が収まるカメラを定義して `--camera` で確認する。

撮影がタイムアウトしたら、Resoniteが実際に画像を書き出した場所と形式を確認する。月別フォルダーなどに出力されている場合は、そのフォルダーを `--screenshots-dir` で指定し、`--output` の拡張子を実際の形式に合わせる。撮影で確認した表示と、実際に押して確認した操作は分けて報告する。
