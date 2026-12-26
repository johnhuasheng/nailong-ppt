import cv2,numpy as np,sys,subprocess
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
S=2                       # layout is in 1920x1080 units, pictures are drawn S times larger
W,H,FPS=1920*S,1080*S,60
rd=lambda n:cv2.imread(f'pup4/{n}.png',-1)
def pm(i):
    i=i.astype(np.float32);i[...,:3]*=i[...,3:]/255;return i.clip(0,255).astype(np.uint8)
def crop(i):
    x,y,w,h=cv2.boundingRect(i[...,3]);return pm(i)[y:y+h,x:x+w],(x/S,y/S)
c01=lambda x:min(1.,max(0.,x))
seg=lambda t,a,b:c01((t-a)/(b-a))
eo=lambda x:1-(1-x)**3
ei=lambda x:x**3
eio=lambda x:x*x*(3-2*x)
def back(x,s=1.5):x-=1;return x*x*((s+1)*x+s)+1
def over(dst,src,M):
    """premultiplied layer placed with affine M, only touching its own bounds"""
    M=np.array(M,float);M[:,2]*=S;h,w=src.shape[:2];p=M@np.array([[0,w,0,w],[0,0,h,h],[1,1,1,1.]])
    x0,y0=np.floor(p.min(1)).astype(int)-1;x1,y1=np.ceil(p.max(1)).astype(int)+2
    x0,y0,x1,y1=max(x0,0),max(y0,0),min(x1,W),min(y1,H)
    if x1-x0<2 or y1-y0<2:return
    M[0,2]-=x0;M[1,2]-=y0
    s=cv2.warpAffine(src,np.float32(M),(x1-x0,y1-y0),flags=cv2.INTER_LINEAR if abs(M[0,0])>.55 else cv2.INTER_AREA,borderValue=0)
    d=dst[y0:y1,x0:x1];inv=cv2.merge([255-s[...,3]]*3);d[:]=cv2.add(cv2.multiply(d,inv,scale=1/255.),s[...,:3])
def aff(pivot,pos,sx,sy,rot=0,sh=0):
    r=np.deg2rad(rot);A=np.array([[np.cos(r),-np.sin(r)],[np.sin(r),np.cos(r)]])@np.array([[sx,sh*sy],[0,sy]])
    return np.column_stack([A,np.array(pos)-A@np.array(pivot)])
# torn halves -------------------------------------------------------------
def torn(img,p,q,seed,shadow=True):
    rng=np.random.RandomState(seed);n=900;t=np.linspace(-.08,1.08,n);p,q=np.array(p,float)*S,np.array(q,float)*S;d=q-p;L=np.hypot(*d);nr=np.array([-d[1],d[0]])/L
    def noise(a):
        z=np.zeros(n)
        for k,amp in((9,.55),(31,.3),(110,.13),(420,.05)):z+=np.interp(t,np.linspace(-.08,1.08,k),rng.uniform(-1,1,k))*amp
        return z*a
    e1=noise(26*S);e2=noise(11*S);base=p+t[:,None]*d;out=[]
    for sgn in(1,-1):
        far=[q+d*.6+nr*sgn*3000*S,p-d*.6+nr*sgn*3000*S]
        def mask(off):
            m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32(np.vstack([base+nr*(off[:,None]),far])*8)],255,cv2.LINE_AA,3);return m
        inner=mask(e1+sgn*0.0);outer=mask(e1-sgn*(17*S+np.abs(e2)))
        g=np.random.RandomState(1).normal(0,5,(H,W)).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),1)[...,None]*1.6
        rim=np.clip(np.array([228,238,243],np.float32)+g,0,255);a=inner[...,None]/255.
        rgb=img*a+rim*(1-a);o=outer.astype(np.float32)/255
        sd=cv2.GaussianBlur(cv2.warpAffine(outer,np.float32([[1,0,6*S],[0,1,10*S*sgn]]),(W,H),borderMode=cv2.BORDER_REPLICATE),(0,0),14*S).astype(np.float32)/255*.5
        al=o+(1-o)*sd;out.append(np.dstack([rgb*o[...,None],al*255]).clip(0,255).astype(np.uint8))
    return out
def bolts(im,c,r,alpha,seed=7,n=13,cols=((24,34,236),(22,20,20))):
    rng=np.random.RandomState(seed)
    for k in range(n):
        th=k*2*np.pi/n+rng.uniform(-.18,.18);l=rng.uniform(.7,1.25);a=r*l;b=a+alpha*rng.uniform(120,330);wd=alpha*rng.uniform(7,17)
        if alpha<.03:continue
        u=np.array([np.cos(th),np.sin(th)]);v=np.array([-u[1],u[0]]);m=(a+b)/2
        pts=[u*b,u*m+v*wd*1.6,u*m+v*wd*.2,u*a,u*m-v*wd*1.4,u*m-v*wd*.1]
        cv2.fillPoly(im,[np.int32((np.array(pts)+c)*8*S)],cols[k%3==0],cv2.LINE_AA,3)
def crescent(im,c,r0,a0,a1,th,col):
    if a1-a0<1:return
    a=np.deg2rad(np.linspace(a0,a1,160));w=np.sin(np.linspace(0,np.pi,160))**.8*th*np.linspace(.35,1,160)
    o=np.c_[np.cos(a)*(r0+w*.5),np.sin(a)*(r0+w*.5)*.62];i=np.c_[np.cos(a)*(r0-w*.5),np.sin(a)*(r0-w*.5)*.62]
    cv2.fillPoly(im,[np.int32((np.vstack([o,i[::-1]])+c)*8*S)],col,cv2.LINE_AA,3)
