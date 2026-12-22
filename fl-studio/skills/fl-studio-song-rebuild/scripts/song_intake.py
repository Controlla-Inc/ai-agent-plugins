"""Local reference intake. Estimate pulse and key candidates, never purchase jobs."""
from pathlib import Path
import argparse, hashlib, json, subprocess, tempfile, wave, math
import numpy as np
from scipy.signal import correlate, find_peaks
import mido
from ffmpeg_path import ffmpeg

def pulse(env):
    x=env-env.mean()
    if len(x)<1000 or x.std()<1e-7:return []
    ac=correlate(x,x,mode='full',method='fft')[len(x)-1:]
    ac/=ac[0]
    bpm=np.arange(60,191,.05)
    score=sum(w*np.interp(12000*k/bpm,np.arange(len(ac)),ac,right=0)
              for k,w in [(1,1),(2,.75),(3,.55),(4,.7),(8,.5),(16,.4)])
    peaks=find_peaks(score,distance=60)[0]
    return [round(float(bpm[i]),2) for i in sorted(peaks,key=lambda i:-score[i])[:3] if score[i]>.15]

def analyze(x):
    if len(x)<120000 or np.max(abs(x))<1e-5:raise ValueError('Need at least ten seconds of audible music')
    windows=np.lib.stride_tricks.sliding_window_view(x,512)[::60]
    win=np.hanning(512).astype('f')
    flux=[]
    prev=np.zeros((1,257))
    for j in range(0,len(windows),1024):
        spec=np.log1p(12*abs(np.fft.rfft(windows[j:j+1024]*win)))
        flux.extend(np.maximum(0,np.diff(spec,axis=0,prepend=prev)).mean(axis=1))
        prev=spec[-1:]
    flux=np.array(flux)
    chroma=np.zeros(12)
    f=np.fft.rfftfreq(16384,1/12000)
    keep=(f>48)&(f<1100)
    pc=np.rint(69+12*np.log2(f[keep]/440)).astype(int)%12
    for w in np.lib.stride_tricks.sliding_window_view(x,8192)[::3000]:
        mag=abs(np.fft.rfft(w*np.hanning(8192),16384))[keep]
        c=np.bincount(pc,weights=mag**1.5,minlength=12)
        chroma+=c/(c.sum()+1e-10)
    ranks=[]
    for quality,profile in [('major',[6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]),('minor',[6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])]:
        for i,n in enumerate('C C# D Eb E F F# G Ab A Bb B'.split()):
            if chroma.std()>0:ranks.append((float(np.corrcoef(chroma,np.roll(profile,i))[0,1]),n+' '+quality))
    return dict(seconds=round(len(x)/12000,4),bpm_candidates=pulse(flux),
                bpm_by_third=[pulse(part) for part in np.array_split(flux,3)],
                key_candidates=[n for _,n in sorted(ranks,reverse=True)[:3]])

def run(source,dest,bpm=None,downbeat=None):
    if dest.exists():raise FileExistsError('Use a fresh destination')
    if (bpm is None)!=(downbeat is None):raise ValueError('Specify both BPM and first downbeat in seconds')
    if bpm is not None and not (20<=bpm<=400 and 0<=downbeat<240/bpm):raise ValueError('Use a downbeat within the first bar')
    digest=hashlib.sha256()
    with source.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):digest.update(b)
    dest.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        root=Path(tmp)/'project'
        root.mkdir()
        for name in ('MIDI','Raw','Stems','Kit','Patches','Checks'): (root/name).mkdir()
        ff=[ffmpeg() or 'ffmpeg','-nostdin','-v','error','-n','-i',str(source.resolve()),'-map','0:a:0','-vn']
        x=np.frombuffer(subprocess.check_output(ff+['-ar','12000','-ac','1','-f','f32le','-']),dtype='<f4')
        result=dict(source=source.name,sha256=digest.hexdigest(),**analyze(x))
        result['grid']='pending listening check'
        result['jobs']=[]
        if bpm:
            bar=240/bpm
            offset=bar-downbeat if downbeat else 0
            bars=math.ceil((len(x)/12000+offset)/bar-1e-7)
            frames=round(bars*bar*48000)
            delay=round(offset*48000)
            result['grid']=dict(bpm=bpm,downbeat_seconds=downbeat,prepend_frames=delay,bars=bars,frames=frames,rate=48000)
            subprocess.run(ff+['-ar','48000','-ac','2','-af',f'aresample=48000,adelay={delay}S:all=1,apad=whole_len={frames},atrim=end_sample={frames}','-c:a','pcm_s16le',str(root/'Checks/Reference.wav')],check=True)
            with wave.open(str(root/'Checks/Reference.wav')) as w:
                if w.getnframes()!=frames:raise ValueError('Reference alignment failed')
            midi=mido.MidiFile(type=0,ticks_per_beat=96)
            tr=mido.MidiTrack([mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(bpm)),mido.MetaMessage('time_signature',numerator=4,denominator=4)])
            midi.tracks.append(tr)
            first=int(offset>0)
            last=0
            if first:tr.append(mido.MetaMessage('marker',text='Pickup'))
            for i in range(first,bars,8):
                tr.append(mido.MetaMessage('marker',text=f'Bar {i+1}',time=i*384-last));last=i*384
            tr.append(mido.MetaMessage('end_of_track',time=bars*384-last))
            midi.save(root/'Grid draft.mid')
        (root/'Intake.json').write_text(json.dumps(result,indent=2)+'\n')
        root.rename(dest)
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','dest'):p.add_argument(n,type=Path)
    for n in ('bpm','downbeat'):p.add_argument('--'+n,type=float)
    run(**vars(p.parse_args()))
