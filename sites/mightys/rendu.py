import datetime as D, json, math, random
from commun import *
from donnees import NOM_RARETE, slug

NOM = 'VeVe Mightys'
GRAINE = '<svg class="graine" viewBox="0 0 100 64" aria-hidden="true"><path d="M8 34C4 14 26 2 48 6c16 3 22 8 34 8 14 0 18 14 12 26-7 14-24 20-44 19C28 58 11 50 8 34z" fill="#5b1f14"/><path d="M8 34C4 14 26 2 48 6c16 3 22 8 34 8 14 0 18 14 12 26-7 14-24 20-44 19C28 58 11 50 8 34z" fill="none" stroke="#2c0c07" stroke-width="3"/><path d="M42 54c4-7 16-8 24-4" fill="none" stroke="#f7e4cf" stroke-width="5" stroke-linecap="round"/><path d="M22 18c8-6 18-6 26-4" fill="none" stroke="#a8604c" stroke-width="5" stroke-linecap="round"/></svg>'


def gabarit(s, adresse, corps):
    def l(u, t):
        return f'<a href="{u}"{" aria-current=page" if u == adresse else ""}>{t}</a>'
    return f'''<body>
<a class="saut" href="#contenu">Skip to content</a>
<header><div class="c"><a class="marque" href="/">VeVe Mightys</a><nav aria-label="Main">{l('/', 'The deck')}{l('/board/', 'Board of the week')}{l('/series/', 'Series')}{l('/about/', 'About')}</nav></div></header>
<main id="contenu">{corps}</main>
<footer><div class="c"><p>A fan site about the Marvel Mightys collectibles on VeVe. It is not run, endorsed or sponsored by Marvel, VeVe or ECOMI. Characters, names and pictures © MARVEL and VeVe. Prices of {date_en(s.jour)}: floor prices, not advice.</p><nav aria-label="Footer">{l('/about/', 'About')}{l('/legal/', 'Legal and privacy')}</nav></div></footer>
'''


def rendre(d):
    s = Site('mightys', 'vevemightys.com', NOM, gabarit, theme='#cf2319')
    s.jour = d.jour
    l = sorted((p for p in d.objets if p['marque'] == 'Marvel Mightys' and p['sorti']), key=lambda p: (p['date'], p['heure'] or '', p['serie'], p['nom'], p['id']))
    pris, series = set(), {}
    for i, p in enumerate(l, 1):
        p['no'] = i
        a = slug(p['nom'])
        if a in pris:
            a = f'{a}-{slug(p["serie"].replace("Marvel Mightys", ""))}'
        if a in pris:
            a = f'{a}-{i}'
        pris.add(a)
        p['a'] = a
        series.setdefault(p['serie'], []).append(p)
    nom_s = {n: (n.replace('Marvel Mightys - ', '').replace(' Mightys', '').strip() or n) for n in series}
    coul = {n: f'var(--c{i % 7})' for i, n in enumerate(series)}
    lien_s = {}
    for n in series:
        lien_s[n] = f'/series/{slug(nom_s[n])}/'

    def carte(p, ancre=True, prio=False):
        return f'<div class="carte" style="--k:{coul[p["serie"]]}" data-c="{p["id"][:8]}" data-n="{p["no"]}" data-p="{p["floor"] or 0}" data-t="{p["tirage"] or 0}" data-s="{slug(p["serie"])}"><span class="no">{p["no"]}</span>' + (f'<a class="cadre" href="/card/{p["a"]}/">' if ancre else '<div class="cadre">') + f'<img class="im" src="{e(p["image"])}" alt="" {"" if prio else "loading=lazy "}width="330" height="400"><span class="nom">{e(p["nom"])}</span>' + ('</a>' if ancre else '</div>') + f'{GRAINE}<div class="bas"><span>{argent(p["floor"]) if p["floor"] else "no floor"}</span><button class="haric" type="button" aria-pressed="false" aria-label="I have {e(p["nom"])}, number {p["no"]}">I have it</button></div></div>'
    assert len({p['id'][:8] for p in l}) == len(l)
    total = sum(p['floor'] or 0 for p in l)
    # la main d'ouverture : cinq cartes tres repandues, de series differentes
    main, vus = [], set()
    for p in sorted(l, key=lambda p: -(p['tirage'] or 0)):
        if p['serie'] not in vus and p['image'].endswith('webpFull.webp'):
            vus.add(p['serie'])
            main.append(p)
        if len(main) == 5:
            break
    main.sort(key=lambda p: p['no'])
    ev = ''.join(f'<a class="carte" href="/card/{p["a"]}/" style="--k:{coul[p["serie"]]};--r:{(k - 2) * 6}deg;--y:{abs(k - 2) ** 2 * 7}px;text-decoration:none"><span class="no">{p["no"]}</span><span class="cadre"><img class="im" src="{e(p["image"])}" alt="" width="330" height="400"><span class="nom">{e(p["nom"])}</span></span></a>' for k, p in enumerate(main))
    opt = ''.join(f'<option value="{slug(n)}">{e(nom_s[n])} ({len(v)})</option>' for n, v in sorted(series.items(), key=lambda t: nom_s[t[0]].lower()))

    def liste_series(x):
        return '<ul class="series">' + ''.join(f'<li><a href="{lien_s[n]}" style="--k:{coul[n]}">{e(nom_s[n])}<span>{pluriel(len(v), "card")}</span></a></li>' for n, v in x) + '</ul>'
    desc = f'All {len(l)} Marvel Mightys on VeVe, numbered by release, with price, edition size and a checklist of the ones you own.'
    s.page('/', f'Marvel Mightys on VeVe: the full list of {len(l)}, with checklist', desc, f'''<div class="c entree"><div><h1>The whole Mightys deck</h1><p>{len(l)} small heroes and villains, numbered in the order they reached VeVe. Put a bean on the ones you have and see what is left to find.</p><div class="boutons"><a class="btn" href="#deck">Mark my cards</a><a class="btn nu" href="/board/">Play this week’s board</a></div></div><div class="main">{ev}</div></div>
<div class="outils" id="deck"><div class="c"><output>0 of {len(l)}<small>The full deck costs {argent(total)} at floor price</small></output><label>Series <select id="serie"><option value="">All</option>{opt}</select></label><label>Show <select id="montrer"><option value="tout">Everything</option><option value="moi">Mine</option><option value="reste">Missing</option></select></label><label>Order <select id="tri"><option value="no">By number</option><option value="bas">Cheapest first</option><option value="haut">Most expensive first</option><option value="rare">Rarest first</option></select></label></div></div>
<div class="c"><ul class="jeu">{''.join(f"<li>{carte(p)}</li>" for p in l)}</ul><p class="rien" hidden>No card matches. Change the series or show everything.</p>
<section><h2>The {len(series)} series</h2>{liste_series(series.items())}</section></div>''', scripts=['app.js'], ld=[s.website(desc), {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Marvel Mightys on VeVe', 'numberOfItems': len(l), 'itemListElement': [{'@type': 'ListItem', 'position': p['no'], 'name': p['nom'], 'url': f'https://vevemightys.com/card/{p["a"]}/'} for p in l]}])

    for i, p in enumerate(l):
        h = [(j, v) for j, v in d.series.get(p['id'], []) if v]
        g = ''
        if len(h) > 5:
            a, b = D.date.fromisoformat(h[0][0]), d.jour
            nj = (b - a).days or 1
            pts = [((D.date.fromisoformat(j) - a).days, v) for j, v in h]
            lo, hi = min(v for _, v in pts), max(v for _, v in pts)
            la, lb = math.log(lo), math.log(hi)
            Y = lambda v: 12 + (lb - math.log(v)) / ((lb - la) or 1) * 176
            t, py = '', None
            for x, v in pts:
                X = x / nj * 1000
                t += (f'{X:.1f},{py:.1f} ' if py is not None else '') + f'{X:.1f},{Y(v):.1f} '
                py = Y(v)
            t += f'1000,{py:.1f}'
            g = f'<div class="graf"><h2>Floor price since {date_en(a)}</h2><div class="z" tabindex="0" role="group" aria-label="Floor price over time, from {argent(lo)} to {argent(hi)}. Use the arrow keys to read a date."><svg viewBox="0 0 1000 200" preserveAspectRatio="none" aria-hidden="true"><polyline points="{t}" fill="none" stroke="#1c1033" stroke-width="2.6" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg><span class="l" style="top:6%">{argent(hi)}</span>' + (f'<span class="l" style="top:94%">{argent(lo)}</span>' if hi > lo else '') + f'<div class="cur"></div><div class="bulle"></div></div><div class="ax"><span>{date_en(a)}</span><span>Today</span></div></div><script type="application/json" id="hist">{json.dumps(dict(a=a.isoformat(), b=b.isoformat(), p=pts), separators=(",", ":"))}</script>'
        freres = [q for q in series[p['serie']] if q is not p]
        rang = sorted((q['tirage'] or 1e9) for q in l).index(p['tirage'] or 1e9) + 1
        prev, suiv = l[i - 1], l[(i + 1) % len(l)]
        f = [('Floor today', argent(p['floor']) if p['floor'] else 'None', ''), ('Copies', entier(p['tirage']), f'{rang} of {len(l)} by scarcity'), ('Rarity', NOM_RARETE[p['rarete']], ''), ('Store price', argent(p['boutique']), 'blind box' if p['boite'] else ''), ('Record high', argent(p['ath']), date_en(D.date.fromisoformat(p['ath_date'])) if p['ath_date'] else ''), ('Record low', argent(p['atl']), date_en(D.date.fromisoformat(p['atl_date'])) if p['atl_date'] else '')]
        faits = '<dl class="faits">' + ''.join(f'<div><dt>{a}</dt><dd>{b}{f"<small>{c}</small>" if c else ""}</dd></div>' for a, b, c in f) + '</dl>'
        s.page(f'/card/{p["a"]}/', f'{p["nom"]}: Marvel Mightys No. {p["no"]} on VeVe', f'{p["nom"]}, number {p["no"]} of the Marvel Mightys. {entier(p["tirage"])} copies, {NOM_RARETE[p["rarete"]]}, floor price {argent(p["floor"])} on {date_en(d.jour)}, released {date_en(p["date"])}.', f'''<div class="c"><div class="fiche">{carte(p, False, True).replace('alt=""', f'alt="{e(p["nom"])}, Marvel Mightys collectible"', 1)}<div><h1>{e(p['nom'])}</h1><p style="font-size:1.25rem;margin-top:1rem">Number {p['no']} in the deck, released on {date_en(p['date'])} in the series <a href="{lien_s[p['serie']]}">{e(nom_s[p['serie']])}</a>.</p>{faits}<div class="boutons"><a class="btn" href="{e(p['lien'])}" rel="noopener">See it on VeVe</a></div>{g}</div></div>
{f'<section><h2>From the same series</h2><ul class="jeu" style="padding-top:0">' + ''.join(f"<li>{carte(q)}</li>" for q in freres) + '</ul></section>' if freres else ''}<div class="voisins"><a class="btn nu" href="/card/{prev['a']}/">No. {prev['no']}, {e(prev['nom'])}</a><a class="btn nu" href="/card/{suiv['a']}/">No. {suiv['no']}, {e(suiv['nom'])}</a></div></div>'''.replace('class="jeu"', 'class="jeu simple"'), scripts=['app.js'], ld=[s.fil(('The deck', '/'), (nom_s[p['serie']], lien_s[p['serie']]), (p['nom'], f'/card/{p["a"]}/'))])
    s.page('/series/', f'The {len(series)} Marvel Mightys series on VeVe', f'Every Marvel Mightys series released on VeVe, from {nom_s[l[0]["serie"]]} in {l[0]["date"].year} to {nom_s[l[-1]["serie"]]} in {l[-1]["date"].year}.', f'<div class="c pg"><h1>{len(series)} series</h1><p>In the order they came out, from {e(nom_s[l[0]["serie"]])} in {l[0]["date"].year} to {e(nom_s[l[-1]["serie"]])} in {l[-1]["date"].year}.</p></div><div class="c">{liste_series(series.items())}</div>', ld=[s.fil(('The deck', '/'), ('Series', '/series/'))])
    for n, v in series.items():
        c = sum(p['floor'] or 0 for p in v)
        s.page(lien_s[n], f'Marvel Mightys, {nom_s[n]}: {pluriel(len(v), "card")} and prices', f'The {nom_s[n]} series of Marvel Mightys on VeVe: {pluriel(len(v), "collectible")} released from {date_en(v[0]["date"])}, {argent(c)} for all of them at floor price.', f'<div class="c pg"><h1>{e(nom_s[n])}</h1><p>{pluriel(len(v), "card")}, released {"on" if v[0]["date"] == v[-1]["date"] else "from"} {date_en(v[0]["date"])}. {"All of them together cost" if len(v) > 1 else "It costs"} {argent(c)} at floor price today.</p></div><div class="c"><ul class="jeu simple" style="padding-top:.6rem">{"".join(f"<li>{carte(p)}</li>" for p in v)}</ul><p style="padding-top:2rem"><a class="btn nu" href="/series/">All series</a></p></div>', scripts=['app.js'], ld=[s.fil(('The deck', '/'), ('Series', '/series/'), (nom_s[n], lien_s[n]))])
    # la planche de la semaine : la meme pour tout le monde
    an, sem, _ = d.jour.isocalendar()
    abord = [p for p in l if p['floor'] and p['floor'] <= 60 and (p['tirage'] or 0) >= 300]
    pl = random.Random(f'{an}-{sem}').sample(sorted(abord, key=lambda p: p['id']), 9)
    lundi = d.jour - D.timedelta(d.jour.weekday())
    s.page('/board/', 'Mightys board of the week: nine cards to find', 'A new board of nine Marvel Mightys every Monday, the same for every collector. Mark the ones you own and complete a line.', f'<div class="c pg"><h1>Board of the week</h1><p>Nine cards, the same for everyone, from {date_en(lundi, False)} to {date_en(lundi + D.timedelta(6), False)}. How many do you already have? Three in a row is a line. Nine is a full board.</p></div><div class="outils" style="position:static;margin:1rem 0 1.4rem"><div class="c"><output>0 of 9</output></div></div><div class="c"><ul class="table9">{"".join(f"<li>{carte(p, True, True)}</li>" for p in pl)}</ul><section class="prose"><h2>How to play</h2><p>Put a bean on the cards you own. Compare your board with a friend’s, or set yourself the goal of finishing a line before Sunday. Boards only use cards that cost $60 or less, so that nobody is out of the game.</p></section></div>', scripts=['app.js'], ld=[s.fil(('The deck', '/'), ('Board of the week', '/board/'))])
    s.page('/about/', 'About VeVe Mightys, the fan site', 'What the Mightys are, how the numbers are given, and where your checklist is stored.', f'''<div class="c pg"><h1>About the deck</h1></div><div class="c prose"><h2>What are the Mightys?</h2><p>A line of small, big-headed Marvel figures made for VeVe, the digital collectibles app. The first ones came out on {date_en(l[0]['date'])}, and there are {len(l)} so far.</p><h2>Who gave them numbers?</h2><p>We did. VeVe does not number them. The number is the order of release; pieces released on the same day follow in alphabetical order by series and name. A new Mighty always goes to the end of the deck.</p><h2>Where is my checklist?</h2><p>In your browser, on this device. No account, nothing sent anywhere. If you clear your browsing data, the beans go too.</p><h2>The prices</h2><p>They are floor prices, the lowest asked on the VeVe Market, refreshed once a day. A piece can sell for less, for more, or not at all.</p></div>''')
    s.page('/legal/', 'Legal and privacy | VeVe Mightys', 'Publisher, hosting and privacy.', f'<div class="c pg"><h1>Legal and privacy</h1></div><div class="c prose"><h2>Publisher</h2><p>vevemightys.com is a fan site published by a private individual without any commercial aim. The hosting provider knows who they are, as the law requires.</p><h2>Hosting</h2><p>{HEBERGEUR}. Delivery by Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, USA.</p><h2>Rights</h2><p>Marvel characters, names and artwork are © MARVEL. The collectibles are made by VeVe under licence. This site has no link with either of them, stores none of their pictures and sells nothing.</p><h2>Privacy</h2><p>No account, no cookies, no advertising, no statistics script. Your checklist stays in your browser. Pictures are loaded from VeVe’s servers, which see your IP address.</p></div>', index=False)
    s.page('/404/', 'Missing card | VeVe Mightys', 'This page does not exist.', '<div class="c pg"><h1>This card is missing</h1><p>Even from the full deck.</p><p><a class="btn" href="/">Back to the deck</a></p></div>', index=False, fichier='404.html')
    s.finir(d.jour)
