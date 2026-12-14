#!/usr/bin/env python3
"""shogi-staging: 組み立て済みのサイトに、ステージング用クラウドの設定（app/config.js）を足す。

使い方: STAGING_SUPABASE_KEY=<鍵> python3 cloud_config.py <build.py の出力先>

  - 環境変数 STAGING_SUPABASE_KEY が空なら何もしない
    （＝クラウドにはログインできない。運営アプリ本体はそのまま使える）
  - 入れてよいのは「公開してよい鍵」（sb_publishable_ で始まるもの）だけ。それ以外は失敗させる
  - 鍵そのものは、このリポジトリにもログにも書かない（GitHub の Secrets に置く）
  - つなぐ先はステージング用のプロジェクトだけ。実データは入れない
"""
import json, os, re, sys

STAGING_SUPABASE_URL = 'https://kcvjvhliveixeocgcbpy.supabase.co'
KEY_ENV = 'STAGING_SUPABASE_KEY'
# 本番 Supabase のプロジェクト ID（build.py の FORBIDDEN と同じ）
FORBIDDEN = ['nmlrqgubszmpidddfwvw']


def config_js(key):
    """鍵を検査して app/config.js の中身を返す。鍵の値はエラー文に出さない。"""
    if not re.fullmatch(r'sb_publishable_[A-Za-z0-9_-]{16,200}', key):
        sys.exit('cloud_config: %s が「公開してよい鍵」（sb_publishable_ で始まる）の形ではない。'
                 'secret の鍵や古い形式の鍵は入れない。' % KEY_ENV)
    for bad in FORBIDDEN:
        if bad in key:
            sys.exit('cloud_config: 本番の設定が混ざっている')
    return ('// ステージング用クラウドの設定（公開時に自動で作られる。リポジトリには置かない）\n'
            'window.SHOGI_CLOUD_CONFIG = {\n'
            "  url: '%s',\n"
            "  publishableKey: '%s',\n"
            "  env: 'staging'\n"
            '};\n' % (STAGING_SUPABASE_URL, key))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = sys.argv[1]
    app = os.path.join(out, 'app')
    info_path = os.path.join(out, 'staging-info.json')
    if not os.path.isdir(app) or not os.path.isfile(info_path):
        sys.exit('cloud_config: build.py の出力先ではない: ' + out)
    key = os.environ.get(KEY_ENV, '').strip()
    if key:
        js = config_js(key)  # 検査で落ちるなら、ファイルを作る前に落とす
        with open(os.path.join(app, 'config.js'), 'w', encoding='utf-8') as f:
            f.write(js)
    info = json.load(open(info_path, encoding='utf-8'))
    info['cloud_config'] = bool(key)
    json.dump(info, open(info_path, 'w', encoding='utf-8'), indent=2)
    print('cloud_config: OK  クラウド設定=%s' % ('ステージング用' if key else 'なし'))


if __name__ == '__main__':
    main()
