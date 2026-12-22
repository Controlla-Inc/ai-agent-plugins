"""Create a dry drum bus on the exact unmodified 26.2.3 drum_mixer template."""
import argparse
from pathlib import Path
from section_copy import events, fields, number, records, text_event, check
from split_drums import audit

GROUP = {3, 4, 5, 8, 12, 13}
BUS = 16

def build(src, dest):
    check(src.resolve().parent == dest.resolve().parent, 'Keep source and destination together')
    data = src.read_bytes()
    e = list(events(data))
    check(e[0][2].startswith(b'26.2.3.') and data[10:14]==bytes([12,0,96,0]), 'Unexpected template')
    check(list(map(number,fields(e,104))) == [12,3,6,7,8,13,10,11,2,9,4,5], 'Channel assignments changed')
    names = [v.decode('utf-16le').rstrip('\0') for v in fields(e,204)]
    check(len(names)==16 and names[-1]=='Parallel', 'Insert 16 is not the reserved Parallel insert')
    check([names[i-1].split(' •')[0] for i in sorted(GROUP)]==['Kick','Snare','Closed hat','Shaker','Rim and snap','Log drum'], 'Check drum roles')
    check(fields(e,235)==[b'\0']+[b'\1']*16+[b'\0'], 'Existing sends or custom master routing')
    check(len(fields(e,225))==1 and len(fields(e,213))==5,'Unexpected mix or plug-ins')
    rows=records(fields(e,225)[0],12)
    for i in GROUP | {BUS}:
        state={number(r[4:6]):number(r[8:]) for r in rows if number(r[6:8])==0x7000+64*i}
        check(state.get(0x1fc0)==12800 and state.get(0x1fc1)==0 and state.get(0x1fc2)==0,'Unexpected level, pan or separation')
        check(not any(0x1f40<=k<0x1fc0 for k in state),'Custom send level')
    idx=0
    out=bytearray(data[:22])
    for j,(a,k,d) in enumerate(e):
        raw=data[a:e[j+1][0] if j+1<len(e) else len(data)]
        if k==235:
            if idx in GROUP:
                raw=bytes([235,BUS+1])+bytes(BUS)+b'\1'
            idx+=1
        elif k==204 and d==fields(e,204)[BUS-1]:
            raw=text_event(204,'Drum Bus')
        out.extend(raw)
    out[18:22]=(len(out)-22).to_bytes(4,'little')
    v=list(events(bytes(out)))
    check(len(v)==len(e),'Event count changed')
    check([(k,d) for _,k,d in e if k not in (204,235)]==[(k,d) for _,k,d in v if k not in (204,235)],'Other data changed')
    check(fields(v,204)==fields(e,204)[:-1]+['Drum Bus\0'.encode('utf-16le')],'Label mismatch')
    links=[[j for j,on in enumerate(d) if on] for d in fields(v,235)]
    for i in range(1,17):
        check(links[i]==([BUS] if i in GROUP else [0]), 'Unexpected signal path')
    check(links[0]==[] and links[17]==[], 'Unexpected return')
    check(audit(v)==audit(e),'Notes differ')
    with dest.open('xb') as f:f.write(out)
    print('Verified',len(GROUP),'single routes via 16,',sum(audit(v).values()),'notes')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ('src','dest'):parser.add_argument(name,type=Path)
    build(**vars(parser.parse_args()))
