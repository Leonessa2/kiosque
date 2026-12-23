"""Construit les sites dans dist/. Usage : construire.py [--telecharger] [site ...]"""
import importlib.util, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'outils'))
import donnees

SITES = ['tracker', 'market', 'guide', 'nft', 'coach', 'news', 'omi', 'mightys']
if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--telecharger' in sys.argv:
        donnees.telecharger()
    t = time.time()
    d = donnees.Donnees()
    for s in args or SITES:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sites', s))
        spec = importlib.util.spec_from_file_location('rendu_' + s, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sites', s, 'rendu.py'))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m.rendre(d)
    print(f'{time.time() - t:.0f} s')
