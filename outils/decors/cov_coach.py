import sys; sys.path.insert(0,'/tmp'); import dec; from dec import *
X='/tmp/f/BigShouldersDisplay.ttf'
def base(mot,w,ciel,soleil,piste,face,cote,sd=3,haut=0,W=1500,H=1000):
    dec.F=X; hz=760; s=S(W,H,hz,ciel,[(0,piste[0]),(.35,piste[1]),(1,piste[2])],seed=sd,sol_l=.35)
    r=np.hypot(s.x-W*.5,s.y-430); m=np.clip((350-r)/2,0,1); s.lueur(W*.5,430,560,460,soleil[0],.3); s.pose(ramp(np.clip((s.y-80)/700,0,1),[(0,soleil[0]),(1,soleil[1])]),m)
    rg=np.random.default_rng(sd); m=((s.y>hz-96)&(s.y<hz)).astype(np.float32); s.pose(np.broadcast_to(hx(ciel[0][1])*.8,s.img.shape).astype(np.float32),m); L=np.zeros((H,W),np.float32)
    for _ in range(2600): cv2.circle(L,(int(rg.uniform(0,W)),int(hz-90+rg.integers(0,8)*11.5)),3,float(rg.uniform(.15,.8)),-1,cv2.LINE_AA)
    s.img+=(L*.35)[...,None]*hx('#ffe6b0'); s.sol(); G=np.zeros((H,W),np.float32)
    for i in range(-9,10):
        x0=W*.5+i*140; x1=W*.5+i*300; cv2.fillConvexPoly(G,np.int32([[x0-2,hz],[x0+2,hz],[x1+8,H],[x1-8,H]]),1.,cv2.LINE_AA)
    s.pose(np.broadcast_to(hx('#fff4e4'),s.img.shape),G*.92*s.ma)
    s.chiffres(mot,w,W*.5,face,cote,haut=haut+6,halo='#fff0c0',hk=.2,ep=46,pas=.0024,arete=.3,tex=.05,refl=.35); return s
P=('#e0602f','#c4481f','#8f2c12'); PB=('#4a78e0','#2a52b8','#142a70'); PV=('#a04ac0','#7a2a9a','#3f1258'); PN=('#3aa86a','#1f7a4a','#0b3a24')
blanc=[(0,'#ffffff'),(.55,'#fff3dc'),(1,'#ffd9a0')]
K=dict(gam=.86,exp=1.16,tk=.04,teinte='#ffe6c0',bord='#fff0d0',bk=.6,proj=(20,14,18,.45)); f=lambda s,n:(s.fin('t-'+n,vig=.12,bloom=.08,seuil=.92),print(n))
s=base('LAP 1',1080,[(0,'#07352e'),(.6,'#0f6a55'),(1,'#3fae7e')],('#fff0c4','#ff9a3c'),P,blanc,[(0,'#0a2e28'),(1,'#0e4238')],4); s.objet('z_ad62bc36',440,820,965,sl=180,**K); f(s,'debut')
s=base('SETS',1180,[(0,'#3a0f4a'),(.6,'#8a2a7a'),(1,'#ff8a8a')],('#ffe0b0','#ff6a5a'),PV,blanc,[(0,'#2a0a38'),(1,'#3f1250')],5)
for i,(n,x,w) in enumerate([('z_c74cbe94',1190,440),('z_146ac2a6',290,330),('z_3ed4ad66',520,150)]): 
    try: s.objet(n,w,x,970,sl=int(w*.42),**K)
    except Exception as ex: print(ex)
s.objet('z_92635283',400,810,975,sl=160,**K); f(s,'sets')
s=base('MINT #1',1380,[(0,'#071a4a'),(.6,'#1f4ab0'),(1,'#7ab8ff')],('#fff6d0','#ffc040'),P,[(0,'#fff6b0'),(.5,'#ffd43a'),(1,'#f0a010')],[(0,'#0a1a4a'),(1,'#12286a')],6); s.objet('z_f1bb37cc',620,800,965,sl=170,**K); f(s,'mint')
s=base('CHECK',1260,[(0,'#5a1a0a'),(.6,'#d0561f'),(1,'#ffc06a')],('#fffbe0','#ffe08a'),PN,blanc,[(0,'#4a1408'),(1,'#6a2210')],7); s.objet('z_3facefe2',400,1080,970,sl=170,**K); s.objet('z_258379d9',300,430,975,sl=90,**K); f(s,'bilan')
s=base('DRILLS',1260,[(0,'#071a4a'),(.6,'#1f4ab0'),(1,'#7ab8ff')],('#fff6d0','#ffc040'),PB,blanc,[(0,'#0a1a4a'),(1,'#12286a')],8); s.objet('z_67d718f3',470,760,970,sl=160,**K); f(s,'exos')
s=base('TEST',1100,[(0,'#07352e'),(.6,'#0f6a55'),(1,'#3fae7e')],('#fff0c4','#ff9a3c'),P,[(0,'#fff6b0'),(.5,'#ffd43a'),(1,'#f0a010')],[(0,'#0a2e28'),(1,'#0e4238')],9); s.objet('z_a709645b',640,760,970,sl=240,**K); f(s,'test')
