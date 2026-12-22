"""Verify that aligned PCM WAV stems or an FL re-render reconstruct the intended audio."""
import argparse, json, wave
import numpy as np

def pcm(path):
    with wave.open(str(path),'rb') as f:
        n=f.getnframes()
        rate=f.getframerate()
        width=f.getsampwidth()
        channels=f.getnchannels()
        raw=f.readframes(n)
    if channels!=2 or width not in (2,3,4) or len(raw)!=n*channels*width:
        raise ValueError('Use complete stereo PCM16, PCM24 or PCM32 WAV files')
    if width==3:
        t=np.frombuffer(raw,dtype='u1').reshape(-1,3).astype(np.int32)
        x=(t[:,0]+(t[:,1]<<8)+(t[:,2]<<16))<<8
    elif width==2:
        x=np.frombuffer(raw,dtype='<i2').astype(np.int32)<<16
    else:
        x=np.frombuffer(raw,dtype='<i4')
    return rate,x.reshape(-1,2)

def verify(reference,parts,tail=0):
    rate,base=pcm(reference)
    total=np.zeros(base.shape,dtype=np.int64)
    for path in parts:
        r,x=pcm(path)
        if r!=rate or len(x)<len(base) or len(x)-len(base)>tail or np.any(x[len(base):]):
            raise ValueError(f'Rate, duration or nonzero tail differs for {path}')
        total+=x[:len(base)]
    if not np.any(base):raise ValueError('Silent reference')
    delta=(total-base).astype(float)/2147483648.
    rms=np.sqrt(np.mean(delta**2))
    return dict(sample_rate=rate,frames=len(base),exact=not np.any(delta>0) and not np.any(delta<0),
                peak_error=float(np.max(abs(delta))),error_dBFS=None if not rms else float(20*np.log10(rms)))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('reference');p.add_argument('parts',nargs='+')
    p.add_argument('--max-silent-tail',type=int,default=0,help='Extra zero frames allowed at the end only')
    p.add_argument('--tolerance-dbfs',type=float,default=None,help='Optional RMS residual limit for bit-depth conversions')
    a=p.parse_args()
    result=verify(a.reference,a.parts,a.max_silent_tail)
    print(json.dumps(result,indent=2))
    if not result['exact'] and (a.tolerance_dbfs is None or result['error_dBFS']>a.tolerance_dbfs):
        raise SystemExit('Render differs. Check alignment, gain and independent plugin passes.')
