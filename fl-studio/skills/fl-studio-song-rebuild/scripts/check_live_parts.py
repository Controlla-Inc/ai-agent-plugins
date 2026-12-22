"""Check a sectioned mixed-layout project against replacement single-track MIDI parts."""
from pathlib import Path
from collections import Counter
import argparse
from section_copy import fields, events, records, number, check, mido
from prepare_midi import notes
from split_drums import audit

def verify(project, folder):
    e=list(events(project.read_bytes()))
    audit(e)
    routes=list(map(number,fields(e,104)))
    check(routes==[12,3,6,7,8,13,10,11,2,9,4,5],'Unexpected layout')
    parts={0:'Rim',4:'Shaker',5:'Log',6:'Haze',7:'Felt'}
    actual=Counter()
    patterns=fields(e,224)
    audio=[]
    for clip in records(fields(e,233)[0],88):
        ref=number(clip[6:8])
        lane=500-number(clip[12:16])
        if ref<20480:
            audio.append(ref)
            check(routes[ref]==lane,'Audio route mismatch')
            continue
        for r in records(patterns[ref-20481],24):
            ch=number(r[6:8])
            check(routes[ch]==lane,'Note routed to wrong lane')
            if ch in parts:
                t=number(clip[:4])+number(r[:4])
                actual[ch,t,t+number(r[8:12]),number(r[12:16]),r[21]]+=1
    check(sorted(audio)==[8,9],'Only vocal clips expected')
    expected=Counter()
    for ch,name in parts.items():
        m=mido.MidiFile(folder/(name+'.mid'))
        check(m.ticks_per_beat==96 and len(m.tracks)==1,'Expected single-track 96 PPQ MIDI')
        for t,end,n,v,_ in notes(m.tracks[0]):
            expected[ch,t,end,n,v]+=1
    check(actual==expected,'Note mismatch')
    print(sum(actual.values()),'replacement notes match source MIDI, two vocal clips')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('project',type=Path)
    p.add_argument('folder',type=Path)
    verify(**vars(p.parse_args()))
