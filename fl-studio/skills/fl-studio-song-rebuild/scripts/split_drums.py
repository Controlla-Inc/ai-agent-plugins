"""Split FPC pitch groups in the exact 26.2.3 section_copy layout."""
from section_copy import check, events, fields, number, records, notes_at, text_event, size
from pathlib import Path
from collections import Counter
import struct, argparse

def var(k,d):
    return bytes([k])+size(len(d))+d

def audit(e):
    pats=fields(e,224)
    notes=[]
    ids=set()
    used=[]
    ends={}
    for c in records(fields(e,233)[0],88):
        start,base,ref,length,lane=struct.unpack_from('<IHHII',c)
        uid=number(c[32:36])
        check(uid not in ids and start>=ends.get(lane,0),'Duplicate clip or overlap')
        ids.add(uid)
        ends[lane]=start+length
        if ref<base:continue
        used.append(ref-base)
        rows=records(pats[ref-base-1],24)
        check(all(number(r[:4])+number(r[8:12])<=length for r in rows),'Truncated notes')
        notes.extend(notes_at(rows,start))
    check(sorted(used)==list(range(1,len(pats)+1)),'Expected unique patterns')
    return Counter(notes)

def build(src,dest):
    check(src.resolve().parent==dest.resolve().parent,'Keep media together')
    b=src.read_bytes()
    e=list(events(b))
    check(e[0][2].startswith(b'26.2.3.') and b[10:14]==struct.pack('<HH',10,96),'Version')
    pats=fields(e,224)
    names=[d.decode('utf-16le').rstrip('\0') for d in fields(e,193)]
    n=len(pats)
    check(len(names)==n and list(map(number,fields(e,65)))==list(range(1,n+1))*2,'Unexpected patterns')
    check(len(fields(e,233))==1 and len(fields(e,213))==3,'Unexpected project')
    clips=records(fields(e,233)[0],88)
    before=audit(e)
    tracks=fields(e,238)
    labels=fields(e,239)
    check(all(number(tracks[i][:4])==i+1 and tracks[i][8:]==tracks[2][8:] for i in range(2,13)),'Custom track settings')
    check(all(500-number(c[12:16])<=11 for c in clips),'Need lanes 12 and 13 free')
    roles={36:('Kick',3,0x508bdc),38:('Snare',4,0x6eaddc),42:('Closed hat',5,0x82c8da)}
    new=[]
    extra=[]
    replace={}
    uid=max(number(c[32:36]) for c in clips)
    for c in clips:
        lane=500-number(c[12:16])
        if lane!=3:
            if lane in (4,5):c=c[:12]+struct.pack('<I',500-lane-8)+c[16:]
            new.append(c)
            continue
        pin=number(c[6:8])-20480
        check(0<pin<=n and names[pin-1].startswith('Drums - '),'Unexpected drum clip')
        rows=records(pats[pin-1],24)
        check(all(number(r[6:8])==1 and number(r[12:16]) in roles for r in rows),'Unknown pad or channel')
        first=True
        for key in (42,36,38):
            part=[r for r in rows if number(r[12:16])==key]
            if not part:continue
            role,tr,col=roles[key]
            item=(b''.join(part),role+names[pin-1][5:],col)
            if first:
                replace[pin]=item
                idx=pin
                first=False
            else:
                extra.append(item)
                idx=n+len(extra)
            uid+=1
            clip=bytearray(c)
            last=max(number(r[:4])+number(r[8:12]) for r in part)
            length=min(number(c[8:12]),((last+383)//384)*384)
            struct.pack_into('<HII',clip,6,20480+idx,length,500-tr)
            struct.pack_into('<I',clip,32,uid)
            new.append(bytes(clip))
    check(bool(replace),'No drum patterns')
    new.sort(key=lambda c:(number(c[:4]),-number(c[12:16])))
    out=bytearray(b[:22])
    pin=lane=0
    for j,(a,k,d) in enumerate(e):
        v=b[a:e[j+1][0] if j+1<len(e) else len(b)]
        if k==65:pin=number(d)
        if k==224:
            if pin in replace:v=var(k,replace[pin][0])
            if pin==n:
                for i,(data,name,col) in enumerate(extra,n+1):v+=struct.pack('<BH',65,i)+var(k,data)
        if k==193 and pin in replace:v=text_event(k,replace[pin][1])
        if k==150 and pin in replace:v=struct.pack('<BI',150,replace[pin][2])
        if k==164 and pin==n:
            for i,(data,name,col) in enumerate(extra,n+1):
                v+=struct.pack('<BH',65,i)+text_event(193,name)+struct.pack('<BIBIBIBI',150,col,157,0xffffffff,158,0xffffffff,164,0)
        if k==233:v=var(k,b''.join(new))
        if k==238:
            lane=number(d[:4])
            if lane in (12,13):v=var(k,d[:4]+tracks[lane-9][4:])
            if lane in (3,4,5):v=var(k,d[:4]+struct.pack('<I',list(roles.values())[lane-3][2])+d[8:])
        if k==239:
            if lane in (12,13):v=var(k,labels[lane-9])
            if lane in (3,4,5):v=text_event(k,list(roles.values())[lane-3][0]+' • FPC')
        out+=v
    struct.pack_into('<I',out,18,len(out)-22)
    v=list(events(bytes(out)))
    check(audit(v)==before,'Performance mismatch')
    check(len(fields(v,193))==n+len(extra),'Label mismatch')
    for k in (9,21,64,104,148,156,196,204,205,213,219):
        check(fields(v,k)==fields(e,k),'Routing, state or markers changed')
    with dest.open('xb') as f:f.write(out)
    print(len(replace)+len(extra),'drum clips,',sum(before.values()),'notes verified')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('src','dest'):p.add_argument(name,type=Path)
    build(**vars(p.parse_args()))
