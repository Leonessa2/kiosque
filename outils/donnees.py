"""Lecture des fichiers publics du jour. Une valeur absente reste absente (None)."""
import csv, datetime as D, gzip, io, json, math, os, re, sys, time, unicodedata, urllib.request
from collections import defaultdict

BASE = 'https://github.com/Leonessa2/jetonveve/releases/download'
DOSSIER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'donnees')
FICHIERS = ['catalogue/catalogue.csv.gz', 'drops/drops.csv', 'drops/drops.json', 'cours-omi/omi.csv', 'cours-omi/omi.json',
            'classements/classements.csv', 'classements/classements.json', 'floors-jour/floors_jour.csv.gz', 'floors-jour/floors_jour.json']
BCE = 'https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml'
RARETES = ['COMMON', 'UNCOMMON', 'RARE', 'ULTRA_RARE', 'SECRET_RARE', 'ARTIST_PROOF']
NOM_RARETE = {'COMMON': 'Common', 'UNCOMMON': 'Uncommon', 'RARE': 'Rare', 'ULTRA_RARE': 'Ultra Rare', 'SECRET_RARE': 'Secret Rare', 'ARTIST_PROOF': 'Artist Proof'}


def telecharger():
    os.makedirs(DOSSIER, exist_ok=True)
    for f in FICHIERS + [BCE]:
        url = f if f.startswith('http') else f'{BASE}/{f}'
        cible = os.path.join(DOSSIER, os.path.basename(f))
        for essai in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'curl/8'}), timeout=90) as r:
                    octets = r.read()
                if len(octets) < 40:
                    raise ValueError('fichier vide')
                with open(cible, 'wb') as s:
                    s.write(octets)
                break
            except Exception as e:
                print(f'{f} : essai {essai + 1} : {e}', file=sys.stderr)
                time.sleep(3 * (essai + 1))
        else:
            if f != BCE:
                sys.exit(f'{f} introuvable : rien ne sera publie, la version en ligne reste.')


def nombre(s):
    if s is None or s == '':
        return None
    try:
        return float(str(s).replace(' ', '').replace(',', '.'))
    except ValueError:
        return None


def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower().replace("'", '')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-') or 'x'


def jour(s):
    try:
        return D.datetime.strptime(s[:10], '%d/%m/%Y').date()
    except ValueError:
        return None


def lire(nom):
    p = os.path.join(DOSSIER, nom)
    f = gzip.open(p, 'rt', encoding='utf-8') if nom.endswith('.gz') else open(p, encoding='utf-8')
    with f:
        return list(csv.DictReader(f))


def js(nom):
    with open(os.path.join(DOSSIER, nom), encoding='utf-8') as f:
        return json.load(f)


class Donnees:
    def __init__(self):
        meta = js('floors_jour.json')
        self.collecte = D.datetime.strptime(meta['collecte'], '%Y-%m-%dT%H:%M:%SZ')
        self.jour = self.collecte.date()
        self.pieces = []
        for r in lire('catalogue.csv.gz'):
            d = jour(r['release_date'])
            if not d:
                continue
            h = r['release_date'][11:16]
            self.pieces.append({
                'id': r['uuid'], 'serie_id': r['series_uuid'], 'comic': r['kind'] == 'Comic', 'nom': (r['name_display'] or r['name']).strip(),
                'type': r['edition_type'], 'rarete': r['rarity'], 'date': d, 'heure': h or None, 'serie': r['series'].strip(), 'marque': r['brand'].strip(),
                'licence': r['licensor'].strip(), 'tirage': int(nombre(r['tirage'])) if nombre(r['tirage']) else None, 'boutique': nombre(r['store_price']),
                'image': r['image'], 'lien': r['veve_url'], 'floor': nombre(r['floor']), 'ath': nombre(r['ath']), 'atl': nombre(r['atl']),
                'ath_date': r['ath_date'] or None, 'atl_date': r['atl_date'] or None, 'methode': r['drop_method'], 'frais': r['market_fee'],
                'premiere': int(nombre(r['first_available_edition'])) if nombre(r['first_available_edition']) else None, 'boite': r['is_blindbox'] == 'TRUE',
                'saison': r['season'], 'sorti': d <= self.jour})
        # marques mal remplies a la source : on prend la serie, jamais un nom technique
        for p in self.pieces:
            if 'misconfigured' in p['marque'].lower() or not p['marque']:
                p['marque'] = p['serie']
            if 'null' in p['licence'].lower() or not p['licence']:
                p['licence'] = p['marque']
        self.par_id = {p['id']: p for p in self.pieces}
        self.objets = [p for p in self.pieces if not p['comic']]
        self.bd = [p for p in self.pieces if p['comic']]
        self.drops = lire('drops.csv')
        for x in self.drops:
            x['date'] = D.date.fromisoformat(x['date_sortie'])
            if x['uuid'] in self.par_id:
                x['marque'], x['licence'] = self.par_id[x['uuid']]['marque'], self.par_id[x['uuid']]['licence']
        self.hausses = lire('classements.csv')
        self.omi = [(D.date.fromisoformat(x['date']), nombre(x['prix_usd'])) for x in lire('omi.csv') if nombre(x['prix_usd'])]
        self.omi_meta = js('omi.json')
        self.eur = None
        try:
            x = open(os.path.join(DOSSIER, 'eurofxref-daily.xml'), encoding='utf-8').read()
            self.eur = (float(re.search(r"currency='USD' rate='([\d.]+)'", x).group(1)), re.search(r"time='([\d-]+)'", x).group(1))
        except Exception:
            pass
        self._floors()

    def _floors(self):
        """Series de floors du jour : {id: [(jour, valeur ou None)]}, sans les jours suspects."""
        s = defaultdict(list)
        with gzip.open(os.path.join(DOSSIER, 'floors_jour.csv.gz'), 'rt', encoding='utf-8') as f:
            next(f)
            for l in f:
                u, d, v, x = l.rstrip('\n').split(',')
                if x:
                    continue
                s[u].append((d, float(v) if v else None))
        self.series = s

    def a_la_date(self, uid, d):
        """Dernier floor valide connu au jour d (texte AAAA-MM-JJ)."""
        v = None
        for j, x in self.series.get(uid, ()):
            if j > d:
                break
            if x is not None:
                v = x
        return v

    def indice(self, choix, depuis):
        """Indice chaine : moyenne des variations (en log) de chaque piece, base 100 au premier jour."""
        n = (self.jour - depuis).days
        delta, entree = [0.0] * (n + 1), [0] * (n + 1)
        for p in choix:
            prec = None
            debut = None
            for j, v in self.series.get(p['id'], ()):
                if v is None:
                    continue
                k = (D.date.fromisoformat(j) - depuis).days
                if k > n:
                    break
                if prec is not None and k > 0:
                    r = math.log(v / prec)
                    if abs(r) < math.log(20):
                        delta[k] += r
                if debut is None:
                    debut = max(k, 0)
                prec = v
            if debut is not None and debut <= n:
                entree[debut] += 1
        actifs, val, sortie = 0, 0.0, []
        for k in range(n + 1):
            if k and actifs:
                val += delta[k] / actifs
            actifs += entree[k]
            sortie.append((depuis + D.timedelta(k), 100 * math.exp(val)))
        return sortie
