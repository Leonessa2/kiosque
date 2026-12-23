"""Construit les sites dans dist/. Usage : construire.py [--telecharger] [site ...]"""
import importlib.util, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'outils'))
import donnees, flux

SITES = ['tracker', 'market', 'guide', 'nft', 'coach', 'news', 'omi', 'mightys']
if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--telecharger' in sys.argv:
        donnees.telecharger()
        flux.telecharger(donnees.DOSSIER)
    t = time.time()
    d = donnees.Donnees()
    d.flux = [x for x in flux.charger(donnees.DOSSIER) if x['d'] <= d.jour.isoformat()]
    for s in args or SITES:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sites', s))
        spec = importlib.util.spec_from_file_location('rendu_' + s, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sites', s, 'rendu.py'))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m.rendre(d)
        # chaque site a ses propres modules : on oublie ceux du precedent
        dossier = sys.path.pop(0)
        for n in [n for n, x in sys.modules.items() if (getattr(x, '__file__', None) or '').startswith(dossier + os.sep)]:
            del sys.modules[n]
    print(f'{time.time() - t:.0f} s')
