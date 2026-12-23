import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=2800,1580; hz=1190
rng=np.random.default_rng(4)
def noise(w,h,sc,oct=5,seed=0):
    r=np.random.default_rng(seed);o=np.zeros((h,w),np.float32);a=1
    for i in range(oct):
        g=r.random((max(2,int(h/sc[1]*2**i)),max(2,int(w/sc[0]*2**i))),np.float32); o+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC);a*=.55
    return (o-o.min())/(o.max()-o.min())
def hexc(s): return np.array([int(s[i:i+2],16) for i in(1,3,5)],np.float32)/255
y=np.arange(H,dtype=np.float32)[:,None]; x=np.arange(W,dtype=np.float32)[None]
def ramp(t,stops):
    out=np.zeros(t.shape+(3,),np.float32); ts=[s[0] for s in stops]
    for c in range(3): out[...,c]=np.interp(t,ts,[hexc(s[1])[c] for s in stops])
    return out
t=np.repeat(y/hz,W,1)
sky=ramp(np.clip(t,0,1),[(0,'#160a0e'),(.45,'#3d0f1c'),(.75,'#9c2a16'),(.93,'#f0661a'),(1,'#ffb04a')])
cx=2020
glow=np.exp(-(((x-cx)/900)**2+((y-hz)/520)**2)); dim=np.clip(.30+.95*glow,0,1.15)[...,None]
img=sky*dim
cl=noise(W,H,(900,120),5,3); img*= (0.72+0.55*cl)[...,None]
# sol
g=ramp(np.clip((y-hz)/(H-hz),0,1).repeat(W,1),[(0,'#7a2614'),(.12,'#3a1013'),(1,'#12080b')])
gn=noise(W,H,(260,10),5,8); g*=(.55+.8*gn)[...,None]*(.45+.8*np.exp(-((x-cx)/1000)**2))[...,None]
m=(y>=hz)[...,None]; img=np.where(m,g,img)
# chiffres
f=ImageFont.truetype('/tmp/f/x900.ttf',850); L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L)
bb=d.textbbox((0,0),'1985',font=f); tw,th=bb[2]-bb[0],bb[3]-bb[1]; X=W-tw-60; Y=hz-th+6
d.text((X-bb[0],Y-bb[1]),'1985',font=f,fill=255); D=np.asarray(L,np.float32)/255
print('chiffres',X,Y,tw,th)
side=np.zeros_like(D); vx,vy=1900,hz-40
for k in range(1,46):
    s=1-k*.0022; M=np.float32([[s,0,vx*(1-s)],[0,s,vy*(1-s)]]); side=np.maximum(side,cv2.warpAffine(D,M,(W,H))*(1-k*.004))
halo=cv2.resize(cv2.GaussianBlur(cv2.resize(D,(W//8,H//8)),(0,0),34),(W,H))
img+=halo[...,None]*hexc('#ff5a12')*.55*(~m)
def over(b,c,a): return b*(1-a[...,None])+c*a[...,None]

ty=np.clip((y-Y)/th,0,1).repeat(W,1)
face=ramp(ty,[(0,'#ffe9c9'),(.45,'#ffc27a'),(.8,'#ff7a1f'),(1,'#e2460f')])*(.90+.14*noise(W,H,(700,500),3,5))[...,None]

hi=np.clip(D-np.roll(np.roll(D,4,0),3,1),0,1); 
# reflet
R=np.zeros_like(img);RA=np.zeros_like(D);n=H-hz
R[hz:hz+n]=face[hz-n:hz][::-1];RA[hz:hz+n]=D[hz-n:hz][::-1]
wob=((gn-.5)*46).astype(np.float32); mx=(x.repeat(H,0)+wob*np.clip((y-hz)/n,0,1)); my=y.repeat(W,1)
RA=cv2.GaussianBlur(cv2.remap(RA,mx,my,cv2.INTER_LINEAR),(0,0),sigmaX=5,sigmaY=11); R=cv2.GaussianBlur(R,(0,0),12)
_=(R,RA*(.52*np.clip(1-(y-hz)/n*1.05,0,1))*(.6+.6*gn)*(y>=hz))
# traînées de feu : deux bandes en perspective, des roues vers le bas gauche
def flames(img,p0,p1,w0,w1,h0,h1,seed):
    N=noise(1600,400,(150,120),6,seed); acc=np.zeros((H,W),np.float32)
    for i in range(420):
        s=i/419; s2=s**1.7; px=p0[0]+(p1[0]-p0[0])*s2; py=p0[1]+(p1[1]-p0[1])*s2; w=w0+(w1-w0)*s2; h=(h0+(h1-h0)*s2)*(.35+1.1*N[int(s*380)%400,int(s*1590)])
        yy0,yy1=int(max(0,py-h)),int(min(H,py+w*.3)); xx0,xx1=int(max(0,px-w)),int(min(W,px+w))
        if yy1<=yy0 or xx1<=xx0: continue
        yy=np.arange(yy0,yy1)[:,None];xx=np.arange(xx0,xx1)[None]; v=np.clip((py-yy)/h,-.3,1)
        lean=.35*w*v*np.sin(i*.31)
        a=np.exp(-((xx-px-lean)/(w*.42*(1-.75*np.clip(v,0,1))+1))**2)*np.where(v<0,1+v*3,(1-v)**1.6)
        acc[yy0:yy1,xx0:xx1]+=a*.085
    return acc
fl=flames(img,(1710,1397),(2730,1742),16,105,34,215,2)+flames(img,(2090,1322),(3060,1522),10,80,26,190,6)
fl*=.55+.9*noise(W,H,(60,90),5,12)
fl=np.clip(fl,0,1.6)
fire=ramp(np.clip(fl,0,1.4)/1.4,[(0,'#000000'),(.18,'#8a1a08'),(.45,'#ff5a12'),(.75,'#ffb648'),(1,'#fff0c8')])
gl=cv2.resize(cv2.GaussianBlur(cv2.resize(fl,(W//4,H//4)),(0,0),22),(W,H))
feu=np.clip(fire+gl[...,None]*hexc('#ff4a10')*.35,0,1); cv2.imwrite('/home/claude/vt/project/img/feu.webp',(feu*255).astype(np.uint8)[620:,1500:,::-1],[cv2.IMWRITE_WEBP_QUALITY,82])
# voiture
c=cv2.imread('/tmp/im/delo.png',-1); ys,xs=np.where(c[...,3]>30); c=c[ys.min():ys.max()+1,xs.min():xs.max()+1]
cw=900; ch=int(c.shape[0]*cw/c.shape[1]); c=cv2.resize(c,(cw,ch),interpolation=cv2.INTER_LANCZOS4 if cw>c.shape[1] else cv2.INTER_AREA).astype(np.float32)/255
px,py=1305,1418-ch; A=np.zeros((H,W),np.float32);C=np.zeros((H,W,3),np.float32)
A[py:py+ch,px:px+cw]=np.clip(c[...,3],0,1);C[py:py+ch,px:px+cw]=c[...,2::-1]
sh=np.zeros((H,W),np.float32); cv2.ellipse(sh,(px+cw//2+10,1378),(int(cw*.50),46),0,0,360,1,-1); sh=cv2.GaussianBlur(sh,(0,0),24)

C=np.clip(C,0,1)**.86*1.18
lum=C.mean(2,keepdims=True); C=C*(1-.18)+lum*hexc('#ffb27a')*.30
er=cv2.erode(A,np.ones((3,3)),iterations=2); rim=np.clip(A-cv2.GaussianBlur(er,(0,0),2.5),0,1); top=np.clip(1-(y-py)/(ch*.75),0,1)
C+=rim[...,None]*hexc('#ff9a45')*.95*top[...,None]
cs=cv2.GaussianBlur(cv2.warpAffine(A,np.float32([[1,0,26],[0,1,16]]),(W,H)),(0,0),20)*(y<hz+30)*.5
S_=1-(1-.9*sh)*(1-cs); al=A+(1-A)*S_; rgb=np.clip(C,0,1)*(A/np.maximum(al,1e-3))[...,None]
v=(np.dstack([rgb[...,::-1],al])*255).astype(np.uint8)[600:1500,1180:2380]; cv2.imwrite('/home/claude/vt/project/img/voiture.webp',v,[cv2.IMWRITE_WEBP_QUALITY,90]); print('voiture',v.shape)
# reflet voiture
CR=np.zeros_like(C);AR=np.zeros_like(A);b=1410;n=min(H-b,ch); CR[b:b+n]=C[b-n:b][::-1];AR[b:b+n]=A[b-n:b][::-1]
AR=cv2.GaussianBlur(AR,(0,0),9); img=over(img,cv2.GaussianBlur(CR,(0,0),8),AR*.28*np.clip(1-(y-b)/n,0,1)*(1-A))
# côté gauche plus calme pour le titre
img*= (1-.62*np.clip(1-(x/1300),0,1)**.8*np.clip(1.15-y/(H*.95),.1,1))[...,None]
img+=rng.normal(0,.012,(H,W,1)).astype(np.float32)
f_=np.clip(np.arange(H)/420,0,1)[:,None,None]**1.3; img=np.clip(img,0,1)*f_+np.array([11,4,7],np.float32)/255*(1-f_)
o=(np.clip(img,0,1)*255).astype(np.uint8)[...,::-1]
cv2.imwrite('/home/claude/vt/project/img/fond.webp',o,[cv2.IMWRITE_WEBP_QUALITY,86]); cv2.imwrite('/tmp/fond.png',cv2.resize(o,(1600,903),interpolation=cv2.INTER_AREA))
