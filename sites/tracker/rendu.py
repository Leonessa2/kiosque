"""VeVe Tracker : l'histoire de chaque mint. Anglais a la racine, francais sous /fr/."""
import gzip, json, os, re, shutil, sys
from collections import Counter
from commun import RACINE, Site, date_en, date_fr, e, argent, HEBERGEUR
from donnees import NOM_RARETE, RARETES, slug
import modele as M, sens as SENS
T = M.T
CF = 'https://d11unjture0ske.cloudfront.net/'
FR_RAR = {'COMMON': 'Commune', 'UNCOMMON': 'Peu commune', 'RARE': 'Rare', 'ULTRA_RARE': 'Ultra rare', 'SECRET_RARE': 'Secrète', 'ARTIST_PROOF': 'Épreuve d’artiste'}
NB = '\u00a0'
def nb(n, l): return f'{n:,}' if l == 'en' else f'{n:,}'.replace(',', NB)
def pc(a, b, l): v = 100 * a / b if b else 0; t = f'{v:.0f}' if v >= 10 or v == 0 else f'{v:.1f}'; return t + '%' if l == 'en' else t.replace('.', ',') + NB + '%'
P = {'en': dict(home='/', mint='/mint/', file='/file/delorean-1985/', items='/items/', numbers='/number-meanings/', method='/method/', legal='/legal/'),
     'fr': dict(home='/fr/', mint='/fr/mint/', file='/fr/dossier/delorean-1985/', items='/fr/objets/', numbers='/fr/sens-des-numeros/', method='/fr/methode/', legal='/fr/mentions-legales/')}
def L(en, fr): return {'en': en, 'fr': fr}
NAV = [('numbers', L('Number meanings', 'Sens des numéros')), ('mint', L('Look up a mint', 'Chercher un mint')), ('file', L('A finished file', 'Un dossier fini')), ('items', L('Items', 'Objets'))]


def haut(l, autre):
    sw = (f'<b aria-current="true">EN</b><a href="{autre}" hreflang="fr" lang="fr" aria-label="Version française">FR</a>' if l == 'en' else f'<a href="{autre}" hreflang="en" lang="en" aria-label="English version">EN</a><b aria-current="true">FR</b>')
    return f'''<a class="saut" href="#contenu">{'Skip to content' if l == 'en' else 'Aller au contenu'}</a><header class="top"><div class="w"><a class="logo" href="{P[l]['home']}"><span>#</span>VeVe Tracker</a><nav aria-label="{'Main' if l == 'en' else 'Principal'}">{''.join(f'<a href="{P[l][k]}">{n[l]}</a>' for k, n in NAV)}</nav><div class="lang">{sw}</div></div></header>'''


def pied(l):
    lien = [('mint', L('Look up a mint', 'Chercher un mint')), ('items', L('Items', 'Objets')), ('numbers', L('Number meanings', 'Sens des numéros')), ('method', L('How we know', 'Notre méthode')), ('legal', L('Legal and privacy', 'Mentions légales'))]
    return f'''<footer><div class="w"><a class="logo" href="{P[l]['home']}"><span>#</span>VeVe Tracker</a><div><p style="max-width:52em">{T['foot'][l]}</p><p class="bas">{''.join(f'<a href="{P[l][k]}">{n[l]}</a>' for k, n in lien)}</p></div></div></footer>'''


def gabarit(s, adresse, corps):
    return '<body>\n<div class="vt">' + corps + '</div>\n'


def rendre(d):
    s = Site('tracker', 'vevetracker.com', 'VeVe Tracker', gabarit, theme='#160a0e')
    J = json.loads(gzip.open(os.path.join(RACINE, 'mints', 'index.json.gz')).read())
    with open(os.path.join(RACINE, 'mints', 'mints.bin'), 'rb') as f:
        BIN = f.read()
    os.makedirs(os.path.join(s.out, 'd'), exist_ok=True)
    shutil.copy(os.path.join(RACINE, 'mints', 'mints.bin'), os.path.join(s.out, 'd', 'mints-20260716.bin'))

    def table(uid):
        x = J[uid]; b = gzip.decompress(BIN[x[1]:x[1] + x[2]]); n = x[3]
        return b[:n], b[n:2 * n], b[2 * n:]

    # --- ce que le numero veut dire, objet par objet
    def annees(p):
        nom = f'{p["nom"]} {p["serie"]} {p["marque"]}'.lower(); r = []
        for i, (m, an, en, fr) in enumerate(SENS.ANNEES):
            if re.search(m, nom): r.append(i)
        return r[:4]
    connus = lambda p: p['id'] in J and J[p['id']][4] > 0
    objets = [p for p in d.objets if connus(p)]; bd = [p for p in d.bd if connus(p)]
    marques = sorted({p['marque'] for p in objets + bd}); im = {m: i for i, m in enumerate(marques)}

    def ligne(p):
        x = J[p['id']]
        return [p['id'][:8], p['nom'], RARETES.index(p['rarete']) if p['rarete'] in RARETES else -1, x[3], x[1], x[2], x[5], x[6], x[7], x[8], x[9], x[10], p['image'][len(CF):] if (p['image'] or '').startswith(CF) else '', p['floor'], p['date'].isoformat(), im[p['marque']], annees(p)]
    objets.sort(key=lambda p: -(p['ath'] or 0)); bd.sort(key=lambda p: -(p['ath'] or 0))
    assert len({p['id'][:8] for p in objets + bd}) == len(objets) + len(bd), 'identifiants courts en double'
    s.json('/d/objects.json', {'m': marques, 'o': [ligne(p) for p in objets]})
    s.json('/d/comics.json', [ligne(p) for p in bd])
    for l in ('en', 'fr'):
        k = 0 if l == 'en' else 1
        s.json(f'/d/words-{l}.json', {'g': {str(n): v[k] for n, v in SENS.GENERAUX.items()}, 'a': [[a[1], a[2 + k]] for a in SENS.ANNEES]})

    # --- accueil et dossier, depuis la maquette
    DELO = next(p for p in objets if p['id'].startswith('c898af60')); rd = ligne(DELO)
    def trous(h, l):
        rep = {'{{shown}}': '1985', '{{n}}': '1985', '{{r1}}': M.ANS[l][2], '{{r2}}': M.MEAN[l]['1985'], '{{fs}}': '30.36cqw', '{{px}}': '93.8%', '{{py}}': '15%'}
        h = re.sub(r'(<(?:span|b|i)(?: style="[^"]*")?)>\{\{shown\}\}', r'\1 data-n>1985', h)
        h = h.replace('<b>{{r1}}</b>{{r2}}', '<b data-r1>{{r1}}</b><span data-r2>{{r2}}</span>').replace('class="num" style="font-size:{{fs}}"', 'class="num" data-num style="font-size:30.36cqw"')
        h = h.replace('style="left:{{px}};top:{{py}}"', 'data-pin style="left:93.8%;top:15%"')
        h = re.sub(r' onInput="\{\{set\}\}"', ' data-in', h); h = re.sub(r' onClick="\{\{p(\d+)\}\}"', r' data-go="\1"', h)
        h = h.replace(' style="opacity:{{fo}}"', '').replace('<canvas ref="{{cv}}"', f'<canvas data-feu="{s.a("feux.webp")}"')
        for a, b in rep.items(): h = h.replace(a, b)
        assert '{{' not in h, h[h.index('{{') - 80:h.index('{{') + 40]
        h = re.sub(r'<header class="top">.*?</header>', '@@HAUT@@', h, flags=re.S); h = re.sub(r'<footer>.*?</footer>', '@@PIED@@', h, flags=re.S)
        h = re.sub(r'src="img/([\w-]+\.webp)"', lambda m: f'src="{s.a(m.group(1))}"', h)
        vus = [0]
        def paresse(m):
            vus[0] += 1
            return m.group(0) if vus[0] <= 2 else m.group(0).replace('<img', '<img loading="lazy"')
        return re.sub(r'<img[^>]*>', paresse, h).replace('<main>', '').replace('<section class="', '<main id="contenu"><section class="', 1).replace('"Main.dc.html"', f'"{P[l]["home"]}"').replace('"Accueil.dc.html"', f'"{P[l]["home"]}"').replace('"File.dc.html"', f'"{P[l]["file"]}"').replace('"Dossier.dc.html"', f'"{P[l]["file"]}"')
    script_delo = json.dumps(rd[:12], ensure_ascii=False)
    total = sum(J[p['id']][4] for p in objets + bd); seuls = sum(J[p['id']][6] for p in objets + bd)
    DESC = L(f'Look up any VeVe mint: how many hands it went through, when it last moved, and what its number refers to. {total/1e6:.1f} million mints on record.', f'Cherche n’importe quel mint VeVe : par combien de mains il est passé, quand il a bougé, et à quoi son numéro fait référence. {str(round(total/1e6, 1)).replace(".", ",")} millions de mints suivis.')
    for l in ('en', 'fr'):
        o = 'fr' if l == 'en' else 'en'; g = P[l]; alt = lambda k: {'en': P['en'][k], 'fr': P['fr'][k], 'x-default': P['en'][k]}
        kw = lambda k: dict(lang=l, autres=alt(k))
        fmt = lambda x: x.replace('@@HAUT@@', haut(l, HA)).replace('@@PIED@@', pied(l))
        HA = P[o]['home']
        h = trous(M.home(l), l).replace('href="#service" class="btn"', '')
        h = h.replace(f'<a class="btn" href="#service">', f'<a class="btn" href="{g["mint"]}">').replace('<a class="po" href="#service"', f'<a class="po" href="{g["mint"]}"')
        h = h.replace('data-in>', f'data-in data-l="{l}" data-o=\'{e(script_delo)}\' data-w=\'{e(json.dumps([M.MEAN[l], M.ANS[l]], ensure_ascii=False))}\'>', 1)
        s.page(g['home'], L('VeVe Tracker: who held your mint, and what its number means', 'VeVe Tracker : qui a eu ton mint, et ce que dit son numéro')[l], DESC[l], fmt(h), scripts=('app.js',), ld=[s.website(DESC[l])], **kw('home'))
        HA = P[o]['file']
        h = trous(M.fichier(l), l).replace(f'<a class="btn k" style="margin-top:24px" href="{g["home"]}">', f'<a class="btn k" style="margin-top:24px" href="{g["mint"]}">')
        s.page(g['file'], L('DeLorean no. 1985: a finished provenance file | VeVe Tracker', 'DeLorean n° 1985 : un dossier de provenance fini | VeVe Tracker')[l], L('The full history of mint 1985 of VeVe’s 1:1 DeLorean: its holders, the set it belongs to, what 1985 refers to, and what could not be found.', 'L’histoire complète du mint 1985 de la DeLorean 1:1 de VeVe : ses détenteurs, son ensemble, le sens de 1985, et ce qu’on n’a pas trouvé.')[l], fmt(h), scripts=('app.js',), ld=[s.fil(('VeVe Tracker', g['home']), ('DeLorean 1985', g['file']))], type_='article', **kw('file'))

        # --- recherche d'un mint
        HA = P[o]['mint']; x = L
        champ = f'''@@HAUT@@<main id="contenu"><section class="mt"><div class="w"><div><h1>{x('Look up a mint', 'Cherche un mint')[l]}</h1><p style="margin-top:18px">{x(f'{nb(len(objets), l)} collectibles and {nb(len(bd), l)} comics, every number on record. Free, nothing to sign up for.', f'{nb(len(objets), l)} objets et {nb(len(bd), l)} comics, tous les numéros suivis. Gratuit, sans inscription.')[l]}</p>
<form id="f" data-l="{l}" data-v="{d.jour.isoformat()}"><div><label for="q">{x('Collectible or comic', 'Objet ou comic')[l]}</label><input id="q" type="search" autocomplete="off" role="combobox" aria-expanded="false" aria-controls="ls" placeholder="{x('Type a name', 'Tape un nom')[l]}"></div><div><label for="m">{x('Mint', 'Mint')[l]}</label><input class="nm" id="m" type="text" inputmode="numeric" maxlength="6" autocomplete="off" value="88"></div><div class="lst"><ul id="ls" hidden></ul></div></form><p id="no" style="margin-top:18px;font-weight:700" aria-live="polite">{x('Loading the list…', 'Chargement de la liste…')[l]}</p></div>
<div class="sc" aria-hidden="true"><div class="num" id="nu"></div><img class="ob" id="ob" alt="" hidden></div></div></section>
<div class="facts"><div class="w"><dl id="fa"></dl></div></div><section class="sec"><div class="w"><div class="res"><div><h2>{x('What the number says', 'Ce que dit le numéro')[l]}</h2><ul id="se"></ul></div><div><h2>{x('How it compares', 'Face aux autres')[l]}</h2><ul id="co"></ul></div></div><noscript><p>{x('This page needs JavaScript to read the records.', 'Cette page a besoin de JavaScript pour lire les relevés.')[l]}</p></noscript></div></section>
<section class="pale"><div class="w sec"><div class="two"><div><h2 style="font-size:clamp(44px,5vw,76px)">{x('What this look-up knows', 'Ce que sait cette recherche')[l]}</h2></div><div><p class="lead">{x('How many holders each mint has had since December 2021, the month it last changed hands, and how often it was put up for sale. The records stop on 16 July 2026.', 'Combien de détenteurs chaque mint a eus depuis décembre 2021, le mois où il a changé de mains, et combien de fois il a été mis en vente. Les relevés s’arrêtent au 16 juillet 2026.')[l]}</p><p class="lead" style="margin-top:16px">{x('It does not show who the holders are. Dates, wallets and the story belong in a file.', 'Elle ne dit pas qui sont les détenteurs. Les dates, les portefeuilles et l’histoire, c’est le travail d’un dossier.')[l]} <a href="{g['file']}" style="color:#9c3400;font-weight:700">{x('See a finished one', 'En voir un fini')[l]}</a></p></div></div></div></section></main>@@PIED@@'''
        s.page(g['mint'], x('Look up any VeVe mint number | VeVe Tracker', 'Chercher un numéro de mint VeVe | VeVe Tracker')[l], x('Pick a VeVe collectible or comic, type a mint number, and see how many holders it has had, when it last moved, and what the number refers to.', 'Choisis un objet ou un comic VeVe, tape un numéro de mint, et vois combien de détenteurs il a eus, quand il a bougé, et ce que son numéro évoque.')[l], fmt(champ), scripts=('app.js',), ld=[s.fil(('VeVe Tracker', g['home']), (x('Look up a mint', 'Chercher un mint')[l], g['mint']))], **kw('mint'))

        # --- sens des numeros
        HA = P[o]['numbers']; k = 0 if l == 'en' else 1
        gen = ''.join(f'<li><b>{str(n).zfill(3) if n == 7 else n}</b>{e(v[k])}</li>' for n, v in sorted(SENS.GENERAUX.items()))
        an = ''.join(f'<li><b>{a}</b>{e(t)}</li>' for a, t in sorted({(a[1], a[2 + k]) for a in SENS.ANNEES}))
        s.page(g['numbers'], x('What VeVe mint numbers mean: years, codes and round numbers', 'Sens des numéros de mint VeVe : années, codes et chiffres ronds')[l], x('The numbers collectors look for on VeVe, and why: first appearances, film years, secret codes, round and repeated numbers.', 'Les numéros que les collectionneurs cherchent sur VeVe, et pourquoi : premières apparitions, années de films, codes, chiffres ronds et répétés.')[l], fmt(f'''@@HAUT@@<main id="contenu"><div class="w ht"><h1>{x('What a number can mean', 'Ce qu’un numéro peut dire')[l]}</h1><p class="lead">{x('Every VeVe item is numbered. Most numbers are just numbers. These are not.', 'Chaque objet VeVe est numéroté. La plupart des numéros ne disent rien. Pas ceux-ci.')[l]}</p></div>
<section class="w" style="padding-bottom:80px"><h2 style="margin:20px 0 30px">{x('Codes and nods', 'Codes et clins d’œil')[l]}</h2><ul class="bl">{gen}</ul><h2 style="margin:80px 0 30px">{x('Years that belong to a character', 'Les années d’un personnage')[l]}</h2><ul class="bl">{an}</ul>
<div class="pr"><h2>{x('Patterns', 'Les motifs')[l]}</h2><p>{x('Number 1, the last number of the run, repeated digits such as 777 or 2222, runs such as 1234, and numbers that read the same both ways such as 1551. The look-up spots all of them, and also the drop day of the item written as a number: 408 for 8 April.', 'Le numéro 1, le dernier du tirage, les chiffres répétés comme 777 ou 2222, les suites comme 1234, et les nombres qui se lisent dans les deux sens comme 1551. La recherche les repère tous, ainsi que le jour du drop écrit en chiffres : 804 pour le 8 avril.')[l]}</p><p style="margin-top:26px"><a class="btn" href="{g['mint']}">{x('Try your own number', 'Essaie ton numéro')[l]}</a></p></div></section></main>@@PIED@@'''), ld=[s.fil(('VeVe Tracker', g['home']), (x('Number meanings', 'Sens des numéros')[l], g['numbers']))], **kw('numbers'))

        # --- methode, mentions
        HA = P[o]['method']
        s.page(g['method'], x('How VeVe Tracker knows who held a mint', 'Comment VeVe Tracker sait qui a eu un mint')[l], x('Where the records come from, how a listing is told apart from a sale, and what nobody can know.', 'D’où viennent les relevés, comment distinguer une annonce d’une vente, et ce que personne ne peut savoir.')[l], fmt(f'''@@HAUT@@<main id="contenu"><div class="w ht"><h1>{x('How we know', 'Notre méthode')[l]}</h1></div><div class="w pr" style="margin-left:auto;margin-right:auto;max-width:1360px;padding-bottom:90px"><div class="pr">
<h2>{x('Three blockchains, one record', 'Trois blockchains, un seul relevé')[l]}</h2><p>{x('VeVe has kept its mints on GoChain, then Immutable X from December 2021, then Collect Chain since January 2026. GoChain never showed which collector held which mint. The last two do, by wallet address. We saved both, transfer by transfer.', 'VeVe a gardé ses mints sur GoChain, puis Immutable X à partir de décembre 2021, puis Collect Chain depuis janvier 2026. GoChain n’a jamais montré quel collectionneur avait quel mint. Les deux autres le montrent, par adresse de portefeuille. Nous avons gardé les deux, transfert par transfert.')[l]}</p>
<h2>{x('What counts as a holder', 'Ce qui compte comme détenteur')[l]}</h2><p>{x('A holder is a collector’s wallet. The wallets VeVe uses to issue, deliver, sell and retire mints are left out. When a mint is put up for sale it moves to a market wallet, then to the buyer, or back to its owner. Only the first case is a new holder.', 'Un détenteur est le portefeuille d’un collectionneur. Ceux que VeVe utilise pour émettre, livrer, vendre et retirer des mints ne comptent pas. Un mint mis en vente part sur un portefeuille de marché, puis chez l’acheteur, ou revient chez son propriétaire. Seul le premier cas fait un nouveau détenteur.')[l]}</p>
<h2>{x('What nobody can tell you', 'Ce que personne ne peut te dire')[l]}</h2><p>{x('Who held a mint before December 2021. The price of a transfer: the chain does not store it. Whether two wallets belong to the same person. We say so whenever it matters.', 'Qui avait un mint avant décembre 2021. Le prix d’un transfert : la chaîne ne l’enregistre pas. Si deux portefeuilles sont à la même personne. Nous le disons chaque fois que ça compte.')[l]}</p>
<h2>{x('How fresh it is', 'La date des relevés')[l]}</h2><p>{x(f'Holders and listings: from 15 December 2021 to 16 July 2026. Floor prices: {date_en(d.jour)}, refreshed every day.', f'Détenteurs et mises en vente : du 15 décembre 2021 au 16 juillet 2026. Prix les plus bas : {date_fr(d.jour)}, mis à jour chaque jour.')[l]}</p></div></div></main>@@PIED@@'''), **kw('method'))
        HA = P[o]['legal']
        s.page(g['legal'], x('Legal and privacy | VeVe Tracker', 'Mentions légales et vie privée | VeVe Tracker')[l], x('Who publishes VeVe Tracker, who hosts it, and what it does with your data.', 'Qui publie VeVe Tracker, qui l’héberge, et ce qu’il fait de tes données.')[l], fmt(f'''@@HAUT@@<main id="contenu"><div class="w ht"><h1>{x('Legal and privacy', 'Mentions légales')[l]}</h1></div><div class="w" style="padding-bottom:90px"><div class="pr">
<h2>{x('Publisher', 'Éditeur')[l]}</h2><p>{x('vevetracker.com is published on a non-professional basis by a private individual, whose identity has been given to the hosting provider as the law allows. Nothing is sold on this site today.', 'vevetracker.com est publié à titre non professionnel par un particulier, dont l’identité a été donnée à l’hébergeur comme la loi le permet. Rien n’est vendu sur ce site aujourd’hui.')[l]}</p>
<h2>{x('Hosting', 'Hébergement')[l]}</h2><p>{HEBERGEUR}. {x('Delivered through', 'Diffusé par')[l]} Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, USA.</p>
<h2>{x('Independence', 'Indépendance')[l]}</h2><p>{x('This site is not run, endorsed or sponsored by VeVe or ECOMI. Names and images belong to their owners and are used to identify the items.', 'Ce site n’est ni géré, ni approuvé, ni soutenu par VeVe ou ECOMI. Les noms et les images appartiennent à leurs ayants droit et servent à identifier les objets.')[l]}</p>
<h2>{x('Your data', 'Tes données')[l]}</h2><p>{x('No account, no cookie, no visitor tracking of ours. What you search stays in your browser. Item pictures load from VeVe’s own server. Wallet addresses are public information; we shorten them and never attach a name.', 'Pas de compte, pas de cookie, pas de suivi de notre part. Tes recherches restent dans ton navigateur. Les images des objets viennent du serveur de VeVe. Les adresses de portefeuille sont publiques ; nous les raccourcissons et n’y accolons jamais un nom.')[l]}</p></div></div></main>@@PIED@@'''), **kw('legal'))

    # --- fiches d'objets
    choix, vus = [], Counter()
    for p in objets:
        if J[p['id']][3] >= 50 and p['sorti'] and p['image'] and vus[p['marque']] < 40:
            vus[p['marque']] += 1; choix.append(p)
        if len(choix) == 400: break
    adr = {}
    for p in choix:
        a = slug(p['nom'])[:70].strip('-'); b = a
        if b in adr.values(): b = f'{a}-{slug(NOM_RARETE.get(p["rarete"], ""))}'
        if b in adr.values(): b = f'{a}-{p["id"][:6]}'
        adr[p['id']] = b
    for l in ('en', 'fr'):
        o = 'fr' if l == 'en' else 'en'; g, x, k = P[l], L, 0 if l == 'en' else 1
        rar = lambda p: (NOM_RARETE if l == 'en' else FR_RAR).get(p['rarete'], '')
        cartes = ''.join(f'<a href="{g["items"]}{adr[p["id"]]}/"><img src="{e(p["image"])}" alt="" loading="lazy" width="660" height="870">{e(p["nom"])}<small>{rar(p)}, {nb(J[p["id"]][3], l)} {x("mints", "mints")[l]}</small></a>' for p in choix)
        s.page(g['items'], x('400 VeVe collectibles, mint by mint | VeVe Tracker', '400 objets VeVe, mint par mint | VeVe Tracker')[l], x('For 400 VeVe collectibles: how many mints never moved, which one travelled the most, and where the famous numbers are.', 'Pour 400 objets VeVe : combien de mints n’ont jamais bougé, lequel a le plus voyagé, et où en sont les numéros célèbres.')[l], f'''{haut(l, P[o]['items'])}<main id="contenu"><div class="w ht"><h1>{x('Mint by mint', 'Mint par mint')[l]}</h1><p class="lead">{x('The 400 collectibles that have reached the highest floor prices. Every other item is in the look-up.', 'Les 400 objets dont le prix d’entrée est monté le plus haut. Tous les autres sont dans la recherche.')[l]}</p></div><div class="w" style="padding-bottom:90px"><div class="gri">{cartes}</div></div></main>{pied(l)}''', lang=l, autres={'en': P['en']['items'], 'fr': P['fr']['items'], 'x-default': P['en']['items']}, ld=[s.fil(('VeVe Tracker', g['home']), (x('Items', 'Objets')[l], g['items']))])
        for p in choix:
            H, V, Mo = table(p['id']); y = J[p['id']]; N = y[3]; sortis = y[4] - y[5]; vivants = y[4] - y[7]
            def etat(n):
                h = H[n - 1]
                if h == 0: return x('Not on record', 'Aucune trace')[l]
                if h == 1: return x('Never released', 'Jamais sorti')[l]
                if h == 255: return x('Retired: burned or crafted', 'Retiré : brûlé ou transformé')[l]
                t = x(f'{h - 1} holder' + ('s' if h > 2 else ''), f'{h - 1} détenteur' + ('s' if h > 2 else ''))[l]
                v = V[n - 1]
                return t + (x(f', listed {v} time' + ('s' if v > 1 else ''), f', mis en vente {v} fois')[l] if v else '')
            num = [(1, x('The first of the run', 'Le premier du tirage')[l])] + [(SENS.ANNEES[i][1], SENS.ANNEES[i][2 + k]) for i in annees(p)] + [(n, v[k]) for n, v in SENS.GENERAUX.items() if n in (7, 42, 88, 100, 616, 626, 666, 1138, 1701, 2187, 3000)] + [(777, x('Three sevens', 'Trois sept')[l]), (N, x('The last of the run', 'Le dernier du tirage')[l])]
            js, lignes = set(), ''
            for n, t in sorted(num):
                if 1 <= n <= N and n not in js: js.add(n); lignes += f'<tr><td>{n}</td><td>{e(t)}</td><td>{etat(n)}</td></tr>'
            nom = e(p['nom']); a = adr[p['id']]; ref = p['id'][:8]
            maxi = x(f'Mint {y[9]} has had {y[8]} holders, more than any other.', f'Le mint {y[9]} a eu {y[8]} détenteurs, plus que tout autre.')[l] if y[8] > 2 else ''
            faits = [(nb(N, l), x('mints in the run', 'mints dans le tirage')[l]), (pc(y[6], sortis, l), x('of released mints have had a single holder', 'des mints sortis n’ont eu qu’un détenteur')[l])]
            if y[5]: faits.append((nb(y[5], l), x('never left the issuer', 'n’ont jamais quitté l’émetteur')[l]))
            if y[7]: faits.append((nb(y[7], l), x('retired: burned or crafted', 'retirés : brûlés ou transformés')[l]))
            if y[8] > 2: faits.append((str(y[8]), x(f'holders for mint {y[9]}, the record', f'détenteurs pour le mint {y[9]}, le record')[l]))
            prix = x(f'The cheapest one is listed at {argent(p["floor"])} on {date_en(d.jour)}. That is a price for any number, not for a special one.', f'Le moins cher est affiché à {argent(p["floor"]).replace("$", "").replace(",", NB).replace(".", ",")}{NB}$ le {date_fr(d.jour)}. C’est un prix pour n’importe quel numéro, pas pour un numéro recherché.')[l] if p['floor'] else x('Nobody is selling one today.', 'Personne n’en vend aujourd’hui.')[l]
            titre = x(f'{p["nom"]}{"" if a == slug(p["nom"])[:70].strip("-") else " " + rar(p) + " " + ref[:4]}: mint numbers and holders', f'{p["nom"]}{"" if a == slug(p["nom"])[:70].strip("-") else " " + rar(p) + " " + ref[:4]} : numéros et détenteurs')[l]
            s.page(f'{g["items"]}{a}/', titre, x(f'{nb(N, l)} mints of {p["nom"]} on VeVe: {pc(y[6], sortis, l)} have had a single holder. See the first, the last and the famous numbers.', f'{nb(N, l)} mints de {p["nom"]} sur VeVe : {pc(y[6], sortis, l)} n’ont eu qu’un détenteur. Le premier, le dernier et les numéros célèbres.')[l], f'''{haut(l, P[o]['items'] + a + '/')}<main id="contenu"><div class="w" style="padding-top:130px;padding-bottom:70px"><div class="it"><img src="{e(p['image'])}" alt="{nom}" width="660" height="870"><div><h1 style="font-size:clamp(48px,6vw,96px)">{nom}</h1><p class="lead" style="margin-top:20px">{rar(p)}, {x('released on ' + date_en(p['date']), 'sorti le ' + date_fr(p['date']))[l]}. {maxi} {prix}</p><p style="margin-top:28px"><a class="btn" href="{g['mint']}#{ref}/1">{x('Look up your number', 'Cherche ton numéro')[l]}</a></p></div></div>
<ul class="bl" style="margin-top:60px">{''.join(f'<li><b>{q}</b>{t}</li>' for q, t in faits)}</ul></div>
<section class="pale"><div class="w sec"><div class="mean"><h2 style="font-size:clamp(44px,5vw,76px)">{x('The numbers people look for', 'Les numéros qu’on cherche')[l]}</h2><div class="tb" tabindex="0" role="group" aria-label="{x('Numbers', 'Numéros')[l]}"><table><thead><tr><th scope="col">Mint</th><th scope="col">{x('Refers to', 'Fait référence à')[l]}</th><th scope="col">{x('On record', 'Relevés')[l]}</th></tr></thead><tbody>{lignes}</tbody></table></div></div></div></section></main>{pied(l)}''', lang=l, autres={'en': f'{P["en"]["items"]}{a}/', 'fr': f'{P["fr"]["items"]}{a}/', 'x-default': f'{P["en"]["items"]}{a}/'}, image=p['image'], ld=[s.fil(('VeVe Tracker', g['home']), (x('Items', 'Objets')[l], g['items']), (p['nom'], f'{g["items"]}{a}/'))])
    s.page('/404/', 'Page not found | VeVe Tracker', 'This page does not exist on VeVe Tracker.', f'''{haut('en', '/fr/')}<main id="contenu"><div class="w ht" style="min-height:60vh"><h1>No trace of this page</h1><p class="lead">The address may have changed. The records have not.</p><p style="margin-top:26px"><a class="btn" href="/mint/">Look up a mint</a></p></div></main>{pied('en')}''', index=False, fichier='404.html')
    s.finir(d.jour)
