"""Compare scheduled notes with aligned MIDI on the FL 26.2.3 rebuild layout."""
import argparse,struct
from collections import Counter
from pathlib import Path
import mido
from live_arrange import check,events,fields,number,records,notes

def scheduled(project,channels):
    data=project.read_bytes()
    e=list(events(data))
    check(e[0][2].startswith(b'26.2.3.') and number(data[12:14])==96 and len(fields(e,233))==1,'Expected FL 26.2.3 single arrangement at 96 PPQ')
    check(channels and all(0<=i<number(data[10:12]) for i in channels),'Unknown channel')
    patterns={}
    for _,k,x in e:
        if k==65:pt=number(x)
        if k==224:patterns[pt]=list(struct.iter_unpack('<IHHII8B',x))
    result=Counter()
    for clip in records(fields(e,233)[0],88):
        pattern=number(clip[6:8])-20480
        if pattern<=0:continue
        check(clip[24:32]==bytes([255])*8,'Only full untrimmed pattern instances are supported')
        start=number(clip[:4])
        for tick,_,c,length,pitch,*controls in patterns.get(pattern,[]):
            if c in channels:
                check(tick<number(clip[8:12]),'Note begins beyond pattern clip')
                result[(start+tick,length,pitch,controls[5])]+=1
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('project',type=Path)
    p.add_argument('midi',type=Path,nargs='+')
    p.add_argument('--channels',type=int,nargs='+',required=True,help='Zero-based FL channel indices')
    a=p.parse_args()
    actual=scheduled(a.project,set(a.channels))
    expected=Counter()
    for path in a.midi:
        m=mido.MidiFile(path)
        check(len(m.tracks)==1,'Use aligned single-track MIDI files')
        for t,z,n,h,_ in notes(m.tracks[0]):
            check(t*96%m.ticks_per_beat==0 and z*96%m.ticks_per_beat==0,'First quantize MIDI to project PPQ')
            expected[(t*96//m.ticks_per_beat,(z-t)*96//m.ticks_per_beat,n,h)]+=1
    check(bool(expected) and expected==actual,f'Extra {(actual-expected).most_common(5)} missing {(expected-actual).most_common(5)}')
    print(sum(actual.values()),'scheduled notes match')
