import sys; sys.path.insert(0,'/tmp'); from dec import *
def ville(s,seed,y0,hmin,hmax,wmin,wmax,c,fen,dens,al=1.):
    rg=np.random.default_rng(seed); M=np.zeros((s.H,s.W),np.float32); L=np.zeros((s.H,s.W),np.float32); x=-20
    while x<s.W:
        w=int(rg.uniform(wmin,wmax)); h=int(rg.uniform(hmin,hmax)); cv2.rectangle(M,(x,y0-h),(x+w,y0),1.,-1)
        if rg.random()<.4: cv2.rectangle(M,(x+w//3,y0-h-int(h*.12)),(x+2*w//3,y0-h),1.,-1)
        if rg.random()<.3: cv2.line(M,(x+w//2,y0-h-int(h*.3)),(x+w//2,y0-h),1.,3)
        g=max(9,int(wmin*.16))
        for yy in range(y0-h+g,y0-g,int(g*1.5)):
            for xx in range(x+g,x+w-g//2,g):
                if rg.random()<dens: cv2.rectangle(L,(xx,yy),(xx+g//2,yy+int(g*.7)),float(rg.uniform(.35,1)),-1)
        x+=w+int(rg.uniform(-4,wmin*.18))
    s.pose(np.broadcast_to(hx(c),s.img.shape),M*al); s.img+=(L*M*al)[...,None]*hx(fen)
def spidey():
    W,H=1480,1160; hz=880; s=S(W,H,hz,[(0,'#0d0a35'),(.35,'#3a1470'),(.68,'#c22a7c'),(.9,'#ff7a6a'),(1,'#ffc58a')],[(0,'#4a1a55'),(.2,'#230c3a'),(1,'#120726')],seed=21)
    s.lueur(W*.5,hz,W*.45,300,'#ff8a5a',.35); cl=noise(W,H,500,90,5,4); s.img*=(.8+.4*cl)[...,None]
    ville(s,3,hz,150,430,70,130,'#8a2a78','#ffd59a',.10,.75); ville(s,9,hz,110,360,80,170,'#4a1660','#ffcf7a',.22,.92); s.sol()
    pts=lambda s,f,t: f*(1-.34*np.clip(1-np.hypot((s.x%16)-8,(s.y%16)-8)/(2.0+5.2*t),0,1)[...,None]**.4)
    s.chiffres('1962',1290,W*.5,[(0,'#fff6dc'),(.4,'#ffd87a'),(.75,'#ff9a5a'),(1,'#ff4a7a')],[(0,'#5a0a3a'),(1,'#8a1244')],haut=205,halo='#ff3a8a',hk=.35,masque=pts,arete=.55,fuite=(W*.5,hz-60),pied=28)
    ville(s,31,hz+6,110,265,90,210,'#1d0a38','#ffd27a',.30)
    # toiles
    T=np.zeros((H,W),np.float32); rg=np.random.default_rng(5)
    for a,b,q in([(1330,-10),(1105,400),60],[(1420,-10),(1135,430),90],[(-10,120),(330,470),70],[(-10,250),(330,520),50]):
        p=np.array([[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t+q*4*t*(1-t)*.5] for t in np.linspace(0,1,50)]); cv2.polylines(T,[np.int32(p*8)],False,.9,2,cv2.LINE_AA,3)
    s.img+=(T*.75)[...,None]*hx('#ffe9f2')
    s.objet('spidey',860,W*.5,1090,gam=.86,exp=1.22,teinte='#ffb0d0',tk=.12,bord='#ffb39a',bk=1.,proj=(20,26,20,.55),sl=360)
    s.fin('s1962',bas=('#1a0b33',.86))
def iron():
    W,H=1080,1160; hz=900; s=S(W,H,hz,[(0,'#12030a'),(.5,'#3c0713'),(1,'#a3121f')],[(0,'#5a0a14'),(.25,'#27060c'),(1,'#14040a')],seed=33)
    # arc lumineux
    r=np.hypot(s.x-W/2,s.y-430); 
    for R,w,k in((405,5,1.),(372,2,.5),(440,16,.28),(500,2,.28)): 
        th=np.arctan2(s.y-430,s.x-W/2); seg=1. if w==5 else (np.sin(th*(36 if w>5 else 12))>-.2)
        s.img+=(np.exp(-((r-R)/w)**2)*k*seg)[...,None]*hx('#c8f4ff')
    s.img+=(np.exp(-((r-405)/46)**2)*.42)[...,None]*hx('#38c8ff'); s.lueur(W/2,430,330,330,'#5ad8ff',.42); s.sol()
    s.chiffres('1963',960,W*.5,[(0,'#ff6a5a'),(.12,'#e0182c'),(.52,'#b00a20'),(.56,'#ff4a4a'),(1,'#7a0416')],[(0,'#3a0008'),(1,'#5a0410')],haut=105,halo='#ff2030',hk=.2,tex=.06,arete=.8,refl=.55)
    s.objet('iron',560,W*.5,1072,gam=.9,exp=1.22,teinte='#ffd27a',tk=.1,bord='#a8ecff',bk=1.1,proj=(18,20,18,.6),sl=170)
    e=s.points(150,(60,200,W-60,1010),(1,3),'#ffb648',8,al=(5,-26)); s.img+=bl(e,7)[...,None]*hx('#ff7a1a')*1.4
    s.fin('s1963',bas=('#1c060c',.86))
def r2():
    W,H=1480,1160; hz=880; vx,vy=W*.5,430; s=S(W,H,hz,[(0,'#040516'),(.6,'#0a1250'),(1,'#1f46d0')],[(0,'#142a9a'),(.2,'#0a1250'),(1,'#050825')],seed=44)
    rg=np.random.default_rng(2); L=np.zeros((H,W),np.float32)
    for _ in range(900):
        a=rg.uniform(0,2*np.pi); d=rg.uniform(60,1000); l=d*rg.uniform(.05,.42); b=float(rg.uniform(.15,1)*min(1,d/420)); u=np.array([np.cos(a),np.sin(a)]); p=np.array([vx,vy]); cv2.line(L,tuple(np.int32((p+u*d)*8)),tuple(np.int32((p+u*(d+l))*8)),b,1 if d<500 else 2,cv2.LINE_AA,3)
    s.img+=L[...,None]*hx('#d8e6ff')+bl(L,8)[...,None]*hx('#4a78ff')*1.1; s.lueur(vx,vy,300,240,'#9ac0ff',.5); s.sol()
    G=np.zeros((H,W),np.float32)
    for i in range(-14,15): cv2.line(G,(int(vx+i*62),hz),(int(vx+i*330),H+40),.6,2,cv2.LINE_AA)
    s.img+=(G*s.ma*(1-s.g)**.6*.4)[...,None]*hx('#6a96ff')
    s.chiffres('1977',1260,W*.5,[(0,'#f4f9ff'),(.4,'#a9c8ff'),(.75,'#5a86ff'),(1,'#2a48d8')],[(0,'#101c70'),(1,'#1a30a8')],haut=150,halo='#5a8aff',hk=.5,arete=.6,refl=.6)
    s.objet('r2',420,W*.5,1090,gam=.92,exp=1.2,teinte='#ffd890',tk=.08,bord='#cfe0ff',bk=1.1,proj=(24,18,22,.6),sl=190,miroir=.4)
    s.fin('s1977',bas=('#070b2e',.86))
def batman():
    W,H=1080,1160; hz=930; s=S(W,H,hz,[(0,'#05070c'),(.5,'#131a26'),(1,'#3a4557')],[(0,'#2a323f'),(.3,'#10141b'),(1,'#07090d')],seed=55)
    mx,my,R=W*.5,330,330; r=np.hypot(s.x-mx,s.y-my); cr=noise(W,H,170,170,5,6); m=np.clip((R-r)/2.5,0,1); s.lueur(mx,my,620,560,'#f2d774',.32)
    s.pose((hx('#ffeeb0')*(.80+.28*cr[...,None])),m)
    c=noise(W,H,620,80,6,18); a=np.clip((c-.42)*2.6,0,1)*np.clip((s.y-250)/300,0,1)*.9; s.pose(np.broadcast_to(hx('#0c1119'),s.img.shape),a)
    ville(s,14,hz,120,330,50,120,'#0a0e15','#f4d75a',.05); s.sol()
    s.objet('batman2',800,W*.5+6,1115,gam=1.32,exp=.86,teinte='#9fb4d8',tk=.25,bord='#ffe9a0',bk=1.1,proj=(0,0,1,0),ombre=0,sol=False)
    f=noise(W,H,520,130,5,23); s.pose(np.broadcast_to(hx('#4a566b'),s.img.shape),np.clip(f*np.exp(-((s.y-900)/190)**2)*1.1,0,1)); t=np.clip((s.y-hz)/14,0,1); s.pose(s.sg*.9,t)
    s.chiffres('1939',980,W*.5,[(0,'#fff0a0'),(.35,'#ffc928'),(.8,'#c07c08'),(1,'#5a3804')],[(0,'#2e1e02'),(1,'#1a1102')],haut=-60,halo='#000000',hk=0,arete=.8,refl=.6,tex=.25,tn=(120,160))
    p=s.points(420,(-60,-60,W,H),(1,2),'#b8c8e4',9,al=(-14,62),k=.30)
    s.fin('s1939',bas=('#0a0c11',.86),vig=.45)
def bond():
    W,H=1480,1160; hz=800; s=S(W,H,hz,[(0,'#02140f'),(.5,'#0a4334'),(1,'#5fcfa4')],[(0,'#2f8a6a'),(.18,'#0e3b2d'),(1,'#04170f')],seed=66)
    rg=np.random.default_rng(12)
    for k,(c,al,h0,h1,n) in enumerate((('#2f8f72',.55,240,420,34),('#12573f',.8,220,470,26),('#062a1e',1.,120,360,22))):
        M=np.zeros((H,W),np.float32)
        for i in range(n):
            x=(i+.5+rg.uniform(-.45,.45))*W/n; h=rg.uniform(h0,h1); 
            if k==2 and abs(x-W/2)<W*.30: h*=.45
            w=h*.2
            for j in range(9): 
                t=j/9; yy=hz+12-h*(1-t*.94); q=w*(.16+t*1.); cv2.fillPoly(M,[np.int32([(x,yy-h*.09),(x-q,yy+h*.11),(x-q*.35,yy+h*.07),(x+q*.35,yy+h*.07),(x+q,yy+h*.11)])],1.,cv2.LINE_AA)
        s.pose(np.broadcast_to(hx(c),s.img.shape),M*al)
        if k<2: s.pose(np.broadcast_to(hx('#7fe0ba'),s.img.shape),np.clip(noise(W,H,600,140,5,70+k)*np.exp(-((s.y-hz)/170)**2)*.6,0,1))
    s.sol()
    s.chiffres('007',1130,W*.5,[(0,'#ffffff'),(.42,'#c4ece0'),(.52,'#4f8f7e'),(.6,'#e6fff6'),(1,'#5aa48e')],[(0,'#07281e'),(1,'#0b3a2b')],haut=60,halo='#a8ffe0',hk=.3,tex=.05,arete=.7,refl=.6)
    s.pose(np.broadcast_to(hx('#9ff0d0'),s.img.shape),np.clip(noise(W,H,700,120,5,81)*np.exp(-((s.y-hz-10)/80)**2)*.5,0,1))
    s.objet('db5',1010,W*.5+10,1070,gam=.86,exp=1.16,teinte='#c8fff0',tk=.14,bord='#e8fff8',bk=.9,proj=(20,10,26,.6))
    s.fin('s007',bas=('#05180f',.88))
if __name__=='__main__':
    for n in sys.argv[1:]: globals()[n]()
