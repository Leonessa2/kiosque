"""Ce que les sites partagent : ecriture des pages, plan du site, fichiers, petits outils de texte."""
import datetime as D, hashlib, html, json, os, shutil

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOIS = 'January February March April May June July August September October November December'.split()
MOIS_FR = 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()
JOURS = 'Monday Tuesday Wednesday Thursday Friday Saturday Sunday'.split()


def e(s):
    return html.escape(str(s), quote=True)


def argent(v):
    if v is None:
        return '–'
    if v >= 1000:
        return f'${v:,.0f}'
    return f'${v:.0f}' if abs(v - round(v)) < 0.005 else f'${v:.2f}'


def entier(n):
    return '–' if n is None else f'{n:,}'


def pct(v, d=1):
    if v is None:
        return '–'
    v = round(v, d) + 0.0
    return f'{"+" if v > 0 else "−" if v < 0 else ""}{abs(v):.{d}f}%'


def date_en(d, annee=True):
    return f'{d.day} {MOIS[d.month - 1]}' + (f' {d.year}' if annee else '')


def date_fr(d, annee=True):
    return f'{"1er" if d.day == 1 else d.day} {MOIS_FR[d.month - 1]}' + (f' {d.year}' if annee else '')


def pluriel(n, mot, pl=None):
    return f'{n:,} {mot if n == 1 else pl or mot + "s"}'


class Site:
    """Un site = un domaine, un dossier de fichiers, un gabarit."""

    def __init__(self, cle, domaine, nom, gabarit, lang='en', theme='#ffffff'):
        self.cle, self.domaine, self.nom, self.gabarit, self.lang, self.theme = cle, domaine, nom, gabarit, lang, theme
        self.src = os.path.join(RACINE, 'sites', cle)
        self.out = os.path.join(RACINE, 'dist', domaine)
        shutil.rmtree(self.out, ignore_errors=True)
        os.makedirs(self.out)
        self.adresses, self.v = [], {}
        for f in sorted(os.listdir(self.src)):
            if f.endswith(('.css', '.js', '.woff2', '.svg', '.png', '.jpg', '.webp')):
                with open(os.path.join(self.src, f), 'rb') as s:
                    self.v[f] = hashlib.sha256(s.read()).hexdigest()[:8]
        self.og = next((f for f in ('og.jpg', 'og.png') if f in self.v), None)
        os.makedirs(os.path.join(self.out, 'a'))
        for f in self.v:
            with open(os.path.join(self.src, f), 'rb') as s:
                b = s.read()
            if f.endswith('.css'):
                t = b.decode()
                for g in self.v:
                    t = t.replace(f'url({g})', f'url({g}?v={self.v[g]})')
                b = t.encode()
                self.v[f] = hashlib.sha256(b).hexdigest()[:8]
            with open(os.path.join(self.out, 'a', f), 'wb') as s:
                s.write(b)

    def dossier(self, nom):
        """Copie un sous-dossier d'images ; renvoie {nom sans extension: adresse}."""
        os.makedirs(os.path.join(self.out, 'a', nom), exist_ok=True); r = {}
        for f in sorted(os.listdir(os.path.join(self.src, nom))):
            with open(os.path.join(self.src, nom, f), 'rb') as x:
                b = x.read()
            with open(os.path.join(self.out, 'a', nom, f), 'wb') as x:
                x.write(b)
            r[f.rsplit('.', 1)[0]] = f'/a/{nom}/{f}?v={hashlib.sha256(b).hexdigest()[:8]}'
        return r

    def a(self, f):
        return f'/a/{f}?v={self.v[f]}'

    def ecrire(self, chemin, contenu):
        p = os.path.join(self.out, chemin.lstrip('/'))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as s:
            s.write(contenu)

    def json(self, chemin, objet):
        self.ecrire(chemin, json.dumps(objet, ensure_ascii=False, separators=(',', ':')))

    def page(self, adresse, titre, desc, corps, *, index=True, ld=None, scripts=(), type_='website', maj=None, fichier=None, image=None, lang=None, autres=None):
        assert adresse.startswith('/') and adresse.endswith('/'), adresse
        url = f'https://{self.domaine}{adresse}'
        polices = ''.join(f'<link rel="preload" href="{self.a(f)}" as="font" type="font/woff2" crossorigin>' for f in ('titre.woff2', 'texte.woff2') if f in self.v)
        tete = f'''<!doctype html>
<html lang="{lang or self.lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titre)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{'index,follow,max-image-preview:large' if index else 'noindex,follow'}">
''' + (f'<link rel="canonical" href="{url}">\n' if fichier != '404.html' else '') + ''.join(f'<link rel="alternate" hreflang="{k}" href="https://{self.domaine}{v}">\n' for k, v in (autres or {}).items()) + f'''<meta property="og:type" content="{type_}">
<meta property="og:site_name" content="{e(self.nom)}">
<meta property="og:title" content="{e(titre)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
''' + (f'<meta property="og:image" content="{image or "https://" + self.domaine + self.a(self.og)}">\n' + ('' if image else '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n') + '<meta name="twitter:card" content="summary_large_image">\n' if self.og else '') + f'''<meta name="theme-color" content="{self.theme}">
<link rel="icon" href="{self.a('icone.svg')}" type="image/svg+xml">
{polices}
<link rel="stylesheet" href="{self.a('style.css')}">
''' + ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n'.replace('</', '<\\/').replace('<\\/script>', '</script>') for x in (ld or [])) + '</head>\n'
        contenu = tete + self.gabarit(self, adresse, corps) + ''.join(f'<script src="{self.a(s)}" defer></script>\n' for s in scripts) + '</body>\n</html>\n'
        self.ecrire(fichier or adresse + 'index.html', contenu)
        if index and not fichier:
            self.adresses.append((url, maj))

    def fil(self, *etapes):
        """Donnees structurees du fil d'Ariane."""
        return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': f'https://{self.domaine}{u}'} for i, (n, u) in enumerate(etapes)]}

    def website(self, desc):
        return {'@context': 'https://schema.org', '@type': 'WebSite', 'name': self.nom, 'url': f'https://{self.domaine}/', 'inLanguage': self.lang, 'description': desc}

    def finir(self, jour):
        lignes = ''.join(f'<url><loc>{e(u)}</loc><lastmod>{(m or jour).isoformat()}</lastmod></url>\n' for u, m in self.adresses)
        self.ecrire('sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{lignes}</urlset>\n')
        self.ecrire('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: https://{self.domaine}/sitemap.xml\n')
        print(f'{self.domaine} : {len(self.adresses)} pages')


def courbe(points, l, h, haut=6, bas=6):
    """Points [(x 0..1, valeur)] -> texte pour <polyline>."""
    vs = [v for _, v in points]
    mi, ma = min(vs), max(vs)
    ec = (ma - mi) or 1
    return ' '.join(f'{x * l:.1f},{haut + (ma - v) / ec * (h - haut - bas):.1f}' for x, v in points)


HEBERGEUR = 'Hostinger International Ltd., 61 Lordou Vironos Street, 6023 Larnaca, Cyprus'
