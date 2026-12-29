# リポジトリ共通の作業ルール

## 配布とレビュー

- リリースでは、配布対象のソースから新規生成したResoniteアイテムを配布する。旧版の配置物や利用者データの移行は、明示的に依頼された場合だけ実装・レビューの対象にする。
- ワールドで手動調整した箇所は生成元に反映し、新規生成で再現できるか確認する。現行版で作ったアイテムの保存・再読込・複製も確認対象に含める。
- 生成元や配置手順を変更するPRのレビューでは、対象コミットから一時領域にソースを展開し、再生成したファイルとGit管理下の生成物を比較する。新規配置の検証には開発中のアイテムとは別の配置記録を使う。
- Slot構成、複製、UIXの入力や操作判定、ProtoFluxの計算量を扱うときは、[Resoniteアイテムの構造設計スキル](.agents/skills/resonite-item-architecture/SKILL.md)を参照する。

## アイテムの構成

- 個別の指定がない限り、生成時に `ObjectRoot` を持つSlotの初期 `Scale` を `(1, 1, 1)` に、`Grabbable.Scalable` を `true` に設定する。
- Canvas内外を問わず、空間配置に使わない生成Slotはローカル位置をゼロ、回転を単位回転、スケールを等倍にする。矩形の配置はUIXのLayoutやRectTransformで行う。本体の配置、Canvasの倍率、音源の位置、ProtoFluxノードの配置など意味のある変換は維持する。
- 動的変数を生成するときは、`DynamicVariableSpace` を持つSlotの直下に `DV` を1つ作り、その下に変数ごとのSlotを作る。変数を定義する `DynamicValueVariable`、`DynamicField` などは対応する `DV/<変数名>` に置く。
- 可変の識別子を含む変数名は `Width.A` のように `.` でつなぐ。Space名との区切りには `/` を使い、変数のパスは `FlexTable/Width.A`、配置先は `DV/Width.A` とする。
- アイテム全体で共有できる動的変数はルートの `DynamicVariableSpace` にまとめる。複製ごとに同名の変数を独立させる場合など、参照範囲を分ける必要があるときだけ別のSpaceを作る。
- ProtoFluxで動的変数を参照するときは `DynamicVariableValueInput` / `DynamicVariableObjectInput`、変更するときは `WriteDynamicValueVariable` / `WriteDynamicObjectVariable` を使う。参照元のSlotを実行時に指定する必要がある場合だけ `ReadDynamicValueVariable` / `ReadDynamicObjectVariable` を使う。変数の `Value` をFluxの入出力に直接接続しない。

## UIXのレイアウト・入力欄・ボタン

- 表示中のUIXを退避するときは、Canvas配下のSlotをCanvas外の非アクティブな親へ移さない。元の階層を保ち、必要な範囲を複製する。[Canvasが消えた場合の確認と復旧](.agents/skills/resonite-item-architecture/references/ui-reuse.md#slotの移動後にcanvasが消える)も参照する。
- `LayoutElement` の未指定の寸法は `-1` にする。通常の寸法には `PreferredWidth` / `PreferredHeight`、下限には `MinWidth` / `MinHeight` を使う。明示的に0で上書きする項目がある場合だけ `UseZeroMetrics = true` にする。
- 個別の指定がない限り、`TextEditor.Text` が参照する `UIX.Text` は `ParseRichText = true` で生成する。
- 通常のボタンを追加するときは、必ず `Button.ColorDrivers` の `ColorDrive` をそのボタンの背景に接続し、通常・ホバー・押下で色を変える。複製後も操作したボタンだけが反応することを確認する。状態に応じて別の処理が背景色を制御する場合も、ホバーと押下を色で区別する。
- 真偽値とオン・オフの表示を連動させるトグルには `UIX.Checkbox` を使う。同じSlotの `Button.SendSlotEvents` を有効にし、`TargetState` に切り替えるフィールド、`CheckVisual` に表示を制御するboolフィールドを接続する。背景色で示す場合は、FlexTableのGrabbableと同様に `CheckVisual` から `BooleanValueDriver<colorX>.State` を駆動する。

## 開発ワールドへの反映

- アイテムを編集したら、接続先と対象を特定し、各ツールの手順で定義の検証と差分確認を行ってからResoLoopで反映する。反映後に対象を読み戻し、同じ定義の再適用で意図しない差分が出ないことを確認する。
- 開発中の対象があれば更新し、不在を確認できたら最新のソースから所定の場所に再生成する。接続失敗や対象の取り違えが疑われる場合は不在と判断しない。新規生成の検証には既存データを消さずに別の検証用アイテムを使う。
- 利用者が変更する設定の初期値は `initialFields` に置き、再適用のたびに指定値へ戻す項目は `fields` に置く。初期値の変更は新規生成で確認する。既存の設定値も変更する場合は対象と現在値を照合し、対象の項目だけを更新する。
- データの置換や削除を伴うテストは、検証用の複製か新規生成したアイテムで行う。操作前と片付け前にワールドと対象のIDを照合する。テンプレートを変更した場合は、既存の複製と新たに生成した実体を区別して確認する。
- 検証結果は、ビルド、ワールドでの構成・参照、Impulseなどで模擬した操作、実際の入力や視聴、保存・再読込を区別して報告する。例えば、音声出力の参照や再生時刻の進行だけでは聞こえたことまで確認できない。

## 作業ファイルとコミット

- 一時スクリプト、パッチ、検証用コピー、ログ、個人設定を含む配置用JSONは、リポジトリ直下のGit管理外の `.work/<ツール名>/` に置く。ビルド出力やResoLoopの状態は各ツールの設定に従い、いずれもコミットしない。
- 変更作業を終えたら差分と検証結果を確認し、今回の変更だけをコミットする。生成元を変更した場合は、対応するGit管理下の生成物も再生成して同じコミットに含める。
