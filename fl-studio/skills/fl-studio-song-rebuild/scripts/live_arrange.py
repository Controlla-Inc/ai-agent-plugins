"""Extract or populate the fixed FL 26.2.3 live instrument rack."""
import argparse, os, re, struct, wave
from pathlib import Path
from collections import Counter, defaultdict
import mido
from section_copy import events, fields, number, records, text_event, check, notes_at
from split_drums import audit, var
from prepare_midi import notes

ROUTES=[12,3,6,7,8,13,10,11,2,9,4,5]
LABELS=['Rim and snap | FPC','Kick | FPC','Bass | Serum 2','Chords | Serum 2',
        'Shaker | FPC','Log drum | FPC','Haze | Faded Keys','Felt | EZkeys 2',
        'Lead vocal','Backing vocals','Snare | FPC','Closed hat | FPC']
FILES={'FPC':1,'Night Pulse':2,'Palm':3,'Shaker':4,'Log':5,'Haze':6,'Felt':7,'Rim':0}
PADS={0:{37,39},1:{36,38,42},4:{42,46},5:{41,43,45,47}}
VOCALS={8:'lead.wav',9:'bgv.wav'}

def read_project(src):
    b=src.read_bytes()
    e=list(events(b))
    check(e[0][2].startswith(b'26.2.3.') and b[10:14]==struct.pack('<HH',12,96)
          and number(b[18:22])==len(b)-22,'Wrong FLP version or size')
    check(list(map(number,fields(e,104)))==ROUTES and len(fields(e,213))==10
          and len(fields(e,196))==2 and len(fields(e,233))==1,'Wrong live rack')
    check(list(map(number,fields(e,21)))==[2]*8+[4,4,2,2],'Unexpected plugins')
    return b,e

def write_project(src,dest,bpm,paths,patterns=b'',meta=b'',playlist=b'',markers=b'',swap=None):
    b,e=read_project(src)
    out=bytearray(b[:22])
    ch=None
    skip=set()
    for j,(a,k,d) in enumerate(e):
        if k in (65,148):
            codes=[65,224] if k==65 and e[j+1][1]==224 else ([65,193,150,157,158,164] if k==65 else [148,33,34,46,45,168,101,205])
            check([x[1] for x in e[j:j+len(codes)]]==codes,'Unexpected pattern metadata')
            skip.update(range(j,j+len(codes)))
    for j,(a,k,d) in enumerate(e):
        if j in skip:continue
        raw=b[a:e[j+1][0] if j+1<len(e) else len(b)]
        if k==64:
            ch=number(d)
            if ch==1:out+=meta
        if k==216:raw+=patterns
        if k==156:raw=struct.pack('<BI',156,round(bpm*1000))
        if k==203:raw=text_event(203,LABELS[ch])
        if k==196:raw=text_event(196,str(paths[ch].resolve()))
        if k==202:raw=text_event(202,str(dest.parent.resolve())+os.sep)
        if k==233:raw=var(233,playlist)+markers
        if k==213 and swap:
            for old,new in swap.items():
                check(len(old)==len(new),'FPC paths must have equal encoded lengths')
                raw=raw.replace(old,new)
        out+=raw
    out[18:22]=struct.pack('<I',len(out)-22)
    v=list(events(bytes(out)))
    for key in (64,104,219,225,235,204):
        check(fields(e,key)==fields(v,key),'Routing or mix changed')
    if not swap:check(fields(e,213)==fields(v,213),'Plugin state changed')
    check(fields(v,233)==[playlist] and len(fields(v,196))==2,'Playlist mismatch')
    return bytes(out),v

def starter(src,dest):
    b,e=read_project(src)
    check(not dest.exists() and dest.parent.exists(),'Choose a fresh project in an existing folder')
    swap={}
    for d in fields(e,213):
        for m in re.finditer(rb'(?:[ -~]\x00){10,}?w\x00a\x00v\x00',d):
            f=Path(m.group().decode('utf-16le'))
            if not f.is_absolute():continue
            check(f.is_file() and f.parent==src.resolve().parent,'Check local pad samples')
            target=dest.resolve().parent/f.name
            check(len(str(f))==len(str(target)),'Use same folder or equal length ASCII path')
            if target!=f:
                if target.exists():check(f.read_bytes()==target.read_bytes(),'Sample collision')
                else:
                    with target.open('xb') as h:h.write(f.read_bytes())
                swap[m.group()]=str(target).encode('utf-16le')
    paths={}
    for ch in VOCALS:
        f=dest.parent/('Empty lead.wav' if ch==8 else 'Empty backing.wav')
        if not f.exists():
            with wave.open(str(f),'wb') as w:
                w.setparams((2,2,48000,0,'NONE',''));w.writeframes(bytes(48000*4))
        with wave.open(str(f)) as w:check(w.getnframes()==48000 and not any(w.readframes(48000)),'Invalid placeholder')
        paths[ch]=f
    out,v=write_project(src,dest,number(fields(e,156)[0])/1000,paths,swap=swap)
    check(not any(fields(v,k) for k in (65,224,148,205)) and fields(v,233)==[b''],'Starter contains arrangement')
    check(all(d not in out for d in fields(e,196)),'Old vocals remain')
    with dest.open('xb') as f:f.write(out)
    print('Empty rack verified,',len(swap),'sample paths relocated')

def midi_file(path,bpm):
    m=mido.MidiFile(path)
    for tr in m.tracks:
        for msg in tr:
            if msg.type=='time_signature':check((msg.numerator,msg.denominator)==(4,4),'Expected 4/4')
            if msg.type=='set_tempo':check(abs(mido.tempo2bpm(msg.tempo)-bpm)<.01,'Tempo mismatch')
    return m

def arrange(src,folder,marker_file,dest,bpm,bars):
    b,e=read_project(src)
    check(not dest.exists() and 20<=bpm<=400 and bars>=1 and not fields(e,224),'Use empty rack, fresh output and valid tempo')
    end=bars*384
    markers=midi_file(marker_file,bpm)
    marks=[]
    for tr in markers.tracks:
        t=0
        for msg in tr:
            t+=msg.time
            if msg.type=='marker':marks.append((round(t*96/markers.ticks_per_beat),msg.text))
    marks.sort()
    check(marks and marks[0][0]==0 and marks[-1][0]<end and len({t for t,_ in marks})==len(marks),'Invalid marker layout')
    marker_data=bytearray()
    for t,label in marks:
        marker_data+=struct.pack('<BI',148,t)+bytes.fromhex('210422042e002d00a800000000650000')+text_event(205,label)
    rows=defaultdict(list)
    for name,ch in FILES.items():
        m=midi_file(folder/'MIDI'/(name+'.mid'),bpm)
        check(len(m.tracks)==1,'Provide single-track MIDI')
        for t,stop,n,vel,_ in sorted(notes(m.tracks[0])):
            a,z=[round(x*96/m.ticks_per_beat) for x in (t,stop)]
            check(a<z<=end,'Note outside grid or shorter than one tick')
            if ch in PADS:check(n in PADS[ch],'Unexpected pad in '+name)
            c={36:1,38:10,42:11}[n] if ch==1 else ch
            rows[c].append(struct.pack('<IHHII8B',a,0x4000,c,z-a,n,120,0,64,0,64,vel,128,128))
    check(rows,'No notes')
    clips=[]
    def clip(ch,ref,t,length,audio=False):
        offsets=struct.pack('<ff',-1,-1) if audio else bytes([255])*8
        d=struct.pack('<IHHII',t,20480,ref,length,500-ROUTES[ch])+bytes.fromhex('7800400040648080')+offsets
        d+=struct.pack('<I',len(clips)+1)+bytes(16)+struct.pack('<f',1)+bytes(8)+struct.pack('<d',1)+bytes(4)+bytes([255])*4+bytes(8)
        check(len(d)==88,'Clip record')
        clips.append(d)
    paths={}
    for ch,name in VOCALS.items():
        f=folder/name
        if f.exists():
            with wave.open(str(f)) as w:
                check(w.getnchannels()==2 and abs(w.getnframes()-round(240*bars*w.getframerate()/bpm))<=1,'Align and pad '+name)
            paths[ch]=f
            clip(ch,ch,0,end,True)
        else:paths[ch]=Path(fields(e,196)[ch-8].decode('utf-16le').rstrip(chr(0)))
        check(paths[ch].is_file(),'Missing audio file')
    pat=bytearray();meta=bytearray();idx=0
    for ch in sorted(rows,key=ROUTES.__getitem__):
        cuts=[(0,marks[0][1])]
        for t,name in marks[1:]:
            pos=t
            while True:
                earlier=min([number(r[:4]) for r in rows[ch] if number(r[:4])<pos<number(r[:4])+number(r[8:12])] or [pos])
                if earlier==pos:break
                pos=earlier
            if t-pos<=4 and pos>cuts[-1][0]:cuts.append((pos,name))
        cuts.append((end,''))
        for (lo,name),(hi,_) in zip(cuts,cuts[1:]):
            group=[r for r in rows[ch] if lo<=number(r[:4])<hi]
            if not group:continue
            idx+=1
            check(idx<=999,'Too many patterns')
            tag=struct.pack('<BH',65,idx)
            pat+=tag+var(224,b''.join(notes_at(group,-lo)))
            meta+=tag+text_event(193,LABELS[ch].split(' |')[0]+' - '+name)+bytes([150])+fields(e,128)[ch]+struct.pack('<BIBIBI',157,0xffffffff,158,0xffffffff,164,0)
            last=max(number(r[:4])+number(r[8:12]) for r in group)
            clip(ch,20480+idx,lo,min(hi-lo,((last-lo+383)//384)*384))
    clips.sort(key=lambda c:(number(c[:4]),-number(c[12:16])))
    out,v=write_project(src,dest,bpm,paths,pat,meta,b''.join(clips),marker_data)
    check(audit(v)==Counter(r for group in rows.values() for r in group),'Performance mismatch')
    check(len(fields(v,193))==idx and len(fields(v,205))==len(marks),'Metadata mismatch')
    with dest.open('xb') as f:f.write(out)
    print(idx,'patterns,',len(marks),'markers,',sum(audit(v).values()),'verified notes')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    subs=parser.add_subparsers(dest='action',required=True)
    for action in ('starter','arrange'):
        p=subs.add_parser(action)
        for arg in ('src','dest'):p.add_argument(arg,type=Path)
        if action=='arrange':
            for arg,kind in [('folder',Path),('marker_file',Path),('bpm',float),('bars',int)]:
                p.add_argument('--'+arg.replace('_','-'),dest=arg,type=kind,required=True)
    args=vars(parser.parse_args())
    action=args.pop('action')
    (starter if action=='starter' else arrange)(**args)
