import datetime as D, json
from collections import defaultdict
from commun import *
from donnees import NOM_RARETE, slug

NOM = 'VeVe Market Report'
TEINTES = ['--f4', '--f3', '--f2', '--f1', '--n', '--c1', '--c2', '--c3', '--c4']


def cran(v, pas=1.0):
    """Variation en % -> cran de -4 (froid) a 4 (chaud) ; 0 = presque rien."""
    if v is None:
        return 0
    a = abs(v) / pas
    n = 0 if a < 1 else 1 if a < 3 else 2 if a < 7 else 3 if a < 15 else 4
    return n if v > 0 else -n


def gabarit(s, adresse, corps):
    def l(u, t):
        return f'<a href="{u}"{" aria-current=page" if u == adresse else ""}>{t}</a>'
    bandes = ''.join(f'<b style="background:var({t})"></b>' for t in ('--f4', '--f2', '--n', '--c2', '--c4'))
    return f'''<body>
<a class="saut" href="#contenu">Skip to content</a>
<header><div class="c"><a class="marque" href="/"><i aria-hidden="true">{bandes}</i>VeVe Market Report</a><nav aria-label="Main">{l('/', 'Today')}{l('/licensors/', 'Licensors')}{l('/records/', 'Records')}{l('/method/', 'Method')}</nav></div></header>
<main id="contenu">{corps}</main>
<footer><div class="c"><p>An independent report on the VeVe market, made from public prices of {date_en(s.jour)}. Not run by, or connected to, VeVe or ECOMI; names and pictures belong to their owners. It describes prices. It does not predict them and it is not financial advice.</p><nav aria-label="Footer">{l('/method/', 'How the index is made')}{l('/legal/', 'Legal and privacy')}</nav></div></footer>
'''


def relief(mot, c):
    """Le mot du jour en lettres geantes : la fin du titre. Le titre le contient aussi, cache a l'oeil, pour les lecteurs d'ecran et Google."""
    return f'<div class="relief {"froid" if c < 0 else "chaud" if c > 0 else "calme"}" style="--l:{len(mot) + .5 * sum(mot.count(x) for x in "WM")}" aria-hidden="true"><span>{mot}</span></div>'


def graphe(series, noms, mot=None):
    """Bandes hebdomadaires colorees par la variation sur 30 jours, et la courbe de l'indice.
    mot = {cle: (mot du jour, cran)} : ecrit en relief entre les bandes et la courbe (la courbe passe devant)."""
    g, L, H = '', 1000, 400
    for k, (cle, s) in enumerate(series.items()):
        v = [x for _, x in s]
        n = len(v)
        b = ''
        for a in range(0, n, 7):
            z = min(a + 6, n - 1)
            m = (v[z] / v[max(0, z - 30)] - 1) * 100
            x0, x1 = a / n * L, min(a + 7, n) / n * L
            b += f'<rect x="{x0:.1f}" y="0" width="{x1 - x0 + .6:.1f}" height="{H}" fill="var({TEINTES[cran(m) + 4]})"/>'
        pts = courbe([(i / (n - 1), x) for i, x in enumerate(v)], L, H, 60, 50)
        y = float(pts.split()[-1].split(',')[1]) / H * 100
        g += f'<div data-g="{cle}"{" hidden" if k else ""}><svg viewBox="0 0 {L} {H}" preserveAspectRatio="none" aria-hidden="true">{b}</svg>{relief(*mot[cle]) if mot else ""}<svg viewBox="0 0 {L} {H}" preserveAspectRatio="none" role="img" aria-label="{e(noms[cle])} index over a year, from {v[0]:.0f} to {v[-1]:.0f}"><polyline points="{pts}" fill="none" stroke="#fff" stroke-width="8" stroke-linejoin="round" vector-effect="non-scaling-stroke"/><polyline points="{pts}" fill="none" stroke="var(--encre)" stroke-width="3.5" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg><span class="repere" style="right:.6rem;top:{min(max(y - 11, 8), 90):.1f}%">{v[-1]:.1f}</span></div>'
    return g


def rendre(d):
    s = Site('market', 'vevemarket.com', NOM, gabarit, theme='#ffffff')
    s.jour = d.jour
    depuis = d.jour - D.timedelta(365)
    ix = {'c': d.indice(d.objets, depuis), 'b': d.indice(d.bd, depuis)}
    noms = {'c': 'Collectibles', 'b': 'Comics'}
    ref = {n: str(d.jour - D.timedelta(n)) for n in (7, 30, 90, 365)}
    auj = str(d.jour)
    for p in d.pieces:
        p['f0'] = d.a_la_date(p['id'], auj)
        p['f7'], p['f30'] = d.a_la_date(p['id'], ref[7]), d.a_la_date(p['id'], ref[30])

    def var(serie, n):
        return (serie[-1][1] / serie[-1 - n][1] - 1) * 100

    def souffle(l, cle):
        u = sum(1 for p in l if p['f0'] and p[cle] and p['f0'] > p[cle])
        b = sum(1 for p in l if p['f0'] and p[cle] and p['f0'] < p[cle])
        return u, sum(1 for p in l if p['f0'] and p[cle] and p['f0'] == p[cle]), b
    c30, b30 = var(ix['c'], 30), var(ix['b'], 30)

    def etat(v):
        a = abs(v)
        return 'steady' if a < 1 else ('warming' if v > 0 else 'cooling') if a < 7 else ('heating up' if v > 0 else 'freezing')
    mots = {k: (etat(v).upper(), cran(v)) for k, v in (('c', c30), ('b', b30))}

    def phrase(nom, v):
        return f'{nom} {"rose" if v > 0 else "fell"} {abs(v):.1f}%' if abs(v) >= .1 else f'{nom} did not move'
    if f'{c30:.1f}' == f'{b30:.1f}' and abs(c30) >= .1:
        chiffres = f'{phrase("Floors", c30)} in 30 days, for collectibles and comics alike'
    else:
        chiffres = f'{phrase("Collectible floors", c30)} in 30 days and {phrase("comic floors", b30)}'
    texte = f'{chiffres}. Prices collected on {date_en(d.jour)}.'

    def releve():
        r = ''
        for n, t in ((7, '7 days'), (30, '30 days'), (90, '90 days'), (365, 'One year')):
            r += f'<tr><th scope="row">{t}</th>' + ''.join(f'<td class="t{cran(var(ix[k], n))}">{pct(var(ix[k], n))}</td>' for k in 'cb') + '</tr>'
        return f'<table class="releve"><thead><tr><td><span class="saut">Period</span></td><th scope="col">Collectibles</th><th scope="col">Comics</th></tr></thead><tbody>{r}</tbody></table>'

    def partage(nom, l):
        u, m, b = souffle(l, 'f7')
        t = u + m + b or 1
        return f'<p class="nom">{nom}</p><div class="part" role="img" aria-label="{u} up, {m} unchanged, {b} down"><b style="flex:{b / t:.4f};background:var(--f3)"></b><b style="flex:{m / t:.4f};background:var(--n)"></b><b style="flex:{u / t:.4f};background:var(--c2)"></b></div><div class="part-l"><span>{b:,} down</span><span>{m:,} unchanged</span><span>{u:,} up</span></div>'
    bornes = [(0, 5, 'Under $5'), (5, 10, '$5 to $10'), (10, 25, '$10 to $25'), (25, 50, '$25 to $50'), (50, 100, '$50 to $100'), (100, 500, '$100 to $500'), (500, 1e12, '$500 and over')]
    ob = [p for p in d.objets if p['f0'] and p['sorti']]
    comptes = [(t, sum(1 for p in ob if a <= p['f0'] < b)) for a, b, t in bornes]
    mx = max(c for _, c in comptes)
    tranches = '<dl class="tranches">' + ''.join(f'<div><dt>{t}</dt><dd><b style="width:{c / mx * 78:.1f}%"></b>{c:,}</dd></div>' for t, c in comptes) + '</dl>'
    med = sorted(p['f0'] for p in ob)[len(ob) // 2]

    # par licence
    par = defaultdict(list)
    for p in d.pieces:
        if p['f0'] and p['sorti']:
            par[p['licence']].append(p)
    lic = []
    for n, l in par.items():
        suivis = [p for p in l if p['f30']]
        if len(suivis) < 12:
            continue
        i = d.indice(l, depuis)
        u, m, b = souffle(l, 'f30')
        lic.append(dict(nom=n, a=slug(n), l=l, i=i, v=var(i, 30), u=u, m=m, b=b, total=sum(p['f0'] for p in l)))
    lic.sort(key=lambda x: -len(x['l']))

    def tuile(x):
        k = cran(x['v'])
        return f'<li><a class="t{k}" href="/licensors/{x["a"]}/"><span>{e(x["nom"])}</span><small>{pluriel(len(x["l"]), "piece")}</small><b>{pct(x["v"])}</b></a></li>'

    def rang(p, dernier, cellule, sous=''):
        return '<tr><td>' + (f'<img src="{e(p["image"])}" alt="{e(p["nom"])}" loading="lazy" width="54" height="70">' if p['image'] else '') + f'</td><td><a href="{e(p["lien"])}" rel="noopener"><b>{e(p["nom"])}</b></a><small>{NOM_RARETE[p["rarete"]]}, {e(p["licence"])}</small>{f'<small class="mobile">{sous}</small>' if sous else ""}</td><td class="n cache">{dernier}</td><td class="n">{cellule}</td></tr>'
    def fourchette(h):
        return f'{argent(float(h["floor_j7"]))} to {argent(float(h["floor"]))}'
    hausses = ''.join(rang(d.par_id[h['uuid']], fourchette(h), f'<span class="pastille t{cran(float(h["variation_7j_pct"]))}">{pct(float(h["variation_7j_pct"]), 0)}</span>', fourchette(h)) for h in sorted(d.hausses, key=lambda h: -float(h['variation_7j_pct'])) if h['uuid'] in d.par_id)
    echelle = '<div class="legende">Change over 30 days: <span aria-hidden="true">' + ''.join(f'<b style="background:var({t})"></b>' for t in TEINTES) + '</span> −15% to +15%</div>'
    donnees = json.dumps({'d': depuis.isoformat(), 's': {k: [round(v, 2) for _, v in x] for k, x in ix.items()}}, separators=(',', ':'))
    desc = f'{texte} Index, breadth and price bands for {len(d.pieces):,} VeVe pieces, updated daily.'
    s.page('/', f'VeVe market today: {pct(c30)} for collectibles in 30 days', desc, f'''
<div class="c ciel barre"><h1>The VeVe market is <span class="saut">{etat(c30)}</span></h1><div class="choix" role="group" aria-label="Index shown"><button type="button" data-s="c" aria-pressed="true">Collectibles</button><button type="button" data-s="b" aria-pressed="false">Comics</button></div></div>
<div class="bandes" tabindex="0" role="group" aria-label="Floor index over one year. Use the left and right arrows to read a day.">{graphe(ix, noms, mots)}<div class="cur"></div><div class="bulle" aria-live="polite"></div></div>
<div class="c"><div class="axe"><span>{date_en(depuis)}</span><span>{date_en(depuis + D.timedelta(182))}</span><span>{date_en(d.jour)}</span></div><p class="reponse">{texte.replace(date_en(d.jour), date_en(d.jour).replace(" ", "&nbsp;"))}</p><div class="cle"><p class="note">Floor index, 100 on {date_en(depuis)}. The line is the index, each stripe is one week.</p>{echelle}</div>
<section class="duo"><div><h2>The reading</h2>{releve()}</div><div><h2>How many moved this week</h2>{partage('Collectibles', d.objets)}<div style="height:1.6rem"></div>{partage('Comics', d.bd)}</div></section>
<section><h2>By licensor</h2><p>Change of the floor index over 30 days. The twelve licensors with the most pieces.</p><ul class="lic">{''.join(map(tuile, lic[:12]))}</ul><p style="margin-top:1.2rem"><a href="/licensors/">All {len(lic)} licensors</a></p></section>
<section class="duo"><div><h2>What collectibles cost</h2><p>{len(ob):,} collectibles have a price today. Half of them cost {argent(med)} or less.</p></div>{tranches}</section>
<section><h2>Rises backed by sales</h2><p>The largest floor increases of the week among pieces that really changed hands at least five times. A rise without sales is only a higher asking price, so it is not listed.</p><div class="table"><table class="t"><thead><tr><th scope="col"><span class="saut">Picture</span></th><th scope="col">Piece</th><th scope="col" class="n cache">Floor</th><th scope="col" class="n">7 days</th></tr></thead><tbody>{hausses}</tbody></table></div></section></div>
<script type="application/json" id="serie">{donnees}</script>''', scripts=['app.js'], ld=[s.website('Daily report on the VeVe digital collectibles market.')])

    s.page('/licensors/', f'VeVe market by licensor: {len(lic)} compared', f'Floor price trend over 30 days for {len(lic)} VeVe licensors, from Marvel to tokidoki. Updated {date_en(d.jour)}.', f'<div class="c ciel"><h1>Which licensors are warming up?</h1><p>Change of the floor index over 30 days, for every licensor with at least twelve priced pieces, largest catalogue first.</p>{echelle}</div><div class="c"><ul class="lic">{"".join(map(tuile, lic))}</ul></div>', ld=[s.fil(('Today', '/'), ('Licensors', '/licensors/'))])
    for x in lic:
        top = sorted(x['l'], key=lambda p: -p['f0'])[:15]
        g = graphe({'c': x['i']}, {'c': x['nom']})
        dj = json.dumps({'d': depuis.isoformat(), 's': {'c': [round(v, 2) for _, v in x['i']]}}, separators=(',', ':'))
        rangs = ''.join(rang(p, argent(p['ath']), f'<b>{argent(p["f0"])}</b>') for p in top)
        s.page(f'/licensors/{x["a"]}/', f'{x["nom"]} on VeVe: floor prices and trend', f'{x["nom"]} on the VeVe market on {date_en(d.jour)}: {pluriel(len(x["l"]), "priced piece")}, floor index {pct(x["v"])} over 30 days, and the most expensive pieces.', f'''<div class="c fil"><a href="/licensors/">All licensors</a></div><div class="c ciel"><h1>{e(x['nom'])}</h1><p>{pluriel(len(x['l']), 'piece')} with a floor price. Over 30 days the index moved by {pct(x['v'])}: {x['u']:,} floors rose, {x['b']:,} fell and {x['m']:,} did not move.</p>{echelle}</div>
<div class="bandes" tabindex="0" role="group" aria-label="Floor index over one year. Use the left and right arrows to read a day.">{g}<div class="cur"></div><div class="bulle"></div></div><div class="c"><div class="axe"><span>{date_en(depuis)}</span><span>{date_en(d.jour)}</span></div>
<section><h2>The most expensive pieces</h2><div class="table"><table class="t"><thead><tr><th scope="col"><span class="saut">Picture</span></th><th scope="col">Piece</th><th scope="col" class="n cache">Record high</th><th scope="col" class="n">Floor</th></tr></thead><tbody>{rangs}</tbody></table></div></section></div><script type="application/json" id="serie">{dj}</script>''', scripts=['app.js'], ld=[s.fil(('Today', '/'), ('Licensors', '/licensors/'), (x['nom'], f'/licensors/{x["a"]}/'))])

    lim = str(d.jour - D.timedelta(7))
    sorties = d.jour - D.timedelta(30)
    hauts = sorted((p for p in d.pieces if p['ath_date'] and p['ath_date'] >= lim and p['date'] < sorties and p['ath'] and p['ath'] >= 5 and p['f30'] and p['ath'] <= 3 * p['f30']), key=lambda p: -p['ath'])[:25]
    bas = sorted((p for p in d.pieces if p['atl_date'] and p['atl_date'] >= lim and p['date'] < sorties and p['atl'] and p['ath'] and p['ath'] >= 5), key=lambda p: -p['ath'] / p['atl'])[:25]

    def tab(l, cle, autre, t1, t2):
        if not l:
            return '<p>None in the last seven days.</p>'
        return f'<div class="table"><table class="t"><thead><tr><th scope="col"><span class="saut">Picture</span></th><th scope="col">Piece</th><th scope="col" class="n cache">{t2}</th><th scope="col" class="n">{t1}</th></tr></thead><tbody>' + ''.join(rang(p, argent(p[autre]), f'<b>{argent(p[cle])}</b><small>{date_en(D.date.fromisoformat(p[cle + "_date"]), False)}</small>') for p in l) + '</tbody></table></div>'
    s.page('/records/', 'VeVe records this week: new highs and new lows', f'VeVe pieces that set a record high or a record low floor price in the seven days to {date_en(d.jour)}.', f'<div class="c ciel"><h1>Records of the week</h1><p>Pieces at least a month old whose floor reached its highest or lowest point ever in the seven days to {date_en(d.jour)}. A high more than three times the price of last month is not listed: it is almost always one seller asking for the moon.</p></div><div class="c duo"><section><h2>New highs</h2>{tab(hauts, "ath", "atl", "High", "Record low")}</section><section><h2>New lows</h2>{tab(bas, "atl", "ath", "Low", "Record high")}</section></div>', ld=[s.fil(('Today', '/'), ('Records', '/records/'))])
    s.page('/method/', 'How the VeVe floor index is calculated', 'The method behind the VeVe floor index: which prices count, which are thrown out, and what the index cannot tell you.', f'''<div class="c ciel prose"><h1>How the index is made</h1>
<h2>One day, one floor</h2><p>For each piece we keep the floor price that lasted the longest during the day. A bargain that sells within a minute, or a joke price that appears for an hour, does not become the price of the day.</p>
<h2>Every piece counts the same</h2><p>Each day we take the change in floor of every piece, in percent, and average them (a geometric average). A $5 piece that doubles weighs as much as a $5,000 piece that doubles. New releases join on their second day, so a big drop does not move the index by itself.</p>
<h2>What we throw out</h2><p>Floors under $1, floors of $15,000 or more ($100,000 before 2023), and floors twenty times above or below the usual price of the piece. If a piece has no usable price on a day, its last good one stays.</p>
<h2>What it cannot tell you</h2><p>A floor is an asking price. Many comics keep their store price for months because nobody is trading them, which makes the comics index calmer than the market feels. Few prices were collected for comics between 30 September and 25 November 2026, so changes in that period show up late.</p>
<h2>The colours</h2><p>Blue means the index fell over the 30 days before that week, orange means it rose, grey means it moved by less than 1%. The darkest shades start at 15%.</p></div>''')
    s.page('/legal/', 'Legal and privacy | VeVe Market Report', 'Publisher, hosting and privacy.', f'''<div class="c ciel prose"><h1>Legal and privacy</h1><h2>Who publishes this</h2><p>vevemarket.com is a non-professional publication by a private individual. Their identity is held by the hosting provider, as the law allows.</p><h2>Hosting</h2><p>{HEBERGEUR}. Traffic passes through Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, USA.</p><h2>Independence</h2><p>No link with VeVe, ECOMI or any licensor. Their names and pictures identify the pieces and remain their property.</p><h2>Privacy</h2><p>No cookies, no account, no advertising, no visitor statistics script. Pictures come straight from VeVe’s servers, which receive your IP address when they load.</p></div>''', index=False)
    s.page('/404/', 'Page not found | VeVe Market Report', 'This page does not exist.', '<div class="c ciel"><h1>No report at this address</h1><p>It may have moved. <a href="/">Read today’s report</a> or <a href="/licensors/">find a licensor</a>.</p></div>', index=False, fichier='404.html')
    s.finir(d.jour)
