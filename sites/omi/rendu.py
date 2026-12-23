import json, math
from commun import *

NOM = 'OMI France'
JOURS_FR = 'lundi mardi mercredi jeudi vendredi samedi dimanche'.split()


def fr(v, n=2):
    return f'{v:,.{n}f}'.replace(',', '\u202f').replace('.', ',')


def pf(v, n=1):
    return f'{"+" if v > 0 else "−" if v < 0 else ""}{fr(abs(v), n)} %'


def rosace(cx, cy, r, a, n, phases, coul, ep=1.1, pas=300):
    """Rosace de billet de banque : la meme onde circulaire, repetee en se decalant."""
    s = ''
    for k in range(phases):
        ph = 2 * math.pi * k / phases
        pts = []
        for i in range(pas + 1):
            t = 2 * math.pi * i / pas
            q = r + a * math.sin(n * t + ph) * (0.72 + 0.28 * math.cos(3 * t))
            pts.append(f'{cx + q * math.cos(t):.0f} {cy + q * math.sin(t):.0f}')
        s += f'<path d="M{"L".join(pts)}Z"/>'
    return f'<g fill="none" stroke="{coul}" stroke-width="{ep}">{s}</g>'


def ruban(y, l, a, onde, n, coul, ep=1.1):
    s = ''
    for k in range(n):
        ph = math.pi * 2 * k / n
        pts = [f'{x} {y + a * math.sin(x / onde + ph) * (0.55 + 0.45 * math.sin(x / (onde * 5.3))):.1f}' for x in range(0, l + 1, 12)]
        s += f'<path d="M{"L".join(pts)}"/>'
    return f'<g fill="none" stroke="{coul}" stroke-width="{ep}">{s}</g>'


def gabarit(s, adresse, corps):
    def l(u, t):
        return f'<a href="{u}"{" aria-current=page" if u == adresse else ""}>{t}</a>'
    return f'''<body>
<a class="saut" href="#contenu">Aller au contenu</a>
<header><div class="c"><a class="marque" href="/"><img src="{s.a('icone.svg')}" alt="" width="34" height="34">OMI France</a><nav aria-label="Principal">{l('/', 'Cours')}{l('/a-quoi-sert-omi/', 'À quoi ça sert')}{l('/histoire/', 'Histoire')}{l('/risques/', 'Risques')}</nav></div></header>
<main id="contenu">{corps}</main>
<footer><div class="c"><p>OMI France est un site d’information indépendant, tenu par un collectionneur. Il n’a aucun lien avec ECOMI ni VeVe, ne vend rien et ne touche rien sur vos achats. Le cours vient de la plateforme gate.io (paire OMI/USDT), relevé une fois par jour. Rien ici n’est un conseil en investissement : un crypto-actif peut perdre toute sa valeur.</p><nav aria-label="Pied de page">{l('/cours-historique/', 'Historique du cours')}{l('/mentions-legales/', 'Mentions légales')}</nav></div></footer>
'''


def rendre(d):
    s = Site('omi', 'omifrance.fr', NOM, gabarit, lang='fr', theme='#e2d5f5')
    s.jour = d.jour
    usd = d.omi_meta['prix_usd']
    eur = d.eur[0] if d.eur else None          # dollars pour un euro
    serie = d.omi
    h = {j: v for j, v in serie}
    fin, der = serie[-1]

    def var(n):
        j = fin - D.timedelta(n)
        return (der / h[j] - 1) * 100 if j in h else None
    import datetime as D
    v7 = d.omi_meta.get('variation_7j_pct')
    v30, v90 = var(30), var(90)
    mille = usd * 1000
    mille_e = mille / eur if eur else None
    quand = D.datetime.strptime(d.omi_meta['mesure'], '%Y-%m-%dT%H:%M:%SZ')
    fond = f'<svg class="fond" viewBox="0 0 1200 560" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="1200" height="560" fill="#3b1173"/>{ruban(500, 1200, 46, 62, 14, "#5c3398")}{ruban(40, 1200, 34, 48, 10, "#552c90")}{rosace(600, 285, 225, 62, 18, 12, "#552c90", 1.2)}{rosace(600, 285, 118, 34, 12, 9, "#70345f", 1.2)}</svg>'
    band = f'<svg class="bandeau" viewBox="0 0 1200 60" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{ruban(30, 1200, 24, 38, 9, "#8a63c4", 1.2)}</svg>'
    # courbe
    vs = [v for _, v in serie]
    mi, ma = min(vs), max(vs)
    n = len(serie)
    pts = courbe([(i / (n - 1), v) for i, (_, v) in enumerate(serie)], 1000, 300, 24, 24)
    y = lambda v: (24 + (ma - v) / ((ma - mi) or 1) * 252) / 300 * 100
    aire = f'<path d="M0,300 L{pts.replace(" ", " L")} L1000,300Z" fill="url(#h)"/>'
    graf = f'''<div class="graf" tabindex="0" role="group" aria-label="Prix de 1 000 OMI en dollars du {date_fr(serie[0][0])} au {date_fr(fin)}. Flèches gauche et droite pour lire un jour."><svg viewBox="0 0 1000 300" preserveAspectRatio="none" aria-hidden="true"><defs><pattern id="h" width="7" height="7" patternUnits="userSpaceOnUse"><path d="M0 1h7" stroke="#8a63c4" stroke-width="1.3"/></pattern></defs>{aire}<polyline points="{pts}" fill="none" stroke="#3b1173" stroke-width="3" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg><span class="l" style="top:{y(ma):.1f}%">{fr(ma * 1000, 3)} $</span><span class="l" style="top:{y(mi):.1f}%">{fr(mi * 1000, 3)} $</span><div class="cur"></div><div class="bulle"></div></div><div class="axe"><span>{date_fr(serie[0][0])}</span><span>{date_fr(fin)}</span></div><script type="application/json" id="serie">{json.dumps([[j.isoformat(), v] for j, v in serie], separators=(",", ":"))}</script>'''
    ligne_e = f'soit {fr(mille_e, 3)} €' if eur else ''
    desc = f'Cours du jeton OMI le {date_fr(d.jour)} : {fr(mille, 3)} $ les 1 000 OMI{", " + ligne_e if ligne_e else ""}. Convertisseur en euros, courbe et explications en français.'
    variations = ', '.join(f'{pf(v)} sur {t}' for v, t in ((v7, '7 jours'), (v30, '30 jours'), (v90, '90 jours')) if v is not None)
    faq = [('Quelle est la différence entre OMI et les gems ?', 'Les gems sont la monnaie interne de l’application VeVe : un gem vaut toujours un dollar et ne peut pas en sortir. OMI est une cryptomonnaie : son prix change en permanence et elle s’échange hors de VeVe.'),
           ('Faut-il des OMI pour utiliser VeVe ?', 'Non. On achète sur VeVe avec des gems, payés par carte bancaire. Beaucoup de collectionneurs n’ont jamais eu un seul OMI.'),
           ('Peut-on encore convertir ses OMI en gems ?', 'Non. Cette conversion, ouverte le 19 novembre 2025, a été arrêtée le 1er octobre 2026.')]
    s.page('/', f'Cours OMI en euros : prix du jeton OMI (ECOMI) aujourd’hui', desc, f'''
<div class="c"><div class="billet">{fond}<div class="int"><div><h1>Combien valent vos OMI ?</h1><div class="valeur">{fr(mille, 3)}&nbsp;$ <small>les 1&#8239;000 OMI</small></div>{f"<p>{ligne_e[0].upper() + ligne_e[1:]}. Relevé le {date_fr(d.jour)}.</p>" if eur else f"<p>Relevé le {date_fr(d.jour)}.</p>"}<p class="var">{variations}</p></div>
<div class="conv" data-usd="{usd}" data-eur="{eur or ''}"><h2>Convertir</h2><label>OMI <input name="omi" inputmode="decimal" autocomplete="off" value="1 000 000"></label>{'<label>Euros <input name="eur" inputmode="decimal" autocomplete="off" value=""></label>' if eur else ''}<label>Dollars <input name="usd" inputmode="decimal" autocomplete="off" value="{fr(usd * 1e6)}"></label><p>{f"Un euro vaut {fr(eur, 4)} $ (Banque centrale européenne, {date_fr(D.date.fromisoformat(d.eur[1]))}). " if eur else ""}Valeur indicative, avant les frais de la plateforme.</p></div></div></div></div>
<div class="c"><section><h2>Quatre mois de cours</h2><p>Prix de 1&#8239;000 OMI en dollars, à la clôture de chaque jour. Le plus haut de la période est {fr(ma * 1000, 3)} $, le plus bas {fr(mi * 1000, 3)} $.</p>{graf}<p style="margin-top:1rem"><a href="/cours-historique/">Voir le cours jour par jour</a></p></section>
<section class="duo"><div><h2>OMI, en trois phrases</h2><p>OMI est la cryptomonnaie liée à VeVe, l’application d’objets de collection numériques. Elle est émise par la société ECOMI. Elle sert à vendre des pièces hors de l’application et à gagner des récompenses quand on la bloque pendant plusieurs mois.</p><p><a class="btn" href="/a-quoi-sert-omi/">À quoi sert OMI</a></p></div><div class="alerte"><h2>Avant d’en acheter</h2><p>Le prix d’OMI se compte en fractions de centime et a déjà perdu l’essentiel de sa valeur depuis 2021. N’y mettez que ce que vous pouvez perdre entièrement.</p><p><a href="/risques/">Lire les risques, un par un</a></p></div></section>
<section class="faq"><h2>Questions courantes</h2>{''.join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faq)}</section></div>''', scripts=['app.js'], ld=[s.website('Le jeton OMI expliqué en français : cours, convertisseur, usages et risques.'), {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}])

    s.page('/a-quoi-sert-omi/', 'À quoi sert le jeton OMI ? Les usages réels en 2026', 'Vendre des objets VeVe sur StackR, bloquer ses OMI dans OMI Unlimited, rachat et destruction de jetons : ce qui existe, et ce qui n’existe plus.', f'''<div class="c pg"><h1>À quoi sert OMI ?</h1><p>À deux choses aujourd’hui, et à une de moins qu’avant. Voici la liste à jour en décembre 2026.</p></div>{band}<div class="c">
<section><h2>Ce que l’on peut faire</h2><dl class="use"><div><dt>Acheter et vendre sur StackR</dt><dd><p>StackR est une place de marché séparée de VeVe. On y échange des objets de collection VeVe contre des OMI. Depuis le 19 novembre 2025, c’est la seule façon de vendre une pièce VeVe contre des OMI : sur le marché de VeVe, on est payé en gems.</p></dd></div><div><dt>Bloquer ses OMI pour des récompenses</dt><dd><p>Le programme s’appelle OMI Unlimited, ouvert le 1er octobre 2026 sur le réseau Base. Il faut bloquer au moins un million d’OMI, pour une durée de trois mois à deux ans. Les récompenses sont des gems et des objets de collection, pas des OMI. Partir avant la fin coûte 20 % de la mise. La première saison va jusqu’au 31 décembre 2026.</p></dd></div></dl></section>
<section><h2>Ce qui n’existe plus</h2><dl class="use non"><div><dt>Changer ses OMI en gems</dt><dd><p>La conversion directe a duré un peu plus de dix mois, du 19 novembre 2025 au 1er octobre 2026. Beaucoup de guides en parlent encore au présent.</p></dd></div></dl></section>
<section><h2>Le rachat et la destruction de jetons</h2><p>Quand quelqu’un achète des gems avec la cryptomonnaie USDC sur StackR, ECOMI annonce que 10 % du montant sert à acheter des OMI sur le marché, puis à les détruire. Il y a donc un peu moins d’OMI en circulation à chaque achat.</p><p>Cela ne dit rien du prix à venir : tout dépend du volume réellement acheté, comparé aux centaines de milliards d’OMI qui existent.</p></section>
<section><h2>Sources</h2><ul class="sources"><li>ECOMI, <a href="https://ecomi.com/news/omi-unlimited-goes-live-october-1" rel="noopener">OMI Unlimited Goes Live October 1</a>, 28 septembre 2026 (en anglais)</li><li>ECOMI, <a href="https://ecomi-official.medium.com/the-next-chapter-for-omi-from-utility-to-rewards-b7c0acd55ddc" rel="noopener">The Next Chapter for OMI</a>, septembre 2026 (en anglais)</li><li>VeVe, <a href="https://www.veve.me/blog/veve/updates/omi-to-gems/" rel="noopener">Use OMI to Power Your VeVe Collection</a>, novembre 2025 (en anglais)</li><li>Bitcoin.com, <a href="https://www.bitcoin.com/price/ecomi/" rel="noopener">fiche ECOMI</a>, novembre 2026 (en anglais)</li></ul></section></div>''', ld=[s.fil(('Cours', '/'), ('À quoi sert OMI', '/a-quoi-sert-omi/'))])
    s.page('/histoire/', 'Histoire du jeton OMI : de GoChain à Base', 'Les grandes dates d’OMI : lancement, passage sur Ethereum, 340 milliards de jetons supprimés, conversion en gems, OMI Unlimited.', f'''<div class="c pg"><h1>L’histoire d’OMI</h1><p>Un jeton né sur un réseau, déménagé sur un deuxième, puis ouvert sur un troisième.</p></div>{band}<div class="c"><section><ol class="frise">
<li><b>Au départ</b><p>OMI est créé à 750 milliards d’exemplaires et circule d’abord sur GoChain, une petite blockchain publique. VeVe ouvre au public à la fin de 2020.</p></li>
<li><b>Mars 2021</b><p>Le cours atteint son record, au plus fort de l’engouement pour les NFT : environ 0,013 $ l’unité, soit 13 $ les 1&#8239;000 OMI. Il vaut aujourd’hui {fr(mille, 2)} $ les 1&#8239;000.</p></li>
<li><b>Janvier 2022</b><p>Le jeton passe sur Ethereum, au format ERC-20, celui de la plupart des cryptomonnaies de ce réseau.</p></li>
<li><b>2024</b><p>OMI arrive aussi sur Base, un réseau relié à Ethereum où les transactions coûtent moins cher. Les deux versions existent en parallèle, avec deux adresses de contrat différentes. En septembre, ECOMI annonce la suppression définitive de 340 milliards de jetons de réserve.</p></li>
<li><b>Novembre 2025</b><p>Ouverture de la conversion d’OMI en gems, le 19. Le même jour, les gems cessent d’être retirables en argent.</p></li>
<li><b>Octobre 2026</b><p>Fermeture de cette conversion et lancement d’OMI Unlimited, qui récompense ceux qui bloquent leurs jetons.</p></li></ol></section>
<section><h2>Source</h2><ul class="sources"><li>Bitcoin.com, <a href="https://www.bitcoin.com/price/ecomi/" rel="noopener">fiche ECOMI</a>, chiffres vérifiés par ce site en novembre 2026 (en anglais)</li><li>ECOMI, <a href="https://ecomi.com/news/omi-unlimited-goes-live-october-1" rel="noopener">OMI Unlimited Goes Live October 1</a> (en anglais)</li></ul></section></div>''', ld=[s.fil(('Cours', '/'), ('Histoire', '/histoire/'))])
    s.page('/risques/', 'Les risques du jeton OMI, un par un', 'Volatilité, peu d’acheteurs, dépendance à une seule société, blocage des jetons, erreurs de réseau : ce qu’il faut savoir avant d’acheter des OMI.', f'''<div class="c pg"><h1>Les risques, un par un</h1><p>Ce site ne vous dira ni d’acheter ni de vendre. Il vous dit ce qui peut mal tourner.</p></div><div class="c prose">
<h2>Tout perdre</h2><p>Le cours est {math.floor((1 - usd / 0.0134) * 100)} % sous son record de mars 2021. Un prix très bas n’est pas une bonne affaire en soi : il peut encore baisser, et aucune règle ne l’oblige à remonter.</p>
<h2>Ne pas trouver d’acheteur</h2><p>OMI s’échange sur un petit nombre de plateformes, avec des volumes modestes. Une grosse vente peut faire baisser le prix à elle seule. Une plateforme peut aussi retirer le jeton de sa liste.</p>
<h2>Dépendre d’une seule société</h2><p>L’utilité d’OMI est décidée par ECOMI. Elle peut l’élargir ou la réduire : la conversion en gems a existé moins d’un an.</p>
<h2>Bloquer ses jetons</h2><p>Dans OMI Unlimited, les jetons sont immobilisés de trois mois à deux ans. Si le cours chute pendant ce temps, il faut attendre, ou partir en laissant 20 %.</p>
<h2>Se tromper de réseau</h2><p>OMI existe sur Ethereum et sur Base. Un envoi sur le mauvais réseau ou à la mauvaise adresse peut être perdu pour toujours. Faites d’abord un essai avec une petite somme.</p>
<h2>Tomber sur une plateforme non autorisée</h2><p>Depuis juillet 2026, seules les plateformes autorisées selon le règlement européen MiCA peuvent proposer leurs services sur les crypto-actifs en France. L’Autorité des marchés financiers publie la <a href="https://www.amf-france.org/fr/espace-epargnants/actualites-mises-en-garde/entree-en-application-du-reglement-europeen-mica-quelles-consequences-pour-les-detenteurs-de-cryptos" rel="noopener">liste blanche</a> : vérifiez-la avant d’ouvrir un compte.</p>
<h2>Oublier les impôts</h2><p>En France, vendre des cryptomonnaies contre des euros peut créer un gain à déclarer, et un compte ouvert sur une plateforme étrangère se déclare aussi. Les règles à jour sont sur impots.gouv.fr.</p>
<h2>Se faire voler</h2><p>Personne de sérieux ne vous demandera votre phrase secrète, ni ne vous promettra de doubler vos OMI. Ce site ne vous écrira jamais.</p></div>''', ld=[s.fil(('Cours', '/'), ('Risques', '/risques/'))])
    rangs, prec = [], None
    for j, v in serie:
        x = (v / prec - 1) * 100 if prec else None
        rangs.append(f'<tr><td>{date_fr(j)}</td><td class="n">{fr(v * 1000, 4)} $</td><td class="n {"" if not x else "h" if x > 0 else "b"}">{pf(x) if x is not None else "–"}</td></tr>')
        prec = v
    s.page('/cours-historique/', 'Historique du cours OMI, jour par jour', f'Le prix de clôture du jeton OMI pour chacun des {n} derniers jours, en dollars les 1 000 OMI.', f'<div class="c pg"><h1>Le cours, jour par jour</h1><p>Prix de clôture de 1&#8239;000 OMI en dollars, sur les {n} derniers jours connus. Un jour sans mesure n’apparaît pas.</p></div><div class="c"><section style="padding-top:1.6rem"><div class="table"><table><thead><tr><th scope="col">Jour</th><th scope="col" class="n">1&#8239;000 OMI</th><th scope="col" class="n">Variation</th></tr></thead><tbody>{"".join(reversed(rangs))}</tbody></table></div></section></div>', ld=[s.fil(('Cours', '/'), ('Historique', '/cours-historique/'))])
    s.page('/mentions-legales/', 'Mentions légales | OMI France', 'Éditeur, hébergeur et vie privée.', f'''<div class="c pg"><h1>Mentions légales</h1></div><div class="c prose"><h2>Éditeur</h2><p>omifrance.fr est édité à titre non professionnel par un particulier. Conformément à l’article 1-1 de la loi n° 2004-575 du 21 juin 2004 pour la confiance dans l’économie numérique, son identité a été communiquée à l’hébergeur.</p><h2>Hébergeur</h2><p>Hostinger International Ltd., 61 Lordou Vironos Street, 6023 Larnaca, Chypre. Le site est servi par Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, États-Unis.</p><h2>Indépendance</h2><p>Ce site n’est pas un site d’ECOMI ni de VeVe. Les noms OMI, ECOMI, VeVe et StackR appartiennent à leurs propriétaires et servent seulement à en parler.</p><h2>Pas de conseil</h2><p>Les informations sont données à titre documentaire. Elles ne sont ni un conseil en investissement, ni une incitation à acheter ou à vendre un crypto-actif.</p><h2>Vie privée</h2><p>Aucun compte, aucun cookie, aucune publicité, aucun outil de statistiques. Ce que vous tapez dans le convertisseur reste dans votre navigateur.</p></div>''', index=False)
    s.page('/404/', 'Page introuvable | OMI France', 'Cette page n’existe pas.', '<div class="c pg"><h1>Cette page n’a pas cours</h1><p>L’adresse n’existe pas, ou n’existe plus. <a href="/">Revenir au cours d’OMI</a>.</p></div>', index=False, fichier='404.html')
    s.finir(d.jour)
