"""The other page-turn clips, 3840x2160 @ 60 fps. usage: anim5.py CLIP [frame numbers -> contact sheet]"""
from lib4k import *
import lib4k
cv2.setNumThreads(1)
name=sys.argv[1]
def L(n):i,o=crop(rd(n));return i,o
BG=lambda n:cv2.imread(f'bg4/{n}.jpg')
def put(im,l,pivot,pos,sx,sy=None,rot=0):
    i,o=l;over(im,i,aff((pivot[0]-o[0],pivot[1]-o[1]),pos,sx,sx if sy is None else sy,rot))
def cam(im,src,z=1,c=(960,540),dx=0,dy=0,rot=0):
    M=aff((c[0]*S,c[1]*S),((c[0]+dx)*S,(c[1]+dy)*S),z,z,rot);im[:]=cv2.warpAffine(src,np.float32(M),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def star(im,img,c,r,seed=1,n=26,rot=0,rim=15):
    """reveal img through a jagged torn hole that grows from c"""
    if r<=2:return
    rg=np.random.RandomState(seed);th=np.linspace(0,2*np.pi,2*n,endpoint=False)+rg.uniform(-.05,.05,2*n)+rot
    q=np.where(np.arange(2*n)%2==0,rg.uniform(1.0,1.45,2*n),rg.uniform(.62,.82,2*n))*r;p=np.c_[np.cos(th)*q*1.25,np.sin(th)*q]
    for g,src in((rim,None),(0,img)):
        m=np.zeros((H,W),np.uint8);k=(1+g/max(r,40));cv2.fillPoly(m,[np.int32((p*k+c)*8*S)],255,cv2.LINE_AA,3)
        x,y,w,h=cv2.boundingRect(m)
        if w==0:return
        s=np.s_[y:y+h,x:x+w];a=cv2.merge([m[s]]*3);d=im[s]
        o=np.full_like(d,(238,244,248)) if src is None else src[s]
        d[:]=cv2.add(cv2.multiply(d,cv2.bitwise_not(a),scale=1/255.),cv2.multiply(o,a,scale=1/255.))
def grow(im,c,r,seed,draw):
    """draw a full-frame layer, visible only inside a growing jagged patch (no picture edges)"""
    if r>=1800:draw(im);return
    q=im.copy();draw(q);star(im,q,c,r,seed,rim=0)
def lines(im,c,r,alpha,seed=3,n=40,col=(20,20,24)):
    if alpha<.02:return
    rg=np.random.RandomState(seed)
    for k in range(n):
        th=rg.uniform(0,2*np.pi);a=r*rg.uniform(1,1.5);b=a+2200;wd=alpha*rg.uniform(4,20);u=np.array([np.cos(th),np.sin(th)]);v=np.array([-u[1],u[0]])
        cv2.fillPoly(im,[np.int32((np.array([u*a,u*b+v*wd,u*b-v*wd])+c)*8*S)],col if k%4 else (28,36,228),cv2.LINE_AA,3)
def shake(im,t,hits):
    amp=0
    for t0,am in hits:
        dt=t-t0
        if 0<=dt<.2:amp+=am*(1-dt/.2)**2*np.sin(dt*95)
    return cv2.warpAffine(im,np.float32([[1,0,amp*.6*S],[0,1,amp*S]]),(W,H),borderMode=cv2.BORDER_REFLECT) if abs(amp)>.3 else im
def cutflash(im,t,t0,p,q,w0=26):
    fl=seg(t,t0-.07,t0+.10)
    if 0<fl<1:
        p,q=np.array(p,float),np.array(q,float);d=q-p;n=np.array([-d[1],d[0]])/np.hypot(*d);hd=eo(seg(t,t0-.07,t0-.005));tl=eo(seg(t,t0,t0+.1));w=w0*np.sin(np.pi*fl);a,b=q-d*hd,q-d*tl*.95
        for ww,c in((w*1.9,(20,20,24)),(w,(255,255,255))):cv2.fillPoly(im,[np.int32(np.array([a,(a+b)/2+n*ww,b,(a+b)/2-n*ww])*8*S)],c,cv2.LINE_AA,3)
def half(im,l,g,dx,dy,rot):z=1+.12*c01(g*6);over(im,l,aff((960,540),(960+dx*g,540+dy*g),z,z,rot*g))
new=lambda:np.empty((H,W,3),np.uint8)
def arrive(im,t,t0,b3u,arms,src=(960,1000),s0=.8):
    """arms-crossed landing shared by the clips that end on the section page"""
    k=seg(t,t0,t0+.24);v=eo(k);land=seg(t,t0+.2,t0+.42);sq=1-.10*np.sin(np.pi*land)*(1-land)*2
    x=src[0]+(590-src[0])*v;y=src[1]+(1050-src[1])*v-45*np.sin(np.pi*k);sc=s0+(1-s0)*v
    put(im,arms,(590,1050),(x,y),sc*(2-sq),sc*sq,8*(1-v))
if name=='c2':
    T,END,CUTS=1.5,1.36,(.24,.31,)
    b1,b2=BG(1),BG(2);s1,s8,s0=rd('bg1u'),rd('s128'),rd('s130');u2=rd('bg2u');fly=L('fly');pun=L('punch');R=torn(s0,(1058,1100),(874,-20),4);blk=np.full_like(s0,(12,10,10));first,last=b1,b2
    def comp(t):
        im=new()
        if t<.24:
            k=eio(seg(t,0,.10));m=ei(seg(t,.10,.24));(im.__setitem__(slice(None),b1) if t<.10 else cam(im,s0,1+.02*m));z=(1+.05*k)*(1-.42*m);put(im,fly,(960,560),(960,560+10*m),z,z*(1-.05*m),-.8*k)
        elif t<.31:cam(im,s8,1.02+.02*seg(t,.24,.31))
        else:
            g=seg(t,.42,.92);g=(g*g*g*.65+g*.35);
            if g<=0:cam(im,s0,1.035-.035*eo(seg(t,.31,.42)))
            else:
                im[:]=blk;r=eo(seg(t,.60,.98))
                if r<1:star(im,u2,(1180,600),1750*r,3,rot=.3*r)
                else:im[:]=u2
                b=back(seg(t,.60,END-.10),1.25);q=1-b
                if t>.60:put(im,pun,(1560,1079),(1560-90*q,1079+max(0,820*q)),1-.22*q,None,-9*q)
                if g<1:half(im,R[1],g,-1500,-60,-9);half(im,R[0],g,1500,60,9)
        return shake(im,t,((.31,12),(.42,7),(.92,6)))
if name=='c3':
    T,END,CUTS=1.75,1.62,(.13,.52,.78,.96)
    b2,b3=BG(2),BG(3);u2,u3,pap,arms=rd('bg2u'),rd('bg3u'),rd('paper'),L('arms');pun,big,face,lean,rays=map(L,('punch','bigfist','face','lean','rays'));first,last=b2,b3
    def comp(t):
        im=new()
        if t<.13:
            k=eio(seg(t,0,.13));im[:]=b2;put(im,pun,(1700,1079),(1700,1079),1+.035*k)
        elif t<.52:
            k=back(seg(t,.13,.27),1.8);h=seg(t,.27,.40);z=ei(seg(t,.39,.52));cam(im,u2,1.03+.03*h+.5*z,(700,480))
            lines(im,(700,480),620,np.sin(np.pi*seg(t,.14,.42)));s=(.80+.20*k+.03*h)*(1+2.6*z);put(im,big,(700+700*(1-z),480+599*(1-z)),(700+700*(1-z),480+599*(1-z)),s)
            if t>.45:star(im,pap,(620,430),1900*ei(seg(t,.45,.52)),5)
        else:
            im[:]=pap;rr=eo(seg(t,.54,.80));fade=seg(t,.98,1.26)
            grow(im,(1200,590),60+1900*rr,6,lambda q:put(q,rays,(1250,600),(1230,590),1.12+.10*seg(t,.52,1.2),None,-5*(1-rr)))
            if t<.78:
                k=back(seg(t,.52,.74),1.1);put(im,face,(956,538),(1130-174*k,560-22*k),.08+.92*k,None,-40*(1-k))
            else:
                if t<.96:
                    k=eo(seg(t,.78,.90));j=ei(seg(t,.88,.96));put(im,lean,(880,1050),(940-60*j,1062-30*j),1.10-.14*k,(1.02-.05*k)*(1+.05*j),2*j)
                else:
                    r=eo(seg(t,.98,1.36))
                    if r<1:star(im,u3,(900,560),1750*r,9)
                    else:im[:]=u3
                    bolts(im,(620,1040),260+300*eo(seg(t,1.16,1.40)),.7*np.sin(np.pi*seg(t,1.16,1.40)),11,9,((22,20,20),)*2);arrive(im,t,.96,u3,arms,(860,1040),.92)
        return shake(im,t,((.22,14),(.52,8),(.70,8),(1.17,9)))
if name=='tilt':
    T,END,CUTS=2.0,1.88,(.14,.45,.57,.69,.81,1.10)
    b4,b5=BG(4),BG(5);u4,u5,pap=rd('bg4u'),rd('bg5u'),rd('paper');gia,hold,sa,sb,sc_,sl,tc,spl,stk,fan=map(L,('giant','hold','spina','spinb','spinc','slash','tiltc','splat','strokes','fan'));first,last=b4,b5
    def comp(t):
        im=new()
        if t<.14:
            k=eio(seg(t,0,.14));im[:]=b4;put(im,gia,(1600,1079),(1600,1079),1+.035*k)
        elif t<.45:
            im[:]=pap;a=eo(seg(t,.14,.30));b=ei(seg(t,.27,.45));z=1.48-.46*a;r=z*(1-.93*b)
            put(im,spl,(1000,560),(1110-110*a,570-10*a),r,None,-10*b);z*=1-.40*b;put(im,hold,(1000,600),(1110-110*a,610-10*a),z,None,6*b)
        elif t<1.10:
            im[:]=pap;w=eo(seg(t,.55,.76))
            if t<.81 and w>0:grow(im,(1000,560),1850*w,8,lambda q:put(q,stk,(1000,560),(1000,560),1.02))
            if t<.57:
                k=eo(seg(t,.45,.57));put(im,sa,(1000,830),(1000,850+18*(1-k)),(.70+.30*k)*(.55+.45*np.sin(np.pi*(.25+.6*k))),.70+.30*k,-10*(1-k))
            elif t<.69:
                k=seg(t,.57,.69);put(im,sb,(960,890),(985-10*k,880),(1.0+.04*k)*(.60+.40*np.sin(np.pi*(.2+.6*k))),1.0+.02*k,4-6*k)
            elif t<.81:
                k=seg(t,.69,.81);put(im,sc_,(1000,890),(980-60*k,880),1.02*(.62+.38*np.sin(np.pi*(.2+.6*k))),1.02,-3+5*k)
            else:
                f=eo(seg(t,.81,1.0));h=seg(t,.95,1.12);grow(im,(880,560),1850*f,9,lambda q:put(q,fan,(800,560),(850,560),1.08+.05*h));k=back(seg(t,.81,.92),1.6)
                put(im,sl,(740,880),(880-60*k-10*h,900),.94+.12*k+.02*h,None,-8*(1-k))
                s=seg(t,.80,.94);e=seg(t,.88,1.10)
                for th,col,dr in((170,(20,20,24),12),(134,(28,36,238),0),(76,(250,252,255),-10)):crescent(im,np.array([900,600]),760+dr,-150+215*eo(e),-150+215*eo(s),th*(1-.6*e),col)
        else:
            r=eo(seg(t,1.08,1.50))
            if r<1:
                im[:]=pap;put(im,fan,(800,560),(850,560),1.13+.3*seg(t,1.10,1.3));star(im,u5,(1000,560),1850*r,14)
            else:im[:]=u5
            k=back(seg(t,1.10,END-.12),1.2);q=1-k;put(im,tc,(560,1010),(560+300*q,1010-40*q),1-.18*q,None,10*q)
        return shake(im,t,((.14,8),(.84,13),(1.30,8)))
if name=='sec':
    T,END,CUTS=1.75,1.64,(.22,.64,.92)
    b5,b3=BG(5),BG(3);u5,pg,u3,pap,arms=rd('bg5u'),rd('page5'),rd('bg3u'),rd('paper'),L('arms');tc,cr,bp,bl=map(L,('tiltc','crouch','burstp','blast'));SL=((-30,1010),(1950,60));R=torn(pg,*SL,8);first,last=b5,b3
    M0=np.array([[1.522,-.1,-381.209],[.1,1.522,-378.841]])
    def comp(t):
        im=new()
        if t<.50:
            k=eio(seg(t,.03,.36))
            if t<.05:im[:]=u5
            else:
                M=M0*(1-k)+np.array([[1,0,0],[0,1,0]])*k;M[:,2]*=S;im[:]=cv2.warpAffine(pg,np.float32(M),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            z=1/(1+.522*k)
            if t<.22:
                sq=1-.12*eio(seg(t,.08,.22));put(im,tc,(560,1010),(560+240*k,1010-200*k),z*(2-sq),z*sq,-3*k)
            else:
                q=eo(seg(t,.22,.34));put(im,cr,(880,830),(800+80*k,810+20*k),(1.35-.35*k)*(1+.12*(1-q)),(1.35-.35*k)*(1-.10*(1-q)))
        else:
            im[:]=pap;g=seg(t,.50,.86);g=g*g*.7+g*.3;v=eo(seg(t,.64,.94))
            if t>=.64:grow(im,(960,580),120+1700*v,12,lambda q:put(q,bl,(960,560),(960,560),1.03+.06*v+.4*ei(seg(t,.90,1.25)),None,-5*(1-v)))
            if t<.92:
                if g<1:half(im,R[0],g,-300,1250,-5);half(im,R[1],g,300,-1250,5)
                if t<.64:
                    a=eio(seg(t,.52,.64));put(im,cr,(880,830),(880+50*a,830),1+.06*a,1-.16*a)
                else:
                    k=back(seg(t,.64,.80),1.7);put(im,bp,(930,840),(940,850-70*np.sin(np.pi*seg(t,.64,.92))),.90+.45*k,None,-6*(1-k))
            else:
                r=eo(seg(t,1.0,1.36))
                if r<1:star(im,u3,(900,560),1750*r,9)
                else:im[:]=u3
                bolts(im,(620,1040),260+300*eo(seg(t,1.12,1.36)),.7*np.sin(np.pi*seg(t,1.12,1.36)),11,9,((22,20,20),)*2);arrive(im,t,.92,u3,arms,(900,1030),.80)
        cutflash(im,t,.50,*SL)
        return shake(im,t,((.33,6),(.50,12),(.68,10),(1.13,9)))
def frame(i,sub=6):
    t=i/FPS
    if i==0:return first
    if t>=END:return last
    if t<.03:return comp(t)
    acc=np.zeros((H,W,3),np.uint16)
    for k in range(sub):
        tt=t+(k/sub)*.28/FPS
        for cu in CUTS:
            if t<cu<=tt:tt=cu-1e-4
        acc+=comp(tt)
    return (acc//sub).astype(np.uint8)
def enc(frames,out,crf='17'):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-profile:v','high','-level','5.2','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709','-crf',crf,'-maxrate','80M','-bufsize','80M','-bf','0','-g','30','-preset','medium','-movflags','+faststart','-an',out],stdin=subprocess.PIPE)
    for f in frames:p.stdin.write(f.tobytes())
    p.stdin.close();p.wait()
if __name__=='__main__':
    N=int(T*FPS);A=[int(x) for x in sys.argv[2:]]
    if A:
        if A==[0]:A=[int(round(x)) for x in np.linspace(2,END*60+1,24)]
        with ProcessPoolExecutor(2) as e:r=list(e.map(lambda_f:=frame,A)) if 0 else list(e.map(frame,A,[1]*len(A)))
        r=[cv2.putText(cv2.resize(x,(480,270),interpolation=cv2.INTER_AREA),str(i),(8,28),0,.8,(255,0,255),2) for x,i in zip(r,A)]
        while len(r)%4:r.append(np.zeros_like(r[0]))
        cv2.imwrite(f'an_{name}.jpg',np.vstack([np.hstack(r[i:i+4]) for i in range(0,len(r),4)]))
    else:
        with ProcessPoolExecutor(4) as e:enc(e.map(frame,range(N),chunksize=2),f'pup4/{name}.mp4')
