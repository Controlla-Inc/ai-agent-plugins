"""Finish a prepared paired project and marker MIDI in one pass."""
import argparse
from contextlib import ExitStack
from pathlib import Path
from uuid import uuid4
import playlist_copy, section_copy, split_drums, drum_mixer, drum_bus, mix_buses
from section_copy import check

def finish(src, midi, dest, bars, bpm):
    check(src.resolve().parent==dest.resolve().parent,'Keep project files together')
    check(not dest.exists() and dest.suffix.lower()=='.flp','Use a new FLP filename')
    with ExitStack() as stack:
        def run(func, *args):
            tmp=src.parent/('.rebuild-'+uuid4().hex+'.flp')
            func(tmp,*args)
            stack.callback(tmp.unlink,missing_ok=True)
            return tmp
        previous=run(lambda path: playlist_copy.make(src,path,bars,bpm,False))
        marked=run(lambda path: section_copy.build(previous,midi,path))
        current=marked
        for step in (split_drums,drum_mixer,drum_bus):
            current=run(lambda path: step.build(current,path))
        mix_buses.build(current,dest)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ('src','midi','dest'):p.add_argument(arg,type=Path)
    p.add_argument('--bars',required=True,type=int)
    p.add_argument('--bpm',required=True,type=float)
    finish(**vars(p.parse_args()))
