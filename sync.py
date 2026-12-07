#!/usr/bin/env python3
"""Filmarksの公開プロフィールから評価済みの映画を読み、site/movies.json と site/sync.json を更新する。
ユーザーIDは環境変数 FILMARKS_USER で渡す。感想はスマホの中にあり、ここでは扱わない。"""
import datetime, html, json, os, pathlib, re, sys, time, urllib.error, urllib.request

USER = os.environ.get("FILMARKS_USER", "").strip()
if not re.fullmatch(r"\w+", USER, re.A):
    sys.exit("FILMARKS_USER が設定されていません")
SITE = pathlib.Path(__file__).resolve().parent / "site"
movies, seen = [], set()
for page in range(1, 200):
    req = urllib.request.Request(f"https://filmarks.com/users/{USER}?page={page}", headers={"User-Agent": "Mozilla/5.0"})
    try:
        body = urllib.request.urlopen(req, timeout=30).read().decode()
    except urllib.error.HTTPError as e:
        if e.code == 404 and page > 1:   # 最後のページの次は404になる
            break
        raise
    found = 0
    for card in body.split('<div class="c-content-card">')[1:]:
        m = re.search(r'c-content-card__title"><a href="/movies/(\d+)[^"]*">(.*?)<span>\((\d{4})?', card)
        r = re.search(r'c-rating__score">([\d.]+)<', card)
        p = re.search(r'c-content__jacket"[^>]*><img [^>]*src="(https://d2ueuvlup6lbue\.cloudfront\.net/[^"]+)"', card)
        if not m or m[1] in seen:
            continue
        seen.add(m[1]); found += 1
        if r:
            movies.append({"id": m[1], "title": html.unescape(re.sub("<.*?>", "", m[2])).strip(), "year": m[3] or "",
                           "score": float(r[1]), "poster": html.unescape(p[1]) if p else ""})
    if not found:      # 新しい作品が1本もないページまで読む
        break
    time.sleep(1)
if not movies:
    sys.exit("1本も読めませんでした。何も更新していません。")
(SITE / "movies.json").write_text("[\n" + ",\n".join(json.dumps(m, ensure_ascii=False) for m in movies) + "\n]\n")
jst = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
(SITE / "sync.json").write_text(json.dumps({"at": jst.strftime("%Y-%m-%d %H:%M")}) + "\n")
print(len(movies), "本")
