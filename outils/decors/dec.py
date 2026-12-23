import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
F='/tmp/f/x900.ttf'
def hx(s): return np.array([int(s[i:i+2],16) for i in(1,3,5)],np.float32)/255
def bl(a,s,sy=None):
    sy=sy or s
    if min(s,sy)>9:
        k=4 if min(s,sy)<40 else 8; h,w=a.shape[:2]; return cv2.resize(cv2.GaussianBlur(cv2.resize(a,(max(2,w//k),max(2,h//k)),interpolation=cv2.INTER_AREA),(0,0),sigmaX=s/k,sigmaY=sy/k),(w,h),interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(a,(0,0),sigmaX=s,sigmaY=sy)
def noise(w,h,sx,sy,o=5,seed=0,p=.55):
    r=np.random.default_rng(seed);out=np.zeros((h,w),np.float32);a=1.
    for i in range(o): out+=a*cv2.resize(r.random((max(2,int(h/sy*2**i)),max(2,int(w/sx*2**i))),np.float32),(w,h),interpolation=cv2.INTER_CUBIC);a*=p
    lo,hi=np.percentile(out,[.5,99.5]); return np.clip((out-lo)/(hi-lo),0,1)
def ramp(t,st):
    o=np.empty(t.shape+(3,),np.float32); xs=[s[0] for s in st]; c=np.array([hx(s[1]) for s in st])
    for i in range(3): o[...,i]=np.interp(t,xs,c[:,i])
    return o
class S:
    def __init__(s,W,H,hz,sky,sol,cx=None,seed=1,sol_l=.9):
        s.W,s.H,s.hz,s.seed=W,H,hz,seed; s.cx=W/2 if cx is None else cx
        s.y=np.arange(H,dtype=np.float32)[:,None].repeat(W,1); s.x=np.arange(W,dtype=np.float32)[None].repeat(H,0)
        s.img=ramp(np.clip(s.y/hz,0,1),sky); s.g=np.clip((s.y-hz)/(H-hz),0,1); s.sg=ramp(s.g,sol); s.gn=noise(W,H,W*.12,11,5,seed+7); s.ma=(s.y>=hz); s.gl=np.zeros((H,W,3),np.float32)
        s.sg*=(.6+.75*s.gn)[...,None]; s.sl=sol_l
    def lueur(s,cx,cy,rx,ry,c,k=1.):
        s.img+=np.exp(-(((s.x-cx)/rx)**2+((s.y-cy)/ry)**2))[...,None]*hx(c)*k
    def pose(s,c,a): s.img=s.img*(1-a[...,None])+c*a[...,None]
    def ecran(s,c): s.img=1-(1-np.clip(s.img,0,1))*(1-np.clip(c,0,1))
    def sol(s): 
        d=s.sl*np.exp(-((s.x-s.cx)/(s.W*.62))**2)+(1-s.sl); s.img=np.where(s.ma[...,None],s.sg*d[...,None],s.img)
    def chiffres(s,txt,w,x,face,cote,haut=0,fuite=None,ep=46,pas=.0022,tex=.14,tn=(700,500),halo='#ffffff',hk=.4,arete=.35,masque=None,pied=8,refl=.5):
        W,H=s.W,s.H; f0=ImageFont.truetype(F,1000); b=f0.getbbox(txt); f=ImageFont.truetype(F,int(1000*w/(b[2]-b[0]))); b=f.getbbox(txt); tw,th=b[2]-b[0],b[3]-b[1]
        X=int(x-tw/2); Y=s.hz-th+pied-haut; L=Image.new('L',(W,H),0); ImageDraw.Draw(L).text((X-b[0],Y-b[1]),txt,font=f,fill=255); D=np.asarray(L,np.float32)/255
        s.D,s.X,s.Y,s.tw,s.th=np.maximum(D,getattr(s,'D',0)),X,Y,tw,th
        vx,vy=fuite or (W*.5,s.hz-th*.1); sd=np.zeros_like(D)
        for k in range(1,ep):
            q=1-k*pas; sd=np.maximum(sd,cv2.warpAffine(D,np.float32([[q,0,vx*(1-q)],[0,q,vy*(1-q)]]),(W,H)))
        s.img+=bl(D,W*.028)[...,None]*hx(halo)*hk*(~s.ma)[...,None]
        t=np.clip((s.y-Y)/th,0,1); s.pose(ramp(t,cote),sd)
        fc=ramp(t,face)*(1-tex/2+tex*noise(W,H,*tn,4,s.seed+5))[...,None]
        if masque is not None: fc=masque(s,fc,t)
        s.pose(fc,D); hi=np.clip(D-np.roll(np.roll(D,4,0),3,1),0,1); lo=np.clip(D-np.roll(np.roll(D,-4,0),-3,1),0,1)
        s.img+=hi[...,None]*arete*hx('#fff4e6'); s.img*=1-(lo*.35)[...,None]
        s.miroir(fc,D,min(s.H-3,s.hz+(-haut if haut<0 else 0)+2),refl)
    def miroir(s,c,a,b,k,fl=5):
        n=min(s.H-b,b); 
        if n<=2: return
        R=np.zeros_like(c);A=np.zeros_like(a); R[b:b+n]=c[b-n:b][::-1];A[b:b+n]=a[b-n:b][::-1]
        wob=(s.gn-.5)*44*np.clip((s.y-b)/n,0,1); A=bl(cv2.remap(A.astype(np.float32),(s.x+wob).astype(np.float32),s.y,cv2.INTER_LINEAR),fl,fl*2.2); R=bl(R,10)
        s.pose(R,np.clip(A*k*np.clip(1-(s.y-b)/n*1.05,0,1)*(.55+.7*s.gn),0,1)*(s.y>=b))
    def objet(s,nom,w,x,yb,gam=.88,exp=1.15,teinte='#ffffff',tk=.2,bord='#ffffff',bk=.9,ombre=.9,sol=True,miroir=.28,flip=False,rot=0,proj=(26,14,20,.55),h=None,sl=None):
        W,H=s.W,s.H; c=cv2.imread('/tmp/im/%s.png'%nom,-1); ys,xs=np.where(c[...,3]>30); c=c[ys.min():ys.max()+1,xs.min():xs.max()+1]
        if flip: c=c[:,::-1]
        c=c.astype(np.float32)/255
        if nom=='spidey': c[...,3]*=np.clip((c.shape[1]-1-np.arange(c.shape[1]))/26,0,1)[None]
        c[...,:3]*=c[...,3:]
        q=w/c.shape[1]; cw,ch=int(w),int(c.shape[0]*q); X,Y=x-cw/2,yb-ch
        M=np.float32([[q,0,X],[0,q,Y]]); 
        if rot: R=cv2.getRotationMatrix2D((x,yb-ch/2),rot,1); M=(R@np.vstack([M,[0,0,1]])).astype(np.float32)
        if q<1: c=cv2.GaussianBlur(c,(0,0),max(.01,.35*(1/q-1)+.01))
        o=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_LANCZOS4 if q>=1 else cv2.INTER_AREA); A=np.clip(o[...,3],0,1); C=np.clip(o[...,2::-1]/np.maximum(A,.02)[...,None],0,1)
        if q>1.05: C=np.clip(C+ (C-bl(C,1.6))*.55,0,1)
        dx,dy,bs,k=proj
        if k: P=bl(cv2.warpAffine(A,np.float32([[1,0,dx],[0,1,dy]]),(W,H)),bs); s.img*=1-(P*k*np.maximum(getattr(s,'D',np.zeros((H,W),np.float32)),0)*(1-A))[...,None]
        if ombre:
            e=np.zeros((H,W),np.float32); cv2.ellipse(e,(int(x),int(yb-ch*.03)),(int(cw*.5 if sl is None else sl),int(max(16,cw*.05))),0,0,360,1,-1); s.img*=1-(ombre*bl(e,cw*.028+6))[...,None]
        if miroir and sol: 
            s.miroir(C,A,int(yb-6),miroir,8)
        C=C**gam*exp; l=C.mean(2,keepdims=True); C=C*(1-tk)+l*hx(teinte)*tk*1.5
        er=cv2.erode(A,np.ones((3,3)),iterations=2); rim=np.clip(A-bl(er,2.5),0,1); top=np.clip(1.05-(s.y-Y)/(ch*.85),0,1); C=C+rim[...,None]*hx(bord)*bk*top[...,None]
        s.pose(C,A); s.A=A; s.o=(X,Y,cw,ch)
    def feu(s,p0,p1,w0,w1,h0,h1,seed=2,k=.45,t=.3,**_):
        def per(sz,sd,o):
            r=np.random.default_rng(sd); f=np.zeros((sz,sz),np.float32); a=1.
            for i in range(o): n=4*2**i; g=np.tile(r.random((n,n),np.float32),(3,3)); f+=a*cv2.resize(g,(sz*3,sz*3),interpolation=cv2.INTER_CUBIC)[sz:2*sz,sz:2*sz]; a*=.55
            lo,hi=np.percentile(f,[1,99]); return np.clip((f-lo)/(hi-lo),0,1)
        A,B=per(512,seed,5),per(512,seed+5,4); sm=lambda T,u,v: cv2.remap(T,np.mod(u,1).astype(np.float32)*511,np.mod(v,1).astype(np.float32)*511,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        u=(s.x-p0[0])/(p1[0]-p0[0]); uc=np.clip(u,0,1.2); H=(h0+(h1-h0)*uc)*1.15; L=np.log(H/H.min())/((h1-h0)*1.15/(p1[0]-p0[0])); v=(p0[1]+u*(p1[1]-p0[1])-s.y)/H; sw=.1*np.sin(6.283*(t+v*.7)+L*3)*np.clip(v,0,1)
        n=sm(A,L*1.+sw,v*.3+t)*.64+sm(B,L*2.2+sw,v*.6+2*t)*.36; I=np.clip((n*1.2-.10+.42*sm(B,L*.2,np.full_like(v,.3))-np.clip(v,0,None))/.95,0,1)
        b=(w0+(w1-w0)*uc)*.55/H; I=np.where(v<0,I*np.clip(1+v/b,0,1)**1.4,I)*np.clip(u*14,0,1)*(u>0)*np.clip((1.02-u)*8,0,1)
        s.ecran(ramp(I,[(0,'#000000'),(.16,'#4a0a04'),(.36,'#c22c08'),(.6,'#ff6a14'),(.84,'#ffa838'),(1,'#ffdf90')])); s.img+=bl(I,s.W*.012)[...,None]*hx('#ff4a10')*k
    def points(s,n,box,r,c,seed,flou=0,al=(0,0),k=1.):
        rg=np.random.default_rng(seed); L=np.zeros((s.H,s.W),np.float32); x0,y0,x1,y1=box
        for _ in range(n):
            x,y=rg.uniform(x0,x1),rg.uniform(y0,y1); q=rg.uniform(*r); b=float(rg.uniform(.3,1)); 
            if al!=(0,0): m=rg.uniform(.4,1.3); cv2.line(L,(int(x*8),int(y*8)),(int((x+al[0]*m)*8),int((y+al[1]*m)*8)),b,max(1,int(q)),cv2.LINE_AA,3)
            else: cv2.circle(L,(int(x*8),int(y*8)),int(q*8),b,-1,cv2.LINE_AA,3)
        if flou: L=bl(L,flou)
        s.img+=L[...,None]*hx(c)*k; return L
    def fin(s,nom,q=86,vig=.35,grain=.012,bas=None,bloom=.22,seuil=.72):
        i=np.clip(s.img,0,None); b=np.clip(i-seuil,0,1); i=i+bl(b,s.W*.012)*bloom*2+bl(b,s.W*.04)*bloom
        if vig: i*=1-(vig*np.clip(((s.x/s.W-.5)*1.5)**2+((s.y/s.H-.5)*1.35)**2,0,1))[...,None]
        if bas: t=np.clip((s.y/s.H-bas[1])/(1-bas[1]),0,1)[...,None]**1.3; i=i*(1-t)+hx(bas[0])*t
        i=i+np.random.default_rng(3).normal(0,grain,(s.H,s.W,1)).astype(np.float32)
        o=(np.clip(i,0,1)*255).astype(np.uint8)[...,::-1]; cv2.imwrite('/tmp/out/%s.webp'%nom,o,[cv2.IMWRITE_WEBP_QUALITY,q]); cv2.imwrite('/tmp/v-%s.jpg'%nom,cv2.resize(o,None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA)); print(nom,o.shape)
