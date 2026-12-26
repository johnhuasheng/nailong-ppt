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
arms,ao=crop(rd('arms'));rais,ro=crop(rd('raise'));swg,so=crop(rd('swing'));gia,go=crop(rd('giant'))
b3u,b4u,paper=rd('bg3u'),rd('bg4u'),rd('paper');b4=cv2.imread('bg4/4.jpg');b3=cv2.imread('bg4/3.jpg')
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
ripA=torn(b3u,(-20,900),(1940,250),3)
paperS=paper.copy()
ripB=None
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
T1,T2,T3,T4,END=.14,.40,.74,1.12,1.62
SL=((-30,985),(1950,330))      # slash line of the sword cut
def foot(i,o,x,y):return (x-o[0],y-o[1])
def scene_mid(t,im,between=None):
    """plain paper: leap + spin, land, wind up, slash"""
    im[:]=paper
    f=eo(seg(t,T1,.5));bolts(im,(900,560),180+620*f,np.sin(np.pi*seg(t,T1+.02,.52)))
    d=seg(t,T2+.01,T2+.24);bolts(im,(985,905),230+260*eo(d),.55*np.sin(np.pi*d),11,9,((22,20,20),(22,20,20)))
    if between:between()
    if t<T3-.02 and t>=T2-.10:
        k=seg(t,T2-.10,T2+.02);land=seg(t,T2,T2+.22)
        sq=1-.13*np.sin(np.pi*land)*(1-land)*2
        flip=np.sin(np.pi/2*seg(t,T2-.10,T2+.015));wind=eio(seg(t,T3-.17,T3-.03))
        y=905-170*(1-k)**1.5*(k<1)
        over(im,rais,aff(foot(rais,ro,1000,880),(985+45*wind,y),max(.06,flip)*(2-sq)*1.02,sq*1.02,7*wind-9*(1-k)))
    if t>=T3-.02:
        k=eo(seg(t,T3-.02,T3+.13));hold=seg(t,T3+.10,T4+.1)
        x=1330-250*(1-k)-26*hold;rot=26*(1-k)-1.5*hold
        over(im,swg,aff(foot(swg,so,1330,860),(x+70,905),1.10+.03*hold,1.10+.03*hold,rot))
        s=seg(t,T3-.03,T3+.10);e=seg(t,T3+.05,T3+.26);a1=300-215*eo(s);a0=300-215*eo(e)
        for th,col,dr in((190,(20,20,24),12),(150,(28,36,238),0),(86,(250,252,255),-10)):crescent(im,np.array([1130,640]),820+dr,a1,a0,th*(1-.6*e),col)
def comp(t):
    im=np.empty((H,W,3),np.uint8)
    if t<T1:
        im[:]=b3u;k=eio(seg(t,0,T1));over(im,arms,aff(foot(arms,ao,590,1050),(590,1050),1+.07*k,1-.10*k))
    elif t<T4:
        k=seg(t,T1,T1+.36)
        def rip():
            if k>=1:return
            g=ei(k)*.75+k*.25
            over(im,ripA[0],aff((960,540),(960-120*g,540+1150*g),1+.12*c01(g*6),1+.12*c01(g*6),9*g));over(im,ripA[1],aff((960,540),(960+160*g,540-1050*g),1+.12*c01(g*6),1+.12*c01(g*6),-8*g))
        scene_mid(t,im,rip)
        u=seg(t,T1,T2-.05)
        if t<T2-.10:      # leap in front of the ripping page
            v=eo(u);sx=max(.05,abs(np.cos(np.pi/2*seg(t,T2-.20,T2-.10))));st=1+.12*np.sin(np.pi*u)
            sc=1-.24*eio(u);x=590+395*eio(u);y=1050-300*np.sin(np.pi*min(u*.62,1))+60*u
            over(im,arms,aff(foot(arms,ao,590,1050),(x,y),sc*sx/st**.5,sc*st,-10*np.sin(np.pi*u)))
    else:
        g=seg(t,T4,T4+.34);h=eo(seg(t,T4+.02,END-.14));bk=back(seg(t,T4+.02,END-.12),1.15)
        z=1+.06*(1-h);im[:]=cv2.warpAffine(b4u,np.float32(aff((960*S,540*S),(960*S,540*S),z,z)),(W,H),borderMode=cv2.BORDER_REPLICATE)
        q=1-bk;over(im,gia,aff((1480-go[0],1079-go[1]),(1480+330*q,1079+760*q),1-.16*q,1-.16*q,13*q))
        if g<1:
            gg=ei(g)*.7+g*.3
            over(im,ripB[0],aff((960,540),(960-80*gg,540+1100*gg),1+.12*c01(gg*6),1+.12*c01(gg*6),7*gg));over(im,ripB[1],aff((960,540),(960+130*gg,540-1150*gg),1+.12*c01(gg*6),1+.12*c01(gg*6),-7*gg))
    # cut flash along the slash line, impact shake
    fl=seg(t,T4-.07,T4+.10)
    if 0<fl<1:
        p,q=np.array(SL[0],float),np.array(SL[1],float);d=q-p;n=np.array([-d[1],d[0]])/np.hypot(*d);hd=eo(seg(t,T4-.07,T4-.005));tl=eo(seg(t,T4+.0,T4+.10));w=26*np.sin(np.pi*fl)
        a,b=q-d*hd,q-d*tl*.95
        for ww,c in((w*1.9,(20,20,24)),(w,(255,255,255))):cv2.fillPoly(im,[np.int32(np.array([a,(a+b)/2+n*ww,b,(a+b)/2-n*ww])*8*S)],c,cv2.LINE_AA,3)
    amp=0
    for t0,am in((T2,10),(T3+.05,9),(T4,13)):
        dt=t-t0
        if 0<=dt<.22:amp+=am*(1-dt/.22)**2*np.sin(dt*95)
    if abs(amp)>.3:im=cv2.warpAffine(im,np.float32([[1,0,amp*.6*S],[0,1,amp*S]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    return im
CUTS=(T1,T2-.10,T3-.02,T4)
def frame(i,sub=6):
    t=i/FPS
    if i==0:return b3
    if t>=END:return b4
    if t<T1-.03:return comp(t)
    if T3-.03<t<T3+.09 or T2-.2<t<T2-.05:sub=12
    acc=np.zeros((H,W,3),np.uint16)
    for k in range(sub):
        tt=t+(k/sub)*.28/FPS
        for cu in CUTS:
            if t<cu<=tt:tt=cu-1e-4
        acc+=comp(tt)
    return (acc//sub).astype(np.uint8)
def init():
    global ripB
    m=np.empty((H,W,3),np.uint8);scene_mid(T4-1e-4,m);ripB=torn(m,*SL,8)
init()
N=int((END+.10)*FPS)
if __name__=='__main__':
    if len(sys.argv)>1:
        L=[int(x) for x in sys.argv[1:]]
        with ProcessPoolExecutor(4) as e:r=list(e.map(frame,L))
        r=[cv2.putText(cv2.resize(x,(640,360),interpolation=cv2.INTER_AREA),str(i),(8,28),0,.9,(0,255,255),2) for x,i in zip(r,L)]
        while len(r)%4:r.append(np.zeros_like(r[0]))
        cv2.imwrite('an.jpg',np.vstack([np.hstack(r[i:i+4]) for i in range(0,len(r),4)]));sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-profile:v','high','-level','5.2','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709','-crf','17','-maxrate','80M','-bufsize','80M','-bf','0','-g','30','-preset','medium','-movflags','+faststart','-an','pup4/sword.mp4'],stdin=subprocess.PIPE)
    with ProcessPoolExecutor(4) as e:
        for f in e.map(frame,range(N),chunksize=2):p.stdin.write(f.tobytes())
    p.stdin.close();p.wait()
