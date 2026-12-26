from lib4k import *
cv2.setNumThreads(1)
T=2.4;N=int(T*FPS);O=950
B=cv2.imread('bg4/15.jpg')
P_=lambda q:np.int32([((x+O)*S*8,y*S*8) for x,y in q])
def poly(q):m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[P_(q)],255,cv2.LINE_AA,3);return m
def smooth(q,n=12):   # Chaikin
    q=np.array(q,float)
    for _ in range(3):q=np.stack([.75*q+.25*np.roll(q,-1,0),.25*q+.75*np.roll(q,-1,0)],1).reshape(-1,2)
    return q
ARM=smooth([(354,309),(362,285),(385,255),(411,215),(413,190),(400,176),(380,172),(374,150),(345,128),(318,120),(290,122),(250,133),(224,155),(212,195),(207,240),(188,285),(186,335),(200,390),(235,432),(285,460),(322,472),(345,458),(372,425),(387,385),(386,350),(372,328)])
MARK=[(134,150),(155,108),(178,100),(186,74),(222,68),(244,72),(300,70),(312,108),(300,118),(245,125),(238,146),(218,146),(218,190),(196,212),(176,206),(166,182),(140,178)]
C=np.array([(424,168),(415,205),(385,258),(356,306),(338,350),(328,400),(322,440),(326,485)],float);t=np.linspace(0,7,80);C=np.c_[[np.interp(t,range(8),C[:,k]) for k in(0,1)]].T;C=cv2.GaussianBlur(np.pad(C,((8,8),(0,0)),'edge'),(1,15),0)[8:-8]
body=poly(np.vstack([C,[(420,485),(470,300),(470,168)]]))
def stroke(w):m=np.zeros((H,W),np.uint8);cv2.polylines(m,[P_(C)],False,255,int(w*S),cv2.LINE_AA,3);return m
mk=poly(MARK);am=poly(ARM);am=cv2.max(am,cv2.subtract(cv2.dilate(am,cv2.getStructuringElement(2,(37,37))),cv2.max(body,stroke(30))))
am=cv2.GaussianBlur(am,(0,0),1.2);both=cv2.max(mk,am)
# what is behind the arm: red paper, then the shoulder with its own outline
f32=B.astype(np.float32);src=B[int(20*S):int(120*S),int((320+O)*S):int((420+O)*S)]
tile=np.concatenate([src,src[:,::-1]],1);tile=np.concatenate([tile,tile[::-1]],0);red=np.tile(tile,(H//tile.shape[0]+1,W//tile.shape[1]+1,1))[:H,:W]
a=cv2.GaussianBlur(cv2.subtract(cv2.dilate(both,np.ones((5,5))),cv2.erode(cv2.subtract(body,poly(ARM)),np.ones((5,5)))),(0,0),2)[...,None]/255.;U=(B*(1-a)+red*a)
lim=cv2.dilate(am,np.ones((13,13)));lim=cv2.GaussianBlur(lim,(0,0),2)
for m,c in((stroke(34),(238,243,246)),(body,None),(stroke(5),(14,16,18))):
    x=(m.astype(np.float32)*lim/65025.)[...,None]
    if c is None:
        ye=np.empty_like(U);yy=np.linspace(0,1,H)[:,None];ye[:]=np.array([78,206,243]);U=U*(1-x)+ye*x
    else:U=U*(1-x)+np.array(c)*x
U=U.clip(0,255).astype(np.uint8)
lay=pm(np.dstack([B,both]));x,y,w,h=cv2.boundingRect(both);lay=lay[y:y+h,x:x+w];o=(x/S,y/S);PV=(O+336,425)
def frame(i):
    u=2*np.pi*2*i/N;th=-15*(1-np.cos(u))/2;im=U.copy();over(im,lay,aff((PV[0]-o[0],PV[1]-o[1]),PV,1,1,th));return im
if __name__=='__main__':
    if len(sys.argv)>1:
        r=[cv2.resize(f[0:1300,1900:3840],(970,650),interpolation=cv2.INTER_AREA) for f in(frame(1),frame(12),frame(24),frame(36))];cv2.imwrite('an_end.jpg',np.vstack([np.hstack(r[:2]),np.hstack(r[2:])]))
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-profile:v','high','-level','5.2','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709','-crf','18','-maxrate','60M','-bufsize','60M','-bf','0','-g','72','-preset','medium','-movflags','+faststart','-an','pup4/end.mp4'],stdin=subprocess.PIPE)
        with ProcessPoolExecutor(2) as e:
            for f in e.map(frame,range(N),chunksize=4):p.stdin.write(f.tobytes())
        p.stdin.close();p.wait()
