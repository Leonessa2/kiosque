import sys; sys.path.insert(0,'/tmp'); import dec; from dec import *; from pieces import *
def base(sky,sol,mot,w,f='/tmp/f/Unbounded.ttf',haut=10,face=None,cote=None,cl=7,seed=3):
    dec.F=f; W,H=1500,1000; hz=760; s=S(W,H,hz,sky,sol,seed=seed); s.points(70,(0,0,W,420),(1,2),'#ffffff',seed,k=.7)
    n=noise(W,H,420,90,5,cl); a=np.clip((n-.45)*2.4,0,1)*np.exp(-((s.y-640)/120)**2); s.pose((hx('#fff0ea')*np.ones((H,W,1),np.float32)).astype(np.float32),a*.6); s.sol()
    s.chiffres(mot,w,W*.5,face or [(0,'#ffffff'),(.6,'#f3ecff'),(1,'#cbb6ff')],cote or [(0,'#3a1fa8'),(1,'#5a36d0')],haut=haut,halo='#ffffff',hk=.25,ep=46,pas=.0024,arete=.3,tex=.04,refl=.45); return s
V=[(0,'#2a1c8c'),(.55,'#7a5ae6'),(1,'#ffc2b0')]; VS=[(0,'#8a66e0'),(.35,'#4a32b0'),(1,'#1f1568')]
C=[(0,'#7a1540'),(.55,'#ff5a4a'),(1,'#ffd08a')]; CS=[(0,'#ff8a5a'),(.35,'#c0304a'),(1,'#5a1038')]
N=[(0,'#070a2c'),(.6,'#2a2a9a'),(1,'#7a8cff')]; NS=[(0,'#4a5ae0'),(.35,'#22288a'),(1,'#0a0d3a')]
T=[(0,'#06413f'),(.6,'#19a08a'),(1,'#d8f7b0')]; TS=[(0,'#4ac8a0'),(.35,'#127a6a'),(1,'#06413f')]
K=dict(gam=.85,exp=1.15,tk=.04,teinte='#fff0d0',bord='#fff6d0',bk=.6)
s=base(C,CS,'SAISON 2',1330,f='/tmp/f/x900.ttf',cote=[(0,'#6a1238'),(1,'#8a1a40')],face=[(0,'#ffffff'),(1,'#ffe0d0')]); piece(s,750,800,300,.97,-8,28); pile(s,300,900,3,240,sd=1); pile(s,1210,900,5,240,sd=2); s.fin('c-saison-2',vig=.1,bloom=.1,seuil=.92)
s=base(N,NS,'973',1180,haut=30); 
for i,(x,n) in enumerate([(150,2),(390,3),(640,5),(890,7),(1140,9),(1370,11)]): pile(s,x,930,n,215,ep=26,sd=i)
s.fin('c-bilan',vig=.1,bloom=.1,seuil=.92)
# carte bancaire inventee
s=base(T,TS,'CARTE',1120,f='/tmp/f/x900.ttf',cote=[(0,'#04302e'),(1,'#0a4a44')],face=[(0,'#ffffff'),(1,'#e0fff0')])
c=np.zeros((500,790,4),np.uint8); im=Image.new('RGBA',(1580,1000),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,1579,999),90,fill=(34,24,120,255)); d.ellipse((900,-300,1900,700),fill=(74,50,190,255)); d.ellipse((1150,350,1900,1100),fill=(255,96,80,255))
m=Image.new('L',(1580,1000),0); ImageDraw.Draw(m).rounded_rectangle((0,0,1579,999),90,fill=255); im.putalpha(m); d=ImageDraw.Draw(im); d.rounded_rectangle((130,330,360,500),30,fill=(255,210,110,255)); [d.line((130,330+k,360,330+k),fill=(200,150,50,255),width=6) for k in(57,113)]; d.line((245,330,245,500),fill=(200,150,50,255),width=6)
f=ImageFont.truetype('/tmp/f/BarlowCondensed.ttf',130); d.text((130,590),'0000 0000 0000 0000',font=f,fill=(255,255,255,255)); d.text((130,780),'EXEMPLE',font=ImageFont.truetype('/tmp/f/BarlowCondensed.ttf',90),fill=(210,200,255,255))
cv2.imwrite('/tmp/im/cb.png',np.asarray(im)[...,[2,1,0,3]]); s.objet('cb',520,700,930,rot=9,sol=False,ombre=.5,proj=(24,20,24,.5),**K); piece(s,1190,820,250,.95,12,26); pile(s,240,930,3,230,sd=4); s.fin('c-carte',vig=.1,bloom=.1,seuil=.92)
s=base(V,VS,'BONUS',1180,f='/tmp/f/x900.ttf')
for i,(x,n) in enumerate([(230,2),(500,4),(770,6),(1040,8),(1300,10)]): pile(s,x,920,n,235,ep=28,sd=i+9)
s.fin('c-bonus',vig=.1,bloom=.1,seuil=.92)
s=base(T,TS,'RETRAIT',1280,f='/tmp/f/x900.ttf',cote=[(0,'#04302e'),(1,'#0a4a44')],face=[(0,'#ffffff'),(1,'#e0fff0')]); s.objet('z_955b5afd',470,430,930,proj=(24,18,24,.5),sl=230,**K)
for a in[(840,560,170,.7,24,10),(1010,430,130,.6,-30,80),(1160,640,200,.85,14,200),(1330,420,100,.6,40,20)]: piece(s,*a[:4],a[4],a[2]*.1,a[5],0)
pile(s,1180,930,2,250,sd=5); s.fin('c-retrait',vig=.1,bloom=.1,seuil=.92)
s=base(C,CS,'FIN',1040,cote=[(0,'#6a1238'),(1,'#8a1a40')],face=[(0,'#ffffff'),(1,'#ffe0d0')]); s.objet('z_ebf0810d',620,740,930,proj=(24,18,24,.5),sl=230,**K); s.fin('c-fin-gems',vig=.1,bloom=.1,seuil=.92)
s=base(N,NS,'20 %',1100,haut=20); piece(s,520,830,330,.96,-14,30); piece(s,980,860,280,.5,10,28,70); s.points(60,(300,300,1200,900),(1,3),'#ffb648',8,al=(4,-24)); s.fin('c-risques',vig=.1,bloom=.1,seuil=.92)
s=base(V,VS,'STAKING',1260,f='/tmp/f/x900.ttf',haut=20); s.objet('z_7a11cc10',470,1080,470,sol=False,ombre=0,proj=(16,12,24,.35),**K); pile(s,330,920,6,260,sd=3); piece(s,680,830,280,.96,-8,28); s.fin('c-staking',vig=.1,bloom=.1,seuil=.92)
