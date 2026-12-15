#!/usr/bin/env python3
"""shogi-staging: 公開元の枝にあれば写すページ（無ければ何もしない）。

使い方: python3 optional_docs.py <shogi のチェックアウト先> <出力先>

対象: docs/privacy.html（個人情報の取り扱い）・docs/terms.html（利用規約）
  build.py の FILES は「必ず在るもの」。この 2 つは、入る前の枝には無いので、在るときだけ写す。
  本番の設定が混ざっていたら失敗させる（build.py と同じ検査）。
"""
import os, shutil, sys

FILES = ['docs/privacy.html', 'docs/terms.html']
FORBIDDEN = ['nmlrqgubszmpidddfwvw']


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out = sys.argv[1], sys.argv[2]
    n = 0
    for f in FILES:
        s = os.path.join(src, f)
        if not os.path.exists(s):
            continue
        if os.path.islink(s) or not os.path.isfile(s):
            sys.exit('optional_docs: 通常ファイルでない: ' + f)
        b = open(s, 'rb').read()
        for bad in FORBIDDEN:
            if bad.encode() in b:
                sys.exit('optional_docs: 本番の設定が混ざっている: ' + f)
        d = os.path.join(out, f)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(s, d)
        n += 1
    print('optional_docs: OK  copied=%d' % n)


if __name__ == '__main__':
    main()
