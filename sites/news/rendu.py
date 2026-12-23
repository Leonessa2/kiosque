import datetime as D
from collections import defaultdict
from commun import *
from donnees import NOM_RARETE, RARETES

NOM = 'VeVe News'
FLECHE = '<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M3 10h13M10 4l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.8"/></svg>'
FLECHE_G = FLECHE.replace('<svg', '<svg style="transform:scaleX(-1)"')
METHODE = {'WAITLIST': 'by waitlist', 'AUCTION': 'at auction', 'CRAFT': 'by crafting', 'RESERVATION': 'by reservation'}


def gabarit(s, adresse, corps):
    def l(u, t):
        return f'<a href="{u}"{" aria-current=page" if u == adresse else ""}>{t}</a>'
    tete, _, suite = corps.partition('<!--fin-tete-->')
    return f'''<body>
<a class="saut" href="#contenu">Skip to content</a>
<div class="bande"><header><div class="c"><a class="marque" href="/">VeVe News</a><nav aria-label="Main">{l('/', 'Today')}{l('/upcoming/', 'Upcoming')}{l('/archive/', 'Past days')}</nav></div></header></div>
<main id="contenu"><div class="bande">{tete}</div>{suite}</main>
<footer><div class="c"><p>VeVe News is an independent bulletin, written automatically every day from the public VeVe catalogue. It is not run by VeVe or ECOMI. Names and pictures belong to their owners. Prices are asking prices, not advice.</p><nav aria-label="Footer">{l('/about/', 'How it is written')}<a href="/feed.xml">RSS feed</a>{l('/legal/', 'Legal and privacy')}</nav></div></footer>
'''


def liste(l):
    l = list(l)
    return l[0] if len(l) == 1 else ', '.join(l[:-1]) + ' and ' + l[-1]


def prix(l):
    v = sorted({p['boutique'] for p in l if p['boutique']})
    return '' if not v else argent(v[0]) if len(v) == 1 else f'{argent(v[0])} to {argent(v[-1])}'


def tirages(l):
    v = sorted({p['tirage'] for p in l if p['tirage']})
    return '' if not v else f'{v[0]:,}' if len(v) == 1 else f'{v[0]:,} to {v[-1]:,}'


def groupes(l):
    """Objets par marque ; comics par editeur."""
    g = defaultdict(list)
    for p in l:
        g[(p['comic'], p['licence'] if p['comic'] else p['marque'])].append(p)
    r = []
    for (c, n), v in g.items():
        v.sort(key=lambda p: (p['nom'], RARETES.index(p['rarete'])))
        r.append(dict(comic=c, nom=n, p=v, titres=list(dict.fromkeys(p['nom'] for p in v)), img=next((p['image'] for p in v if p['image']), None)))
    return sorted(r, key=lambda x: (x['comic'], -len(x['p'])))


def titre(g, futur=False):
    t, n = g['titres'], len(g['titres'])
    v = 'will release' if futur else 'releases'
    if g['comic']:
        return f'{t[0]} {"joins" if not futur else "will join"} the digital comics' if n == 1 else f'{g["nom"]} {v} {n} digital comics'
    m = g['p'][0]['methode']
    if n == 1:
        a = {'AUCTION': 'goes to auction', 'CRAFT': 'can be crafted'}.get(m, 'arrives on VeVe')
        b = {'AUCTION': 'will go to auction', 'CRAFT': 'will be open to crafting'}.get(m, 'is coming to VeVe')
        return f'{t[0]} {b if futur else a}'
    if n == 2:
        return f'{t[0]} and {t[1]} {"are coming to" if futur else "arrive on"} VeVe'
    return f'{g["nom"]}: {n} new collectibles' + (' on the way' if futur else '')


def detail(g):
    l, m = g['p'], g['p'][0]
    r = []
    if g['comic']:
        r.append(f'{pluriel(len(g["titres"]), "title")}, {tirages(l)} copies per cover' if tirages(l) else pluriel(len(g['titres']), 'title'))
        if prix(l):
            r.append(f'{prix(l)} in the store')
    else:
        if len(g['titres']) > 2:
            r.append(liste(g['titres'][:4]) + (f', and {len(g["titres"]) - 4} more' if len(g['titres']) > 4 else ''))
        if tirages(l):
            r.append(f'{tirages(l)} {"copy" if tirages(l) == "1" else "copies"}' + (' each' if len(l) > 1 and '–' not in tirages(l) and ' to ' not in tirages(l) else ''))
        if prix(l) and m['methode'] not in ('AUCTION', 'CRAFT'):
            r.append(prix(l) + (', in a blind box' if m['boite'] else ''))
        if m['methode'] in ('WAITLIST', 'RESERVATION'):
            r.append('sold ' + METHODE[m['methode']])
    if m['heure']:
        r.append(f'at {m["heure"]} UTC')
    return '. '.join(x[0].upper() + x[1:] for x in r) + '.' if r else ''


def rendre(d):
    s = Site('news', 'vevenews.com', NOM, gabarit, theme='#ffd100')
    par_jour = defaultdict(list)
    for p in d.pieces:
        par_jour[p['date']].append(p)
    ix = {k: dict(d.indice(l, d.jour - D.timedelta(130))) for k, l in (('c', d.objets), ('b', d.bd))}

    def mouvement(j):
        def m(k, n):
            a, b = ix[k].get(j - D.timedelta(n)), ix[k].get(j)
            return (b / a - 1) * 100 if a and b else None
        c, b = m('c', 7), m('b', 7)
        if c is None or b is None:
            return None, ''

        def dit(n, v):
            return f'{n} floors {"held" if abs(v) < .3 else "rose " + f"{abs(v):.1f}%" if v > 0 else "slipped " + f"{abs(v):.1f}%"}'
        t = 'Prices were flat over the week' if abs(c) < .3 and abs(b) < .3 else f'Collectible prices {"edge up" if c > 0 else "edge down"} over the week' if abs(c) < 3 else f'Collectible prices {"climb" if c > 0 else "drop"} {abs(c):.0f}% in a week'
        return t, f'{dit("Collectible", c)} and {dit("comic", b)} between {date_en(j - D.timedelta(7), False)} and {date_en(j, False)}, on average.'

    def bloc_info(g, une=False, table=False, futur=False):
        im = f'<img src="{e(g["img"])}" alt="{e(g["titres"][0])}" {"" if une else "loading=lazy "}width="272" height="346">' if g['img'] and (not g['comic'] or une) else ''
        extra = ''
        if g['comic'] and len(g['titres']) > 1:
            extra = '<ul class="titres">' + ''.join(f'<li>{e(t)}</li>' for t in g['titres'][:40]) + '</ul>'
        elif table and not g['comic']:
            rangs = ''.join(f'<tr><td><a href="{e(p["lien"])}" rel="noopener">{e(p["nom"])}</a></td><td class="t-c">{NOM_RARETE[p["rarete"]]}</td><td class="nb">{entier(p["tirage"])}</td><td class="nb">{argent(p["boutique"])}</td>' + ('' if futur else f'<td class="nb">{argent(p["floor"])}</td>') + '</tr>' for p in g['p'])
            extra = f'<div class="table"><table><thead><tr><th scope="col">Piece</th><th scope="col" class="t-c">Rarity</th><th scope="col" class="nb">Copies</th><th scope="col" class="nb">Store</th>{"" if futur else "<th scope=col class=nb>Floor now</th>"}</tr></thead><tbody>{rangs}</tbody></table></div>'
        lic = g['p'][0]['licence']
        return f'<article class="info{" une" if une and im else ""}"><div><h3>{e(titre(g, futur))}</h3><p>{e(detail(g))}</p>' + (f'<p class="det">{e(lic)}</p>' if lic != g['nom'] and not g['comic'] else '') + (extra if not (une and im) else '') + f'</div>{im}</article>' + (f'<div>{extra}</div>' if une and im and extra else '')

    def zone(lettre, t, corps, id_):
        return f'<section class="zone" id="{id_}"><div class="lettre" aria-hidden="true">{lettre}</div><div><h2>{t}</h2>{corps}</div></section>'

    editions = []
    for n in range(0, 91):
        j = d.jour - D.timedelta(n)
        g = groupes(par_jour.get(j, []))
        if g or n == 0:
            editions.append(dict(j=j, g=g, u=f'/{j.isoformat()}/'))

    futurs = [(j, groupes(l)) for j, l in sorted(par_jour.items()) if j > d.jour]
    # la une du jour : la sortie du jour, sinon le mouvement des prix
    def une(x):
        if x['g']:
            t = titre(x['g'][0])
            autres = len(x['g']) - 1
            return t, detail(x['g'][0])
        t, dt = mouvement(x['j'])
        return t or 'A quiet day on VeVe', dt
    for x in editions:
        x['t'], x['d'] = une(x)
    if not editions[0]['g'] and futurs and (futurs[0][0] - d.jour).days == 1:
        g = futurs[0][1][0]
        n = len(g['titres'])
        editions[0]['t'] = 'Tomorrow on VeVe: ' + (g['titres'][0] if n == 1 else f'{n} digital comics from {g["nom"]}' if g['comic'] else f'{n} new {g["nom"]} collectibles')
        editions[0]['d'] = detail(g)

    def jours(l):
        return '<ul class="jours">' + ''.join(f'<li><a href="{x["u"]}"><b>{JOURS[x["j"].weekday()][:3]} {date_en(x["j"], False)}</b><span>{e(x["t"])}</span><small>{pluriel(sum(len(g["titres"]) for g in x["g"]), "release")}</small></a></li>' for x in l) + '</ul>'

    def corps(x, i, accueil=False):
        z = []
        if x['g']:
            z.append(zone('A', 'Released ' + ('today' if i == 0 else 'that day'), ''.join(bloc_info(g, k == 0, True) for k, g in enumerate(x['g'])), 'released'))
        suite = futurs if i == 0 else []
        if suite:
            z.append(zone(chr(65 + len(z)), 'Arriving next', ''.join(f'<p class="det" style="margin:1.2rem 0 -.7rem;font-weight:700">{JOURS[j.weekday()]} {date_en(j, False)}</p>' + ''.join(bloc_info(g, k == 0 and jj == 0 and not x['g'], False, True) for k, g in enumerate(gs)) for jj, (j, gs) in enumerate(suite[:4])), 'next'))
        t, dt = mouvement(x['j'])
        if t:
            z.append(zone(chr(65 + len(z)), 'Prices', f'<article class="info"><div><h3>{t}</h3><p>{dt}</p></div></article>', 'prices'))
        if i == 0 and d.hausses:
            mv = ''.join(f'<article class="info"><img src="{e(h["image"])}" alt="{e(h["nom"])}" loading="lazy" width="83" height="106"><div><h3>{e(h["nom"])}</h3><p class="det">{NOM_RARETE[h["rarete"]]}, {argent(float(h["floor_j7"]))} to {argent(float(h["floor"]))}</p></div><b>{pct(float(h["variation_7j_pct"]), 0)}</b></article>' for h in sorted(d.hausses, key=lambda h: (h['type'] == 'comic', int(h['rang']))) if h['image'])
            z.append(zone(chr(65 + len(z)), 'Biggest rises with real sales', f'<p style="margin-top:1rem">Floor prices over seven days, only for pieces sold at least five times.</p><div class="mv">{mv}</div>', 'rises'))
        return ''.join(z)

    def panneau(x, h1, extra=''):
        return f'<div class="c panneau"><div><time datetime="{x["j"].isoformat()}">{JOURS[x["j"].weekday()]} {date_en(x["j"])}</time><h1>{e(h1)}</h1>{extra}</div><div class="porte" aria-hidden="true">{x["j"].day}</div></div>'
    x0 = editions[0]
    desc = f'{x0["t"]}. {x0["d"]} VeVe releases, upcoming drops and price moves, every day.'
    accueil = panneau(x0, x0['t']) + '<!--fin-tete--><div class="c">' + corps(x0, 0, True) + zone('<svg width="44%" viewBox="0 0 20 20"><path d="M17 10H4M10 4l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="3"/></svg>', 'The days before', jours(editions[1:9]) + '<p style="margin-top:1.4rem"><a class="btn" href="/archive/">All past days ' + FLECHE + '</a></p>', 'before') + '</div>'
    s.page('/', f'VeVe News: {x0["t"]}', desc[:300], accueil, ld=[s.website('Independent daily bulletin about VeVe digital collectibles and comics.')])
    for i, x in enumerate(editions):
        ap = f'<a class="btn" href="{editions[i - 1]["u"]}">Next day {FLECHE}</a>' if i else '<span></span>'
        av = f'<a class="btn" href="{editions[i + 1]["u"]}">{FLECHE_G} Previous day</a>' if i + 1 < len(editions) else '<span></span>'
        img = next((g['img'] for g in x['g'] if g['img']), None)
        art = {'@context': 'https://schema.org', '@type': 'NewsArticle', 'headline': x['t'][:110], 'datePublished': x['j'].isoformat() + 'T18:00:00Z', 'dateModified': d.collecte.isoformat() + 'Z' if i == 0 else x['j'].isoformat() + 'T18:00:00Z', 'mainEntityOfPage': f'https://vevenews.com{x["u"]}', 'author': {'@type': 'Organization', 'name': NOM, 'url': 'https://vevenews.com/about/'}, 'publisher': {'@type': 'Organization', 'name': NOM}, **({'image': [img]} if img else {})}
        s.page(x['u'], f'{x["t"]} ({date_en(x["j"])})', f'VeVe on {date_en(x["j"])}. {x["d"]}'[:300], panneau(x, x['t']) + '<!--fin-tete--><div class="c">' + corps(x, i) + f'<div class="voisin">{av}{ap}</div></div>', type_='article', ld=[art, s.fil(('VeVe News', '/'), ('Past days', '/archive/'), (date_en(x['j']), x['u']))], maj=x['j'], index=bool(x['g']) or i == 0)

    def arrive():
        if not futurs:
            return '<p style="padding-top:2rem">Nothing is announced yet. VeVe usually publishes the next releases a few days ahead.</p>'
        return ''.join(zone(str(j.day), f'{JOURS[j.weekday()]} {date_en(j, False)}', ''.join(bloc_info(g, False, True, True) for g in gs), j.isoformat()) for j, gs in futurs)
    nf = sum(len(g['titres']) for _, gs in futurs for g in gs)
    s.page('/upcoming/', 'Upcoming VeVe drops: dates, prices and edition sizes', f'{pluriel(nf, "release")} already in the VeVe catalogue for the coming days, with date, time in UTC, price and number of copies.', f'<div class="c panneau"><div><h1>Arriving on VeVe</h1><p style="margin:1rem 0 0;font-size:1.15rem">{pluriel(nf, "release")} already in the catalogue. Times are in UTC; comics come without an hour. VeVe can change a date.</p></div></div><!--fin-tete--><div class="c">{arrive()}</div>', ld=[s.fil(('VeVe News', '/'), ('Upcoming', '/upcoming/'))])
    mois = defaultdict(list)
    for x in editions:
        mois[(x['j'].year, x['j'].month)].append(x)
    s.page('/archive/', 'VeVe News archive: every release, day by day', 'Three months of VeVe releases and headlines, one page per day.', '<div class="c panneau"><div><h1>Past days</h1><p style="margin:1rem 0 0;font-size:1.15rem">Three months of releases, one page per day. Each page also shows what the pieces cost now.</p></div></div><!--fin-tete--><div class="c">' + ''.join(f'<h2 class="mois">{MOIS[m - 1]} {a}</h2>{jours(l)}' for (a, m), l in mois.items()) + '</div>', ld=[s.fil(('VeVe News', '/'), ('Past days', '/archive/'))])
    s.page('/about/', 'How VeVe News is written', 'VeVe News is written by a program from the public VeVe catalogue. What it covers, what it leaves out, and how to spot an error.', '''<div class="c panneau"><div><h1>How it is written</h1></div></div><!--fin-tete--><div class="c prose"><h2>By a program, from facts</h2><p>Every day a program reads the public VeVe catalogue and writes the bulletin: what was released, how many copies, at what price, what is announced next, and how prices moved. Nobody edits the page before it goes out, and no text is copied from VeVe’s own announcements.</p><h2>What it leaves out</h2><p>Rumours, opinions and predictions. If the catalogue does not give a price, a time or a number of copies, the bulletin does not either.</p><h2>Prices</h2><p>A price is the lowest one asked on the market. “Biggest rises” only lists pieces sold at least five times in the week, because a rise without a sale is just an ambitious seller.</p><h2>Days stay online for three months</h2><p>The “floor now” column on older days shows the current price, not the price of that day.</p></div>''')
    s.page('/legal/', 'Legal and privacy | VeVe News', 'Publisher, hosting and privacy.', f'<div class="c panneau"><div><h1>Legal and privacy</h1></div></div><!--fin-tete--><div class="c prose"><h2>Publisher</h2><p>vevenews.com is published on a non-professional basis by a private individual. The hosting provider has their identity, in line with the law.</p><h2>Hosting</h2><p>{HEBERGEUR}. Delivered through Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, USA.</p><h2>Independence</h2><p>VeVe News is not VeVe. It has no link with VeVe, ECOMI or the brands it writes about, whose names and pictures remain their property.</p><h2>Privacy</h2><p>No account, no cookies, no advertising, no statistics script. Pictures come from VeVe’s servers, which see your IP address when they load.</p></div>', index=False)
    s.page('/404/', 'Page not found | VeVe News', 'This page does not exist.', '<div class="c panneau"><div><h1>No arrival at this address</h1><p style="margin:1rem 0">The page may be more than three months old.</p><div class="sens"><a href="/">Today’s news</a><a href="/archive/">Past days</a></div></div></div><!--fin-tete-->', index=False, fichier='404.html')
    items = ''.join(f'<item><title>{e(x["t"])}</title><link>https://vevenews.com{x["u"]}</link><guid>https://vevenews.com{x["u"]}</guid><pubDate>{D.datetime(x["j"].year, x["j"].month, x["j"].day, 18):%a, %d %b %Y %H:%M:%S} +0000</pubDate><description>{e(x["d"])}</description></item>' for x in editions[:30])
    s.ecrire('feed.xml', f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>VeVe News</title><link>https://vevenews.com/</link><description>Independent daily bulletin about VeVe.</description><language>en</language>{items}</channel></rss>')
    s.finir(d.jour)
