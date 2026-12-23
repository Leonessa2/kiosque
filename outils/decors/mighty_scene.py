import sys; sys.path.insert(0,'/tmp'); import dec; from dec import *
dec.F='/tmp/f/TitanOne.ttf'
W,H=2800,1180; hz=850; J='#ffcf24'
s=S(W,H,hz,[(0,J),(1,'#ffc107')],[(0,'#ffb300'),(.25,'#ffc21a'),(1,J)],seed=3,sol_l=0)
s.img=np.broadcast_to(hx(J),(H,W,3)).astype(np.float32).copy()
# studio : sol a peine plus chaud, fondu
g=np.clip((s.y-560)/500,0,1); s.img=s.img*(1-.0)+0; s.img*=(1-.10*np.exp(-((s.y-800)/190)**2))[...,None]; s.ma=np.zeros_like(s.ma); s.gn=np.full((H,W),.5,np.float32)
s.chiffres('MIGHTYS',2280,W*.5,[(0,'#ff6a4a'),(.45,'#ee2a1c'),(1,'#c21410')],[(0,'#7a0a0c'),(1,'#96100e')],haut=60,halo='#ffffff',hk=0,ep=60,pas=.0019,tex=.05,arete=.75,refl=0,fuite=(W*.5,hz+120))
D=s.D.copy(); X,Y,tw,th=s.X,s.Y,s.tw,s.th; print(X,Y,tw,th)
top=lambda x: int(np.argmax(D[:,int(x)]>.5))
def sur(n,x,w,**k):
    y=min(top(x-w*.15),top(x+w*.15)) if D[:,int(x)].max()>.5 else Y; s.objet('mg_'+n,w,x,y+12,gam=.9,exp=1.12,tk=.04,teinte='#fff0c0',bord='#fff6d8',bk=.7,ombre=0,sol=False,proj=(0,0,1,0),**k)
for n,x,w in [('4af8ec82',X+tw*.075,190),('6423ffc0',X+tw*.30,200),('fff6c15f',X+tw*.455,230),('9d25ee7b',X+tw*.63,230),('febe115c',X+tw*.80,270),('719d16e4',X+tw*.945,150)]: sur(n,x,w)
L=[('0ef6bfe9',150,300),('796348ff',420,300),('8fb5ccce',655,250),('856e7c22',905,330),('668bbcec',1125,190),('febf96ab',1345,300),('ad1dc02e',1555,190),('0f0391cb',1760,290),('3f12e502',2010,350),('c62142c0',2265,310),('ba623eaa',2490,240),('72b60c77',2680,190)]
for i,(n,x,w) in enumerate(L):
    s.D=np.zeros((H,W),np.float32); s.objet('mg_'+n,w,x,1120-(i%2)*46,gam=.9,exp=1.14,tk=.03,teinte='#fff0c0',bord='#fff6d8',bk=.6,ombre=.42,sol=False,proj=(0,0,1,0))
o=s.img; t=np.clip(s.y/90,0,1)[...,None]; o=o*t+hx(J)*(1-t); t=np.clip((H-s.y)/60,0,1)[...,None]; o=o*t+hx(J)*(1-t)
o=(np.clip(o,0,1)*255).astype(np.uint8)[...,::-1]; cv2.imwrite('/tmp/mhero.webp',o,[cv2.IMWRITE_WEBP_QUALITY,88]); cv2.imwrite('/tmp/v.jpg',cv2.resize(o,(1500,632),interpolation=cv2.INTER_AREA))
