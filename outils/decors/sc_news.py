import sys; sys.path.insert(0,'/tmp'); import dec; from dec import *; from dec1 import ville
dec.F='/tmp/f/x900.ttf'
W,H=2800,1500; hz=1200
s=S(W,H,hz,[(0,'#070a2c'),(.45,'#141a6e'),(.78,'#5a35b8'),(.95,'#ff5c8a'),(1,'#ffb07a')],[(0,'#3a2a86'),(.25,'#1a1650'),(1,'#0a0a2a')],seed=12)
cl=noise(W,H,900,130,5,4); s.img*=(.75+.5*cl)[...,None]
# projecteurs
for x0,a,w,k in[(300,-.35,.09,.32),(820,.12,.07,.26),(2050,-.16,.07,.26),(2560,.32,.09,.32)]:
    dy=np.maximum(hz-s.y,1); u=(s.x-x0)/dy-a; b=np.exp(-(u/w)**2)*(s.y<hz)*np.clip(1-dy/1500,0,1)**.7; s.img+=(b*k)[...,None]*hx('#bfe0ff')
ville(s,5,hz,180,520,80,170,'#33208a','#ffd59a',.12,.8); ville(s,8,hz,120,400,110,230,'#1a1360','#ffcf7a',.24,.95); s.sol()
s.chiffres('NEWS',2350,W*.5,[(0,'#ffffff'),(.5,'#fff3ee'),(1,'#ffc9c0')],[(0,'#b00f22'),(1,'#e0182c')],haut=20,halo='#ff2a50',hk=.55,ep=56,pas=.002,arete=.4,tex=.05,refl=.55) if 0 else s.chiffres('NEWS',2150,W*.5,[(0,'#ff5a4a'),(.5,'#f01e2c'),(1,'#c40a22')],[(0,'#5a0418'),(1,'#7c0820')],haut=20,halo='#ff2a50',hk=.6,ep=56,pas=.002,arete=.8,tex=.05,refl=.55)
print(s.X,s.Y,s.tw,s.th)
s.objet('z_42883b04',250,330,640,gam=.9,exp=1.1,teinte='#ffd0e0',tk=.08,bord='#ffd0e0',bk=.6,ombre=0,sol=False,rot=8,proj=(0,0,1,0))
s.objet('z_42883b04',330,2500,640,gam=.9,exp=1.12,teinte='#ffd0e0',tk=.08,bord='#ffd0e0',bk=.6,ombre=0,sol=False,rot=-7,proj=(0,0,1,0))
s.objet('z_c74cbe94',900,1890,1400,gam=.92,exp=1.1,teinte='#ffd0c0',tk=.05,bord='#ffc0d8',bk=.7,proj=(26,20,26,.6),sl=440)
s.objet('z_3bd89ff5',262,1010,1430,gam=.9,exp=1.14,teinte='#fff0d0',tk=.04,bord='#ffe0f0',bk=.8,proj=(28,18,24,.6),sl=150)
s.objet('z_f09d3ca4',360,470,1400,gam=1.,exp=1.25,teinte='#c0d0ff',tk=.12,bord='#c0d8ff',bk=.8,proj=(24,16,24,.6),sl=190)
# phares
e=s.points(120,(60,300,W-60,1150),(1,3),'#ffd9b0',8,al=(3,-10),k=.6)
s.fin('news',bas=('#0a0a2a',.93),vig=.25)
