# SoundDeck のバージョン管理

- ユーザーがバージョンや更新区分を指定した場合は、その指定を優先する。
- 通常の開発では `VERSION` の `MAJOR.MINOR.PATCH-dev` を維持する。機能追加、修正、検証、再配置で数値を上げない。
- 公開用の生成を依頼されたときだけ、SoundDeck 直下で `node release.mjs` を実行する。既定では PATCH を 1 つ上げ、指定があれば `node release.mjs 1.1.0` のように公開番号を渡す。
- 公開用の配置には `build/releases/<公開番号>/` の生成物と専用の配置記録を使う。同じ公開版の再生成はそのフォルダーの `deploy.mjs build` で行う。
- 公開用の生成後は、更新された `VERSION` と開発版の生成物を合わせてコミットする。
