# TRPGItemPacker の開発

- [共通ルール](../AGENTS.md) と [開発ガイド](DEVELOPMENT.md) を参照する。[初回の準備](README.md#初回の準備)の後、ビルド・再生成・公開用の配置は[配置スキル](../.agents/skills/resoloop-deploy/SKILL.md)に従う。
- `base/modules.json` は基準の本体に格納されているソースの識別に使う。通常のロジック変更では書き換えない。
- `playerConfig` と接続する内部キーと PL 表示を区別する。公開判定を変更するときは[公開範囲の表](README.md#公開範囲と操作パネル)に沿って、GM の在席・不在と指定内外の PL で確認する。
