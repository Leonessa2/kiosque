import sys; sys.path.insert(0,'/tmp'); import dec; from dec import *; from dec1 import ville
X='/tmp/f/x900.ttf'
def base(sky,sol,mot,w,face,cote,haut=10,seed=3,vi=None,et=1,hk=.4,halo='#ffffff'):
    dec.F=X; W,H=1500,1000; hz=780; s=S(W,H,hz,sky,sol,seed=seed)
    n=noise(W,H,420,90,5,seed+4); s.img*=(.82+.36*n)[...,None]
    if et: s.points(70,(0,0,W,420),(1,2),'#ffffff',seed,k=.7)
    if vi: ville(s,seed,hz,110,330,50,110,vi[0],vi[2],.16,.9); ville(s,seed+9,hz,70,230,70,140,vi[1],vi[2],.24,.95)
    s.sol(); s.chiffres(mot,w,W*.5,face,cote,haut=haut,halo=halo,hk=hk,ep=46,pas=.0024,arete=.5,tex=.05,refl=.45); return s
K=dict(gam=.88,exp=1.15,tk=.04,teinte='#fff0d8',bord='#ffffff',bk=.6); f=lambda s,n: s.fin('n-'+n,vig=.15,bloom=.12,seuil=.9)
s=base([(0,'#04140c'),(.6,'#0f5a34'),(1,'#7be08a')],[(0,'#1a7a48'),(.3,'#0a3a22'),(1,'#03120a')],'DOOM',1330,[(0,'#f2fff0'),(1,'#a8f0b0')],[(0,'#043018'),(1,'#0a4a28')],halo='#4aff8a')
s.objet('z_80e01c94',500,620,975,proj=(22,16,22,.5),sl=230,**K); s.objet('z_b66fc49c',400,1150,955,proj=(20,14,20,.5),sl=130,**K); f(s,'doom')
s=base([(0,'#0b1650'),(.6,'#2f62c8'),(1,'#cfe6ff')],[(0,'#f4f9ff'),(.4,'#c8dcf4'),(1,'#7fa0d0')],'XMAS',1300,[(0,'#ff6a5a'),(1,'#d0142a')],[(0,'#ffffff'),(1,'#dfeaf8')],hk=.2,seed=5)
s.objet('z_c138bc64',900,760,960,proj=(22,16,22,.45),sl=330,**K); s.points(420,(0,0,1500,1000),(2,6),'#ffffff',11,k=.9); f(s,'xmas')
s=base([(0,'#1f8fe0'),(.6,'#7fd0ff'),(1,'#fff2d0')],[(0,'#ffffff'),(.4,'#e6f4ff'),(1,'#a8d4f4')],'YIP YIP!',1380,[(0,'#ff9a3a'),(1,'#f0581a')],[(0,'#8a2408'),(1,'#a83410')],et=0,hk=.25,haut=60)
n=noise(1500,1000,300,160,6,3); a=np.clip((n-.42)*3.4,0,1)*np.clip((s.y-640)/160,0,1); s.pose(np.ones_like(s.img)*(.9+.1*n[...,None]).astype(np.float32),a.astype(np.float32))
s.objet('z_ce6d9154',820,750,970,sol=False,ombre=.25,proj=(22,18,24,.4),**K); f(s,'appa')
s=base([(0,'#2a0a3a'),(.6,'#c01a6a'),(1,'#ffb06a')],[(0,'#e0406a'),(.3,'#7a1450'),(1,'#200830')],'MINT #1',1360,[(0,'#ffffff'),(1,'#ffe0c0')],[(0,'#5a0a3a'),(1,'#7a1048')],vi=('#8a1a5a','#5a0f48','#ffd59a'))
s.objet('z_2c4fd7ba',250,750,985,proj=(20,14,20,.5),sl=120,**K); f(s,'offre')
s=base([(0,'#041a10'),(.6,'#1f7a2a'),(1,'#c8e85a')],[(0,'#4a9a3a'),(.3,'#1a4a1a'),(1,'#06140a')],'TURTLES',1390,[(0,'#d8ff6a'),(1,'#5ac82a')],[(0,'#0a3010'),(1,'#124a18')],vi=('#1a5a24','#0f3a18','#ffe08a'))
s.objet('z_c74cbe94',560,1090,960,proj=(20,14,20,.5),sl=270,**K); s.objet('z_146ac2a6',430,400,975,proj=(20,14,20,.5),sl=170,**K); f(s,'tortues')
s=base([(0,'#070a2c'),(.6,'#3a2ab8'),(1,'#ff7a9a')],[(0,'#4a3ac0'),(.3,'#1a1650'),(1,'#0a0a2a')],'12.4M',1300,[(0,'#ff5a4a'),(1,'#d0142a')],[(0,'#5a0418'),(1,'#7c0820')],vi=('#33208a','#1a1360','#ffd59a'),halo='#ff2a50')
for x,y,w,r in[(250,560,230,8),(620,420,170,-6),(1230,640,290,-8),(930,930,250,5),(470,960,250,-5)]: s.objet('z_42883b04',w,x,y,rot=r,sol=False,ombre=0,proj=(16,12,18,.35),**K)
f(s,'mints')
