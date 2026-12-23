import sys; sys.path.insert(0,'/tmp'); from dec import *
# boucle de feu : 16 images, bruit periodique qui monte
w,h=700,516; N=16; k=w/1300; ox,oy=1500,620
yy,xx=np.mgrid[0:h,0:w].astype(np.float32); X=xx/k+ox; Y=yy/k+oy
def per(sz,seed,o=5):
    r=np.random.default_rng(seed); f=np.zeros((sz,sz),np.float32); a=1.
    for i in range(o):
        n=4*2**i; g=r.random((n,n),np.float32); g=np.tile(g,(3,3)); q=cv2.resize(g,(sz*3,sz*3),interpolation=cv2.INTER_CUBIC)[sz:2*sz,sz:2*sz]; f+=a*q; a*=.55
    lo,hi=np.percentile(f,[1,99]); return np.clip((f-lo)/(hi-lo),0,1)
A,B=per(512,3),per(512,8,4)
smp=lambda T,u,v: cv2.remap(T,np.mod(u,1).astype(np.float32)*511,np.mod(v,1).astype(np.float32)*511,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def tr(p0,p1,h0,h1,b0,b1,t,s):
    u=(X-p0[0])/(p1[0]-p0[0]); uc=np.clip(u,0,1.2); yb=p0[1]+u*(p1[1]-p0[1]); H=h0+(h1-h0)*uc; sl=(h1-h0)/(p1[0]-p0[0]); L=np.log(H/h0)/sl
    v=(yb-Y)/H; sw=.10*np.sin(6.283*(t+v*.7)+L*3)*np.clip(v,0,1)
    n=smp(A,L*1.0+sw+s,v*.30+t)*.64+smp(B,L*2.2+sw+s*2,v*.6+2*t)*.36
    big=smp(B,L*.2+s,np.full_like(v,.3)+t*0+.12*np.sin(6.283*t+L))
    I=np.clip((n*1.2-.10+.42*big-np.clip(v,0,None)*1.0)/.95,0,1)
    b=(b0+(b1-b0)*uc)/H; I=np.where(v<0,I*np.clip(1+v/b,0,1)**1.4,I); return I*np.clip(u*14,0,1)*(u>0)
F=[]
for i in range(N):
    t=i/N; a=tr((1705,1397),(2730,1742),46,250,16,52,t,.13); b=tr((2085,1322),(3060,1522),36,210,10,40,t,.57); I=np.clip(np.maximum(a,b),0,1)
    c=ramp(I,[(0,'#000000'),(.16,'#4a0a04'),(.36,'#c22c08'),(.6,'#ff6a14'),(.84,'#ffa838'),(1,'#ffdf90')]); g=bl(I,22)[...,None]*hx('#ff4a10')*.5; F.append(np.clip(c+g,0,1))
sh=np.vstack([np.hstack(F[r*4:r*4+4]) for r in range(4)]); cv2.imwrite('/home/claude/vt/project/img/feux.webp',(sh*255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,72])
cv2.imwrite('/home/claude/vt/project/img/feu.webp',(cv2.resize(F[0],(1300,960),interpolation=cv2.INTER_CUBIC).clip(0,1)*255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,80])
cv2.imwrite('/tmp/fx.jpg',(np.hstack([F[0],F[5],F[10]])*255).astype(np.uint8)[...,::-1]); print(np.abs(F[0]-F[-1]).mean(),np.abs(F[3]-F[4]).mean())
