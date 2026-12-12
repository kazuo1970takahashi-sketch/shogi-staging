#!/usr/bin/env python3
"""shogi-staging: 開発版の SHOGI-TOUR をステージング用サイトに組み立てる。

使い方: python3 build.py <shogi のチェックアウト先> <出力先> <コミットSHA> [枝の名前]

枝の名前が開発用の枝（DEFAULT_REF）と違うときは、帯の色と文言が変わる。

やること（アプリ本体のロジックには手を入れない）:
  1. 公開に必要なファイルだけを写す
  2. 3つのページの先頭に「ガード」を入れる
     - *.github.io で開かれたら何も保存させない（本番と同じドメインでデータを共有しないため）
  3. 画面の一番上に「ステージング環境」の帯を入れる
  4. キャッシュ名と ?v= をコミットSHAにする（毎回確実に新しい版が出るように）
  5. 本番の設定が混ざっていたら失敗させる
"""
import json, os, re, shutil, sys, datetime

STAGING_HOST = 'staging.shogi-tour.jp'
DEFAULT_REF = 'chore/shogi-tour-apphq-003h-2d-orphan-clean-base'
FILES = ['shogi_v4.html', 'index.html', 'sw.js', 'manifest.webmanifest',
         'apple-touch-icon.png', 'icon-192.png', 'icon-192-maskable.png',
         'icon-512.png', 'icon-512-maskable.png',
         'app/index.html', 'app/auth.js',
         'docs/manual_sp.html', 'docs/manual_print.html',
         'docs/manual_first_time.html', 'docs/install_guide.html']
PAGES = ['shogi_v4.html', 'index.html', 'app/index.html']
# 本番の設定が紛れ込んだら止める（本番 Supabase のプロジェクト ID）
FORBIDDEN = ['nmlrqgubszmpidddfwvw']

GUARD = ('<script>/* STAGING-GUARD: github.io で開かれたら保存を一切させない */'
 '(function(){var h=location.hostname;'
 'if(!/(^|\\.)github\\.io$/.test(h))return;'
 'window.__STAGING_BLOCKED__=true;'
 'var mem={};var fake={getItem:function(k){return Object.prototype.hasOwnProperty.call(mem,k)?mem[k]:null;},'
 'setItem:function(k,v){mem[k]=String(v);},removeItem:function(k){delete mem[k];},clear:function(){mem={};},'
 'key:function(i){return Object.keys(mem)[i]||null;}};'
 'Object.defineProperty(fake,"length",{get:function(){return Object.keys(mem).length;}});'
 'try{Object.defineProperty(window,"localStorage",{configurable:true,get:function(){return fake;}});}catch(e){}'
 'try{var P=Storage.prototype;P.setItem=function(){};P.removeItem=function(){};P.clear=function(){};'
 'P.getItem=function(){return null;};}catch(e){}'
 'try{if(navigator.serviceWorker){navigator.serviceWorker.register=function(){'
 'return Promise.reject(new Error("staging guard"));};}}catch(e){}'
 'document.addEventListener("DOMContentLoaded",function(){var d=document.createElement("div");'
 'd.setAttribute("role","alert");'
 'd.style.cssText="position:fixed;left:0;right:0;top:0;bottom:0;z-index:2147483647;background:#fff;color:#7c2d12;'
 'padding:24px;font:bold 18px/1.7 sans-serif;overflow:auto";'
 'd.innerHTML="このアドレスでは使えません。<br>ステージング環境は次のアドレスで開いてください。<br>'
 '<a href=\\"https://%s/\\">https://%s/</a>";document.body.appendChild(d);});'
 '})();</script>\n') % (STAGING_HOST, STAGING_HOST)

def banner(sha7, ref):
    if ref == DEFAULT_REF:
        color, text = '#b45309', 'ステージング環境（確認用・本番ではありません）'
    else:
        color, text = '#6d28d9', 'ステージング環境（作業中の枝 %s を表示中・本番ではありません）' % ref
    return ('<div id="staging-banner" role="status" style="background:%s;color:#fff;text-align:center;'
            'font:bold 15px/1.5 sans-serif;padding:6px 8px">%s'
            '　版 %s</div>\n' % (color, text, sha7))

def inject_once(text, pattern, addition, name):
    m = re.search(pattern, text, flags=re.M)
    if not m:
        sys.exit('build: %s に差し込み位置が見つからない: %s' % (name, pattern))
    return text[:m.end()] + addition + text[m.end():]

def main():
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    src, out, sha = sys.argv[1], sys.argv[2], sys.argv[3]
    ref = sys.argv[4] if len(sys.argv) == 5 else DEFAULT_REF
    if not re.fullmatch(r'[A-Za-z0-9._/-]{1,200}', ref):
        sys.exit('build: 枝の名前に使えない文字がある')
    if not re.fullmatch(r'[0-9a-f]{40}', sha):
        sys.exit('build: SHA は40桁の16進で渡す')
    sha7 = sha[:7]
    if os.path.exists(out):
        shutil.rmtree(out)
    for f in FILES:
        s = os.path.join(src, f)
        if os.path.islink(s) or not os.path.isfile(s):
            sys.exit('build: 必要なファイルが無い（または通常ファイルでない）: ' + f)
        d = os.path.join(out, f)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(s, d)

    for f in PAGES:
        p = os.path.join(out, f)
        t = open(p, encoding='utf-8').read()
        t = inject_once(t, r'^<head>\n', GUARD, f)
        t = inject_once(t, r'^<body[^>]*>\n', banner(sha7, ref), f)
        t, n = re.subn(r'<title>', '<title>[確認用] ', t, count=1)
        if n != 1:
            sys.exit('build: %s に title が無い' % f)
        open(p, 'w', encoding='utf-8').write(t)

    p = os.path.join(out, 'sw.js')
    t = open(p, encoding='utf-8').read()
    t, n = re.subn(r"^var CACHE = '[^']*';", "var CACHE = 'shogi-tour-staging-%s';" % sha7, t, count=1, flags=re.M)
    if n != 1:
        sys.exit('build: sw.js の CACHE 行が見つからない')
    open(p, 'w', encoding='utf-8').write(t)

    p = os.path.join(out, 'index.html')
    t = open(p, encoding='utf-8').read()
    t, n = re.subn(r'shogi_v4\.html\?v=[0-9A-Za-z]+', 'shogi_v4.html?v=' + sha7, t)
    if n < 1:
        sys.exit('build: index.html に ?v= が見つからない')
    open(p, 'w', encoding='utf-8').write(t)

    p = os.path.join(out, 'manifest.webmanifest')
    m = json.load(open(p, encoding='utf-8'))
    m['name'] = '[確認用] ' + m.get('name', '')
    m['short_name'] = '確認用 将棋'
    json.dump(m, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

    for root, _, names in os.walk(out):
        for n_ in names:
            b = open(os.path.join(root, n_), 'rb').read()
            for bad in FORBIDDEN:
                if bad.encode() in b:
                    sys.exit('build: 本番の設定が混ざっている: %s に %s' % (os.path.join(root, n_), bad))

    info = {'source_repo': 'kazuo1970takahashi-sketch/shogi', 'source_ref': ref, 'source_sha': sha,
            'built_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
    json.dump(info, open(os.path.join(out, 'staging-info.json'), 'w'), indent=2)
    open(os.path.join(out, '.nojekyll'), 'w').close()
    print('build: OK  ref=%s  sha=%s  files=%d' % (ref, sha7, sum(len(n) for _, _, n in os.walk(out))))

if __name__ == '__main__':
    main()
