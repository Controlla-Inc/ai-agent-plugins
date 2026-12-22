"""Add dry music and vocal groups to a pristine drum_bus.py project."""
import argparse
from pathlib import Path
from section_copy import events, fields, number, records, text_event, check
from split_drums import audit
from drum_bus import GROUP

BUSES = {14: {2, 9}, 15: {6, 7, 10, 11}, 16: GROUP}
TARGET = {i: bus for bus, members in BUSES.items() for i in members}
LABELS = {14: 'Vocal Bus', 15: 'Music Bus'}

def route(i):
    return bytes(i) + bytes([1])

def build(src, dest):
    check(src.resolve().parent == dest.resolve().parent, 'Keep media together')
    b = src.read_bytes()
    e = list(events(b))
    check(e[0][2].startswith(b'26.2.3.') and b[10:14]==bytes([12,0,96,0]),'Unexpected layout')
    check(len(b)-22==number(b[18:22]),'Length mismatch')
    names = [s.decode('utf-16le').rstrip(chr(0)) for s in fields(e,204)]
    check(len(names)==16 and names[13:]==['Reverb','Delay','Drum Bus'],'Reserved inserts changed')
    check([names[i-1].split(' •')[0] for i in (2,9,6,7,10,11)]==
          ['Lead vocal','Backing vocals','Night Pulse','Palm','Haze','Felt'],'Check roles')
    check(list(map(number,fields(e,104)))==[12,3,6,7,8,13,10,11,2,9,4,5],'Channel routes changed')
    check(len(fields(e,213))==5 and len(fields(e,225))==1,'Unexpected plug-ins or mixer')
    original = [bytes(1)]+[route(16 if i in GROUP else 0) for i in range(1,17)]+[bytes(1)]
    check(fields(e,235)==original,'Unexpected sends')
    starts=[j for j,(_,k,d) in enumerate(e) if k==236]
    check(len(starts)==18,'Unexpected Mixer layout')
    rows=records(fields(e,225)[0],12)
    for i in BUSES:
        block=e[starts[i]:starts[i]+13]
        check([k for _,k,d in block]==[236,53]+[98]*10+[235],'Occupied bus slots')
        state={number(r[4:6]):number(r[8:]) for r in rows if number(r[6:8])==0x7000+64*i}
        check([state.get(k) for k in (0x1fc0,0x1fc1,0x1fc2)]==[12800,0,0],'Modified bus')
    check(not any(0x1f40<=number(r[4:6])<0x1fc0 for r in rows),'Custom sends')
    out=bytearray(b[:22])
    idx=0
    for j,(a,k,d) in enumerate(e):
        raw=b[a:e[j+1][0] if j+1<len(e) else len(b)]
        if k==204 and idx in LABELS:
            raw=text_event(204,LABELS[idx])
        if k==235:
            if TARGET.get(idx) in LABELS:
                r=route(TARGET[idx])
                raw=bytes([235,len(r)])+r
            idx+=1
        out.extend(raw)
    out[18:22]=(len(out)-22).to_bytes(4,'little')
    v=list(events(bytes(out)))
    expected=names[:13]+['Vocal Bus','Music Bus','Drum Bus']
    check([s.decode('utf-16le').rstrip(chr(0)) for s in fields(v,204)]==expected,'Bus names')
    check(fields(v,235)==[bytes(1)]+[route(TARGET.get(i,0)) for i in range(1,17)]+[bytes(1)],'Signal graph')
    check(len(e)==len(v) and sum(x[1:]!=y[1:] for x,y in zip(e,v))==8,'Unexpected edits')
    check(audit(e)==audit(v),'Notes changed')
    with dest.open('xb') as f:f.write(out)
    print('Verified 12 exclusive paths, three master returns,',sum(audit(v).values()),'notes')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ('src','dest'):p.add_argument(arg,type=Path)
    build(**vars(p.parse_args()))
