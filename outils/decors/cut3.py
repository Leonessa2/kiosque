import cv2,numpy as np,onnxruntime as ort,sys,glob,os
s=ort.InferenceSession('/tmp/isnet.onnx',providers=['CPUExecutionProvider'])
src,dst,H=sys.argv[1],sys.argv[2],int(sys.argv[3]); os.makedirs(dst,exist_ok=True)
for f in sys.argv[4:]:
    o=f'{dst}/{f}.webp'
    if os.path.exists(o): continue
    im=cv2.imread(f'{src}/{f}'); 
    if im is None: print('vide',f); continue
    im=im[:,:,:3]
    h,w=im.shape[:2]; k=1.0
    b=im.astype(np.float32)/255; dark=b[:30].mean()<.3; b2=np.clip(b**.62,0,1) if dark else b
    x=cv2.resize(b2.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1]-.5
    y=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]; y=(y-y.min())/(y.max()-y.min())
    a=np.clip((cv2.resize(y,(w,h),interpolation=cv2.INTER_CUBIC)-.14)/.72,0,1)
    a=np.maximum(a,(lambda f:(cv2.drawContours(np.zeros(a.shape,np.uint8),cv2.findContours(f,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],-1,1,-1)))(cv2.morphologyEx((a>.35).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((41,41),np.uint8))).astype(np.float32))
    n,l,st,_=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8)); keep=np.zeros_like(a)
    for i in range(1,n):
        if st[i,4]>.012*st[1:,4].max(): keep[l==i]=1
    a*=cv2.dilate(keep,np.ones((5,5)))
    ys,xs=np.where(a>.1); 
    if len(ys)<500: print('rate',f); continue
    c=np.dstack([im,(a*255).astype(np.uint8)])[ys.min():ys.max()+1,xs.min():xs.max()+1]
    q=min(1,H/c.shape[0]); 
    if q<1: 
        p=c.astype(np.float32); p[...,:3]*=p[...,3:]/255; p=cv2.resize(p,None,fx=q,fy=q,interpolation=cv2.INTER_AREA); p[...,:3]/=np.maximum(p[...,3:]/255,.004); c=np.clip(p,0,255).astype(np.uint8)
    cv2.imwrite(o,c,[cv2.IMWRITE_WEBP_QUALITY,84])
