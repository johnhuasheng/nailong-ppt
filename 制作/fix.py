import cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
from scenes import *
Mi=np.vstack([M345,[0,0,1]]);Mi=np.linalg.inv(Mi)[:2]
def jag(p,q,n,a,rg):
    t=np.linspace(0,1,n)[:,None];p,q=np.array(p,float),np.array(q,float);d=(q-p)/np.hypot(*(q-p));return p+(q-p)*t+np.array([-d[1],d[0]])*rg.uniform(-a,a,(n,1))
def fillhole(im,hole,M=None):
    rg=np.random.RandomState(4);poly=np.vstack([jag((905,280),(778,1008),50,5,rg),jag((778,1008),(1450,858),50,4,rg),[(1450,280)]])
    if M is not None:poly=poly@M[:,:2].T+M[:,2]
    red=np.full_like(im,(16,34,236));cr=np.full_like(im,np.median(im[(im.min(2)>215)],axis=0).astype(np.uint8))
    m=np.zeros((H,W),np.uint8);r=cv2.fillPoly(m.copy(),[np.int32(poly*8)],255,cv2.LINE_AA,3);x=mixm(red,np.full_like(im,(235,243,248)),cv2.dilate(r,np.ones((13,13))),.8);x=mixm(x,cr,r,.8)
    x=np.clip(x+cv2.GaussianBlur(rg.normal(0,14,(H,W)).astype(np.float32),(0,0),3)[...,None]*2,0,255).astype(np.uint8);return mixm(im,x,hole,4)
def g(n):
    if n=='page5':
        f=F(345);h=dil(A('crouch'),15);h=cv2.fillPoly(h,[np.int32([(690,800),(750,850),(1080,815),(1060,770),(900,780)])],255);f=corner_(f);out('page5',fillhole(f,h,Mi))
    if n=='bg5u':out('bg5u',fillhole(cv2.imread('bg/5.jpg'),dil(A('tiltc'),19)))
    if n in('rays','strokes','fan'):
        fr,ch,y=KEY[n];im,a=key(fr,A(ch),ymax=y);a[dil(A(ch),27)>0]=0;out(n,im,a)
    if n=='blast':
        im=F(536);hole=np.zeros((H,W),np.uint8);cv2.fillPoly(hole,[np.int32([(630,290),(760,240),(890,275),(940,410),(1035,490),(1020,570),(990,830),(925,960),(980,1010),(460,1010),(560,900),(500,700),(530,490),(600,400)])],255)
        fl=im[:,::-1];sh=np.empty_like(im);xs=np.clip(2*1022-np.arange(W),0,W-1);sh=im[:,xs];im=mixm(im,sh,hole,2)
        L=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32);p=np.median(L[(np.abs(L-np.array([238,130,140])).max(2)<16)],axis=0);d=np.linalg.norm((L-p)*[.8,1.4,1.2],axis=2);a=(np.clip((d-26)/22,0,1)*255).astype(np.uint8);a[1035:]=0;a[1015:,1700:]=0;out(n,im,a)
    if n=='face':
        for d,k in(('pup',1),('pup4',2)):
            i=cv2.imread(f'{d}/face.png',-1);m=np.zeros(i.shape[:2],np.uint8);cv2.rectangle(m,(850*k,100*k),(935*k,205*k),255,-1);c=i[...,:3].copy();b=cv2.medianBlur(c,81);c=mixm(c,b,m,6) if k==1 else (c*(1-soft(m,8))+b*soft(m,8)).astype(np.uint8);cv2.imwrite(f'{d}/face.png',np.dstack([c,i[...,3]]),[16,1])
def corner_(f):return f
if __name__=='__main__':
    L_=['blast','page5','bg5u','rays','strokes','fan','face']
    with ProcessPoolExecutor(4) as e:list(e.map(g,L_))
    r=[]
    for n in L_[:6]:
        i=cv2.imread(f'pup/{n}.png',-1)
        if i.shape[2]==4:a=i[...,3:]/255.;i=(i[...,:3]*a+np.array([225,239,251])*(1-a)).astype(np.uint8)
        r.append(cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA))
    cv2.imwrite('p3.jpg',np.vstack([np.hstack(r[:3]),np.hstack(r[3:])]))
