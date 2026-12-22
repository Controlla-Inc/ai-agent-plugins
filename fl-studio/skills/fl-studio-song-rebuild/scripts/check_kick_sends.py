"""Validate the FL 26.2.3 kick and five independent limiter links in this layout."""
from pathlib import Path
from section_copy import events,number,fields,check
import struct,sys

def validate(path):
    raw=Path(path).read_bytes()
    es=list(events(raw))
    check(number(raw[18:22])==len(raw)-22 and es[0][2].startswith(b'26.2.3.'),'Unknown build')
    starts=[j for j,(_,k,d) in enumerate(es) if k==236]
    routes=fields(es,235)
    state=list(struct.iter_unpack('<IHHI',fields(es,225)[0]))
    kick=3
    receivers=[6,7,10,11,13]
    check([i for i,h in enumerate(routes[kick]) if h]==receivers+[16],'Unexpected kick outputs')
    check(not any(c==0x70c0 and k==0x2010 and val!=12800 for t,k,c,val in state),'Drum bus send changed')
    for i in receivers:
        check([val for t,k,c,val in state if c==0x70c0 and k==0x2000+i]==[0],'Kick send must be silent')
        check([j for j,r in enumerate(routes) if i<len(r) and r[i]]==[kick],'First input must be kick alone')
        check([j for j,v in enumerate(routes[i]) if v]==[15],'Check music bus')
        check((0,0x1f00,0x7000+64*i,1) in state,'Slot bypassed')
        block=es[starts[i]+2:starts[i]+10]
        check(block[0][1]==201 and block[0][2].decode('utf-16le').rstrip(chr(0))=='Fruity Limiter','Check slot name')
        check(block[-1][1:]==(98,bytes(2)) and block[-2][1]==213,'Check slot index')
        d=block[-2][2]
        check(len(d)==169 and number(d[:4])==7 and number(d[164:168])==1,'Check external key')
        check(number(d[152:156])==1 and number(d[40:44])>0,'Check compressor mode')
    print('Five silent sends and five external inputs verified in file. Check meters in FL.')
if __name__=='__main__':validate(sys.argv[1])
