import sys; sys.path.insert(0,'/tmp'); from dec import *; from dec1 import ville
def eclair(s,p,q,seed,ep=5,c='#e8e4ff',br=.35):
    rg=np.random.default_rng(seed); L=np.zeros((s.H,s.W),np.float32)
    def tr(a,b,w,pr):
        P=[np.array(a,float),np.array(b,float)]
        for _ in range(6):
            Q=[P[0]]
            for u,v in zip(P,P[1:]): d=v-u; m=(u+v)/2+np.array([-d[1],d[0]])*rg.uniform(-.17,.17); Q+=[m,v]
            P=Q
        cv2.polylines(L,[np.int32(np.array(P)*8)],False,1. if pr==0 else .6,max(1,int(w)),cv2.LINE_AA,3)
        if pr<2:
            for k in range(8,len(P)-6,7):
                if rg.random()<br: d=P[k]-P[k-1]; an=np.arctan2(d[1],d[0])+rg.choice([-1,1])*rg.uniform(.3,.8); l=rg.uniform(60,230)*(1 if pr==0 else .5); tr(P[k],P[k]+np.array([np.cos(an),np.sin(an)])*l,w*.45,pr+1)
    tr(p,q,ep,0); s.img+=L[...,None]*hx('#ffffff')+bl(L,6)[...,None]*hx(c)*2.2+bl(L,34)[...,None]*hx('#8a6cff')*3.2
def e1885():
    W,H=1160,960; hz=690; s=S(W,H,hz,[(0,'#2b5a86'),(.45,'#e0a45a'),(.85,'#ffd98f'),(1,'#fff0c0')],[(0,'#d8985a'),(.3,'#a8602c'),(1,'#5a2c14')],seed=85)
    s.lueur(W*.62,hz-190,150,150,'#fffbe0',.8); s.lueur(W*.62,hz-190,520,360,'#ffb050',.35)
    rg=np.random.default_rng(4)
    for k,(c,al,hh) in enumerate((('#c98a5a',.7,190),('#8e4a2a',.95,130))):
        M=np.zeros((H,W),np.float32)
        for x0,w in ([(20,330),(820,300)] if k==0 else [(-60,300),(470,150),(930,320)]):
            h=hh*rg.uniform(.75,1.1); P=[(x0-60,hz+5),(x0,hz-h*.45)]
            for t in np.linspace(0,1,9): P.append((x0+w*t*.9+10,hz-h*(1+rg.uniform(-.05,.05))))
            P+=[(x0+w,hz-h*.45),(x0+w+70,hz+5)]; cv2.fillPoly(M,[np.int32(P)],1.,cv2.LINE_AA)
        s.pose(np.broadcast_to(hx(c),s.img.shape)*(.8+.4*noise(W,H,60,18,4,k+2))[...,None],M*al)
    s.sol()
    s.chiffres('1885',1010,W*.5,[(0,'#fff0c8'),(.5,'#e8a860'),(1,'#a85824')],[(0,'#5a2a12'),(1,'#7a3c18')],haut=20,halo='#ffe0a0',hk=.2,tex=.55,tn=(500,14),arete=.5,refl=0)
    s.objet('delo',640,W*.5+30,880,gam=.9,exp=1.2,teinte='#ffce90',tk=.3,bord='#ffe8b8',bk=.8,miroir=0)
    f=noise(W,H,300,120,6,9); d=np.clip(f*1.5-.35,0,1)*np.exp(-((s.y-880)/85)**2)*np.clip((s.x-480)/330,0,1); s.pose(np.broadcast_to(hx('#e8b27a'),s.img.shape),np.clip(d*1.15,0,.94))
    s.fin('e1885',vig=.3,bloom=.15)
def e1955():
    W,H=1160,960; hz=690; s=S(W,H,hz,[(0,'#070618'),(.6,'#2a1e66'),(1,'#7a62d8')],[(0,'#4a3aa0'),(.25,'#1c1550'),(1,'#09071c')],seed=55)
    c=noise(W,H,520,150,6,5); s.img*=(.45+1.0*c)[...,None]; eclair(s,(700,-10),(590,300),3,7); eclair(s,(1010,-10),(930,430),8,3,br=.2)
    ville(s,5,hz,60,170,80,190,'#0e0a2a','#ffd98a',.16); s.sol()
    s.chiffres('1955',1010,W*.5,[(0,'#ffffff'),(.4,'#d4ccff'),(1,'#6a50e0')],[(0,'#1c1260'),(1,'#2c1e84')],haut=20,halo='#a88cff',hk=.6,arete=.8,refl=.7)
    eclair(s,(590,300),(500,420),14,4,br=.6); eclair(s,(590,300),(720,430),19,3,br=.5)
    s.feu((610,868),(1290,1040),10,60,20,120,5,k=.3)
    s.objet('delo',640,W*.5-40,880,gam=.92,exp=1.12,teinte='#b8a8ff',tk=.24,bord='#e8e0ff',bk=1.1,miroir=.35)
    s.points(260,(-30,-60,W,H),(1,2),'#c8c0ff',9,al=(-10,54),k=.26); s.fin('e1955')
def e2015():
    W,H=1160,960; hz=690; s=S(W,H,hz,[(0,'#04182a'),(.5,'#0b5a78'),(.9,'#ff8ab0'),(1,'#ffd0b8')],[(0,'#1a7a94'),(.3,'#0a3248'),(1,'#041522')],seed=15)
    c=noise(W,H,600,70,6,11); s.pose(np.broadcast_to(hx('#ffc0cf'),s.img.shape),np.clip((c-.55)*2,0,1)*np.clip(1-abs(s.y-430)/260,0,1)*.7)
    ville(s,7,hz,160,430,40,95,'#0d4a66','#9ff4ff',.3,.8); ville(s,8,hz,60,240,60,140,'#062a40','#ffb0d8',.3); s.sol()
    for y0,y1,c,k in((120,300,'#ff5a9a',5),(210,330,'#5af0ff',8)):
        rg=np.random.default_rng(k); 
        for i in range(26):
            t=.52+.48*(i+rg.uniform(0,.6))/26; x=W*t; y=y0+(y1-y0)*t; s.lueur(x,y,4+9*t,3+5*t,c,1.3)
    s.chiffres('2015',1010,W*.5,[(0,'#f0ffff'),(.45,'#7af0ff'),(1,'#ff6ab0')],[(0,'#063a54'),(1,'#5a1a52')],haut=40,halo='#6af0ff',hk=.5,arete=.8,refl=.7)
    s.lueur(W*.5,880,330,40,'#4af0ff',.7)
    s.objet('hover',640,W*.5+10,840,gam=.9,exp=1.2,teinte='#c0f8ff',tk=.16,bord='#ffc8e0',bk=1.,rot=4,ombre=.5,miroir=.3)
    s.fin('e2015')
def six():
    W,H=2880,1240; hz=850; s=S(W,H,hz,[(0,'#12060f'),(.45,'#4a1024'),(.8,'#c23a1a'),(1,'#ffa84a')],[(0,'#7a2614'),(.14,'#38101a'),(1,'#10070c')],seed=6,sol_l=.35)
    s.img*=(.7+.6*noise(W,H,900,110,6,4))[...,None]
    M=np.zeros((H,W),np.float32); r=noise(W,8,420,9,6,31)[3]; 
    cv2.fillPoly(M,[np.int32([(0,hz+4)]+[(x,hz-20-150*r[x]) for x in range(0,W,6)]+[(W,hz+4)])],1.,cv2.LINE_AA); s.pose(np.broadcast_to(hx('#2c0a14'),s.img.shape),M)
    P=np.zeros((H,W),np.float32); rg=np.random.default_rng(3)
    for i in range(3): s.lueur(480+960*i,hz,420,230,'#ff6a1a',.5)
    s.sol(); D=[]
    face=[(0,'#ffe9c9'),(.45,'#ffc27a'),(.8,'#ff7a1f'),(1,'#e2460f')]; cote=[(0,'#4a0e14'),(1,'#7a1c14')]
    for i,(t,w) in enumerate((('1985',800),('88',470),('1985',800))): s.chiffres(t,w,480+960*i,face,cote,haut=40,halo='#ff5a12',hk=.45,fuite=(480+960*i-40,hz-30))
    # bande de route
    for i in range(22): 
        x=i*150-40; cv2.fillPoly(P,[np.int32([(x,1168),(x+86,1168),(x+80,1180),(x-8,1180)])],1.,cv2.LINE_AA)
    s.img+=(P*(.4+.5*s.gn))[...,None]*hx('#ffcf8a')*.45
    for i in range(3):
        x=480+960*i
        if i==0: s.feu((x+40,1080),(x+720,1200),14,46,30,120,3); 
        else: s.feu((x+150,1050),(x+800,975),16,34,34,100,4+i); s.lueur(x-20,1112,330,26,'#5af0ff',.55)
    s.objet('delo',720,480-20,1094,gam=.86,exp=1.18,teinte='#ffb27a',tk=.22,bord='#ff9a45',bk=1.)
    s.objet('hover',690,1440-10,1062,gam=.86,exp=1.15,teinte='#ffb27a',tk=.2,bord='#ff9a45',bk=1.,rot=3,ombre=.6)
    s.objet('hover',690,2400-10,1062,gam=.86,exp=1.15,teinte='#ffb27a',tk=.2,bord='#ff9a45',bk=1.,rot=3,ombre=.6)
    s.fin('six',vig=.2,q=84)
if __name__=='__main__':
    for n in sys.argv[1:]: globals()[n]()
