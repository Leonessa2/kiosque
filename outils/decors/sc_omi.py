import sys; sys.path.insert(0,'/tmp'); import dec; from dec import *
dec.F='/tmp/f/Unbounded.ttf'
W,H=2800,1500; hz=1160
s=S(W,H,hz,[(0,'#1d1470'),(.4,'#5a3fd0'),(.75,'#b48cf2'),(1,'#ffc9b8')],[(0,'#8a66e0'),(.35,'#4a32b0'),(1,'#1f1568')],seed=27)
s.points(160,(0,0,W,520),(1,3),'#ffffff',2,k=.8)
n=noise(W,H,520,120,6,8); a=np.clip((n-.45)*2.4,0,1)*np.exp(-((s.y-980)/170)**2); s.pose((hx('#ffe4dc')*(.9+.1*n[...,None])).astype(np.float32),a*.8)
s.lueur(2210,370,520,420,'#ffe9b0',.35); s.sol()
s.chiffres('OMI',2080,W*.46,[(0,'#ffffff'),(.6,'#f3ecff'),(1,'#cbb6ff')],[(0,'#3a1fa8'),(1,'#5a36d0')],haut=10,halo='#ffffff',hk=.25,ep=60,pas=.0022,arete=.3,tex=.04,refl=.5)
print(s.X,s.Y,s.tw,s.th)
s.objet('z_7a11cc10',760,2330,900,gam=.85,exp=1.2,tk=.05,teinte='#fff0d0',bord='#fff6d0',bk=.6,ombre=0,sol=False,proj=(20,16,30,.35))
# pieces d'or : la face du jeton, inclinee, avec sa tranche
im=cv2.imread('/tmp/cand/4134563c').astype(np.float32)/255; x0,y0,R=329.5,435.5,150; N=700
fc=cv2.warpAffine(im,np.float32([[R*2/N,0,x0-R],[0,R*2/N,y0-R]]),(N,N),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_CUBIC)
yy,xx=np.mgrid[0:N,0:N].astype(np.float32); rr=np.hypot(xx-N/2,yy-N/2)/(N/2); fa=np.clip((1-rr)*N/2/1.5,0,1); an=np.arctan2(yy-N/2,xx-N/2)
fc=np.clip(fc[...,::-1],0,1)**1.25; fc*=(.92+.32*np.cos(2*an+.9)[...,None]*np.clip((rr-.2),0,1)[...,None]); fc=np.where((rr>.94)[...,None],hx('#ffdf7a')*(.75+.35*np.cos(an+2.2)[...,None]),fc); fc=np.clip(fc,0,1.2).astype(np.float32)
def piece(cx,cy,d,e,rot,ep,ang=0,som=.55):
    """d diametre, e aplatissement 0..1, rot rotation ecran, ep epaisseur (decalage de la tranche)"""
    c,sn=np.cos(np.radians(rot)),np.sin(np.radians(rot)); q=d/N; ca,sa=np.cos(np.radians(ang)),np.sin(np.radians(ang))
    A=np.array([[c,-sn],[sn,c]])@np.array([[1,0],[0,e]])@np.array([[ca,-sa],[sa,ca]])*q
    def M(dx,dy): t=np.array([cx+dx,cy+dy])-A@np.array([N/2,N/2]); return np.float32(np.hstack([A,t[:,None]]))
    n=np.array([-sn,c]); n=n if n[1]>0 else -n
    B=np.zeros((H,W),np.float32); e2=cv2.warpAffine(fa,M(0,0),(W,H))
    sh=bl(cv2.warpAffine(fa,M(n[0]*ep+18,n[1]*ep+20),(W,H)),16); s.img*=1-(sh*som)[...,None]
    for k in range(0,int(ep),2): B=np.maximum(B,cv2.warpAffine(fa,M(n[0]*k,n[1]*k),(W,H)))
    u=((s.x-cx)*c+(s.y-cy)*sn)/(d/2); strie=.78+.22*np.sin(np.arcsin(np.clip(u,-.999,.999))*70); lum=.45+.75*np.exp(-((u+.35)/.4)**2)+.25*np.exp(-((u-.7)/.2)**2)
    s.pose((hx('#e39a1c')*(lum*strie)[...,None]).astype(np.float32),B); s.pose(cv2.warpAffine(fc,M(0,0),(W,H),flags=cv2.INTER_AREA),e2)
def pile(cx,yb,n,d,e=.3,ep=34,sd=0):
    r=np.random.default_rng(sd)
    for i in range(n): piece(cx+r.uniform(-9,9),yb-i*ep,d,e,r.uniform(-1.2,1.2),ep-3,r.uniform(0,360),som=.0 if i else .5)
pile(300,1300,7,330,sd=1); pile(640,1370,4,340,sd=2); pile(2440,1330,6,350,sd=3); pile(2060,1390,3,350,sd=4); pile(1000,1420,2,340,sd=6)
piece(1420,1190,520,.97,-9,46,0,.6)
piece(1770,1420,300,.42,14,34,40)
for x,y,d,e,r,g in[(1180,330,130,.75,30,20),(1530,170,96,.5,-40,70),(860,250,84,.85,12,10),(520,520,120,.6,55,200)]: piece(x,y,d,e,r,d*.09,g,0)
s.points(26,(100,900,W-100,1400),(2,4),'#fff2b0',3,k=1.2)
s.fin('omi',bas=('#1f1568',.94),vig=.15,bloom=.14,seuil=.88)
