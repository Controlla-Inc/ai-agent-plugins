"""Estimate early pitch bias in an isolated monophonic synth render with aligned MIDI."""
import argparse,mido,numpy as np,csv
from scipy.io.wavfile import read
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('midi');p.add_argument('wav');p.add_argument('--offset',type=float,default=0,help='Seconds in the MIDI corresponding to WAV time zero')
p.add_argument('--out',required=True)
a=p.parse_args()
r,y=read(a.wav)
if y.ndim>1:y=y.mean(axis=1)
m=mido.MidiFile(a.midi);time=0;active={};rows=[]
for msg in m:
    time+=msg.time
    if msg.type not in ('note_on','note_off'):continue
    if msg.type=='note_on' and msg.velocity:
        active[msg.note]=time
        continue
    if msg.note not in active:continue
    t=active.pop(msg.note)-a.offset
    lo=round(r*(t+.0173));hi=round(r*min(t+.089,time-a.offset-.0058))
    if lo<0 or hi>len(y) or hi-lo<.035*r:continue
    x=y[lo:hi]
    if np.max(abs(x))==0:continue
    f=440*2**((msg.note-69)/12)
    size=max(65536,2**int(np.ceil(np.log2(len(x)))))
    spec=abs(np.fft.rfft(x*np.hanning(len(x)),n=size))
    k0=round(f*.956*size/r);k1=round(f*1.045*size/r)
    k=k0+np.argmax(spec[k0:k1])
    rows.append([round(t,4),msg.note,round(1200*np.log2(k*r/size/f),2),int(k in (k0,k1-1))])
if not rows:raise SystemExit('No usable notes')
with open(a.out,'w',newline='') as file:
    w=csv.writer(file);w.writerow(['Seconds','MIDI','Cents','Search edge']);w.writerows(rows)
print(len(rows),'notes, median cents',np.median([q[2] for q in rows]),'search edge hits',sum(q[3] for q in rows))
