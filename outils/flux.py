"""Annonces officielles de VeVe et d'ECOMI : titre, date, adresse, rien d'autre. Une source muette ne bloque rien : on garde la derniere liste connue."""
import datetime as D, email.utils, html, json, os, re, sys, urllib.request
ICI = os.path.dirname(os.path.abspath(__file__))
GARDE = os.path.join(ICI, 'flux.json')
VEVE = {'veve/updates': 'app', 'veve/events': 'events', 'collectibles': 'collectibles', 'comics': 'comics', 'artworks': 'artworks', 'news': 'culture', 'fandoms': 'culture'}


def lire(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (compatible; kiosque)'}), timeout=40) as r:
        return r.read().decode('utf-8', 'replace')


def net(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<!\[CDATA\[|\]\]>|<[^>]+>', '', s))).strip()


def telecharger(dossier):
    v = {x['u']: x for x in json.load(open(GARDE, encoding='utf-8'))} if os.path.exists(GARDE) else {}
    for c, g in VEVE.items():
        try:
            for i in re.findall(r'<item>(.*?)</item>', lire(f'https://www.veve.me/blog/category/{c}/feed/'), re.S):
                k = lambda b: net(re.search(rf'<{b}>(.*?)</{b}>', i, re.S).group(1))
                u = k('link')
                if not u.startswith('https://www.veve.me/'):
                    continue
                v.setdefault(u, dict(u=u, t=k('title'), d=email.utils.parsedate_to_datetime(k('pubDate')).date().isoformat(), s='veve', c=g))
        except Exception as e:
            print(f'flux {c} : {e}', file=sys.stderr)
    try:
        for a, d, t in re.findall(r'<a href="(/news/[a-z0-9-]+)"[^>]*>.*?<time dateTime="(\d{4}-\d\d-\d\d)".*?<h[23][^>]*>(.*?)</h[23]>', lire('https://ecomi.com/news'), re.S):
            v['https://ecomi.com' + a] = dict(u='https://ecomi.com' + a, t=net(t), d=d, s='ecomi', c='omi')
    except Exception as e:
        print(f'flux ecomi : {e}', file=sys.stderr)
    l = sorted(v.values(), key=lambda x: (x['d'], x['u']), reverse=True)
    json.dump(l, open(os.path.join(dossier, 'flux.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    return l


def charger(dossier):
    p = os.path.join(dossier, 'flux.json')
    return json.load(open(p if os.path.exists(p) else GARDE, encoding='utf-8'))
