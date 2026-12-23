"""VeVe Mightys : le club de ceux qui collectionnent les Mightys."""
import datetime as D, gzip, json, os
from commun import RACINE, Site, argent, date_en, e, entier, HEBERGEUR, pluriel
from donnees import NOM_RARETE, slug
COUL = {'jaune': ('#ffcf24', '#1d1233'), 'rouge': ('#d9261c', '#ffffff'), 'bleu': ('#1463d6', '#ffffff'), 'menthe': ('#2fc98f', '#1d1233'), 'rose': ('#ff8ec4', '#1d1233'), 'orange': ('#ff8a1e', '#1d1233'), 'violet': ('#6a3de0', '#ffffff'), 'ciel': ('#6fd0ff', '#1d1233')}
ORDRE = ['bleu', 'rouge', 'menthe', 'violet', 'orange', 'ciel', 'rose']


def gabarit(s, a, corps):
    l = lambda u, t: f'<a href="{u}"{" aria-current=page" if u == a else ""}>{t}</a>'
    return f'''<body><a class="saut" href="#contenu">Skip to content</a>
<header><div class="c"><a class="lg" href="/">Mightys Club</a><nav aria-label="Main">{l('/album/', 'My album')}{l('/series/', 'Series')}{l('/club-card/', 'Club card')}{l('/about/', 'About')}</nav></div></header>
<main id="contenu">{corps}</main>
<footer><div class="c"><p>A fan club site about the Marvel Mightys on VeVe. It is not run or endorsed by Marvel, VeVe or ECOMI. Characters, names and pictures © MARVEL and VeVe. Floor prices of {date_en(s.jour)}, not advice.</p><nav aria-label="Footer">{l('/about/', 'About')}{l('/legal/', 'Legal and privacy')}</nav></div></footer>
'''


def rendre(d):
    s = Site('mightys', 'vevemightys.com', 'Mightys Club', gabarit, theme='#ffcf24'); s.jour = d.jour
    fig = s.dossier('figures'); coul = json.load(open(os.path.join(s.src, 'couleurs.json')))
    J = json.loads(gzip.open(os.path.join(RACINE, 'mints', 'index.json.gz')).read())
    l = sorted((p for p in d.objets if 'mightys' in (p['serie'] + ' ' + p['nom']).lower() and 'jaxx' not in p['nom'].lower() and p['sorti'] and p['image']), key=lambda p: (p['date'], p['serie'], p['nom']))
    pris, series = set(), {}
    for i, p in enumerate(l, 1):
        c = p['id'][:8]; a = slug(p['nom']); a = a if a not in pris else f'{a}-{i}'; pris.add(a)
        p.update(no=i, a=a, c=c, img=fig.get(c, p['image']), k=coul.get(c, ORDRE[i % 7])); series.setdefault(p['serie'], []).append(p)
    N = len(l); ns = {n: (n.replace('Marvel Mightys - ', '').replace('Mightys Series 1', '').replace(' Mightys', '').replace(' - Adam Warlock', ': Adam Warlock').strip()) for n in series}
    ls = {n: f'/series/{slug(ns[n])}/' for n in series}; ks = {n: ORDRE[i % 7] for i, n in enumerate(series)}
    cout = lambda v: sum(p['floor'] or 0 for p in v)
    im = lambda p, alt='', x='loading="lazy"': f'<img src="{e(p["img"])}" alt="{e(alt)}" {x}>'
    total = cout(l)

    def rayon(n, h='h3'):
        v = series[n]
        return f'<section class="ray k {ks[n]}" style="--n:{len(v)}"><div class="h"><{h}><a href="{ls[n]}">{e(ns[n])}</a></{h}><span>{pluriel(len(v), "figure")}, {argent(cout(v))} for all</span></div><div class="etg">{"".join(f"""<a href="/mighty/{p["a"]}/" aria-label="{e(p["nom"])}">{im(p)}</a>""" for p in v)}</div></section>'
    # la figurine de la semaine : elle change chaque lundi, sans tirage au sort
    lundi = d.jour - D.timedelta(days=d.jour.weekday()); grands = [p for p in l if p['c'] in fig]
    sem = grands[(lundi.toordinal() // 7 * 31) % len(grands)]
    def histoire(p):
        r = f'Released on {date_en(p["date"])} in the {ns[p["serie"]]} set, {entier(p["tirage"])} made.'
        return r
    anniv = sorted(series, key=lambda n: ((series[n][0]['date'].replace(year=d.jour.year) - d.jour).days) % 365)[:3]
    def fete(n):
        q = series[n][0]['date']; an = d.jour.year + (1 if q.replace(year=d.jour.year) < d.jour else 0)
        return f'<a class="k {ks[n]}" href="{ls[n]}"><b>{date_en(q, False)}</b><span style="font-weight:700">{e(ns[n])} turns {an - q.year}</span>{im(series[n][0])}</a>'
    RG = [('Recruit', 'Your first figure', '4af8ec82'), ('Sidekick', '10 figures', '9d25ee7b'), ('Hero', '25 figures', '796348ff'), ('Champion', '50 figures', 'febf96ab'), ('Mighty', f'All {N}', '28ed3953')]
    rangs = '<ul class="gr">' + ''.join(f'<li data-r="{a}"><img src="{fig[c]}" alt="" loading="lazy"><b>{a}</b>{b}</li>' for a, b, c in RG) + '</ul>'
    s.page('/', 'VeVe Mightys Club: every Marvel Mightys figure in one album', f'The club for collectors of the Marvel Mightys on VeVe: all {N} figures in {len(series)} series, an album to fill, a club card, and what is left to find.', f'''<section class="hero"><div class="c"><h1>Small heroes. Big shelves.</h1><p>The club for everyone who collects the Mightys on VeVe. {N} figures, {len(series)} series, one album to fill.</p><div class="bs"><a class="b" href="/album/">Open my album</a><a class="b w" href="/club-card/">Make my club card</a></div></div><img src="{s.a('hero.webp')}" width="2800" height="1180" alt="A crowd of Marvel Mightys figures standing on and around the word Mightys"></section>
<section class="sem k {sem['k'] if sem['k'] != 'jaune' else 'rouge'}"><div class="c"><div style="padding:50px 0"><h2>Mighty of the week</h2><p class="t nom">{e(sem['nom'])}</p><p>{histoire(sem)}</p><div class="bs"><a class="b" href="/mighty/{sem['a']}/">Meet this one</a></div></div><div class="g">{im(sem, sem['nom'], '')}</div></div></section>
<section class="s k blanc"><div class="c"><div class="tete"><h2>The whole team, shelf by shelf</h2><p>Every series in the order it came out. One of each would cost {argent(total)} at today’s floor prices. Tap a figure to meet it.</p></div><div class="rs">{''.join(rayon(n) for n in series)}</div></div></section>
<section class="s k bleu"><div class="c"><div class="tete"><h2>Climb the ranks</h2><p>Tick the figures you have in your album. Your rank goes on your club card, ready to show off.</p></div>{rangs}<div class="bs"><a class="b w" href="/album/">Start ticking</a></div></div></section>
<section class="s"><div class="c"><div class="tete"><h2>Next birthdays</h2><p>Each series has its own release day. These three come next.</p></div><div class="ann">{''.join(fete(n) for n in anniv)}</div></div></section>''', ld=[s.website(f'Fan club for the Marvel Mightys on VeVe, with all {N} figures.')])

    cases = ''.join(f'<h2 style="margin:56px 0 20px;font-size:38px">{e(ns[n])}</h2><div class="alb">' + ''.join(f'<button type="button" class="fg {p["k"]}" aria-pressed="false" data-c="{p["c"]}" data-p="{p["floor"] or 0}"><img src="{e(p["img"])}" alt="" loading="lazy">{e(p["nom"])}<small>{argent(p["floor"]) if p["floor"] else "Nobody selling"}</small></button>' for p in v) + '</div>' for n, v in series.items())
    s.page('/album/', f'My Mightys album: tick the {N} figures you own', f'An album of all {N} Marvel Mightys on VeVe. Tap the ones you own to colour them in, see your rank and what the missing ones cost today.', f'''<div class="c" style="padding-top:36px"><h1>My album</h1><p style="margin:16px 0 26px;font-size:21px;max-width:34em">Tap a shadow when the figure is yours. The album stays in this browser; copy the link to show it, or to keep a backup.</p><p id="autre" hidden style="background:#fff;border-radius:16px;padding:16px 20px;margin-bottom:20px;font-weight:700">You are looking at a shared album. <button class="b" id="mien" type="button" style="min-height:44px;margin-left:12px">Open mine</button></p></div>
<div class="c"><div class="bar"><div class="x"><span><b id="nb">0 of {N}</b></span><span>Rank: <span id="rg">Newcomer</span></span><span id="rs"></span><button type="button" id="lien">Copy my link</button></div><i></i></div><div id="album" style="padding-bottom:90px">{cases}</div></div>''', scripts=('app.js',), ld=[s.fil(('Mightys Club', '/'), ('My album', '/album/'))])

    s.page('/series/', f'The {len(series)} Marvel Mightys series on VeVe, with what each set costs', f'All {len(series)} Mightys series on VeVe in release order: how many figures, what the full set costs today, and which ones are hardest to find.', f'''<div class="c" style="padding-top:36px;padding-bottom:80px"><h1>Every series</h1><p style="margin:16px 0 36px;font-size:21px;max-width:34em">From Thor in June 2022 to the latest arrivals.</p><div class="rs">{''.join(rayon(n, 'h2') for n in series)}</div></div>''', ld=[s.fil(('Mightys Club', '/'), ('Series', '/series/'))])
    for n, v in series.items():
        rare = min(v, key=lambda p: p['tirage'] or 9e9); cher = max(v, key=lambda p: p['floor'] or 0)
        t = f'{len(v)} figures, released {"on " + date_en(v[0]["date"])}. ' if len(v) > 1 else f'One figure, released on {date_en(v[0]["date"])}. '
        t += f'The rarest is {e(rare["nom"])}, with {entier(rare["tirage"])} made. The most expensive today is {e(cher["nom"])}, from {argent(cher["floor"])}.' if len(v) > 1 else f'{entier(rare["tirage"])} were made.'
        cartes = ''.join(f'<a class="k {p["k"]}" href="/mighty/{p["a"]}/" style="border-radius:24px;padding:22px;text-decoration:none;text-align:center;display:block"><img src="{e(p["img"])}" alt="" loading="lazy" style="height:240px;width:100%;object-fit:contain;margin-bottom:14px"><h3>{e(p["nom"])}</h3><p style="font-weight:600;margin-top:6px">{NOM_RARETE.get(p["rarete"], "")}, {entier(p["tirage"])} made<br>{"From " + argent(p["floor"]) if p["floor"] else "Nobody selling today"}</p></a>' for p in v)
        s.page(ls[n], f'{ns[n]} Mightys: the full set on VeVe, {argent(cout(v))} today', f'The {ns[n]} Mightys on VeVe: {pluriel(len(v), "figure")}, {argent(cout(v))} for the full set at floor price on {date_en(d.jour)}.', f'''<div class="c" style="padding-top:36px;padding-bottom:80px"><h1>{e(ns[n])}</h1><p style="margin:16px 0 36px;font-size:21px;max-width:36em">{t} The full set costs {argent(cout(v))} at floor price.</p><div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:18px">{cartes}</div></div>''', ld=[s.fil(('Mightys Club', '/'), ('Series', '/series/'), (ns[n], ls[n]))])
    for i, p in enumerate(l):
        y = J.get(p['id']); av, ap = l[i - 1], l[(i + 1) % N]; f = [('Rarity', NOM_RARETE.get(p['rarete'], '')), ('Made', entier(p['tirage'])), ('Cheapest today', argent(p['floor']) if p['floor'] else 'None for sale'), ('Highest floor ever', argent(p['ath']))]
        x = ''
        if y and y[4] > y[5]:
            so = y[4] - y[5]; x = f'Of the {so:,} that reached collectors, {round(100 * y[6] / so)}% had never changed hands by July 2026.' + (f' Number {y[9]} is the great traveller: {y[8]} owners.' if y[8] > 2 else '')
        s.page(f'/mighty/{p["a"]}/', f'{p["nom"]} Mightys on VeVe: price, edition size and history' if p['a'] == slug(p['nom']) else f'{p["nom"]} Mightys ({ns[p["serie"]]}) on VeVe: price and edition size', f'{p["nom"]}, number {p["no"]} of the {N} Marvel Mightys on VeVe: {entier(p["tirage"])} made, {"from " + argent(p["floor"]) + " today" if p["floor"] else "none for sale today"}, {ns[p["serie"]]} series.', f'''<section class="un k {p['k']}"><div class="c"><div class="im"><span class="no" aria-hidden="true">{p['no']}</span>{im(p, p['nom'] + ', Mightys figure', '')}</div><div><h1>{e(p['nom'])}</h1><p style="font-size:21px;margin-top:16px">Mighty number {p['no']} of {N}. {histoire(p)} {x}</p><dl class="fx">{''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in f)}</dl><div class="bs"><button type="button" class="b" id="jai" data-c="{p['c']}" aria-pressed="false">I have this one</button><a class="b w" href="{e(p['lien'])}" rel="noopener">See it on VeVe</a></div></div></div></section>
<section class="s k blanc"><div class="c"><h2 style="margin-bottom:30px">Same series</h2><div class="rs">{rayon(p['serie'])}</div><p class="pn" style="margin-top:26px"><a href="/mighty/{av['a']}/">Previous: {e(av['nom'])}</a><a href="/mighty/{ap['a']}/">Next: {e(ap['nom'])}</a></p></div></section>''', scripts=('app.js',), image=f'https://vevemightys.com{p["img"]}' if p['img'].startswith('/') else p['img'], ld=[s.fil(('Mightys Club', '/'), (ns[p['serie']], ls[p['serie']]), (p['nom'], f'/mighty/{p["a"]}/'))])
    opts = ''.join(f'<option value="{p["c"]}" data-i="{e(p["img"])}" data-k="{p["k"]}"{" selected" if p["c"] == "ad1dc02e" else ""}>{e(p["nom"])}</option>' for p in sorted(grands, key=lambda p: p['nom']))
    s.page('/club-card/', 'Mightys Club card: make yours and download it', 'Make your own Mightys Club card: your name, your favourite Marvel Mightys figure, your rank and how many you have. Free, made in your browser.', f'''<section class="s k violet" style="padding-top:40px"><div class="c car"><div><h1>Your club card</h1><p style="font-size:21px;margin-top:16px;max-width:28em">Pick your favourite. The rank comes from your album. Nothing leaves your browser.</p><form><label>Name on the card<input type="text" id="nom" maxlength="22" autocomplete="off"></label><label>Favourite Mighty<select id="fav">{opts}</select></label><div class="bs" style="margin-top:6px"><button class="b w" id="png" type="button">Download my card</button></div></form></div><canvas id="carte" width="1200" height="756" role="img" aria-label="Preview of your club card" data-t="{N}" data-c='{json.dumps(COUL)}'></canvas></div></section>
<section class="s"><div class="c"><div class="tete"><h2>The five ranks</h2><p>Your current rank has the dark frame. <a href="/album/">Tick more figures</a> to move up.</p></div>{rangs}</div></section>''', scripts=('app.js',), ld=[s.fil(('Mightys Club', '/'), ('Club card', '/club-card/'))])
    s.page('/about/', 'About the Mightys Club and the Marvel Mightys on VeVe', 'What the Marvel Mightys are, which figures the club counts, where the prices come from and how your album is kept.', f'''<div class="c" style="padding-top:36px;padding-bottom:90px"><div class="pr"><h1>About the club</h1>
<h2>What is a Mighty?</h2><p>A small, big-headed 3D figure of a Marvel character, sold as a numbered digital collectible in the VeVe app. The first six, all from Thor’s world, came out on 29 June 2022.</p>
<h2>What the club counts</h2><p>Every released figure with Mightys in its name or in the name of its series: {N} today. The count updates by itself when VeVe releases more.</p>
<h2>Where the numbers come from</h2><p>Edition sizes and floor prices come from VeVe’s public catalogue, read once a day. A floor is the lowest asking price, not a value. Ownership history comes from the public blockchain records, from December 2021 to 16 July 2026.</p>
<h2>Your album</h2><p>It is saved in your browser only. If you clear your browsing data, it goes too, so keep a copy of your link.</p>
<h2>Joining</h2><p>There is nothing to pay and nothing to sign up for. Fill the album, make the card, show it to other collectors.</p></div></div>''')
    s.page('/legal/', 'Legal and privacy | Mightys Club', 'Who publishes the Mightys Club site, who hosts it, and what it does with your data.', f'''<div class="c" style="padding-top:36px;padding-bottom:90px"><div class="pr"><h1>Legal and privacy</h1><h2>Publisher</h2><p>vevemightys.com is published on a non-professional basis by a private individual, whose identity has been given to the hosting provider as the law allows.</p><h2>Hosting</h2><p>{HEBERGEUR}. Delivered through Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, USA.</p><h2>Independence</h2><p>This is a fan site. It is not run, endorsed or sponsored by Marvel, VeVe or ECOMI. Characters, names and pictures belong to their owners.</p><h2>Your data</h2><p>No account, no cookie, no visitor tracking of ours. Your album and your card stay in your browser.</p></div></div>''')
    s.page('/404/', 'Page not found | Mightys Club', 'This page does not exist on the Mightys Club site.', f'''<section class="un k rouge"><div class="c"><div class="im"><img src="{fig['6423ffc0']}" alt="Cosmo"></div><div><h1>Cosmo looked everywhere</h1><p style="font-size:21px;margin-top:16px">There is nothing at this address.</p><div class="bs"><a class="b w" href="/">Back to the club</a></div></div></div></section>''', index=False, fichier='404.html')
    s.finir(d.jour)
