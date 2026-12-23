import sys; sys.path.insert(0,'/tmp'); import dec; from dec import *
X='/tmp/f/DelaGothicOne.ttf'
def iris(ph,am=.8):
    def g(s,fc,t):
        h=(s.x/s.W*1.6+t*.55+ph+.10*np.sin(s.x/110+t*5)); a=np.stack([.5+.5*np.cos(6.283*(h+o)) for o in(0,.33,.67)],-1); return (.30+am*a*np.array([1.,.85,1.15],np.float32)).astype(np.float32)*(.8+.3*(1-t))[...,None]
    return g
def base(mot,w,haut,ph,c='#1a7ac0',sd=3):
    dec.F=X; W,H=1500,1000; hz=760; s=S(W,H,hz,[(0,'#020308'),(.6,'#070d1d'),(1,'#123a5a')],[(0,'#0f2f48'),(.3,'#081420'),(1,'#020306')],seed=sd); s.sol(); s.lueur(W*.5,540,520,330,c,.4)
    s.chiffres(mot,w,W*.5,[(0,'#ffffff'),(1,'#88ccff')],[(0,'#05080f'),(1,'#0c1a2c')],haut=haut,halo=c,hk=.35,ep=48,pas=.0026,arete=.8,tex=0,refl=.7,masque=iris(ph)); return s
K=dict(gam=.95,exp=1.15,tk=0,bord='#bff0ff',bk=.8)
def f(s,n): s.points(110,(60,60,1440,900),(1,2),'#9fe6ff',5,k=.8); s.fin('b-'+n,vig=.25); print(n)
s=base('OWN',1200,30,.1); s.objet('z_955b5afd',560,750,965,proj=(16,10,18,.5),sl=230,miroir=.4,**K); f(s,'own')
s=base('CHAIN',1360,150,.45,sd=4)
for x,w,y in[(200,230,900),(480,260,930),(790,290,960),(1120,260,930),(1370,210,895)]: s.objet('z_c93849cb',w,x,y,proj=(12,8,14,.4),sl=int(w*.42),miroir=.4,**K)
f(s,'chain')
s=base('BURN',1300,20,.72,'#ff5a1a',sd=5); s.feu((-40,985),(1540,985),60,70,300,380,k=.35); s.objet('mg_febe115c',470,750,970,proj=(16,10,18,.5),sl=170,miroir=.3,**{**K,'bord':'#ffc080'}); f(s,'burn')
s=base('A TO Z',1300,30,.3,'#7a3af0',sd=6); s.objet('z_ad5b7ae1',420,750,965,proj=(0,8,26,.5),sl=170,miroir=.6,**K); f(s,'az')
