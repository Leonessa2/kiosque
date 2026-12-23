import sys; sys.path.insert(0,'/tmp'); import dec; from dec import *
dec.F='/tmp/f/TitanOne.ttf' if 0 else '/tmp/f/AlfaSlabOne.ttf'
W,H=2800,1560; hz=1180
s=S(W,H,hz,[(0,'#2fa4ee'),(.5,'#7fd0f7'),(1,'#e6f7ea')],[(0,'#8ccf5a'),(.4,'#57ab3c'),(1,'#2f7f33')],seed=6,sol_l=0)
# nuages
def nuage(cx,cy,w,h,sd,a):
    n=noise(W,H,260,190,6,sd); m=np.exp(-(((s.x-cx)/w)**2+((s.y-cy)/h)**2)*1.2); d=np.clip((n*.9+m*1.25-1.12)*3.2,0,1)*a; d=bl(d,2); v=np.clip((s.y-cy)/h*.9+n*.7-.25,0,1); c=hx('#ffffff')*(1-v[...,None])+hx('#c9e2f2')*v[...,None]; s.pose(np.clip(c,0,1).astype(np.float32),d)
for a in[(420,520,520,170,1,1),(2380,300,560,170,2,1),(1500,150,420,90,3,.8),(2100,760,600,120,4,.9),(120,880,480,120,5,.9),(1050,860,460,100,7,.8)]: nuage(*a)
# montagnes
def mont(y0,amp,sx,sd,c1,c2,neige=0):
    r=np.random.default_rng(sd); xs=np.arange(W); l=np.zeros(W); a=1
    for i in range(7): n=int(W/sx*2**i)+3; l+=a*np.interp(xs,np.linspace(0,W,n),r.random(n)); a*=.5
    l=(l-l.min())/(l.max()-l.min()); top=y0-amp*l; m=np.clip((s.y-top[None])/2,0,1)*(s.y<hz+40); t=np.clip((s.y-top[None])/amp,0,1); n=noise(W,H,150,60,6,sd+3); c=ramp(np.clip(t*.8+n*.3,0,1),[(0,c1),(1,c2)])*(.86+.28*n)[...,None]
    if neige: k=np.clip((neige-(s.y-(y0-amp))/amp-n*.35)*7,0,1); c=c*(1-k[...,None])+k[...,None]*.97
    s.pose(c.astype(np.float32),m)
mont(1130,470,900,3,'#8fb7d8','#a9d0df',.42); mont(1190,300,620,8,'#5f9bb0','#8cc3b0',0); 
s.img=s.img*1; s.sol()
s.chiffres('GUIDE',2240,W*.5,[(0,'#fff6d6'),(.5,'#ffe08a'),(1,'#ffb53a')],[(0,'#c2541a'),(1,'#d96a20')],haut=-40,halo='#ffffff',hk=.3,ep=56,pas=.002,arete=.5,tex=.05,refl=0)
print(s.X,s.Y,s.tw,s.th)
# colline avant
top=hz+70+60*np.sin(np.arange(W)/W*3.1+.2)-40; gz=noise(W,H,40,26,5,31); m=np.clip((s.y-top[None]-gz*14)/3,0,1); c=ramp(np.clip((s.y-top[None])/360,0,1),[(0,'#9ddc58'),(.3,'#63b83e'),(1,'#2d8436')])*(.78+.42*gz)[...,None]; s.pose(c.astype(np.float32),m)
P=np.zeros((H,W),np.float32); pts=[]
for t in np.linspace(0,1,60): y=H-(H-top.min()-20)*t; x=1400+330*np.sin(t*5.2)*(1-t*.7)+120*t; pts.append((x,y,190*(1-t)**1.3+14))
for (x,y,w),(x2,y2,w2) in zip(pts,pts[1:]): cv2.fillConvexPoly(P,np.int32([[x-w,y],[x+w,y],[x2+w2,y2],[x2-w2,y2]]),1.)
P=bl(P,3); s.pose((hx('#f2d9a0')*(.85+.25*gz[...,None])).astype(np.float32),P)
s.objet('z_f24a2d80',470,2330,760,gam=.85,exp=1.12,teinte='#fff6e0',tk=.03,bord='#ffffff',bk=.35,ombre=0,sol=False,rot=-4,proj=(0,0,1,0))
k=dict(gam=.84,exp=1.12,tk=.05,teinte='#fff2cc',bord='#fff8e0',bk=.6,sol=False,ombre=.5)
s.objet('z_5ba650f9',250,2080,1400,proj=(24,14,20,.35),sl=110,**k)
s.objet('z_ad62bc36',470,690,1460,proj=(26,16,22,.4),sl=170,**k)
s.objet('z_eb33b179',420,1890,1490,proj=(20,14,20,0),sl=210,**k) if 0 else None
s.objet('z_60419d53',240,2560,1330,proj=(0,0,1,0),sl=60,**k) if 0 else None
s.fin('guide',vig=.0,bloom=.08,seuil=.9)
