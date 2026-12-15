#!/usr/bin/env python3
"""通しテストのページ（SIM-PAGE-001）を公開物に足す。

使い方: python3 sim_page.py <SHOGI-TOUR の取得先> <公開物のフォルダ>

SHOGI-TOUR 側の test/tools/sim_page/index.html と test/lib/tournament_sim_core.js を、
公開物の sim/ にそのまま写す（中身は書き換えない）。開く場所は
https://staging.shogi-tour.jp/sim/ 。

- 公開元の枝にこの 2 つが無ければ、何もしない（古い枝を公開するときのため）。
- 片方だけある場合は失敗させる（半端なページを公開しない）。
- このページはステージング専用。本番（production）の公開物は別の手順で作るので、ここを通らない。
"""
import os
import shutil
import sys

FILES = [
    (os.path.join('test', 'tools', 'sim_page', 'index.html'), os.path.join('sim', 'index.html')),
    (os.path.join('test', 'lib', 'tournament_sim_core.js'), os.path.join('sim', 'tournament_sim_core.js')),
]


def main(argv):
    if len(argv) != 3:
        print('使い方: python3 sim_page.py <src> <site>', file=sys.stderr)
        return 2
    src, site = argv[1], argv[2]
    if not os.path.isdir(site):
        print('公開物のフォルダがありません: ' + site, file=sys.stderr)
        return 1
    have = [os.path.isfile(os.path.join(src, a)) for a, _ in FILES]
    if not any(have):
        print('通しテストのページは公開元の枝に無いので、足さない。')
        return 0
    if not all(have):
        missing = [a for (a, _), h in zip(FILES, have) if not h]
        print('通しテストのページのファイルが足りません: ' + ', '.join(missing), file=sys.stderr)
        return 1
    for a, b in FILES:
        dst = os.path.join(site, b)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(os.path.join(src, a), dst)
    # アプリ本体が公開物にあること（ページは ../shogi_v4.html を読み込む）
    if not os.path.isfile(os.path.join(site, 'shogi_v4.html')):
        print('公開物に shogi_v4.html がありません（通しテストのページが動きません）', file=sys.stderr)
        return 1
    print('通しテストのページを足した: sim/index.html, sim/tournament_sim_core.js')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
