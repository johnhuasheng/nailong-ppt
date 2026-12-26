import cv2,numpy as np
W,H=1920,1080
def full(n,avg=()):
    ims=[cv2.imread(f'f/{i:04d}.jpg') for i in (n,*avg)]
    im=np.mean(ims,0).astype(np.uint8) if len(ims)>1 else ims[0]
    return cv2.resize(im[5:1075,1:1724],(W,H),interpolation=cv2.INTER_LANCZOS4)
def sharp(im,a=.45): return cv2.addWeighted(im,1+a,cv2.GaussianBlur(im,(0,0),1.6),-a,0)
def fill(m):
    c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);o=np.zeros_like(m);cv2.drawContours(o,[max(c,key=cv2.contourArea)],-1,255,-1);return o
def soft(m,s=1.2): return cv2.GaussianBlur(m,(0,0),s)
def grab(im,poly,yel=True,it=6):
    p=np.zeros((H,W),np.uint8);cv2.fillPoly(p,[np.int32(poly)],255)
    g=np.full((H,W),cv2.GC_BGD,np.uint8);g[cv2.dilate(p,np.ones((41,41)))>0]=cv2.GC_PR_BGD;g[p>0]=cv2.GC_PR_FGD;g[cv2.erode(p,np.ones((45,45)))>0]=cv2.GC_FGD
    cv2.grabCut(im,g,None,np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_MASK)
    m=np.where((g==1)|(g==3),255,0).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(9,9)));return fill(m)
def save(n,im,m): cv2.imwrite(f'pup/{n}.png',np.dstack([im,m]))
def under(im,m,n):
    s=cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA);k=cv2.dilate(cv2.resize(m,(480,270)),np.ones((7,7)));k=(k>20).astype(np.uint8)*255
    f=cv2.inpaint(s,k,6,cv2.INPAINT_TELEA);f=cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC);a=soft(cv2.dilate(m,np.ones((9,9))),2)[...,None]/255.
    cv2.imwrite(f'pup/{n}.png',(im*(1-a)+f*a).astype(np.uint8))
# arms-crossed
b3=cv2.imread('bg/3.jpg')
P=[(480,45),(590,55),(655,130),(655,190),(605,270),(640,320),(780,410),(795,480),(765,520),(775,620),(730,750),(650,870),(700,910),(720,1050),(470,1060),(485,940),(330,850),(230,700),(215,560),(240,400),(330,220),(380,110)]
m=grab(b3,P);m=cv2.dilate(m,cv2.getStructuringElement(2,(23,23)));save('arms',sharp(b3,.3),soft(m));under(b3,m,'bg3u')
# raised sword, plain paper behind: flood the paper from outside
r=full(240);q=np.array([(474,0),(517,0),(455,85),(440,128),(492,158),(500,98),(530,78),(563,74),(600,95),(610,130),(618,180),(684,222),(704,273),(690,315),(668,333),(643,350),(643,420),(645,520),(563,498),(522,425),(500,485),(386,472),(411,420),(411,365),(431,212),(390,150),(358,145),(360,115),(378,95),(386,72),(425,80)])*[1.92,1.742]
m=grab(r,q);m=cv2.dilate(m,cv2.getStructuringElement(2,(17,17)));save('raise',sharp(r),soft(m,1.0))
pap=full(238,(237,));mm=np.zeros((H,W),np.uint8);mm[100:900,560:1240]=255;mm[930:,1650:]=255;mm[40:950,1150:1400]=255
s=cv2.inpaint(cv2.resize(pap,(480,270)),cv2.resize(mm,(480,270)),5,cv2.INPAINT_TELEA);s=cv2.resize(s,(W,H),interpolation=cv2.INTER_CUBIC)
a=soft(mm,14)[...,None]/255.;grain=(pap[60:400,60:500].astype(int)-cv2.GaussianBlur(pap[60:400,60:500],(0,0),5));G=np.concatenate([grain,grain[:,::-1]],1);G=np.concatenate([G,G[::-1]],0);G=np.tile(G,(2,3,1))[:H,:W]
cv2.imwrite('pup/paper.png',np.clip(pap*(1-a)+(s+G)*a,0,255).astype(np.uint8))
# swing
w=full(665);q=np.array([(58,452),(194,312),(400,262),(512,222),(547,196),(600,170),(612,113),(640,70),(694,50),(750,75),(773,123),(780,204),(842,285),(857,345),(820,377),(797,406),(800,470),(822,507),(724,514),(700,440),(613,446),(540,475),(471,497),(481,461),(535,400),(520,398),(200,499),(130,480)])*[1.92,1.742]
m=grab(w,q);m=cv2.dilate(m,cv2.getStructuringElement(2,(9,9)));
# repair: paper slivers round the blade, specks by the arm, torn strip across the right leg
for c in([(424,541),(700,503),(966,468),(976,425),(990,390),(900,380),(600,440),(420,520)],[(728,757),(880,703),(984,656),(1000,694),(985,720),(740,790)],[(1487,340),(1494,362),(1530,392),(1562,430),(1592,470),(1640,470),(1600,340)]):cv2.fillPoly(m,[np.int32(c)],0,cv2.LINE_AA)
leg=np.int32([(1330,700),(1553,700),(1553,740),(1549,775),(1543,810),(1541,845),(1547,872),(1558,890),(1405,890),(1408,868),(1424,850),(1420,832),(1402,812),(1372,784),(1345,765)])
L=np.zeros_like(m);cv2.fillPoly(L,[leg],255,cv2.LINE_AA)
hs=cv2.cvtColor(w,cv2.COLOR_BGR2HSV);bad=((hs[...,1]<125)&(hs[...,2]>120)|((hs[...,0]<7)|(hs[...,0]>172))&(hs[...,1]>150)&(hs[...,2]>120)).astype(np.uint8)*255
zone=np.zeros_like(m);zone[748:876,1376:1600]=255
b2=cv2.dilate(bad&zone,np.ones((11,11)))|cv2.dilate(255-L,np.ones((5,5)));w=cv2.inpaint(w,b2&zone,5,cv2.INPAINT_TELEA)
g=cv2.GaussianBlur(w,(0,0),6);a=soft((cv2.dilate(b2,np.ones((7,7)))&zone),3)[...,None]/255.;w=(w*(1-a)+g*a).astype(np.uint8)
m[748:884,1376:1620]=L[748:884,1376:1620]
m[885:,1562:]=0;m=fill(m)
save('swing',sharp(w),soft(m,1.2))
# giant
b4=cv2.imread('bg/4.jpg');q=[(560,-5),(860,-5),(1190,260),(1290,310),(1385,285),(1470,180),(1590,130),(1720,170),(1800,290),(1795,480),(1880,700),(1919,800),(1919,1079),(880,1079),(890,1010),(1030,990),(1080,870),(1200,740),(1220,680),(1110,620),(1070,480),(760,220),(600,60)]
m=grab(b4,q,it=4);m=cv2.dilate(m,cv2.getStructuringElement(2,(25,25)));save('giant',b4,soft(m));under(b4,m,'bg4u')
# tidy hidden areas: real paper texture instead of a smear
b4=cv2.imread('bg/4.jpg');red=b4[190:690,70:750];red=np.concatenate([red,red[:,::-1]],1);red=np.concatenate([red,red[::-1],red],0)[:H,:]
u=cv2.imread('pup/bg3u.png');m=cv2.dilate(cv2.imread('pup/arms.png',-1)[...,3],np.ones((15,15)));
rng=np.random.RandomState(2)
ys=np.arange(330,925);ed=748-(ys-330)*.02+np.interp(ys,np.linspace(330,925,60),rng.uniform(-5,5,60));
for y,e in zip(ys,ed): m[y,int(e):]=0
m[:330,790:]=0
a=soft(m,2)[...,None]/255.;R3=np.zeros_like(u);R3[:,:1360]=red;cv2.imwrite('pup/bg3u.png',(u*(1-a)+R3*a).astype(np.uint8))
pp=cv2.imread('pup/paper.png');rng=np.random.RandomState(5);c=np.array([1480,640]);
for k in range(15):
    th=k*2*np.pi/15+rng.uniform(-.1,.1);wd=rng.uniform(.05,.12);col=(24,34,236) if k%3 else (22,20,20)
    e=[c+np.array([np.cos(th+d),np.sin(th+d)])*L for d,L in((-.01,60),(-wd,1500),(wd,1500))];cv2.fillPoly(pp,[np.int32(e)],col,cv2.LINE_AA)
u=cv2.imread('pup/bg4u.png');m=cv2.dilate(cv2.imread('pup/giant.png',-1)[...,3],np.ones((15,15)));a=soft(m,2)[...,None]/255.
cv2.imwrite('pup/bg4u.png',(u*(1-a)+pp*a).astype(np.uint8))
o=[]
for n in('arms','raise','swing','giant'):
    i=cv2.imread(f'pup/{n}.png',-1).astype(float);a=i[...,3:]/255;o.append((i[...,:3]*a+np.array([200,60,200])*(1-a)).astype(np.uint8))
o+=[cv2.imread(f'pup/{n}.png') for n in('bg3u','bg4u','paper')]
o=[cv2.resize(x,(960,540)) for x in o]+[np.zeros((540,960,3),np.uint8)]
cv2.imwrite('pup.jpg',np.vstack([np.hstack(o[i:i+2]) for i in range(0,8,2)]))
