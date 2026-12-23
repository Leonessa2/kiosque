from collections import defaultdict
from commun import *
from donnees import RARETES, NOM_RARETE, slug

NOM = 'VeVe Tracker'


def gabarit(s, adresse, corps):
    def l(u, t):
        return f'<a href="{u}"{" aria-current=page" if u == adresse else ""}>{t}</a>'
    return f'''<body data-v="{s.version}">
<a class="saut" href="#contenu">Skip to content</a>
<header><div class="cadre"><a class="marque" href="/">VeVe<b>Tracker</b></a><nav aria-label="Main">{l('/', 'My collection')}{l('/sets/', 'Cost of a set')}{l('/how-it-works/', 'How it works')}</nav></div></header>
<main id="contenu">{corps}</main>
<footer><div class="cadre"><p>VeVe Tracker is a free tool made by a collector. It is not run by, or connected to, VeVe or ECOMI. Names and pictures belong to their owners. Prices of {date_en(s.jour)}. A floor price is the lowest asking price, not a promise of a sale, and nothing here is financial advice.</p><nav aria-label="Footer">{l('/how-it-works/', 'How it works')}{l('/legal/', 'Legal and privacy')}</nav></div></footer>
'''


def rendre(d):
    s = Site('tracker', 'vevetracker.com', NOM, gabarit, theme='#cdd3ff')
    s.jour, s.version = d.jour, d.collecte.strftime('%Y%m%d%H')
    cle = {}
    for p in d.pieces:
        k = p['id'].replace('-', '')[:10]
        assert k not in cle, 'deux pieces pour une meme cle'
        cle[k] = p
        p['cle'] = k
    # l'index de recherche et les fiches, decoupees en 256 petits fichiers
    groupes, lots = defaultdict(list), defaultdict(dict)
    for p in d.pieces:
        if p['sorti']:
            groupes[(p['nom'], p['licence'])].append([p['cle'], RARETES.index(p['rarete']), p['floor']])
        lots[p['cle'][:2]][p['cle']] = [p['nom'], RARETES.index(p['rarete']), p['floor'], p['image'], p['licence'], p['tirage'], p['lien']]
    s.json('/d/index.json', [[n, l, sorted(v, key=lambda x: x[1])] for (n, l), v in sorted(groupes.items())])
    for k in range(256):
        s.json(f'/d/{k:02x}.json', lots.get(f'{k:02x}', {}))

    # les series completes
    series = defaultdict(list)
    for p in d.objets:
        if p['sorti']:
            series[(p['licence'], p['serie'])].append(p)
    sets, pris = [], set()
    for (lic, nom), v in series.items():
        avec = [p for p in v if p['floor']]
        if len(v) < 4 or len(avec) < 0.75 * len(v) or len(v) > 60:
            continue
        a = slug(nom)
        a = a if a not in pris else slug(lic + ' ' + nom)
        if a in pris:
            continue
        pris.add(a)
        sets.append(dict(nom=nom, lic=lic, p=sorted(v, key=lambda p: (-(p['floor'] or 0), p['nom'])), cout=sum(p['floor'] for p in avec), manque=len(v) - len(avec), a=a, date=min(p['date'] for p in v)))
    sets.sort(key=lambda x: x['nom'].lower())

    def ligne(x):
        return f'<li><a href="/sets/{x["a"]}/">{e(x["nom"])}<small>{e(x["lic"])}, {len(x["p"])} pieces</small></a><span class="etq">{argent(x["cout"])}</span></li>'
    ex = [p for p in sorted(d.objets, key=lambda p: -(p['tirage'] or 0)) if p['floor'] and p['floor'] >= 5 and p['sorti']][:3]
    populaires = sorted((x for x in sets if x['manque'] == 0), key=lambda x: -sum(p['tirage'] or 0 for p in x['p']))[:12]
    n_prix = sum(1 for p in d.pieces if p['floor'] and p['sorti'])
    desc = f'Add your VeVe collectibles and comics and see what they are worth at today’s floor price. {n_prix:,} priced pieces, no account, kept on your device.'
    s.page('/', 'VeVe Tracker: what is your VeVe collection worth?', desc, f'''
<div class="cadre haut"><div><h1>What is your VeVe collection worth?</h1></div>
<div class="total"><span class="etq" aria-live="polite"><span id="somme">$0</span><small id="sous">at floor price</small></span></div></div>
<div class="cadre">
<div class="cherche"><label for="q">Add a collectible or a comic</label><input id="q" type="search" autocomplete="off" spellcheck="false" placeholder="Name, character or brand"><ul class="liste" id="res" hidden></ul></div>
<div style="height:1.2rem"></div>
<div class="bilan" id="bilan" hidden></div>
<ul class="pieces" id="pieces" hidden></ul>
<div class="vide-msg" id="vide"><p>Your list is empty. Type a name above, pick the rarity you own, and the total follows. {n_prix:,} pieces have a price today.</p><button class="btn plein" id="exemple" type="button" data-k="{','.join(p['cle'] for p in ex)}">Try it with three pieces</button></div>
<div class="actions" id="outils" hidden style="margin-top:1.2rem"><button class="btn" id="lien" type="button">Copy a link to this collection</button><button class="btn" id="csv" type="button">Download as a spreadsheet</button><button class="btn" id="tout" type="button">Empty the list</button></div>
<section><h2>What a full set costs</h2><p>The price of every piece in a series, added up at today’s floor. These are the ones with the most copies in circulation.</p><ul class="sets">{''.join(map(ligne, populaires))}</ul><p style="margin-top:1.4rem"><a class="btn" href="/sets/">See all {len(sets)} sets</a></p></section>
<section class="prose"><h2>Where your list is kept</h2><p>In this browser, on this device, and nowhere else. There is no account and nothing is sent to us. To move to another phone or computer, copy the link to your collection and open it there.</p></section>
</div><div class="dit" role="status"></div>''', scripts=['app.js'], ld=[s.website(desc), {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': NOM, 'url': 'https://vevetracker.com/', 'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Any', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}}])

    par_lic = defaultdict(list)
    for x in sets:
        par_lic[x['lic']].append(x)
    blocs = ''.join(f'<section id="{slug(l)}"><h2>{e(l)}</h2><ul class="sets">{"".join(map(ligne, v))}</ul></section>' for l, v in sorted(par_lic.items(), key=lambda t: (-len(t[1]), t[0])))
    s.page('/sets/', f'What a full VeVe set costs: {len(sets)} series added up', f'The cost of completing {len(sets)} VeVe collectible series at the floor price of {date_en(d.jour)}, from Marvel to tokidoki.', f'<div class="cadre tete"><h1>What does a full set cost?</h1><p>{len(sets)} collectible series, each one added up at the floor price of {date_en(d.jour)}. When a piece has no floor price, the page of the set says so.</p></div><div class="cadre">{blocs}</div>', ld=[s.fil(('My collection', '/'), ('Cost of a set', '/sets/'))])
    for x in sets:
        rangs = ''.join(f'<tr><td>' + (f'<img class="vign" src="{e(p["image"])}" alt="{e(p["nom"])}" loading="lazy" width="66" height="83">' if p['image'] else '<span class="vign"></span>') + f'</td><td><a href="{e(p["lien"])}" rel="noopener"><b>{e(p["nom"])}</b></a><br>{NOM_RARETE[p["rarete"]]}, {entier(p["tirage"])} made</td><td class="n">{argent(p["ath"])}</td><td class="n"><span class="etq{"" if p["floor"] else " rien"}" style="font-size:1.5rem">{argent(p["floor"]) if p["floor"] else "no floor"}</span></td></tr>' for p in x['p'])
        cher, bas = x['p'][0], [p for p in x['p'] if p['floor']][-1]
        phrase = f'{len(x["p"])} pieces, released from {date_en(x["date"])}. The most expensive is {e(cher["nom"])} at {argent(cher["floor"])}; the least expensive is {e(bas["nom"])} at {argent(bas["floor"])}.' + (f' {pluriel(x["manque"], "piece")} without a floor price today, left out of the total.' if x['manque'] else '')
        s.page(f'/sets/{x["a"]}/', f'{x["nom"]}: cost of the full VeVe set', f'Completing the {x["nom"]} series on VeVe costs {argent(x["cout"])} at floor price on {date_en(d.jour)}: {len(x["p"])} pieces, prices and edition sizes.', f'''<div class="cadre fil"><a href="/sets/">All sets</a></div><div class="cadre tete"><h1>{e(x['nom'])}</h1><div class="duo"><span class="etq">{argent(x['cout'])}</span><div><p>{phrase}</p><a class="btn plein" href="/#add={','.join(p['cle'] + '.1' for p in x['p'])}">Add the whole set to my collection</a></div></div>
<div class="table"><table><thead><tr><th scope="col"><span class="saut">Picture</span></th><th scope="col">Piece</th><th scope="col" class="n">Record high</th><th scope="col" class="n">Floor</th></tr></thead><tbody>{rangs}</tbody></table></div></div>''', ld=[s.fil(('My collection', '/'), ('Cost of a set', '/sets/'), (x['nom'], f'/sets/{x["a"]}/'))])

    s.page('/how-it-works/', 'How VeVe Tracker works out a value', 'Where the floor prices come from, what a floor price means, what the total leaves out, and where your list is stored.', f'''<div class="cadre tete prose"><h1>How it works</h1>
<h2>The price used is the floor</h2><p>The floor is the lowest asking price for a piece on the VeVe market. Your total is the floor of each piece, times the number of copies you own. It is refreshed once a day; the prices you see now were collected on {date_en(d.jour)}.</p>
<h2>What the total does not tell you</h2><p>A floor is what a seller asks, not what a buyer pays. Selling also costs something: VeVe keeps 2.5% of a market sale and most licensors take a share on top, deducted from what the seller receives. A low edition number can be worth more than the floor; the tracker does not guess how much.</p>
<h2>Pieces without a price</h2><p>Some pieces have no usable floor today: nobody is selling, or the only asking price is not believable. They stay in your list and are left out of the total. We never fill the gap with a guess.</p>
<h2>Your list stays with you</h2><p>It is saved by your own browser on this device. Clearing your browsing data erases it, so keep a copy: “Copy a link to this collection” puts the whole list inside a web address, and “Download as a spreadsheet” gives you a file.</p>
<h2>Prices and gems</h2><p>VeVe prices are in gems. One gem is one US dollar, so the amounts here are shown in dollars.</p></div>''')
    s.page('/legal/', 'Legal and privacy | VeVe Tracker', 'Who publishes VeVe Tracker, who hosts it, and what it does with your data (nothing).', f'''<div class="cadre tete prose"><h1>Legal and privacy</h1><h2>Publisher</h2><p>vevetracker.com is published on a non-professional basis by a private individual, whose identity has been given to the hosting provider as the law allows.</p><h2>Hosting</h2><p>{HEBERGEUR}. Delivered through Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, USA.</p><h2>Independence</h2><p>This site is not run, endorsed or sponsored by VeVe or ECOMI. Brand, character and product names belong to their owners and are used only to identify the pieces.</p><h2>Your data</h2><p>No account, no cookies, no advertising, no statistics script. Your collection is stored by your browser on your device. Pictures are loaded from VeVe’s own servers, which see your IP address, as any website you visit does.</p></div>''', index=False)
    s.page('/404/', 'Page not found | VeVe Tracker', 'This page does not exist.', '<div class="cadre tete"><h1>There is nothing at this address</h1><p>The set may have been renamed. Your collection has not moved.</p><p><a class="btn plein" href="/">Back to my collection</a> <a class="btn" href="/sets/">All sets</a></p></div>', index=False, fichier='404.html')
    s.finir(d.jour)
