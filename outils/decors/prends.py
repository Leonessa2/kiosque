import sys,os,subprocess;sys.path.insert(0,'/home/claude/kiosque/outils')
from donnees import Donnees
from concurrent.futures import ThreadPoolExecutor
d=Donnees(); ids=sys.argv[1:]
def g(i):
    p=next((p for p in d.objets if p['id'].startswith(i)),None); o='/tmp/cand/'+i
    if not os.path.exists(o): subprocess.run(['curl','-sf','-o',o,p['image']])
    return i,p['nom']
for i,n in ThreadPoolExecutor(8).map(g,ids): print(i,n,os.path.exists('/tmp/cand/'+i))
