# リポジトリ共通の作業ルール

## バージョン管理

- 全ツールでSemVerを使い、ツールごとに直下の `VERSION` で管理する。ルートの `DV/Static.ToolName` と `DV/Static.Version` から既定のルート名と見出しを `ツール名 V1.2.3-dev` の形式で組み立てる。`V` は表示時だけ付け、利用者が入力したタイトルは維持する。
- 共通メタデータはルートの `DynamicValueVariable<string>` で公開する。公開版の新規生成時は `DV/Static.PublishedAt` に生成時刻をUTCのISO 8601形式で記録し、再適用と複製では元の値を保つ。開発版は空文字とし、Git管理下の生成物に実行時刻を入れない。
- 開発中は `MAJOR.MINOR.PATCH-dev` とし、機能追加・修正・検証・通常の再生成では数値を上げない。公開指定のない「もう一度生成して」は開発版を対象にする。検証個体の識別には `1.2.3-dev.test.1` のようなプレリリース識別子を使える。
- 新しい公開用アイテムの生成を依頼されたときだけ、対象ツールのPATCHを既定で1つ上げて開発用の接尾辞を外す。ユーザー指定の番号・更新区分を優先する。同じ公開版の再生成ではその版のソース・画像を使って番号を維持する。
- 公開用のビルドが成功したら、その番号に `-dev` を付けて開発を続ける。例として `1.2.3-dev` から公開版 `1.2.4` を作り、開発側の `VERSION` と生成物を `1.2.4-dev` に揃えてコミットする。共通画像を変更しても各ツールの版を一斉に上げない。

## 背面ロゴと画像

- パネルの背面には共通ロゴを入れる。背面全体を覆う背景を親にし、ロゴの `RectTransform` は `AnchorMin = (0.3, 0.3)`、`AnchorMax = (0.7, 0.7)`、`OffsetMin = OffsetMax = (0, 0)` とする。中央の幅・高さ各40%の範囲に収める。
- ロゴは背面用マテリアルで描画し、`PreserveAspect = true`、`FlipHorizontally = true`、`InteractionTarget = false` とする。表に透けず、裏から正しい向きに見え、操作を遮らないことを確認する。
- [共通画像定義](shared/images.json) の `trivrLogo` に背面ロゴのURL・矩形・表示設定をまとめ、ロゴのSlot名も `trivrLogo` とする。アイコンのResDB URLは `icons`、マスク画像の相対パスは `masks` に置く。同じ画像はツール内の操作名が違っても同じキーを参照する。
- ローカル画像は完成したファイルを [shared/images/](shared/images/) に追加し、Gitで管理する。ビルド時に生成・上書きしない。必要な画像が欠けている場合は対象のパスを示してビルドを止める。
- ツールごとに使う画像だけを取り込み、ワールド内の別アイテムに依存させない。共通画像の変更時は利用する各ツールを再生成し、差分を確認する。

## 配布とレビュー

- リリースでは、配布対象のソースから新規生成したResoniteアイテムを配布する。旧版の配置物や利用者データの移行は、明示的に依頼された場合だけ実装・レビューの対象にする。
- ワールドで手動調整した箇所は生成元に反映し、新規生成で再現できるか確認する。現行版で作ったアイテムの保存・再読込・複製も確認対象に含める。
- 生成元や配置手順を変更するPRのレビューでは、対象コミットを一時領域に展開し、再生成したファイルとGit管理下の生成物を比較する。共通仕様を変更した場合は、対象ツールが提供する各形式の最終出力を照合する。
- 作業コピーには同じ版の共通画像定義と必要な画像を含める。FlexTable と TRPGItemPacker はツールの隣に `shared/` を置く。SoundDeck は専用の準備処理を使う。

## アイテムの構成

Slot階層、複製、並べ替え、DVとDriverの整理、UIXの操作判定、ProtoFluxの負荷を扱うときは[構造設計スキル](.agents/skills/resonite-item-architecture/SKILL.md)を参照する。

- 個別の指定がない限り、生成時に `ObjectRoot` を持つSlotの初期 `Scale` を `(1, 1, 1)` に、`Grabbable.Scalable` を `true` に設定する。
- 新規生成する `Slot.Tag` は用途がなければ `null` にする。検索や外部連携に必要なタグは維持する。コンポーネントのイベント用 `Tag` や利用者が追加したSlotのタグは一括で消さない。
- Canvas内外を問わず、空間配置に使わない生成Slotはローカル位置をゼロ、回転を単位回転、スケールを等倍にする。矩形の配置はUIXのLayoutやRectTransformで行う。本体の配置、Canvasの倍率、音源の位置、ProtoFluxノードの配置など意味のある変換は維持する。

## 動的変数

- ツール内で共有するDVはルートの `DynamicVariableSpace` に置く。複製ごとに値を独立させる場合など、参照範囲を分けるときだけSpaceを追加する。`OnlyDirectBinding = true` とし、定義・Driver・Fluxで同じ完全修飾名を使う。
- ツール内で新たに定義するDVは `スペース名/分類.変数名` とし、識別子は `.` でつなぐ。Space直下に `DV` を1つ作り、変数ごとのSlotを `Config` → `Static` → `State` の順で並べる。例として `TRPGItemPacker/State.Show.PL.1` の定義は `DV/State.Show.PL.1` に置く。

| 分類 | 判断基準 | 例 |
| --- | --- | --- |
| `Config` | Inspectorなどで利用者が調整する設定値。専用の設定UIからも編集できる | `Config.PanelColor.Main` |
| `Static` | 生成後にツールが書き換えない値や固定参照。参照先の値は変わってよい | `Static.Version`、`Static.SizeField` |
| `State` | 操作や計算で更新される状態・判定結果 | `State.Show.PL.1`、`State.StructureRevision` |

- 外部連携用の名前・配置と既存の公開インターフェースは維持する。`World/TRPG.IsPL.1` はワールド側の名前で参照する。`RedprintPack` は[専用の配置規約](TRPGItemPacker/DEVELOPMENT.md#dv-の配置と書き込み先)に従い、Spaceと同じSlotに定義を直接付ける。
- ProtoFluxでは固定の読み取りに `DynamicVariableValueInput` / `DynamicVariableObjectInput`、参照元Slotを実行時に選ぶ場合に `ReadDynamicValueVariable` / `ReadDynamicObjectVariable` を使う。書き込みは `WriteDynamicValueVariable` / `WriteDynamicObjectVariable` を使い、ノードから目的の変数を解決できるときは `Target` を省く。DVの `Value` をFluxの入出力に直接接続しない。

## UIXのレイアウト・入力欄・ボタン

- 操作パネルや設定画面ではLayout系コンポーネントを優先する。縦に並ぶセクションには `VerticalLayout`、横一列の操作には `HorizontalLayout`、同じ形式の項目を格子状に並べる場合には `GridLayout` を使う。背景、装飾、ボタン内のアイコンなど、個別に重ねる要素は `RectTransform` で配置する。
- UIXの配置を変更したらワールド内で実際の描画を確認する。サイズが変わる場合は最小サイズと通常サイズ、開閉する場合は展開時と折りたたみ時を確認する。[レイアウト設計と表示確認](.agents/skills/resonite-item-architecture/references/ui-layout.md)に実装例と撮影手順がある。
- 表示中のUIXを退避するときは、Canvas配下のSlotをCanvas外の非アクティブな親へ移さない。元の階層を保ち、必要な範囲を複製する。[Canvasが消えた場合の確認と復旧](.agents/skills/resonite-item-architecture/references/ui-reuse.md#slotの移動後にcanvasが消える)も参照する。
- `LayoutElement` の未指定の寸法は `-1` にする。通常の寸法には `PreferredWidth` / `PreferredHeight`、下限には `MinWidth` / `MinHeight` を使う。明示的に0で上書きする項目がある場合だけ `UseZeroMetrics = true` にする。
- 個別の指定がない限り、`TextEditor.Text` が参照する `UIX.Text` は `ParseRichText = true` で生成する。
- `TextEditor` など、`Undo` フィールドを持つEditor系コンポーネントは `Undo = true` にする。テンプレートや元レコードから引き継ぐ場合も、入力欄が実際に参照するEditorで確認する。
- 状態を表示するだけの行には押下処理を付けず、表示専用の画像と文字は `InteractionTarget = false` にする。ボタンの選択時と同じ配色にする場合は、同じテーマ色を参照する。
- 通常のボタンを追加するときは、必ず `Button.ColorDrivers` の `ColorDrive` をそのボタンの背景に接続し、通常・ホバー・押下で色を変える。複製後も操作したボタンだけが反応することを確認する。状態に応じて別の処理が背景色を制御する場合も、ホバーと押下を色で区別する。
- 真偽値とオン・オフの表示を連動させるトグルには `UIX.Checkbox` を使う。同じSlotの `Button.SendSlotEvents` を有効にし、`TargetState` は切り替えたい書き込み可能な設定フィールドに直接接続する。
- `CheckVisual` は表示を制御するboolフィールドに接続する。背景色だけなら `BooleanValueDriver<colorX>.State` を直接駆動する。背景・文字色・ラベルなど複数の表示が連動する場合は、`ValueMultiDriver<bool>.Value` を駆動し、各表示の `State` を `Drives` に登録する。
- トグルを追加・変更したら、オンとオフの両方で表示と実際の機能を制御するフィールドを照合する。個体ごとに独立する設定では、複製を操作しても元の個体が変化しないことを確認する。

## 開発ワールドへの反映

- アイテムの実装変更、再生成、ワールドへの配置では[ResoLoop配置スキル](.agents/skills/resoloop-deploy/SKILL.md)に沿って対象を照合し、差分確認、反映、読み戻しまで行う。ビルドだけの依頼や文書・スキルだけの変更ではワールドに書き込まない。
- 利用者が確認するために生成した個体は見える位置に残す。破壊的なテストには別の検証用個体を使い、操作前と片付け前にワールドと対象のIDを照合する。
- 利用者が変更する設定の初期値は `initialFields` に置き、再適用のたびに指定値へ戻す項目は `fields` に置く。初期値の変更は新規生成で確認する。既存の設定値も変更する場合は対象と現在値を照合し、対象の項目だけを更新する。
- テンプレートを変更した場合は、既存の複製と新たに生成した実体を区別して確認する。
- 検証結果は、ビルド、ワールドでの構成・参照、Impulseなどで模擬した操作、実際の入力や視聴、保存・再読込を区別して報告する。例えば、音声出力の参照や再生時刻の進行だけでは聞こえたことまで確認できない。

## 作業ファイルとコミット

- 一時スクリプト、パッチ、検証用コピー、ログ、個人設定を含む配置用JSONは、リポジトリ直下のGit管理外の `.work/<ツール名>/` に置く。ビルド出力やResoLoopの状態は各ツールの設定に従い、いずれもコミットしない。
- 変更作業を終えたら差分と検証結果を確認し、今回の変更だけをコミットする。生成元を変更した場合は、対応するGit管理下の生成物も再生成して同じコミットに含める。
