import sys; sys.path.insert(0,'/tmp'); import dec; from dec import *
X='/tmp/f/AlfaSlabOne.ttf'; W,H=1500,1000
def base(mot,w,ciel,mt,herbe,face,cote,sd=3,haut=0):
    dec.F=X; hz=760; s=S(W,H,hz,ciel,[(0,herbe[0]),(1,herbe[2])],seed=sd,sol_l=0)
    for cx,cy,ww,h,q in[(230+sd*37%300,190,280,95,1),(1180-sd*53%260,250,300,85,2),(760,120,220,50,3)]:
        n=noise(W,H,150,110,6,sd*7+q); m=np.exp(-(((s.x-cx)/ww)**2+((s.y-cy)/h)**2)*1.2); d=bl(np.clip((n*.9+m*1.25-1.12)*3.2,0,1),1.6); v=np.clip((s.y-cy)/h*.9+n*.7-.25,0,1); s.pose((hx('#ffffff')*(1-v[...,None])+hx(ciel[1][1])*v[...,None]).astype(np.float32),d)
    for y0,amp,sx,k,c in((720,270,480,1,mt[0]),(765,150,330,2,mt[1])):
        r=np.random.default_rng(sd*3+k); xs=np.arange(W); l=np.zeros(W); a=1
        for i in range(7): N=int(W/sx*2**i)+3; l+=a*np.interp(xs,np.linspace(0,W,N),r.random(N)); a*=.5
        l=(l-l.min())/(l.max()-l.min()); top=y0-amp*l; m=np.clip((s.y-top[None])/2,0,1)*(s.y<hz+30); n=noise(W,H,90,40,6,sd+k); s.pose((np.broadcast_to(hx(c),s.img.shape)*(.86+.28*n)[...,None]).astype(np.float32),m)
    s.sol(); s.chiffres(mot,w,W*.5,face,cote,haut=haut-24,halo='#ffffff',hk=.25,ep=46,pas=.0024,arete=.5,tex=.05,refl=0)
    top=hz+34+34*np.sin(np.arange(W)/W*3.1+.2+sd)-20; gz=noise(W,H,26,17,5,31+sd); m=np.clip((s.y-top[None]-gz*9)/2,0,1); s.pose((ramp(np.clip((s.y-top[None])/230,0,1),[(0,herbe[0]),(.35,herbe[1]),(1,herbe[2])])*(.78+.42*gz)[...,None]).astype(np.float32),m)
    P=np.zeros((H,W),np.float32); pts=[]
    for t in np.linspace(0,1,60): y=H-(H-top.min()-14)*t; pts.append((750+190*np.sin(t*5.2+sd)*(1-t*.7)+70*t,y,110*(1-t)**1.3+8))
    for (x,y,w1),(x2,y2,w2) in zip(pts,pts[1:]): cv2.fillConvexPoly(P,np.int32([[x-w1,y],[x+w1,y],[x2+w2,y2],[x2-w2,y2]]),1.)
    s.pose((hx('#f2d9a0')*(.85+.25*gz[...,None])).astype(np.float32),bl(P,2)); return s
J=([(0,'#2fa4ee'),(.55,'#8fd6f7'),(1,'#e6f7ea')],['#a3c8e0','#6fa9b8'],['#9ddc58','#63b83e','#2d8436'])
S_=([(0,'#ff7a4a'),(.5,'#ffb46a'),(1,'#fff0c0')],['#c98a9a','#8a6a90'],['#d8c84a','#a89a30','#5a6a28'])
M=([(0,'#1fb0a8'),(.5,'#8ee4cc'),(1,'#f4ffe0')],['#8cc8c0','#4f9a94'],['#b8e05a','#74b83e','#2d7a3e'])
R=([(0,'#b86ae0'),(.5,'#f0a8e0'),(1,'#fff0e0')],['#c0a0dc','#8a78b8'],['#a8dc70','#68b050','#2f7a44'])
o=[(0,'#fff6d6'),(.5,'#ffe08a'),(1,'#ffb53a')],[(0,'#c2541a'),(1,'#d96a20')]; r=[(0,'#ff7a5a'),(1,'#e0301c')],[(0,'#7a1408'),(1,'#94200e')]; b=[(0,'#ffffff'),(1,'#e0ecff')],[(0,'#1a4aa0'),(1,'#2a62c0')]; v=[(0,'#ffffff'),(1,'#fff0e0')],[(0,'#7a2a8a'),(1,'#9440a4')]
K=dict(gam=.86,exp=1.12,tk=.04,teinte='#fff4d8',bord='#fffbe8',bk=.6,sol=False,ombre=.5)
f=lambda s,n:(s.fin('g-'+n,vig=0,bloom=.06,seuil=.92),print(n))
s=base('GO!',820,*J,*r,sd=2); s.objet('z_ad62bc36',400,1210,960,proj=(20,14,18,.4),sl=170,**K); f(s,'start')
s=base('DROP',1200,*M,*r,sd=4)
for x,y,w,q in[(260,600,250,7),(1240,560,270,-8),(760,960,330,-3)]: s.objet('z_42883b04',w,x,y,rot=q,proj=(16,12,18,.35),**{**K,'ombre':0})
f(s,'drops')
s=base('1/87',1150,*S_,*b,sd=5); s.objet('z_146ac2a6',380,700,975,proj=(20,14,18,.4),sl=150,**K); f(s,'rarity')
s=base('MARKET',1380,*J,*o,sd=6,haut=60); s.objet('z_955b5afd',430,760,965,proj=(20,14,18,.4),sl=230,**K); f(s,'market')
s=base('GEMS',1220,*R,*v,sd=7); s.objet('z_ebf0810d',600,760,960,proj=(20,14,18,.4),sl=230,**K); f(s,'gems')
s=base('AR',900,*M,*o,sd=8,haut=20); s.objet('z_5ba650f9',300,1120,975,proj=(20,14,18,.4),sl=110,**K); s.objet('z_a709645b',470,360,960,proj=(20,14,18,.4),sl=180,**K); f(s,'ar')
s=base('CRAFT',1340,*S_,*r,sd=9,haut=90); s.objet('z_3a7359fc',600,750,975,proj=(20,14,18,.4),sl=320,**K); f(s,'craft')
s=base('MCP',1100,*R,*o,sd=10); s.objet('z_67d718f3',400,760,975,proj=(20,14,18,.4),sl=170,**K); f(s,'mcp')
s=base('STOP',1300,*S_,*r,sd=11,haut=30); s.objet('z_6b35e0b7',370,720,975,proj=(20,14,18,.4),sl=170,**K); f(s,'safety')
s=base('$10',980,*J,*r,sd=12); s.objet('z_eb33b179',560,780,965,proj=(20,14,18,.4),sl=250,**K); f(s,'budget')
