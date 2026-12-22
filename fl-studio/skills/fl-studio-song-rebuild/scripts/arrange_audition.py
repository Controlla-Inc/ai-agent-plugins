"""Arrange a prepared 12-channel Serum/FPC rack with two aligned vocal clips."""
import argparse, json
from pathlib import Path
import live_arrange as rack

def arrange(src,folder,marker_file,dest,bpm,bars,percussion=frozenset({46,43,49,55}),chops=frozenset(range(36,52))):
    _,e=rack.read_project(src)
    labels=[s.decode('utf-16le').rstrip(chr(0)) for s in rack.fields(e,203)]
    plugins=[s.decode('utf-16le').rstrip(chr(0)) for s in rack.fields(e,201)]
    rack.check(plugins==['FPC','FPC','Fruity Wrapper','Fruity Wrapper','FPC']+['Fruity Wrapper']*3+['','', 'FPC','FPC'],'Inspect instrument order')
    for i in range(2,14):
        bus=14 if i in (2,8,9) else 16 if i in (3,4,5,12) else 15
        rack.check(rack.fields(e,235)[i]==bytes(bus)+bytes([1]),'Unexpected group send')
    keys=json.loads((folder/'Layout.json').read_text(encoding='utf-8-sig'))
    rack.check(len(keys)==8 and set(keys.values())==set(range(8)) and all(Path(n).name==n and n for n in keys),'Invalid MIDI stem names')
    previous=rack.LABELS,rack.FILES,rack.PADS
    try:
        rack.LABELS=labels
        rack.FILES=keys
        rack.PADS={0:set(percussion),1:{36,38,42},4:set(chops)}
        rack.arrange(src,folder,marker_file,dest,bpm,bars)
    finally:
        rack.LABELS,rack.FILES,rack.PADS=previous

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('src','folder','marker_file','dest'):p.add_argument(name,type=Path)
    p.add_argument('--bpm',type=float,required=True)
    p.add_argument('--bars',type=int,required=True)
    arrange(**vars(p.parse_args()))
