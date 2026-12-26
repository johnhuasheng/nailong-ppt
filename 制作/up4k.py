import cv2,numpy as np,os
from concurrent.futures import ProcessPoolExecutor
from hd import hd2
cv2.setNumThreads(1);os.makedirs('pup4',exist_ok=True);os.makedirs('bg4',exist_ok=True)
def al(a):
    a=cv2.resize(cv2.GaussianBlur(a,(0,0),1.5),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
    return (np.clip((a-.5)*2.6+.5,0,1)*255).astype(np.uint8)
def job(f):
    i=cv2.imread(f,-1);o=hd2(i[...,:3],grain=1.3,seed=len(f))
    if i.shape[2]==4:o=np.dstack([o,al(i[...,3])])
    if f.startswith('bg/'):cv2.imwrite('bg4/'+f[3:],o,[1,93])
    else:cv2.imwrite('pup4/'+f[4:],o,[cv2.IMWRITE_PNG_COMPRESSION,1])
if __name__=='__main__':
    import sys
    import glob
    L=sys.argv[1:] or [p.replace('\\','/') for p in sorted(glob.glob('pup/*.png')+glob.glob('bg/*.jpg'))]
    with ProcessPoolExecutor(4) as e:list(e.map(job,L))
