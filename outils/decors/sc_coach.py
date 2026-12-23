import sys; sys.path.insert(0,'/tmp'); import dec; from dec import *
dec.F='/tmp/f/BigShouldersDisplay.ttf'
W,H=2800,1500; hz=1160
s=S(W,H,hz,[(0,'#07352e'),(.6,'#0f6a55'),(1,'#3fae7e')],[(0,'#e0602f'),(.3,'#c4481f'),(1,'#8f2c12')],seed=9,sol_l=.35)
# soleil
r=np.hypot(s.x-W*.5,s.y-640); m=np.clip((560-r)/2.5,0,1); s.lueur(W*.5,640,900,760,'#ffd98a',.35); s.pose(ramp(np.clip((s.y-80)/1100,0,1),[(0,'#fff0c4'),(.6,'#ffc861'),(1,'#ff9a3c')]),m)
# tribunes
rg=np.random.default_rng(4)
for y0,h,c in((hz,150,'#0a3d35'),):
    m=((s.y>y0-h)&(s.y<y0)).astype(np.float32); s.pose(np.broadcast_to(hx(c),s.img.shape),m); L=np.zeros((H,W),np.float32)
    for _ in range(5200): cv2.circle(L,(int(rg.uniform(0,W)),int(y0-h+8+rg.integers(0,8)*18)),5,float(rg.uniform(.15,.8)),-1,cv2.LINE_AA)
    s.img+=(L*.35)[...,None]*hx('#ffe6b0')
s.sol()
G=np.zeros((H,W),np.float32); vx,vy=W*.5,hz-230
for i in range(-9,10):
    x0=vx+i*250; x1=vx+i*520; cv2.fillConvexPoly(G,np.int32([[x0-4,hz],[x0+4,hz],[x1+13,H],[x1-13,H]]),1.,cv2.LINE_AA)
s.pose(np.broadcast_to(hx('#fff4e4'),s.img.shape),G*.92*s.ma)
s.chiffres('COACH',2360,W*.5,[(0,'#ffffff'),(.55,'#fff3dc'),(1,'#ffd9a0')],[(0,'#0a2e28'),(1,'#0e4238')],haut=10,halo='#fff0c0',hk=.25,ep=56,pas=.002,arete=.3,tex=.05,refl=.35)
print(s.X,s.Y,s.tw,s.th)
k=dict(gam=.86,exp=1.16,tk=.05,teinte='#ffe6c0',bord='#fff0d0',bk=.7)
s.objet('z_a709645b',860,1400,1430,proj=(28,18,24,.45),sl=320,**k)
s.objet('z_3facefe2',330,470,1400,proj=(24,16,22,.45),sl=170,**k)
s.objet('z_67d718f3',430,2290,1400,proj=(24,16,22,.45),sl=150,**k)
s.fin('coach',bas=('#8f2c12',.96),vig=.18,bloom=.1,seuil=.92)
