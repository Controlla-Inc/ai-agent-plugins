"""Check simultaneous stabs and gaps in a span of an FL arrangement."""
from check_scheduled_part import scheduled
from pathlib import Path
from collections import defaultdict
import argparse
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('project',type=Path)
p.add_argument('--start',type=int,required=True,help='First bar inclusive')
p.add_argument('--end',type=int,required=True,help='First bar after section')
p.add_argument('--channel',type=int,required=True)
p.add_argument('--silent',nargs='+',type=int,default=[])
p.add_argument('--voices',type=int)
p.add_argument('--count',type=int)
p.add_argument('--printed',action='store_true',help='Require no scheduled notes on the source channel')
a=p.parse_args()
if not 1<=a.start<a.end:p.error('Invalid 4/4 bar range')
lo,hi=(a.start-1)*384,(a.end-1)*384
def between(c):
    for (t,d,n,v),copies in scheduled(a.project,{c}).items():
        if t<hi and t+d>lo:
            for i in range(copies):yield t,d,n
for c in a.silent+([a.channel] if a.printed else []):
    r=next(between(c),None)
    if r:p.error(f'Unexpected note on channel {c} at tick {r[0]}')
if a.printed:
    print('No scheduled source notes overlap this span. Check the audio clips and routing separately.')
else:
    groups=defaultdict(list)
    for t,d,n in between(a.channel):groups[t].append((d,n))
    if not groups or (a.count is not None and len(groups)!=a.count):p.error(f'Found {len(groups)} onsets')
    last=lo-1
    for t,g in sorted(groups.items()):
        lengths={d for d,n in g}
        if len(g)<2 or len({n for d,n in g})!=len(g) or (a.voices and len(g)!=a.voices):
            p.error(f'Check pitches at tick {t}')
        if len(lengths)!=1 or t<=last or min(lengths)<=0 or t+max(lengths)>hi:
            p.error(f'Check gates or gap at tick {t}')
        last=t+max(lengths)
    print(len(groups),'separated stabs with matched note gates')
