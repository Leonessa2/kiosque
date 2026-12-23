import sys; sys.path.insert(0,'/tmp'); from dec import *
def e1985():
    W,H=1160,960; hz=690; s=S(W,H,hz,[(0,'#160a0e'),(.45,'#4a1220'),(.8,'#c23a1a'),(1,'#ffb04a')],[(0,'#7a2614'),(.2,'#3a1013'),(1,'#12080b')],seed=85)
    s.lueur(W*.5,hz,W*.45,280,'#ff6a1a',.5); s.sol()
    s.chiffres('1985',1010,W*.5,[(0,'#ffe9c9'),(.45,'#ffc27a'),(.8,'#ff7a1f'),(1,'#e2460f')],[(0,'#4a0e14'),(1,'#7a1c14')],haut=20,halo='#ff5a12',hk=.5,arete=.5,refl=.6)
    s.feu((580,868),(1290,1060),12,66,24,140,2); s.feu((840,815),(1330,900),8,46,20,110,6)
    s.objet('delo',640,W*.5-40,880,gam=.86,exp=1.18,teinte='#ffb27a',tk=.2,bord='#ff9a45',bk=1.); s.fin('e1985')
def vous():
    W,H=1080,1160; hz=900; s=S(W,H,hz,[(0,'#12060f'),(.6,'#3d1030'),(1,'#8a2a5a')],[(0,'#4a1438'),(.25,'#240a1e'),(1,'#10060d')],seed=9)
    A=np.arctan2(s.x-W/2,s.y+260); s.img+=(np.exp(-(A/.26)**6)*np.clip(1-s.y/1500,0,1)*(.55+.45*noise(W,H,300,260,5,3)))[...,None]*hx('#ffb27a')*.42; s.sol()
    c=cv2.imread('/tmp/im/iron.png',-1); c=c.copy(); ys,xs=np.where(c[...,3]>30); y0=ys.max()-190
    c[:y0+1,:,3]=0; cv2.imwrite('/tmp/im/socle0.png',c)
    # socle seul : ellipse haute + cylindre
    m=np.zeros(c.shape[:2],np.uint8); xx=np.where(c[ys.max()-80,:,3]>200)[0]; x0,x1=xx.min(),xx.max(); cx=(x0+x1)//2; rx=(x1-x0)//2; ry=int(rx*.335)
    cv2.ellipse(m,(cx,ys.max()-ry-56),(rx,ry),0,0,360,255,-1,cv2.LINE_AA); cv2.rectangle(m,(x0,ys.max()-ry-56),(x1,ys.max()-ry),255,-1); cv2.ellipse(m,(cx,ys.max()-ry),(rx,ry),0,0,360,255,-1,cv2.LINE_AA)
    c[...,3]=np.minimum(c[...,3],m); cv2.imwrite('/tmp/im/socle.png',c)
    s.objet('socle',470,W*.5,1080,gam=.9,exp=1.2,teinte='#ffd890',tk=.1,bord='#fff0c8',bk=.6,proj=(0,0,1,0),sl=240,miroir=.35)
    s.D=np.zeros((H,W),np.float32); s.chiffres('?',400,W*.5,[(0,'#ffffff'),(.5,'#ffd9b0'),(1,'#ff7a1f')],[(0,'#5a1a1a'),(1,'#8a2a14')],haut=-30,halo='#ff7a3a',hk=.6,arete=.7,refl=0,ep=30)
    s.points(70,(150,60,W-150,900),(1,3),'#ffd9b0',4,flou=1,k=.6); s.fin('svous',bas=('#1b0818',.86))
e1985(); vous()
