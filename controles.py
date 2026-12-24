"""Controles avant publication : liens internes, titres, descriptions, mots interdits, taille. Sort en erreur au premier probleme."""
import glob, html, json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dist')
MINI = {'vevetracker.com': 200, 'vevemarket.com': 35, 'veveguide.com': 22, 'vevenft.com': 6, 'vevecoach.com': 10, 'vevenews.com': 12, 'omifrance.fr': 13, 'vevemightys.com': 105}
erreurs = []
for dom, mini in MINI.items():
    b = os.path.join(R, dom)
    pages = glob.glob(b + '/**/*.html', recursive=True)
    if len(pages) < mini:
        erreurs.append(f'{dom} : {len(pages)} pages, au moins {mini} attendues')
    titres, descs = {}, {}
    for p in pages:
        t = open(p, encoding='utf-8').read()
        n = p[len(b):]
        ti = html.unescape(re.search(r'<title>(.*?)</title>', t, re.S).group(1))
        de = html.unescape(re.search(r'name="description" content="(.*?)"', t, re.S).group(1))
        noindex = 'content="noindex' in t
        if not noindex:
            if ti in titres:
                erreurs.append(f'{dom}{n} : meme titre que {titres[ti]}')
            titres[ti] = n
            if len(de) < 40:
                erreurs.append(f'{dom}{n} : description trop courte')
        if t.count('<h1') != 1:
            erreurs.append(f'{dom}{n} : {t.count("<h1")} titres h1')
        for u in re.findall(r'(?:href|src|data-q)="(/[^"#]*)', t):
            f = u.split('?')[0]
            if not os.path.exists(b + f + ('index.html' if f.endswith('/') else '')):
                erreurs.append(f'{dom}{n} : lien mort {u}')
        texte = re.sub(r'<script.*?</script>', '', t, flags=re.S)
        for mot in (r'\bNone\b(?! in the last| for sale</dd>|</dd>)', r'\bnan\b', 'undefined', 'Misconfigured', 'Null Licensor', r'\bPreda\b', 'Leonessa', 'jetonveve', 'Traceback', r'\{e\(', r'\{pct'):
            if re.search(mot, texte):
                erreurs.append(f'{dom}{n} : contient {mot}')
        for autre in MINI:
            if autre != dom and autre in t:
                erreurs.append(f'{dom}{n} : cite {autre}')
        for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
            json.loads(m.replace('<\\/', '</'))
    s = open(b + '/sitemap.xml', encoding='utf-8').read()
    if s.count('<loc>') < mini:
        erreurs.append(f'{dom} : plan du site trop court')
if erreurs:
    print('\n'.join(erreurs[:60]))
    sys.exit(f'{len(erreurs)} probleme(s) : rien ne sera publie.')
print('Controles verts.')
