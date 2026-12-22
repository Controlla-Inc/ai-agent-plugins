"""Place a raw transcription on an intake grid, including the source pickup."""
from prepare_midi import absolute,retime,track_from,notes
from pathlib import Path
import argparse,json,mido

def prepare(source, intake, markers, dest, correction_ms=0):
    grid=json.loads(intake.read_text(encoding='utf-8-sig'))['grid']
    bpm=grid['bpm']
    midi=mido.MidiFile(source)
    if midi.type==2:raise ValueError('Independent sequences need separate origin checks')
    raw=retime(midi,bpm)
    out=mido.MidiFile(type=1,ticks_per_beat=960)
    offset=round((grid['prepend_frames']/grid['rate']+correction_ms/1000)*bpm*16)
    length=grid['bars']*3840
    guide=mido.MidiFile(markers)
    meta=[(0,mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(bpm))),(0,mido.MetaMessage('time_signature',numerator=4,denominator=4))]
    for tr in guide.tracks:
        meta.extend((round(t*960/guide.ticks_per_beat),m) for t,m in absolute(tr) if m.type=='marker')
    out.tracks.append(track_from(meta+[(length,mido.MetaMessage('end_of_track'))]))
    for tr in raw.tracks:
        data=[]
        for t,m in absolute(tr):
            if m.is_meta and m.type not in ('track_name','instrument_name'):continue
            tick=0 if m.is_meta else round(t*960/raw.ticks_per_beat)+offset
            if not 0<=tick<=length:raise ValueError('Event outside grid. Check pickup and tail.')
            data.append((tick,m))
        if not any(m.type=='note_on' and m.velocity for _,m in data):continue
        data.append((length,mido.MetaMessage('end_of_track')))
        part=track_from(data)
        if len(notes(part))!=len(notes(tr)):raise ValueError('Note count changed')
        out.tracks.append(part)
    if len(out.tracks)<2:raise ValueError('No playable notes')
    with dest.open('xb') as f:out.save(file=f)
    print('Offset',offset,'ticks at 960 PPQ,',len(out.tracks)-1,'parts')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ('source','intake','markers','dest'):p.add_argument(arg,type=Path)
    p.add_argument('--correction-ms',type=float,default=0)
    prepare(**vars(p.parse_args()))
