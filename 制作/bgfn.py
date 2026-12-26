import cv2,numpy as np,subprocess,os,glob
def load(n): return cv2.imread(f'f/{n:04d}.jpg')
def corner(im):
    # dark strip x>=1552,y>=1021 : mirror the band above, feather left/top seam
    x0,y0,y1=1551,1020,1077
    if im[1040:1070,1580:1700].mean()>60: return im
    h=y1-y0; im=im.copy(); im[1073:]=im[1072]
    im[y0:,x0:]=im[2*y0-im.shape[0]:y0,x0:][::-1]
    a=np.zeros(im.shape[:2],np.uint8); a[y0:,x0-6:x0+14]=255
    return cv2.inpaint(im,a,3,cv2.INPAINT_TELEA)
RN=np.random.RandomState(3)
_e=np.cumsum(RN.randn(400)*1.3);_e=np.clip(_e-cv2.blur(_e.reshape(1,-1).astype(np.float32),(61,1)).ravel(),-7,7)
def halftone(im,x0=1500,src=None):
    # rebuild the hidden corner as the torn dotted paper that surrounds it
    p=(im if src is None else src)[968:1014,1662:1722]; row=np.concatenate([p,p[:,::-1]]*3,1); t=np.concatenate([row,row[::-1],row],0)
    o=im.copy()
    for x in range(x0,1728):
        top=int(1066-(x-x0)*70/(1728-x0)+_e[x-x0]); top=min(top,1019) if x>=1549 else top
        if x>=1549:
            u=min(1,(x-1549)/90.); top=int(1050-35*u+_e[x-x0]*.6)
            o[1017:max(top,1017),x]=im[1017:max(top,1017),int(1548-(x-1549)*.6)]
        o[top:1078,x]=t[:1078-top,x-x0]; o[top:top+4,x]=(236,244,250)
    m=np.zeros(im.shape[:2],np.uint8)
    return o
def finish(im): return cv2.resize(corner(im)[5:1075,1:1724],(1920,1080),interpolation=cv2.INTER_LANCZOS4)
def best(text,cands,box):
    x0,y0,x1,y1=box;t=load(text)[y0:y1,x0:x1].astype(int)
    r=sorted((abs(load(c)[y0:y1,x0:x1].astype(int)-t).mean(),c) for c in cands); print(text,r[:3]); return r[0][1]
