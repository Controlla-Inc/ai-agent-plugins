"""Group aligned PCM16 stereo prints at unity and verify their exact sum."""
import argparse, wave
from contextlib import ExitStack
from pathlib import Path
import numpy as np

def build(folder, dest):
    groups={'Rhythm':['FPC','Shaker','Rim','Log'],'Music':['Bass','Palm','Haze','Felt'],'Vocals':['lead','bgv']}
    with ExitStack() as stack:
        files={name:stack.enter_context(wave.open(str(folder/(name+'.wav')),'rb')) for group in groups.values() for name in group}
        formats={(f.getframerate(),f.getnframes(),f.getnchannels(),f.getsampwidth()) for f in files.values()}
        if len(formats)!=1:raise ValueError('Source formats or lengths differ')
        rate,frames,ch,width=formats.pop()
        if (ch,width)!=(2,2) or not frames:raise ValueError('Expected stereo 16-bit PCM')
        def blocks():
            for f in files.values():f.rewind()
            for pos in range(0,frames,65536):
                n=min(65536,frames-pos)
                yield {k:sum(np.frombuffer(files[s].readframes(n),dtype='<i2').astype(np.int32) for s in names) for k,names in groups.items()}
        peaks={k:0 for k in groups}
        for block in blocks():
            for k,x in block.items():peaks[k]=max(peaks[k],int(np.abs(x).max()))
        if max(peaks.values())>=32768:raise ValueError('Group overload, keep original prints')
        dest.mkdir()
        with ExitStack() as writers:
            outs={k:writers.enter_context(wave.open(str(dest/(k+'.wav')),'wb')) for k in groups}
            for f in outs.values():f.setparams((ch,width,rate,frames,'NONE','not compressed'))
            for block in blocks():
                for k,x in block.items():outs[k].writeframesraw(x.astype('<i2').tobytes())
        saved=[stack.enter_context(wave.open(str(dest/(k+'.wav')),'rb')) for k in groups]
        for block in blocks():
            recovered=sum(np.frombuffer(f.readframes(65536),dtype='<i2').astype(np.int32) for f in saved)
            if not np.array_equal(recovered,sum(block.values())):raise ValueError('Readback mismatch')
        print(rate,frames,peaks,'exact sum verified')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('folder','dest'):p.add_argument(name,type=Path)
    build(**vars(p.parse_args()))
