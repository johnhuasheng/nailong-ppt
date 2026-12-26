import cv2,numpy as np
def coh(img,sigma=9,ss=9,blend=.65,it=4):
    h,w=img.shape[:2]
    for _ in range(it):
        g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY);e=cv2.cornerEigenValsAndVecs(g,ss,3).reshape(h,w,3,2);x,y=e[:,:,1,0],e[:,:,1,1]
        gxx=cv2.Sobel(g,cv2.CV_32F,2,0,ksize=sigma);gxy=cv2.Sobel(g,cv2.CV_32F,1,1,ksize=sigma);gyy=cv2.Sobel(g,cv2.CV_32F,0,2,ksize=sigma)
        m=(x*x*gxx+2*x*y*gxy+y*y*gyy)<0
        ero=cv2.erode(img,None);dil=cv2.dilate(img,None);ero[m]=dil[m]
        img=cv2.addWeighted(img,1-blend,ero,blend,0)
    return img
def hd(im,den=4):
    d=cv2.fastNlMeansDenoisingColored(im,None,den,den,5,15) if den else im
    u=cv2.resize(d,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4)
    return coh(u)
def hd2(im,den=4,grain=2.2,seed=0):
    """4K redraw: crisp coherent edges, clean smooth areas, fine native-resolution grain"""
    H,W=im.shape[:2]
    d=cv2.fastNlMeansDenoisingColored(im,None,den,den,5,15)
    u3=cv2.resize(d,(W*3,H*3),interpolation=cv2.INTER_LANCZOS4)
    c=cv2.resize(coh(u3,9,11,.6,5),(W*2,H*2),interpolation=cv2.INTER_AREA)
    sm=cv2.resize(cv2.bilateralFilter(d,9,14,5),(W*2,H*2),interpolation=cv2.INTER_CUBIC)
    det=cv2.resize(im,(W*2,H*2),interpolation=cv2.INTER_LANCZOS4);det=cv2.addWeighted(det,2.1,cv2.GaussianBlur(det,(0,0),2.2),-1.1,0)
    # strong edges -> coherent, busy texture (sword, brush) -> half detail, rest -> smooth
    l=cv2.cvtColor(sm,cv2.COLOR_BGR2LAB).astype(np.float32);gm=0
    for k in range(3):
        q=l[...,k];gm=np.maximum(gm,cv2.magnitude(cv2.Sobel(q,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(q,cv2.CV_32F,0,1,ksize=3)))
    e=cv2.GaussianBlur(cv2.dilate(gm,np.ones((7,7))),(0,0),2.5);we=np.clip((e-16)/34,0,1)[...,None]
    bz=cv2.GaussianBlur((gm>45).astype(np.float32),(0,0),22);wb=np.clip((bz-.30)/.25,0,1)[...,None]*.6
    ed=c*(1-wb)+det.astype(np.float32)*wb
    o=sm*(1-we)+ed*we
    g=np.random.RandomState(seed).normal(0,grain,(H*2,W*2)).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),.7)*1.6
    return np.clip(o+g[...,None],0,255).astype(np.uint8)
