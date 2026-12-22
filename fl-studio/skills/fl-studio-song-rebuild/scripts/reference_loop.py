"""Make a local, synchronized A/B/C player for three aligned stereo PCM16 WAVs."""
import argparse,base64,wave,json,html
from pathlib import Path
import numpy as np

def build(files,labels,bpm,first,bars,dest):
    if first<1 or bpm<=0 or bars<1 or len(labels)!=3:raise ValueError('Check bar range, tempo and three labels')
    audio=[];rate=None
    for f in files:
        with wave.open(str(f),'rb') as w:
            if w.getnchannels()!=2 or w.getsampwidth()!=2 or rate and rate!=w.getframerate():raise ValueError('Use stereo PCM16 at the same rate')
            rate=w.getframerate()
            start=round((first-1)*240/bpm*rate);length=round(bars*240/bpm*rate)
            w.setpos(start)
            x=np.frombuffer(w.readframes(length),dtype='<i2').astype(float)
            if x.size!=length*2 or x.std()<1:raise ValueError('Missing audio in requested range')
            audio.append(x)
    target=min(3600,min(31000*x.std()/max(abs(x)) for x in audio))
    data=[base64.b64encode(np.rint(x*target/x.std()).astype('<i2')).decode() for x in audio]
    cfg=dict(first=first,bars=bars,rate=rate,bpm=bpm)
    page=Path(__file__).with_name('reference_loop.html').read_text(encoding='utf-8-sig')
    buttons=''.join('<button class="take" data-i="%s"><small>%s</small>%s</button>'%(i,i+1,html.escape(label)) for i,label in enumerate(labels))
    dest.write_text(page.replace('__CFG__',json.dumps(cfg)).replace('__AUDIO__',json.dumps(data)).replace('__BUTTONS__',buttons), encoding='utf-8')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('files',nargs=3,type=Path);p.add_argument('--bpm',type=float,required=True);p.add_argument('--first',type=int,required=True);p.add_argument('--bars',type=int,default=6)
    p.add_argument('--labels',nargs=3,default=['Original','Previous','Revision']);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();build(a.files,a.labels,a.bpm,a.first,a.bars,a.out)
