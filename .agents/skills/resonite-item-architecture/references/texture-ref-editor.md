# StatusSheet V3.1.0のTextureRefEditorの観察例

2026年11月15日にResoniteで観察した、yoshi1123_のStatusSheet固有の配線。移植前に使用中の部品とツールで再確認する。

- 親 `TextureRefEditor` Slotに `FrooxEngine.TextureRefEditor` がある。子 `Image` の `UIX.Button` と `UIX.ButtonRelay.ButtonPressed` が画像クリックを親エディターへ渡す。子 `Button` の `UIX.Button.Pressed` は同じエディターの消去操作につながっていた。
- 親の `_pasteTextureButton` と `_copyTextureButton` は未接続だった。「テクスチャを手に持って画像をクリック」は、上記の画像クリック配線を使う。
- 当時のResoLoopでは `ButtonRelay.ButtonPressed` がReflection上の編集可能メンバーとして公開されず、宣言、`component set`、既存参照編集で設定すると `COMPONENT_MEMBER_NOT_FOUND` になった。一時ProtoFluxの `DuplicateSlot` で配線済みSlotを複製し、画像クリックと消去のイベントが複製先のエディターを指すことを確認した。
- 移植先では `_targetRef` を目的の `AssetRef<ITexture2D>`（例はマテリアルの `Texture`）へ付け替え、参照比較Driverも同じ入力先へつないだ。プレビュー用の `_drive` は複製先の `RawImage.Texture` を指した。Sprite、フォント、材質、一時 `GizmoLink`、大きなローカル座標も監査対象にした。
- カードデッキへの移植では、利用者が表面・裏面の画像をクリックし、両方のプレビューが切り替わることを確認した。UIX監査と宣言の再計画は問題0件だった。別の移植では、最終入力先や保存後の挙動も対象アイテムで確認する。
