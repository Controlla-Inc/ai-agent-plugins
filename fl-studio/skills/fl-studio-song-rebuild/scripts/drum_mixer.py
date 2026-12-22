"""Separate mixer channels for the validated three-pad split_drums layout."""
import argparse
import struct
from pathlib import Path
from collections import Counter
from section_copy import check, events, fields, number, records, text_event, size
from split_drums import audit

def build(src, dest):
    check(src.resolve().parent == dest.resolve().parent, 'Keep sample paths together')
    b=src.read_bytes()
    e=list(events(b))
    check(e[0][2].startswith(b'26.2.3.') and b[10:14]==struct.pack('<HH',10,96),'Wrong layout')
    check(list(map(number,fields(e,104)))==[4,3,6,7,8,5,10,11,2,9],'Unexpected routes')
    check(fields(e,201)[1].decode('utf-16le')=='FPC\0' and len(fields(e,213))==3,'Expected FPC and two Serum channels')
    check(fields(e,132)[1]==struct.pack('<HH',1,1),'Custom cut group')
    labels=fields(e,239)
    tracks=fields(e,238)
    check([d.decode('utf-16le').rstrip('\0') for d in labels[2:5]]==['Kick • FPC','Snare • FPC','Closed hat • FPC'],'Split drums first')
    check(len(fields(e,204))==16 and fields(e,204)[3:5]==labels[11:13],'Custom mixer layout')
    check(all(fields(e,235)[i]==b'\1' for i in (3,4,5,12,13)),'Custom master routing')
    check(len(fields(e,233))==1,'Expected one arrangement')
    audit(e)
    mapping={36:1,38:10,42:11}
    routes=[12,3,6,7,8,13,10,11,2,9,4,5]
    starts=[j for j,(_,k,d) in enumerate(e) if k==64]
    check(len(starts)==10 and list(map(number,fields(e,64)))==list(range(10)),'Channel order')
    raw={a:b[a:z] for (a,_,_),(z,_,_) in zip(e,e[1:]+[(len(b),0,None)])}
    def kit(ch):
        tr=routes[ch]-1
        out=bytearray()
        for a,k,d in e[starts[1]:starts[2]]:
            v=raw[a]
            if k==64:v=struct.pack('<BH',k,ch)
            if k==203:v=bytes([k])+size(len(labels[tr]))+labels[tr]
            if k==128:v=bytes([k])+tracks[tr][4:8]
            if k==104:v=struct.pack('<BH',k,tr+1)
            if k==132:v=struct.pack('<BHH',k,ch,ch)
            out+=v
        return out
    out=bytearray(b[:22])
    mixer=0
    ch=None
    for j,(a,k,d) in enumerate(e):
        if j==starts[1]:out+=kit(1)
        if starts[1]<=j<starts[2]:continue
        if k==99:out+=kit(10)+kit(11)
        if k==64:ch=number(d)
        v=raw[a]
        if k==104:v=struct.pack('<BH',k,routes[ch])
        if k==224:
            part=bytearray(d)
            for i,r in enumerate(records(d,24)):
                if number(r[6:8])==1:
                    pitch=number(r[12:16])
                    check(pitch in mapping,'Unexpected pad')
                    struct.pack_into('<H',part,24*i+6,mapping[pitch])
            v=bytes([k])+size(len(part))+part
        if k==149:mixer+=1
        if mixer in (3,4,5,12,13):
            if k==149:v=bytes([149])+tracks[mixer-1][4:7]+b'\xff'
            if k==204:v=bytes([204])+size(len(labels[mixer-1]))+labels[mixer-1]
        out+=v
    struct.pack_into('<H',out,10,12)
    struct.pack_into('<I',out,18,len(out)-22)
    v=list(events(bytes(out)))
    for k in (9,148,156,193,196,205,225,233,235,238,239):
        check(fields(v,k)==fields(e,k),'Unexpected change to event '+str(k))
    check(fields(v,213)==fields(e,213)+fields(e,213)[:1]*2,'Plugin state mismatch')
    check(list(map(number,fields(v,64)))==list(range(12)),'Channel index mismatch')
    check(list(map(number,fields(v,104)))==routes and fields(v,204)[:13]==labels[:13],'Mixer mismatch')
    patterns=fields(v,224)
    for c in records(fields(v,233)[0],88):
        lane=500-number(c[12:16])
        ref=number(c[6:8])
        if ref<20480:check(routes[ref]==lane,'Audio route mismatch')
        else:
            for r in records(patterns[ref-20481],24):
                ch=number(r[6:8])
                check(routes[ch]==lane,'Pattern route mismatch')
                if lane in (3,4,5):check(mapping[number(r[12:16])]==ch,'Wrong drum lane')
    restored=Counter()
    for r,count in audit(v).items():
        if number(r[6:8]) in (10,11):r=r[:6]+b'\1\0'+r[8:]
        restored[r]+=count
    check(restored==audit(e),'Performance changed')
    with dest.open('xb') as f:f.write(out)
    print('Verified',sum(restored.values()),'notes and',len(routes),'routes')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('src','dest'):p.add_argument(name,type=Path)
    build(**vars(p.parse_args()))
