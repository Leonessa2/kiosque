"""VeVe News: the news of VeVe and its collectors, in English."""
import datetime as D
from collections import defaultdict
from email.utils import format_datetime
from commun import *
from donnees import NOM_RARETE, RARETES
from articles import A
NOM = 'VeVe News'


def gabarit(s, a, corps):
    l = lambda u, t: f'<a href="{u}"{" aria-current=page" if u == a else ""}>{t}</a>'
    return f'''<body>
<a class="saut" href="#contenu">Skip to content</a>
<header><div class="c"><a class="m" href="/">VeVe<b>News</b></a><nav aria-label="Main">{l('/stories/', 'Stories')}{l('/drops/', 'Drops')}{l('/market/', 'Market')}{l('/wire/', 'Official posts')}</nav></div></header>
<main id="contenu">{corps}</main>
<footer><div class="c"><p>VeVe News is an independent site written by collectors. It is not run or endorsed by VeVe or ECOMI. Cover pictures are montages made with VeVe collectibles, © their owners. Prices are asking prices read once a day in VeVe’s public catalogue, not advice.</p><nav aria-label="Footer">{l('/about/', 'About')}<a href="/feed.xml">RSS feed</a>{l('/legal/', 'Legal and privacy')}</nav></div></footer>
'''


def rendre(d):
    s = Site('news', 'vevenews.com', NOM, gabarit, theme='#070a2c'); s.jour = d.jour
    U = lambda x: f'/stories/{x["a"]}/'; iso = D.date.fromisoformat; L = [x for x in A if iso(x['d']) <= d.jour]
    im = lambda x, p='loading="lazy"': f'<div><img src="{s.a(x["img"] + ".webp")}" alt="" width="1300" height="867" {p}></div>'
    st = lambda x, cl='', h='h3', ch=False: f'<a class="st {cl}" href="{U(x)}">{im(x, "" if cl else "loading=lazy")}<p class="d">{x["rub"]}, {date_en(iso(x["d"]))}</p><{h} class="t">{x["t"] if cl else x["court"]}</{h}>{"<p>" + x["ch"] + "</p>" if ch else ""}</a>'
    # sorties
    jours = defaultdict(lambda: defaultdict(list))
    for p in d.pieces:
        if d.jour - D.timedelta(14) <= p['date']:
            jours[p['date']][('c', p['licence']) if p['comic'] else ('o', p['serie'])].append(p)

    def bloc(j, k, v, quand=True):
        v = sorted(v, key=lambda p: (p['nom'], RARETES.index(p['rarete']))); noms = list(dict.fromkeys(p['nom'] for p in v)); p = v[0]; vus, vi = set(), ''
        for q in v:
            if q['image'] and q['nom'] not in vus and len(vus) < 8:
                vus.add(q['nom']); vi += f'<li><a href="{e(q["lien"])}" rel="noopener"><img src="{e(q["image"])}" alt="" loading="lazy" width="240" height="316">{e(q["nom"])}</a></li>'
        bq = sorted({q['boutique'] for q in v if q['boutique']}); pr = '' if not bq else argent(bq[0]) if len(bq) == 1 else f'{argent(bq[0])} to {argent(bq[-1])}'
        t = f'{k[1]}: {pluriel(len(noms), "comic")}' if k[0] == 'c' else k[1]
        n = sum(q['tirage'] or 0 for q in v); inf = [f'{n:,} copies' + (' in all' if len(v) > 1 else '') if n else '', pr + (' a box' if p['boite'] and k[0] == 'o' and pr else ''), {'AUCTION': 'sold at auction', 'CRAFT': 'by crafting'}.get(p['methode'], '') if len({q['methode'] for q in v}) == 1 else '']
        reste = len(noms) - len(vus)
        return f'<div class="pg1"><div><p class="d" style="margin:0 0 8px">{JOURS[j.weekday()]} {date_en(j, False)}{", " + p["heure"] + " UTC" if p["heure"] else ""}</p><h3>{e(t)}</h3><p style="margin-top:12px">{". ".join(x[0].upper() + x[1:] for x in inf if x)}.{f" And {reste} more titles." if reste > 0 else ""}</p></div><ul class="vign">{vi}</ul></div>'
    fut = sorted(j for j in jours if j > d.jour); pas = sorted((j for j in jours if j <= d.jour), reverse=True)
    ordre = lambda j: sorted(jours[j].items(), key=lambda x: (x[0][0] == 'c', -len(x[1])))
    aven = [bloc(j, k, v) for j in fut for k, v in ordre(j)]; rec = [bloc(j, k, v) for j in pas for k, v in ordre(j) if any(q['image'] for q in v)]
    quand = []
    for j in fut + [d.jour]:
        for k, v in ordre(j):
            if v[0]['heure']:
                hh, mm = map(int, v[0]['heure'].split(':')); quand.append([int(D.datetime(j.year, j.month, j.day, hh, mm, tzinfo=D.timezone.utc).timestamp() * 1000), k[1]])
    quand.sort()
    dir_ = f'''<div class="dir" data-quand='{e(json.dumps(quand[:12], ensure_ascii=False))}'><div class="c"><span>Next drop</span><a href="/drops/">{e(quand[0][1])}</a><span class="t k" role="timer" aria-label="Time left before the drop">{date_en(fut[0]) if fut else ""}</span></div></div>''' if quand else ''
    # marche
    def mouv(ty, n):
        r = [x for x in d.hausses if x['type'] == ty and x['image'] and float(x['floor'] or 0) >= 3][:n]
        return '<ul class="mv">' + ''.join(f'<li><a href="{e(d.par_id[x["uuid"]]["lien"]) if x["uuid"] in d.par_id else "/market/"}" rel="noopener"><img src="{e(x["image"])}" alt="" loading="lazy" width="240" height="316"><p class="t">+{float(x["variation_7j_pct"]):.0f}%</p><b>{e(x["nom"])}</b><span>{argent(float(x["floor_j7"]))} to {argent(float(x["floor"]))}, {pluriel(int(x["ventes_7j"]), "sale")}</span></a></li>' for x in r) + '</ul>'
    # annonces officielles
    F = [x for x in d.flux if x['s'] == 'veve']; TI = {'app': 'The app', 'collectibles': 'Collectibles', 'comics': 'Comics', 'events': 'Events', 'artworks': 'Artworks', 'culture': 'Pop culture'}
    fil = lambda c, n, h='h3': f'<div><{h} class="t"{" style=font-size:38px" if h == "h2" else ""}>{TI[c]}</{h}><ul>' + ''.join(f'<li><a href="{e(x["u"])}" rel="noopener"><small>{date_en(iso(x["d"]))}</small>{e(x["t"])}</a></li>' for x in [x for x in F if x['c'] == c][:n]) + '</ul></div>'
    s.page('/', 'VeVe News: drops, market and community news for VeVe collectors', f'Independent VeVe news in English: what drops next, what moves on the market, what changes in the app. {L[0]["court"]}, and more on {date_en(d.jour)}.', f'''<section class="hero"><div class="c"><h1>Live from VeVe</h1><p>What drops, what moves and what changes for collectors. Reported by collectors, independent of VeVe.</p></div><img src="{s.a('hero.webp')}" width="2600" height="1393" alt="Reporter April O’Neil and the blue Channel 6 van in front of giant red letters spelling News, with parcels parachuting over the city"></section>{dir_}
<section class="s"><div class="c"><div class="top">{st(L[0], "une", "h2", True)}<div class="cot">{st(L[1])}{st(L[2])}</div></div><div class="g3">{"".join(st(x) for x in L[3:6])}</div>{'<a class="b" href="/stories/">All stories</a>' if len(L) > 6 else ''}</div></section>
<section class="s nuit"><div class="c"><h2>{"On the schedule" if aven else "Just released"}</h2><div class="pr">{"".join((aven or rec)[:4])}</div><a class="b" href="/drops/">Every recent drop</a></div></section>
<section class="s"><div class="c"><h2>Climbing this week</h2><p style="max-width:40em;margin:-14px 0 28px;font-size:20px">Collectibles whose lowest price rose the most in seven days, with real sales behind them.</p>{mouv("collectible", 5)}<a class="b" href="/market/">Comics too</a></div></section>
<section class="s" style="padding-top:0"><div class="c"><h2>Straight from VeVe</h2><div class="w">{fil("app", 4)}{fil("collectibles", 4)}{fil("events", 4)}</div><a class="b" href="/wire/">All official posts</a></div></section>''', scripts=('app.js',), ld=[s.website('Independent news about VeVe and its collectors.')])
    s.page('/stories/', 'All stories | VeVe News', 'Every story published by VeVe News: drops, app updates, market prices and numbers about VeVe collectibles and comics.', f'<div class="pa"><div class="c"><h1>All stories</h1><div class="g3">{"".join(st(x, h="h2").replace("<h2 class=\"t\"", "<h2 class=\"t\" style=\"font-size:38px\"") for x in L)}</div></div></div>', ld=[s.fil(('VeVe News', '/'), ('Stories', '/stories/'))])
    for x in L:
        src = ''.join(f'<li><a href="{u}" rel="noopener">{t}</a></li>' if u else f'<li>{t}</li>' for t, u in x['src'])
        s.page(U(x), x['t'], x['ch'], f'''<article class="pa"><div class="c"><p class="d" style="margin:0 0 12px">{x["rub"]}. Published on {date_en(iso(x["p"]))}</p><h1 style="font-size:clamp(50px,6.6vw,104px);max-width:12em">{x["t"]}</h1><p class="i">{x["ch"]}</p><img class="couv" src="{s.a(x["img"] + ".webp")}" alt="" width="1300" height="867"><div class="art"><div class="tx">{x["h"]}<h2>Source{"s" if len(x["src"]) > 1 else ""}</h2><ul>{src}</ul></div><aside aria-label="More stories">{"".join(st(z, h="h2").replace("<h2 class=\"t\"", "<h2 class=\"t\" style=\"font-size:32px\"") for z in [z for z in L if z is not x][:3])}</aside></div></div></article>''', type_='article', maj=iso(x['p']), image='https://vevenews.com' + s.a(x['img'] + '.webp'), ld=[s.fil(('VeVe News', '/'), ('Stories', '/stories/'), (x['court'], U(x))), {'@context': 'https://schema.org', '@type': 'NewsArticle', 'headline': x['t'], 'datePublished': x['p'], 'image': 'https://vevenews.com' + s.a(x['img'] + '.webp'), 'author': {'@type': 'Organization', 'name': NOM}, 'publisher': {'@type': 'Organization', 'name': NOM}}])
    prochain = f'<h2>Coming up</h2><div class="pr">{"".join(aven)}</div>' if aven else '<h2>Nothing announced yet</h2><p>VeVe usually announces drops a few days ahead.</p>'
    s.page('/drops/', 'VeVe drops: what is coming and what just came out', f'Every upcoming VeVe drop with its date, time, price and edition size, and everything released in the last two weeks. Updated {date_en(d.jour)}.', f'<div class="nuit"><div class="pa"><div class="c"><h1 style="margin-bottom:40px">Drops</h1>{prochain}</div></div></div><section class="s clair"><div class="c"><h2>The last two weeks</h2><div class="pr">{"".join(rec)}</div></div></section>', ld=[s.fil(('VeVe News', '/'), ('Drops', '/drops/'))])
    s.page('/market/', 'VeVe market this week: the biggest climbers', f'The VeVe collectibles and comics whose floor price climbed the most over seven days, with real sales behind them. Read on {date_en(d.jour)}.', f'''<div class="pa"><div class="c"><h1>Climbing this week</h1><p class="i">Seven days to {date_en(d.jour)}. We only list pieces that actually sold several times, at $3 or more, because one odd listing is not news.</p><h2 style="margin:50px 0 26px">Collectibles</h2>{mouv("collectible", 10)}<h2 style="margin:70px 0 26px">Comics</h2>{mouv("comic", 10)}</div></div>''', ld=[s.fil(('VeVe News', '/'), ('Market', '/market/'))])
    s.page('/wire/', 'Official VeVe posts, sorted by topic', 'The latest posts from the official VeVe blog in one place: app updates, collectibles, comics, artworks, events and pop culture, with links.', f'<div class="pa"><div class="c"><h1>Straight from VeVe</h1><p class="i">Headlines from VeVe’s own blog, with a link to each post. We did not write these.</p><div class="w" style="margin-top:44px">{"".join(fil(c, 12, "h2") for c in TI)}</div></div></div>', ld=[s.fil(('VeVe News', '/'), ('Official posts', '/wire/'))])
    s.page('/about/', 'About VeVe News: who writes it and how', 'How VeVe News works: who writes the stories, where the prices and dates come from, and what the site will never do.', '''<div class="pa"><div class="c"><h1>About VeVe News</h1><div class="tx"><h2>Who we are</h2><p>An independent site for VeVe collectors. Nobody at VeVe or ECOMI reads our stories before they come out, and nobody pays for one.</p><h2>How stories are made</h2><p>Each story names its source at the end. When a sentence is our own reading and not a fact, it says so. AI tools help with the research, the writing and the cover montages.</p><h2>Where the numbers come from</h2><p>Release dates, edition sizes and prices come from VeVe’s public catalogue, read once a day. A price is the lowest asking price, not a value. The figures in a story stay as they were on the day it came out.</p><h2>What we do not do</h2><p>We do not tell you what to buy, and we do not publish rumours or leaks.</p></div></div></div>''')
    s.page('/legal/', 'Legal and privacy | VeVe News', 'Who publishes VeVe News, who hosts it and what it does with your data.', f'''<div class="pa"><div class="c"><h1>Legal and privacy</h1><div class="tx"><h2>Publisher</h2><p>vevenews.com is published on a non-professional basis by a private individual, whose identity has been given to the hosting provider as the law allows.</p><h2>Hosting</h2><p>{HEBERGEUR}. Delivered through Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, USA.</p><h2>Names and pictures</h2><p>VeVe, the brands and the characters belong to their owners. Pictures are used to report on the items they show.</p><h2>Your data</h2><p>No account, no cookie, no visitor tracking of ours.</p></div></div></div>''')
    s.page('/404/', 'Page not found | VeVe News', 'This page does not exist on VeVe News.', f'''<div class="pa"><div class="c"><h1>No signal here</h1><p class="i">This page does not exist, or has moved.</p><a class="b" href="/">Back to the news</a><img class="couv" src="{s.a('hero.webp')}" alt=""></div></div>''', index=False, fichier='404.html')
    dt = lambda x: format_datetime(D.datetime.combine(iso(x['p']), D.time(8), D.timezone.utc))
    s.ecrire('feed.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>VeVe News</title><link>https://vevenews.com/</link><description>Independent news for VeVe collectors</description><language>en</language>' + ''.join(f'<item><title>{e(x["t"])}</title><link>https://vevenews.com{U(x)}</link><guid>https://vevenews.com{U(x)}</guid><pubDate>{dt(x)}</pubDate><description>{e(x["ch"])}</description></item>' for x in L) + '</channel></rss>\n')
    s.finir(d.jour)
