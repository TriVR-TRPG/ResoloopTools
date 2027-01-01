# TRPGItemPacker の開発

- [共通ルール](../AGENTS.md) と [開発ガイド](DEVELOPMENT.md) を参照する。作業コピーには隣の `shared/` を含める。
- [初回の準備](README.md#初回の準備)を行い、[配置手順](README.md#resoloop-からワールドに生成する)に従って `Deploy.ps1` を使う。`live.json` は一部の定義しか含まないため、既存アイテムには直接適用しない。
- [リリース用アイテムの生成](README.md#リリース用アイテムを生成する)では、公開対象のソースと画像を使い、開発版と配置記録を分ける。`Deploy.ps1` で差分を確認してから `-Apply` を付け、ResoLoop で指定のワールドに新規生成する。本体の ID、`Static.Version`、`Static.PublishedAt` を読み戻して確認する。
- ローカルでの定義の再生成には `./Build.ps1 -RecordOnly` を使う。ビルドのみの依頼ではワールドに書き込まない。
- `base/modules.json` は基準の本体に格納されているソースの識別に使う。通常のロジック変更では書き換えない。
- `playerConfig` と接続する内部キーと PL 表示を区別する。公開判定を変更するときは GM と対象内外の PL で確認する。
