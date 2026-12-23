"""VeVe Guide : des guides pour collectionneurs, en anglais et en francais."""
import datetime as D, re, statistics
from collections import Counter
from commun import *
from donnees import NOM_RARETE, RARETES
from guides import G
T = {
 'en': dict(p='', autre='Français', lk='fr', nav=[('/', 'All guides'), ('/collecting-for-10-dollars/', 'On a budget')], saut='Skip to content', pied='VeVe Guide is an independent site written by collectors, not run or endorsed by VeVe or ECOMI. Pictures are montages made with VeVe collectibles, © their owners. Nothing here is financial advice.', leg=('/legal/', 'About and legal'),
   titre='VeVe Guide: how to collect on VeVe, explained simply', desc='Ten free guides to VeVe in plain English: getting started, gems, drops, rarities, the Market, AR, crafting, points and scams.', h1='Your trail through VeVe', ch='Ten short guides, in the order you will need them. Free, up to date, written by collectors.', alt='Explorer Russell and Kevin the bird in front of giant letters spelling Guide, on a green hill, with the balloon house flying above', p2='Follow the trail', c2='Never opened VeVe? Start at 1. Already collecting? Jump to the stop you need.', maj='Checked on', bref='In short', src='Sources', sv='Next stop', lire='Read it', fini='You have reached the end of the trail', retour='Back to the first stop', stop='Stop {} of {}'),
 'fr': dict(p='/fr', autre='English', lk='en', nav=[('/fr/', 'Tous les guides'), ('/fr/collectionner-avec-10-dollars/', 'À petit prix')], saut='Aller au contenu', pied='VeVe Guide est un site indépendant écrit par des collectionneurs, ni géré ni approuvé par VeVe ou ECOMI. Les images sont des montages faits avec des objets de collection VeVe, © leurs propriétaires. Rien ici n’est un conseil financier.', leg=('/fr/mentions-legales/', 'À propos et mentions légales'),
   titre='VeVe Guide : apprendre à collectionner sur VeVe, simplement', desc='Dix guides gratuits sur VeVe en français : débuter, gems, drops, raretés, Market, réalité augmentée, craft, points et arnaques.', h1='Votre sentier dans VeVe', ch='Dix guides courts, dans l’ordre où vous en aurez besoin. Gratuits, à jour, écrits par des collectionneurs.', alt='L’explorateur Russell et l’oiseau Kevin devant le mot Guide en lettres géantes, sur une colline verte, avec la maison aux ballons dans le ciel', p2='Suivez le sentier', c2='Jamais ouvert VeVe ? Commencez à 1. Déjà collectionneur ? Allez à l’étape qu’il vous faut.', maj='Vérifié le', bref='En bref', src='Sources', sv='Étape suivante', lire='Lire ce guide', fini='Vous êtes au bout du sentier', retour='Revenir à la première étape', stop='Étape {} sur {}')}
RFR = {'COMMON': 'Commune (Common)', 'UNCOMMON': 'Peu commune (Uncommon)', 'RARE': 'Rare', 'ULTRA_RARE': 'Ultra rare (Ultra Rare)', 'SECRET_RARE': 'Secrète (Secret Rare)'}


def gabarit(s, a, corps):
    k = 'fr' if a.startswith('/fr/') else 'en'; t = T[k]; l = lambda u, x: f'<a href="{u}"{" aria-current=page" if u == a else ""}>{x}</a>'
    return f'''<body>
<a class="saut" href="#contenu">{t['saut']}</a>
<header><div class="c"><a class="m" href="{t['p']}/">VeVe Guide</a><nav aria-label="{'Principal' if k == 'fr' else 'Main'}">{''.join(l(*x) for x in t['nav'])}</nav><a class="lg" href="{s.paires.get(a, T[t['lk']]['p'] + '/')}" lang="{t['lk']}" hreflang="{t['lk']}">{t['autre']}</a></div></header>
<main id="contenu">{corps}</main>
<footer><div class="c"><p>{t['pied']}</p><nav aria-label="{'Pied de page' if k == 'fr' else 'Footer'}">{l(*t['leg'])}</nav></div></footer>
'''


def rendre(d):
    s = Site('guide', 'veveguide.com', 'VeVe Guide', gabarit, theme='#2fa4ee'); s.jour = d.jour; N = len(G)
    o = [p for p in d.objets if p['sorti'] and p['floor'] and p['tirage']]; q = [p for p in o if p['boutique']]; an = [p for p in d.objets if p['sorti'] and p['date'].year == d.jour.year]
    if len(an) < 40:
        an = [p for p in d.objets if p['sorti'] and p['date'].year == d.jour.year - 1]
    fr_ = lambda x: x.replace(',', '\u00a0').replace('.', ',')
    pris = sorted({p['frais'] for p in d.pieces if p['frais']}, key=lambda x: float(x.rstrip('%'))); pop = Counter(p['frais'] for p in d.pieces if p['frais'] and p['sorti']); tot = sum(pop.values()); deux = pop.most_common(2)

    def bloc(k, m):
        f = k == 'fr'; prix = lambda v: (f'{v:.2f}'.rstrip('0').rstrip('.').replace('.', ',') + '\u00a0$') if f else argent(v)
        if m == 'RARETES':
            l = ''
            for r in RARETES[:5]:
                v = [p for p in o if p['rarete'] == r]; l += f'<tr><th scope="row">{RFR[r] if f else NOM_RARETE[r]}</th><td class="n">{fr_(f"{statistics.median(p["tirage"] for p in v):,.0f}") if f else f"{statistics.median(p["tirage"] for p in v):,.0f}"}</td><td class="n">{prix(statistics.median(p["floor"] for p in v))}</td></tr>'
            return f'<div class="tab"><table><thead><tr><th scope="col">{"Rareté" if f else "Rarity"}</th><th scope="col" class="n">{"Exemplaires" if f else "Copies made"}</th><th scope="col" class="n">{"Prix plancher" if f else "Floor price"}</th></tr></thead><tbody>{l}</tbody></table></div>'
        if m == 'FRAIS':
            a, b = deux; pc = lambda x: round(100 * x[1] / tot); x = lambda z: z.replace('%', '\u00a0%').replace('.', ',') if f else z
            return f'<p>Ils sont prélevés sur ce que reçoit le vendeur, et dépendent de la marque : de {x(pris[0])} à {x(pris[-1])}. Le taux le plus courant est {x(a[0])} ({pc(a)}\u00a0% du catalogue), devant {x(b[0])} ({pc(b)}\u00a0%). Il est indiqué avant de confirmer.</p>' if f else f'<p>They come out of what the seller receives, and depend on the brand: from {pris[0]} to {pris[-1]}. The usual rate is {a[0]} ({pc(a)}% of the catalogue), then {b[0]} ({pc(b)}%). The app shows it before you confirm.</p>'
        if m == 'BUDGET':
            l, vu = [], set()
            for p in sorted((p for p in o if p['floor'] <= 10 and p['image'] and p['tirage'] > 1), key=lambda p: (p['tirage'], p['floor'])):
                if p['serie_id'] not in vu:
                    vu.add(p['serie_id']); l.append(p)
                if len(l) == 24:
                    break
            return '<ul class="bud">' + ''.join(f'<li><a href="{e(p["lien"])}" rel="noopener"><img src="{e(p["image"])}" alt="" loading="lazy" width="240" height="280"><div><b>{prix(p["floor"])}</b><span>{e(p["nom"])}</span>{f"{p["tirage"]} exemplaires" if f else f"{p["tirage"]:,} made"}</div></a></li>' for p in l) + '</ul>'
        n = {'N5': sum(p['floor'] <= 5 for p in o), 'N10': sum(p['floor'] <= 10 for p in o), 'SOUS': round(100 * sum(p['floor'] < p['boutique'] for p in q) / len(q)), 'BOITE': round(100 * sum(p['boite'] for p in an) / len(an))}
        return (date_fr if f else date_en)(d.jour) if m == 'JOUR' else str(n[m])

    def rempli(k, x):
        x = re.sub(r'\[\[(\w+)\]\]', lambda m: bloc(k, m.group(1)), x)
        return re.sub(r'« ', '«\u00a0', re.sub(r' ([:;?!»%$])', '\u00a0\\1', x)) if k == 'fr' else x
    U = lambda k, g: f'{T[k]["p"]}/{g[k]["a"]}/'
    s.paires = {'/': '/fr/', '/fr/': '/', '/legal/': '/fr/mentions-legales/', '/fr/mentions-legales/': '/legal/'}
    for g in G:
        s.paires[U('en', g)] = U('fr', g); s.paires[U('fr', g)] = U('en', g)
    im = lambda g, x='loading="lazy"': f'<img src="{s.a(g["k"] + ".webp")}" alt="" width="1300" height="867" {x}>'
    chemin = lambda i: f'<svg viewBox="0 0 1000 150" preserveAspectRatio="none" aria-hidden="true"><path d="{"M270 0C270 90 730 50 730 150" if i % 2 == 0 else "M730 0C730 90 270 50 270 150"}" fill="none" stroke="#e6c886" stroke-width="16" stroke-linecap="round" stroke-dasharray="2 30" vector-effect="non-scaling-stroke"/></svg>'
    for k, t in T.items():
        alt = {'en': '/', 'fr': '/fr/', 'x-default': '/'}; P = lambda x: rempli(k, x)
        etapes = ''.join(f'<a class="et" href="{U(k, g)}"><div class="im">{im(g)}</div><div><span class="no" aria-hidden="true">{i + 1}</span><h3 class="t">{P(g[k]["c"])}</h3><p>{P(g[k]["ch"])}</p></div>{chemin(i)}</a>' for i, g in enumerate(G))
        s.page(t['p'] + '/', t['titre'], t['desc'], f'''<section class="hero"><div class="c"><h1>{t['h1']}</h1><p>{t['ch']}</p></div><img src="{s.a('hero.webp')}" width="2600" height="1449" alt="{t['alt']}"></section>
<section class="piste"><div class="c"><h2 class="p">{t['p2']}</h2><p>{P(t['c2'])}</p>{etapes}</div></section>''', lang=k, autres=alt, ld=[s.website(t['desc'])])
        for i, g in enumerate(G):
            x = g[k]; n = G[i + 1] if i + 1 < N else None; h = P(x['h']); src = ''.join(f'<li><a href="{u}" rel="noopener">{P(a)}</a></li>' if u else f'<li>{P(a)}</li>' for a, u in x['src'])
            suite = f'<section class="sv"><div class="c"><a class="i" href="{U(k, n)}" tabindex="-1" aria-hidden="true">{im(n)}</a><div><p style="font-weight:800">{t["sv"]}</p><h2 class="t">{P(n[k]["c"])}</h2><a class="b" href="{U(k, n)}">{t["lire"]}</a></div></div></section>' if n else f'<section class="sv"><div class="c"><h2 class="t">{t["fini"]}</h2><div><a class="b" href="{U(k, G[0])}">{t["retour"]}</a></div></div></section>'
            s.page(U(k, g), x['t'], P(x['ch']), f'''<article><div class="c pt"><p class="d">{t['stop'].format(i + 1, N)}. {t['maj']} {(date_fr if k == 'fr' else date_en)(d.jour if '[[' in x['h'] else D.date(2026, 12, 23))}</p><h1>{P(x['t'])}</h1><p class="ch">{P(x['ch'])}</p><img class="couv" src="{s.a(g['k'] + '.webp')}" alt="" width="1300" height="867"><div class="art"><div class="tx">{h}<h2>{t['src']}</h2><ul>{src}</ul></div><aside class="bref"><h2>{t['bref']}</h2><ul>{''.join(f"<li>{P(b)}</li>" for b in x['court'])}</ul></aside></div></div></article>{suite}''', lang=k, autres={'en': U('en', g), 'fr': U('fr', g), 'x-default': U('en', g)}, type_='article', image='https://veveguide.com' + s.a(g['k'] + '.webp'), ld=[s.fil(('VeVe Guide', t['p'] + '/'), (x['c'], U(k, g))), {'@context': 'https://schema.org', '@type': 'Article', 'headline': x['t'], 'inLanguage': k, 'datePublished': '2026-12-23', 'image': 'https://veveguide.com' + s.a(g['k'] + '.webp'), 'author': {'@type': 'Organization', 'name': 'VeVe Guide'}}])
    al = {'en': '/legal/', 'fr': '/fr/mentions-legales/', 'x-default': '/legal/'}
    s.page('/legal/', 'About and legal | VeVe Guide', 'Who writes VeVe Guide, how the guides are checked, who hosts the site and what it does with your data.', f'''<div class="c pt" style="padding-bottom:80px"><h1>About and legal</h1><div class="tx" style="max-width:720px;margin-top:34px"><h2>How the guides are made</h2><p>Each guide names its sources. Prices and counts come from VeVe’s public catalogue and refresh every day. AI tools help with the writing and the pictures.</p><h2>Publisher</h2><p>veveguide.com is published on a non-professional basis by a private individual, whose identity has been given to the hosting provider as the law allows.</p><h2>Hosting</h2><p>{HEBERGEUR}. Delivered through Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, USA.</p><h2>Your data</h2><p>No account, no cookie, no visitor tracking of ours.</p></div></div>''', autres=al)
    s.page('/fr/mentions-legales/', 'À propos et mentions légales | VeVe Guide', 'Qui écrit VeVe Guide, comment les guides sont vérifiés, qui héberge le site et ce qu’il fait de vos données.', '''<div class="c pt" style="padding-bottom:80px"><h1>À propos et mentions légales</h1><div class="tx" style="max-width:720px;margin-top:34px"><h2>Comment les guides sont faits</h2><p>Chaque guide cite ses sources. Les prix et les comptes viennent du catalogue public de VeVe et se mettent à jour chaque jour. Des outils d’IA aident à la rédaction et aux images.</p><h2>Éditeur</h2><p>veveguide.com est édité à titre non professionnel par un particulier. Conformément à l’article 1-1 de la loi n° 2004-575 du 21 juin 2004, son identité a été communiquée à l’hébergeur.</p><h2>Hébergeur</h2><p>Hostinger International Ltd., 61 Lordou Vironos Street, 6023 Larnaca, Chypre. Le site est servi par Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, États-Unis.</p><h2>Vie privée</h2><p>Aucun compte, aucun cookie, aucun suivi de notre part.</p></div></div>''', lang='fr', autres=al)
    s.page('/404/', 'Off the trail | VeVe Guide', 'This page does not exist on VeVe Guide.', f'''<div class="c pt" style="padding-bottom:80px"><h1>You left the trail</h1><p class="ch">This page does not exist. <span lang="fr">Cette page n’existe pas.</span></p><p style="margin:26px 0"><a class="b" href="/">English guides</a> <a class="b" href="/fr/" lang="fr">Guides en français</a></p><img class="couv" src="{s.a('hero.webp')}" alt=""></div>''', index=False, fichier='404.html')
    s.finir(d.jour)
