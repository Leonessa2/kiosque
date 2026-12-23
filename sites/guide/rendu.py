from collections import Counter, defaultdict
from commun import *
from donnees import NOM_RARETE, slug

NOM = 'VeVe Guide'
BUDGETS = [5, 10, 25, 50, 100]


def gabarit(s, adresse, corps):
    def l(u, t):
        ici = u == adresse or (u == '/' and adresse.startswith('/under-'))
        return f'<a href="{u}"{" aria-current=page" if ici else ""}>{t}</a>'
    return f'''<body>
<a class="saut" href="#contenu">Skip to content</a>
<header><div class="c"><a class="marque" href="/"><img src="{s.a('icone.svg')}" alt="" width="32" height="32">VeVe Guide</a><nav aria-label="Main">{l('/', 'By budget')}{l('/universes/', 'By universe')}{l('/first-purchase/', 'First purchase')}</nav></div></header>
<main id="contenu">{corps}</main>
<footer><div class="c"><p>VeVe Guide is an unofficial buying guide written by a collector. It has no link with VeVe or ECOMI, sells nothing and earns nothing from your purchases. Names and pictures belong to their owners. Prices of {date_en(s.jour)}: they are asking prices and can change at any time. A collectible is not an investment, and this is not financial advice.</p><nav aria-label="Footer">{l('/how-we-pick/', 'How we pick')}{l('/legal/', 'Legal and privacy')}</nav></div></footer>
'''


def choisir(l, n):
    """Les plus petits tirages d'abord, deux pieces par serie au plus."""
    vus, r = Counter(), []
    for p in sorted(l, key=lambda p: (p['tirage'] or 1e9, p['floor'], p['nom'])):
        if vus[p['serie_id']] < 1 and vus[p['serie']] < 2:
            vus[p['serie_id']] += 1
            vus[p['serie']] += 1
            r.append(p)
        if len(r) == n:
            break
    return r


def machine(l, budget=None, filtre=True):
    cases = ''
    for i, p in enumerate(l):
        code = f'{chr(65 + i // 6)}{i % 6 + 1}'
        cases += f'<li><button class="case" type="button" aria-pressed="false" data-n="{e(p["nom"])}" data-p="{argent(p["floor"])}" data-r="{NOM_RARETE[p["rarete"]]}" data-t="{entier(p["tirage"])}" data-s="{argent(p["boutique"]) if p["boutique"] else ""}" data-d="{date_en(p["date"])}" data-l="{e(p["licence"])}" data-u="{e(p["lien"])}"><img src="{e(p["image"])}" alt="{e(p["nom"])}" {"loading=lazy " if i > 11 else ""}width="132" height="164"><span class="px"><i>{code}</i>{argent(p["floor"])}</span></button></li>'
    lic = Counter(p['licence'] for p in l)
    opts = ''.join(f'<option value="{e(n)}">{e(n)} ({c})</option>' for n, c in sorted(lic.items(), key=lambda t: (-t[1], t[0])))
    touches = ''.join(f'<a href="{"/" if b == 10 else f"/under-{b}/"}"{" aria-current=page" if b == budget else ""}>${b}</a>' for b in BUDGETS)
    return f'''<div class="machine"><div class="vitre"><ul class="etag">{cases}</ul><p class="rien" hidden>Nothing from this universe at this price.</p></div><div class="pan">
<div class="pave"><h2>Your budget for one piece</h2><div class="touches">{touches}</div></div>
''' + (f'<div><h2><label for="univers">Universe</label></h2><select id="univers"><option value="">Everything ({len(l)})</option>{opts}</select></div>' if filtre else '') + '''
<div class="ecran" aria-live="polite"><button class="fermer" type="button" aria-label="Close"><svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M3 3l12 12M15 3L3 15" stroke="currentColor" stroke-width="2.6"/></svg></button><div class="vue"><p>Press a slot to read about the piece.</p></div></div></div></div>'''


def rendre(d):
    s = Site('guide', 'veveguide.com', NOM, gabarit, theme='#00796f')
    s.jour = d.jour
    import datetime as D
    ok = [p for p in d.objets if p['date'] <= d.jour - D.timedelta(30) and p['floor'] and p['image'] and p['image'].endswith('webpFull.webp') and p['tirage'] and p['floor'] >= 1]
    par = defaultdict(list)
    for p in ok:
        par[p['licence']].append(p)
    univers = sorted(((n, l) for n, l in par.items() if len(l) >= 12), key=lambda t: -len(t[1]))
    liens = '<ul class="univ">' + ''.join(f'<li><a href="/universes/{slug(n)}/">{e(n)}<span>from {argent(min(p["floor"] for p in l))}</span></a></li>' for n, l in univers) + '</ul>'
    liens_courts = '<ul class="univ">' + ''.join(f'<li><a href="/universes/{slug(n)}/">{e(n)}<span>from {argent(min(p["floor"] for p in l))}</span></a></li>' for n, l in univers[:12]) + '</ul>'
    for b in BUDGETS:
        l = [p for p in ok if p['floor'] <= b]
        ch = choisir(l, 48)
        t1 = f'What does ${b} buy on VeVe?'
        desc = f'{len(l):,} VeVe collectibles cost ${b} or less on {date_en(d.jour)}. Here are the rarest of them, with price, rarity and edition size.'
        corps = f'''<div class="c titre"><h1>{t1}</h1><p>{len(l):,} collectibles cost ${b} or less today. The machine holds the {len(ch)} with the smallest editions.</p></div><div class="c">{machine(ch, b)}
<section><h2>Prefer to start from a universe?</h2>{liens_courts}<p style="margin-top:1rem"><a href="/universes/">All {len(univers)} universes</a></p></section>
<section class="faq"><h2>Before you press the button</h2><h3>Is ${b} the final price?</h3><p>Yes for the buyer: the market fee is taken from the seller’s side. VeVe prices are in gems, and one gem is one US dollar.</p><h3>Why are some rare pieces so cheap?</h3><p>A small edition does not make a piece wanted. Price follows demand: a character with few fans can stay cheap even with 100 copies. Buy it because you like it.</p><h3>Can the price be different when I get there?</h3><p>It can. These prices were collected on {date_en(d.jour)}. The cheapest copy may have been sold since, and the next one may cost more.</p></section></div>'''
        s.page('/' if b == 10 else f'/under-{b}/', f'{"VeVe Guide: " if b == 10 else ""}the best VeVe collectibles under ${b}'.replace('the best', 'The rarest' if b != 10 else 'the rarest'), desc, corps, scripts=['app.js'], ld=[s.website('Unofficial buying guide to VeVe collectibles, by budget and by universe.')] if b == 10 else [s.fil(('VeVe Guide', '/'), (f'Under ${b}', f'/under-{b}/'))])
    s.page('/universes/', f'VeVe by universe: {len(univers)} brands and their entry price', f'The lowest price to own something from {len(univers)} universes on VeVe, from Marvel and Star Wars to independent artists.', f'<div class="c titre"><h1>Pick a universe</h1><p>The price shown is the cheapest collectible of that universe today.</p></div><div class="c">{liens}</div>', ld=[s.fil(('VeVe Guide', '/'), ('Universes', '/universes/'))])
    for n, l in univers:
        a = slug(n)
        ch = sorted(choisir(l, 36), key=lambda p: p['floor'])
        paliers = ', '.join(f'{sum(1 for p in l if p["floor"] <= b):,} under ${b}' for b in (10, 25, 100))
        bas = min(l, key=lambda p: p['floor'])
        rare = min(l, key=lambda p: p['tirage'])
        s.page(f'/universes/{a}/', f'{n} on VeVe: what to buy at every price', f'{len(l)} {n} collectibles have a price on VeVe: {paliers}. The cheapest is {bas["nom"]} at {argent(bas["floor"])}.', f'''<div class="c titre"><h1>{e(n)} on VeVe</h1><p>{len(l)} collectibles with a price: {paliers}. The cheapest way in is {e(bas['nom'])} at {argent(bas['floor'])}; the smallest edition is {e(rare['nom'])}, {rare['tirage']:,} copies, at {argent(rare['floor'])}.</p></div><div class="c">{machine(ch, None, False)}<section><h2>Other universes</h2>{liens_courts}<p style="margin-top:1rem"><a href="/universes/">All universes</a></p></section></div>''', scripts=['app.js'], ld=[s.fil(('VeVe Guide', '/'), ('Universes', '/universes/'), (n, f'/universes/{a}/'))])
    s.page('/first-purchase/', 'How to buy your first VeVe collectible, step by step', 'From opening an account to placing your first piece in a showroom: gems, store, market, fees and the mistakes to avoid.', '''<div class="c titre"><h1>Your first purchase</h1><p>Six steps, and the two mistakes nearly everyone makes.</p></div><div class="c"><ol class="etapes">
<li><h2>Open an account on the VeVe app or website</h2><p>Buying does not require proving your identity. Selling on the market does, so do it early if you think you may sell one day.</p></li>
<li><h2>Learn the two shops</h2><p>The Store sells new releases, called drops, at a fixed price. The Market is where collectors sell to each other, at the price they choose. Everything in this guide is on the Market.</p></li>
<li><h2>Buy only the gems you will spend</h2><p>Gems are the money of the app: one gem is one US dollar. Since 19 November 2025 gems cannot be withdrawn or transferred, so a gem you buy can only become a collectible.</p></li>
<li><h2>Compare copies, not only prices</h2><p>Each copy has its own edition number. The cheapest copy usually has an ordinary number. Low numbers cost more, and only matter if they matter to you.</p></li>
<li><h2>Read the edition size</h2><p>The total number of copies says more than the word on the label. “Secret Rare” can mean 100 copies in one series and 2,000 in another.</p></li>
<li><h2>Put it somewhere</h2><p>Place it in a showroom, or in your living room with the camera. If that is no fun, you have learned something for the price of a coffee.</p></li></ol>
<section class="prose"><h2>The two usual mistakes</h2><p><b>Buying right after a drop.</b> In the first hours, prices swing as impatient sellers and buyers meet. Waiting costs nothing if you simply want the piece.</p><p><b>Counting on a resale.</b> Many pieces are worth less than their store price today. When you do sell, VeVe keeps 2.5% and most licensors take a share too, and you are paid in gems.</p><p style="margin-top:1.6rem"><a class="btn" href="/under-5/">Start with $5</a></p></section></div>''', ld=[s.fil(('VeVe Guide', '/'), ('First purchase', '/first-purchase/'))])
    s.page('/how-we-pick/', 'How VeVe Guide picks what goes in the machine', 'The rule behind the selection: price first, then the smallest editions, two pieces per series at most.', f'''<div class="c titre prose"><h1>How we pick</h1><p>A rule picks, not a person, and nobody can pay to be in the machine.</p><h2>The rule</h2><p>We take every collectible whose lowest asking price fits the budget. We rank them by number of copies, smallest first. We keep two pieces per series at most, so one brand cannot fill the shelves.</p><h2>What is left out</h2><p>Pieces without a price today, pieces without a picture, prices that are not believable, and comics, whose prices follow other habits.</p><h2>How fresh it is</h2><p>The shelves are refilled once a day. This selection dates from {date_en(d.jour)}.</p></div>''')
    s.page('/legal/', 'Legal and privacy | VeVe Guide', 'Publisher, hosting and privacy.', f'''<div class="c titre prose"><h1>Legal and privacy</h1><h2>Publisher</h2><p>A private individual publishes veveguide.com, without commercial purpose. The host knows their identity and can give it to the authorities, as the law provides.</p><h2>Host</h2><p>{HEBERGEUR}. Pages are delivered through Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, USA.</p><h2>Independence</h2><p>Not affiliated with VeVe, ECOMI or the brands shown. Their names and images identify the products and remain theirs.</p><h2>Your data</h2><p>We collect none: no account, no cookie, no advertising, no statistics. Pictures are loaded from VeVe’s servers, which see your IP address.</p></div>''', index=False)
    s.page('/404/', 'Empty slot | VeVe Guide', 'This page does not exist.', '<div class="c titre"><h1>This slot is empty</h1><p>The page does not exist, or no longer does.</p><p><a class="btn" href="/">Back to the machine</a></p></div>', index=False, fichier='404.html')
    s.finir(d.jour)
