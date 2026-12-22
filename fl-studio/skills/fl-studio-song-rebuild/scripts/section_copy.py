"""Create a marked, sectioned copy of the 26.2.3 mixed Playlist layout."""
from collections import Counter
from pathlib import Path
import argparse, struct, mido
from fpc_test import events, size

def check(ok, reason):
    if not ok:
        raise ValueError(reason)

def text_event(k, s):
    d = (s+'\0').encode('utf-16le')
    return bytes([k])+size(len(d))+d

def fields(e,k):
    return [d for _,i,d in e if i==k]

def number(d):
    return int.from_bytes(d,'little')

def records(d,n):
    check(len(d)%n==0,'Unexpected record size')
    return [d[i:i+n] for i in range(0,len(d),n)]

def notes_at(rows,start):
    return [struct.pack('<I',number(r[:4])+start)+r[4:] for r in rows]

def build(src,midi,dest):
    check(src.resolve().parent==dest.resolve().parent,'Keep samples and project together')
    b=src.read_bytes()
    e=list(events(b))
    check(e[0][2].startswith(b'26.2.3.') and b[10:14]==struct.pack('<HH',10,96),'Unexpected project version')
    check(not any(k in (148,193,205) for _,k,d in e),'Use an unmarked playlist copy')
    check([number(d) for d in fields(e,65)]==[1,2,3] and fields(e,9)==[b'\1'],'Expected three live patterns in SONG')
    old=fields(e,224)
    clips=records(fields(e,233)[0],88)
    check(len(old)==3 and len(clips)==10 and len(fields(e,233))==1,'Unexpected arrangement')
    end=number(clips[0][8:12])
    check(all(number(c[:4])==0 and number(c[8:12])==end for c in clips),'Expected full-length clips')
    m=mido.MidiFile(midi)
    marks=[]
    bpm=number(fields(e,156)[0])/1000
    for tr in m.tracks:
        t=0
        for msg in tr:
            t+=msg.time
            if msg.type=='set_tempo':
                check(abs(mido.tempo2bpm(msg.tempo)-bpm)<.01,'Tempo mismatch')
            if msg.type=='time_signature':
                check((msg.numerator,msg.denominator)==(4,4),'Requires 4/4')
            if msg.type=='marker':
                marks.append((round(t*96/m.ticks_per_beat),msg.text))
    marks.sort()
    check(marks and marks[0][0]==0 and marks[-1][0]<end and len(set(t for t,_ in marks))==len(marks),'Check first and last markers')
    markers=bytearray()
    for t,label in marks:
        markers+=struct.pack('<BI',148,t)+bytes.fromhex('210422042e002d00a800000000650000')+text_event(205,label)
    audio=[c for c in clips if number(c[6:8])<20480]
    check(len(audio)==7,'Expected seven audio clips')
    new=list(audio)
    patterns=bytearray()
    meta=bytearray()
    idx=0
    for role,c in enumerate([c for c in clips if number(c[6:8])>20480]):
        pin=number(c[6:8])-20480
        check(pin==role+1,'Unexpected pattern order')
        rows=records(old[role],24)
        cuts=[t for t,_ in marks]+[end]
        for j,t in enumerate(cuts[1:-1],1):
            starts=[number(r[:4]) for r in rows if number(r[:4])<t<number(r[:4])+number(r[8:12])]
            if starts:
                check(t-min(starts)<=4,'A sustained note crosses a marker. Move the marker or keep this part continuous.')
                cuts[j]=min(starts)
        for j,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
            group=[r for r in rows if lo<=number(r[:4])<hi]
            if not group: continue
            last=max(number(r[:4])+number(r[8:12]) for r in group)
            check(last<=hi,'Note would be truncated')
            length=min(hi-lo,((last-lo+383)//384)*384)
            idx+=1
            tag=struct.pack('<BH',65,idx)
            d=b''.join(notes_at(group,-lo))
            patterns+=tag+bytes([224])+size(len(d))+d
            label=['Drums','Bass','Chords'][role]+' - '+marks[j][1]
            meta+=tag+text_event(193,label)+struct.pack('<BIBIBIBI',150,[0x4c86cf,0xbc8562,0x8fad56][role],157,0xffffffff,158,0xffffffff,164,0)
            clip=bytearray(c)
            struct.pack_into('<IHHI',clip,0,lo,20480,20480+idx,length)
            struct.pack_into('<I',clip,32,10+idx)
            new.append(bytes(clip))
    new.sort(key=lambda c:(number(c[:4]),-number(c[12:16])))
    payload=b''.join(new)
    out=bytearray(b[:22])
    for j,(a,k,d) in enumerate(e):
        if k==65:
            if number(d)==1:out+=patterns
            continue
        if k==224:continue
        if k==64 and number(d)==1:out+=meta
        if k==233:
            out+=bytes([233])+size(len(payload))+payload+markers
            continue
        out+=b[a:e[j+1][0] if j+1<len(e) else len(b)]
    struct.pack_into('<I',out,18,len(out)-22)
    v=list(events(bytes(out)))
    for k in (9,21,64,104,156,196,213,219):
        check(fields(v,k)==fields(e,k),'Instrument or routing changed')
    check([(number(t),s.decode('utf-16le')[:-1]) for t,s in zip(fields(v,148),fields(v,205))]==marks,'Marker mismatch')
    pats=fields(v,224)
    restored=[]
    used=[]
    for c in records(fields(v,233)[0],88):
        n=number(c[6:8])-20480
        if n<=0:
            check(c in audio,'Audio clip changed')
            continue
        used.append(n)
        notes=records(pats[n-1],24)
        check(all(number(r[:4])+number(r[8:12])<=number(c[8:12]) for r in notes),'Clipped note')
        restored+=notes_at(notes,number(c[:4]))
    check(sorted(used)==list(range(1,idx+1)) and Counter(restored)==Counter(records(b''.join(old),24)),'Note mismatch')
    with dest.open('xb') as f:f.write(out)
    print(len(marks),'markers,',idx,'unique clips,',len(restored),'notes preserved')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('src','midi','dest'):p.add_argument(name,type=Path)
    build(**vars(p.parse_args()))
