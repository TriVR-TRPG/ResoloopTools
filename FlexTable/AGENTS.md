# FlexTable開発メモ

- 処理のソースは `flux/spreadsheet/*.pg`、UIXの生成元は `flux/spreadsheet/build_content.py`。
- ワールドへの変更はResoLoopで行う。接続先を確認してから定義の検証と差分確認を行う。
- 検証用の表は `ResoLoop_Test_*` として特定できる名前で作り、片付ける際は現物のIDを照合する。
- UIとロジックはアイテムの所有範囲に収める。毎フレーム実行する `LocalUpdate` は極力避ける。
- セルのテキストと矩形はセル内に保持する。複製で値や位置が混ざらないように、レイアウト用の変数名は行・列のIDから決める。

