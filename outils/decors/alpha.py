import cv2,sys,numpy as np
for i in sys.argv[1:]:
    c=cv2.imread('/tmp/cand/'+i,-1)
    if c.ndim<3 or c.shape[2]<4 or (c[...,3]<10).mean()<.1: print(i,'sans alpha'); continue
    a=c[...,3]; ys,xs=np.where(a>30); c=c[ys.min():ys.max()+1,xs.min():xs.max()+1]; cv2.imwrite(f'/tmp/im/z_{i}.png',c); print(i,'alpha',c.shape)
