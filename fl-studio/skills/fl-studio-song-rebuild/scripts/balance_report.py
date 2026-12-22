"""Compare aligned stereo files by section. Relative band levels use each section's own RMS."""
from pathlib import Path
import argparse,csv
import numpy as np
from scipy.io.wavfile import read
from scipy.signal import welch
def db(x):return 10*np.log10(np.maximum(x,1e-12))
def metrics(y,sr):
    m=y.mean(axis=1)
    s=(y[:,0]-y[:,1])*.5
    p=np.mean(y*y)
    f,a=welch(y,sr,nperseg=8192,axis=0)
    power=a.mean(axis=1)
    bands=[0,100,250,700,2200,5500,10000,sr/2+1]
    rel=[db(power[(f>=lo)&(f<hi)].sum()/max(power.sum(),1e-12)) for lo,hi in zip(bands,bands[1:])]
    return np.array([db(p),db(np.mean(s*s))-db(np.mean(m*m)),db(np.mean(m*m))-db(p),*rel])
def analyse(path,starts,bpm):
    r,x=read(path,mmap=True)
    if x.ndim!=2 or x.shape[1]!=2 or r<24000 or bpm<=0:raise ValueError('Expected stereo WAV at 24 kHz or above and positive tempo')
    scale=np.iinfo(x.dtype).max+1 if x.dtype.kind=='i' else 1
    offsets=[round((b-1)*240*r/bpm) for b in starts]+[len(x)]
    if offsets[0]<0 or min(np.diff(offsets))<8192:raise ValueError('Check section starts and song length')
    return (r,len(x)),np.stack([metrics(x[i:j].astype(float)/scale,r) for i,j in zip(offsets,offsets[1:])])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('paths',nargs='+');p.add_argument('--bpm',type=float,required=True);p.add_argument('--starts',type=int,nargs='+',required=True);p.add_argument('--out',required=True)
    a=p.parse_args()
    heading='RMS S/M MonoFold Sub100 Low250 Body700 Mid2200 Presence5500 High10000 Air'.split()
    with open(a.out,'w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['File','Bar','dB',*heading])
        for n,path in enumerate(a.paths):
            size,m=analyse(path,a.starts,a.bpm)
            if not n:base=m;duration=size
            if duration!=size:raise ValueError('Match audio rates and durations before comparison')
            for kind,data in [('Measured',m),('Delta',m-base)]:
                if not n and kind=='Delta':continue
                for b,row in zip(a.starts,data):w.writerow([Path(path).name,b,kind,*row.round(2)])
            if n:
                print(path,heading)
                for b,row in zip(a.starts,m-base):print(b,row.round(1))
                print('mean absolute difference',np.abs(m-base).mean(0).round(2))
