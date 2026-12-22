"""Install three auditioned, level-matched main drum samples on a fresh rack copy."""
import argparse,hashlib,struct,wave
from pathlib import Path
from live_arrange import read_project,fields,number,check,events

def build(src,dest,shots):
    check(not dest.exists() and dest.parent.is_dir(),'Use a new destination in an existing kit folder')
    data,e=read_project(src)
    check(not fields(e,224) and fields(e,233)==[b''],'Use the empty starter')
    out=bytearray(data);changes=[]
    for (ch,key,pos,layers),shot in zip([(1,36,1526,5),(10,38,6640,4),(11,42,3270,3)],shots):
        with wave.open(str(shot)) as w:
            check(w.getsampwidth()==2 and w.getframerate()==48000 and w.getnchannels() in (1,2) and 0<w.getnframes()<=240000,'Prepare 48 kHz PCM16 one-shots up to five seconds')
            check(any(w.readframes(w.getnframes())),'Silent pad')
        start=next(i for i,(_,k,d) in enumerate(e) if k==64 and number(d)==ch)
        j=next(i for i in range(start,len(e)) if e[i][1]==213)
        block=e[j][2]
        check(len(block)==28494 and struct.unpack_from('<I',block,pos)[0]==key,'Unexpected FPC layout')
        old=next((f for f in src.parent.glob(str(key)+' *.wav') if block.count(str(f.resolve()).encode('utf-16le'))==layers),None)
        check(old is not None,'Starter pad path mismatch')
        original=str(old.resolve())
        room=len(original)-len(str(dest.resolve().parent))-8
        check(6<=room<=64 and str(dest.resolve()).isascii(),'Use a shorter ASCII output directory')
        name=str(key)+' '+hashlib.sha256(shot.read_bytes()).hexdigest()[:room]+'.wav'
        target=dest.resolve().parent/name
        check(len(str(target))==len(original),'FPC path length mismatch')
        if target.exists():check(target.read_bytes()==shot.read_bytes(),'Sample collision')
        updated=block.replace(original.encode('utf-16le'),str(target).encode('utf-16le'))
        off=e[j+1][0]-len(block)
        check(data[off:e[j+1][0]]==block,'Invalid plugin boundary')
        out[off:e[j+1][0]]=updated
        changes.append((shot,target,updated))
    v=list(events(bytes(out)))
    check(len(v)==len(e) and sum(a[2]!=b[2] for a,b in zip(e,v))==3,'Require three fresh main pad states')
    for shot,target,block in changes:
        check(block in fields(v,213),'Pad state mismatch')
        if not target.exists():
            with target.open('xb') as f:f.write(shot.read_bytes())
        print(shot.name,'->',target.name)
    with dest.open('xb') as f:f.write(out)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('src','dest','kick','snare','hat'):p.add_argument(name,type=Path)
    a=p.parse_args()
    build(a.src,a.dest,[a.kick,a.snare,a.hat])
