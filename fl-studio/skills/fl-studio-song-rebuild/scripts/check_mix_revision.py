"""Check a sectioned 12-channel FL 26.2.3 copy with channel volume pattern events."""
from pathlib import Path
import argparse,struct,wave,re
from live_arrange import read_project,check,fields,records,number,audit

def validate(previous,revision):
    _,old=read_project(previous)
    data,new=read_project(revision)
    for k in (64,104,148,156,193,204,205,224,225,233,235):
        check(fields(old,k)==fields(new,k),f'Unexpected change to event {k}')
    check(audit(old)==audit(new),'Absolute MIDI changed')
    check(not fields(old,223),'Expected a source without pattern automation')
    lengths={}
    for clip in records(fields(new,233)[0],88):
        _,base,ref,length=struct.unpack_from('<IHHI',clip)
        if ref>base:lengths[ref-base]=length
        else:check(struct.unpack_from('<ff',clip,24)==(-1.,-1.),'Unexpected audio offsets')
    count=0
    for j,(_,k,payload) in enumerate(new):
        if k!=223:continue
        check(new[j-1][1]==65 and new[j+1][1]==224,'Check event placement')
        length=lengths[number(new[j-1][2])]
        channels={number(r[6:8]) for r in records(new[j+1][2],24)}
        last=-1
        for t,key,ch,value in struct.iter_unpack('<IHHI',payload):
            check(last<t<length and key==0 and channels=={ch} and 0<value<=12800,'Inspect automation')
            if last<0:check(t==0,'Missing start value')
            last=t
            count+=1
        check(last==length-1,'Missing final point')
    check(count>0,'No volume events')
    files={Path(x.decode('utf-16le').rstrip(chr(0))) for x in fields(new,196)}
    for state in fields(new,213):
        for m in re.finditer(rb'(?:[ -~]\x00){10,}?w\x00a\x00v\x00',state):
            path=Path(m.group().decode('utf-16le'))
            if path.is_absolute():files.add(path)
    for f in files:
        check(f.is_file() and revision.resolve().parent in f.resolve().parents,'Check local sample '+str(f))
        with wave.open(str(f),'rb') as wav:check(wav.getnframes()>0,'Empty WAV')
    print(sum(audit(new).values()),'notes,',count,'points,',len(files),'local WAV files verified')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('previous','revision'):p.add_argument(name,type=Path)
    validate(**vars(p.parse_args()))
