"""Backgrounds without the character, and paint-splash layers, at 4K."""
import cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
from bgfn import load,finish
from hd import hd2
from up4k import al
cv2.setNumThreads(1);W,H=1920,1080
F=lambda n:finish(load(n))
A=lambda n:cv2.imread(f'pup/{n}.png',-1)[...,3]
dil=lambda m,k:cv2.dilate(m,np.ones((k,k),np.uint8))
soft=lambda m,s:cv2.GaussianBlur(m,(0,0),s)[...,None]/255.
def mixm(a,b,m,s=2):x=soft(m,s);return (a*(1-x)+b*x).astype(np.uint8)
def inp(im,m,r=6):
    s=cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA);k=(dil(cv2.resize(m,(480,270)),5)>20).astype(np.uint8)*255
    f=cv2.resize(cv2.inpaint(s,k,r,cv2.INPAINT_TELEA),(W,H),interpolation=cv2.INTER_CUBIC);return mixm(im,f,dil(m,9))
wa=lambda im,M,b=cv2.BORDER_REPLICATE:cv2.warpAffine(im,np.float32(M),(W,H),flags=cv2.INTER_LANCZOS4 if im.ndim==3 else cv2.INTER_LINEAR,borderMode=b)
def out(n,im,a=None):
    cv2.imwrite(f'pup/{n}.png',im if a is None else np.dstack([im,a]),[16,1]);h=hd2(im,grain=1.3)
    cv2.imwrite(f'pup4/{n}.png',h if a is None else np.dstack([h,al(a)]),[16,1])
def key(n,char,k=25,ymax=1080):
    im=F(n);m=dil(char,k);im=inp(im,m);L=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32)
    p=np.array([238,130,140],np.float32);p=np.median(L[(np.abs(L-p).max(2)<16)],axis=0);d=np.linalg.norm((L-p)*[.8,1.4,1.2],axis=2)
    a=(np.clip((d-26)/22,0,1)*255).astype(np.uint8);a[ymax:]=0;a[1015:,1700:]=0;return im,a
M345=np.array([[1.522,-.1,-381.209],[.1,1.522,-378.841]])
def j(n):
    if n=='s128':out('s128',wa(F(128),[[1.005,.002,-5.4],[-.002,1.005,1.6]]))
    if n=='s130':
        s=wa(F(130),[[1.005,.002,-5.427],[-.002,1.005,1.618]]);out('s130',s);out('bg1u',mixm(cv2.imread('bg/1.jpg'),s,dil(A('fly'),13)))
    if n=='bg2u':
        b=cv2.imread('bg/2.jpg');hole=dil(A('punch'),17);o=b.copy()
        c=np.zeros((H,W),np.uint8);cv2.fillPoly(c,[np.int32([(1880,480),(1910,300),(1980,260),(1920+0,200)])],0)
        for f,ch in((176,dil(A('bigfist'),21)),(180,None),(182,None)):
            if ch is None:
                ch=np.full((H,W),255,np.uint8);x0=1000;ch[:,x0:]=0
                q=[(860,330),(1450,330),(1450,900),(860,900)] if f==180 else [(900,360),(1250,360),(1250,830),(900,830)];cv2.fillPoly(ch,[np.int32(q)],255)
                if f==182:ch[560:,:]=255;ch[:,1500:]=255
                if f==180:ch[640:,1300:]=255
            ok=cv2.bitwise_and(hole,255-ch);o=mixm(o,F(f),ok,1.5);hole=cv2.bitwise_and(hole,ch)
        out('bg2u',inp(o,hole))
    if n=='bg5u':
        f=F(345);cm=dil(A('crouch'),15);cm[780:860,640:1090]=255;f=inp(f,cm);out('page5',f)
        b=cv2.imread('bg/5.jpg');out('bg5u',mixm(b,wa(f,M345),dil(A('tiltc'),19)))
    if n in KEY:
        fr,ch,y=KEY[n]
        if ch is None:ch=np.zeros((H,W),np.uint8);cv2.fillPoly(ch,[np.int32([(670,310),(760,270),(870,300),(900,420),(1010,500),(990,560),(960,820),(920,1000),(560,1000),(520,700),(560,500),(640,420)])],255)
        else:ch=A(ch)
        out(n,*key(fr,ch,ymax=y))
KEY={'splat':(285,'hold',1080),'strokes':(297,'spinc',1080),'fan':(299,'slash',1080),'blast':(536,None,1040),'rays':(190,'lean',1080)}
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e:list(e.map(j,['bg2u','bg5u','s130','s128',*KEY]))
    r=[]
    for n in['bg1u','s128','bg2u','bg5u','page5','splat','strokes','fan','blast','rays']:
        i=cv2.imread(f'pup/{n}.png',-1)
        if i.shape[2]==4:a=i[...,3:]/255.;i=(i[...,:3]*a+np.array([225,239,251])*(1-a)).astype(np.uint8)
        r.append(cv2.putText(cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA),n,(8,28),0,.9,(255,0,0),2))
    r+=[np.zeros_like(r[0])]*2
    cv2.imwrite('p3.jpg',np.vstack([np.hstack(r[i:i+3]) for i in range(0,12,3)]))
