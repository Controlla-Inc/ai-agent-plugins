"""Build a local player and a sequential WAV for non-contiguous two-bar comparisons."""
from pathlib import Path
import argparse,wave,tempfile
from reference_loop import build
import numpy as np
def make(files, labels, bpm, starts, dest):
    if bpm<=0 or not starts or min(starts)<1:raise ValueError('Check tempo and section starts')
    def read(f, start):
        with wave.open(str(f),'rb') as w:
            if (w.getnchannels(),w.getsampwidth(),w.getframerate())!=(2,2,rate):raise ValueError('Expected aligned stereo PCM16 at equal rates')
            w.setpos(round((start-1)*rate*240/bpm))
            x=np.frombuffer(w.readframes(n),dtype='<i2').reshape(-1,2).astype(float)
            if len(x)!=n or x.std()<1:raise ValueError('Missing passage')
            return x
    def write(f,y):
        with wave.open(str(f),'wb') as w:
            w.setparams((2,2,rate,0,'NONE','NONE'));w.writeframes(np.rint(y).astype('<i2').tobytes())
    with wave.open(str(files[0]),'rb') as w:rate=w.getframerate()
    n=round(480*rate/bpm);count=len(starts);total=round(480*rate*count/bpm)
    bank=[[],[],[]];seq=[]
    for start in starts:
        takes=[read(f,start) for f in files]
        rms=min(3200,min(29400*q.std()/abs(q).max() for q in takes))
        for i,x in enumerate(takes):
            x*=rms/x.std()
            x[:120]*=np.linspace(0,1,120)[:,None];x[-250:]*=np.linspace(1,0,250)[:,None]
            bank[i].append(x);seq.extend([x,np.zeros((round(rate*.18),2))])
    write(dest.with_suffix('.wav'),np.concatenate(seq))
    with tempfile.TemporaryDirectory() as tmp:
        paths=[Path(tmp)/f'{i}.wav' for i in range(3)]
        for i,f in enumerate(paths):write(f,np.pad(np.concatenate(bank[i]),((0,count),(0,0)))[:total])
        build(paths,labels,bpm,1,count*2,dest)
    page=dest.read_text(encoding='utf-8-sig')
    page=page.replace('let menu=el',"""const starts="""+str(starts)+""",actual=t=>starts[Math.floor(t/2)]+Math.floor(t)%2;
el('title').textContent='Section comparison';
let menu=el""")
    page=page.replace('cfg.first+a+n-1','actual(a)+n-1').replace('cfg.first+a','actual(a)').replace('cfg.first+i','actual(i)').replace('cfg.first+Math.floor(t)','actual(t)').replace('All bars','All sections')
    page=page.replace('4:4','4/4').replace('Switch takes at the same beat.', 'Switch takes at the same beat. Choose a section below or click a bar.').replace('Click the waveform to jump within the loop.','')
    dest.write_text(page, encoding="utf-8")
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('files',nargs=3,type=Path);p.add_argument('--bpm',type=float,required=True);p.add_argument('--starts',type=int,nargs='+',required=True)
    p.add_argument('--labels',nargs=3,default=['Original','Previous','Revision']);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();make(a.files,a.labels,a.bpm,a.starts,a.out)
