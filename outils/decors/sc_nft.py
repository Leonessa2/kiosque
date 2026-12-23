import sys; sys.path.insert(0,'/tmp'); import dec; from dec import *
dec.F='/tmp/f/DelaGothicOne.ttf'
W,H=2800,1560; hz=1180
s=S(W,H,hz,[(0,'#020308'),(.6,'#070d1d'),(1,'#123a5a')],[(0,'#0f2f48'),(.3,'#081420'),(1,'#020306')],seed=19)
rg=np.random.default_rng(7)
# chaine de blocs au loin
def cube(x,y,t,c,al,ang=.5):
    p=lambda a,b,z:(x+(a-b)*t*.87,y+(a+b)*t*.42-z*t)
    f=[([(0,0,1),(1,0,1),(1,1,1),(0,1,1)],1.),([(0,1,0),(1,1,0),(1,1,1),(0,1,1)],.45),([(1,0,0),(1,1,0),(1,1,1),(1,0,1)],.68)]
    for q,l in f:
        M=np.zeros((H,W),np.float32); P=np.int32([p(*v) for v in q]); cv2.fillConvexPoly(M,P,1.,cv2.LINE_AA); s.pose((np.broadcast_to(hx(c),s.img.shape)*l).astype(np.float32),M*al)
        E=np.zeros((H,W),np.float32); cv2.polylines(E,[P],True,1.,2,cv2.LINE_AA); s.img+=E[...,None]*hx('#7adfff')*.5*al
s.sol(); s.lueur(W*.5,760,900,520,'#1a7ac0',.4)
def iris(s,fc,t):
    h=(s.x/W*1.6+t*.55+.10*np.sin(s.x/170+t*5)); a=np.stack([.5+.5*np.cos(6.283*(h+o)) for o in(0,.33,.67)],-1); return (.30+.80*a*np.array([1.,.85,1.15],np.float32)).astype(np.float32)*(.8+.3*(1-t))[...,None]
s.chiffres('NFT',2160,W*.5,[(0,'#ffffff'),(1,'#88ccff')],[(0,'#05080f'),(1,'#0c1a2c')],haut=70,halo='#4ab8ff',hk=.3,ep=60,pas=.0022,arete=.8,tex=.0,refl=.75,masque=iris)
print(s.X,s.Y,s.tw,s.th)
k=dict(gam=.95,exp=1.15,tk=.0,bord='#bff0ff')
s.objet('z_c93849cb',340,330,1330,bk=.7,proj=(20,10,24,.5),sl=170,rot=0,**k)
s.objet('z_c93849cb',230,2540,1250,bk=.7,proj=(20,10,24,.5),sl=110,**k)
s.lueur(W*.5,1200,420,340,'#28c8ff',.5)
s.objet('z_ad5b7ae1',540,W*.5,1480,bk=.9,proj=(0,10,40,.5),sl=300,miroir=.6,**k)
s.points(240,(100,150,W-100,1400),(1,3),'#9fe6ff',5,k=.8)
s.fin('nft',bas=('#020306',.94),vig=.3)
