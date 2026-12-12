# 変更の記録

このリポジトリ（ステージングの仕組み側）に入れた変更の記録です。アプリ本体の変更は [shogi](https://github.com/kazuo1970takahashi-sketch/shogi) の `docs/CHANGELOG.md` にあります。

## 2026-12-12

- リポジトリを作成。`build.py`（組み立て）と `.github/workflows/deploy.yml`（自動公開）を追加
- お名前.com に `staging` の CNAME を追加し、GitHub Pages の公開元を「GitHub Actions」、独自ドメインを `staging.shogi-tour.jp` に設定。Enforce HTTPS を有効化
- 初回公開
- 公開する枝を `SOURCE_REF` ファイルで切り替えられるようにした。開発用の枝以外を出しているときは、帯が紫色になり枝の名前が出る

## 公開する枝の切り替え方

1. `SOURCE_REF` の1行目を、確かめたい枝の名前に書き換えて `main` に入れる（数分で反映）
2. 確認が終わったら、必ず開発用の枝 `chore/shogi-tour-apphq-003h-2d-orphan-clean-base` に戻す

帯がオレンジ色なら開発用の枝、紫色なら作業中の枝を表示しています。
