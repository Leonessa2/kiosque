import sys; sys.path.insert(0,'/tmp'); from dec import *
# pieces d'or : la face du jeton, inclinee, avec sa tranche
im=cv2.imread('/tmp/cand/4134563c').astype(np.float32)/255; x0,y0,R=329.5,435.5,150; N=700
fc=cv2.warpAffine(im,np.float32([[R*2/N,0,x0-R],[0,R*2/N,y0-R]]),(N,N),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_CUBIC)
yy,xx=np.mgrid[0:N,0:N].astype(np.float32); rr=np.hypot(xx-N/2,yy-N/2)/(N/2); fa=np.clip((1-rr)*N/2/1.5,0,1); an=np.arctan2(yy-N/2,xx-N/2)
fc=np.clip(fc[...,::-1],0,1)**1.25; fc*=(.92+.32*np.cos(2*an+.9)[...,None]*np.clip((rr-.2),0,1)[...,None]); fc=np.where((rr>.94)[...,None],hx('#ffdf7a')*(.75+.35*np.cos(an+2.2)[...,None]),fc); fc=np.clip(fc,0,1.2).astype(np.float32)
def piece(s,cx,cy,d,e,rot,ep,ang=0,som=.55):
    """d diametre, e aplatissement 0..1, rot rotation ecran, ep epaisseur (decalage de la tranche)"""
    c,sn=np.cos(np.radians(rot)),np.sin(np.radians(rot)); q=d/N; ca,sa=np.cos(np.radians(ang)),np.sin(np.radians(ang))
    A=np.array([[c,-sn],[sn,c]])@np.array([[1,0],[0,e]])@np.array([[ca,-sa],[sa,ca]])*q
    def M(dx,dy): t=np.array([cx+dx,cy+dy])-A@np.array([N/2,N/2]); return np.float32(np.hstack([A,t[:,None]]))
    n=np.array([-sn,c]); n=n if n[1]>0 else -n
    B=np.zeros((s.H,s.W),np.float32); e2=cv2.warpAffine(fa,M(0,0),(s.W,s.H))
    sh=bl(cv2.warpAffine(fa,M(n[0]*ep+18,n[1]*ep+20),(s.W,s.H)),16); s.img*=1-(sh*som)[...,None]
    for k in range(0,int(ep),2): B=np.maximum(B,cv2.warpAffine(fa,M(n[0]*k,n[1]*k),(s.W,s.H)))
    u=((s.x-cx)*c+(s.y-cy)*sn)/(d/2); strie=.78+.22*np.sin(np.arcsin(np.clip(u,-.999,.999))*70); lum=.45+.75*np.exp(-((u+.35)/.4)**2)+.25*np.exp(-((u-.7)/.2)**2)
    s.pose((hx('#e39a1c')*(lum*strie)[...,None]).astype(np.float32),B); s.pose(cv2.warpAffine(fc,M(0,0),(s.W,s.H),flags=cv2.INTER_AREA),e2)
def pile(s,cx,yb,n,d,e=.3,ep=34,sd=0):
    r=np.random.default_rng(sd)
    for i in range(n): piece(s,cx+r.uniform(-9,9),yb-i*ep,d,e,r.uniform(-1.2,1.2),ep-3,r.uniform(0,360),som=.0 if i else .5)
