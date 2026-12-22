"""Audit the paired Pattern 1 and Playlist layout on a generated 26.2.3 starter."""
import argparse
from pathlib import Path
import struct
from collections import Counter
from fpc_test import events

def check(path, bars, bpm):
    data = path.read_bytes()
    def require(ok, message):
        if not ok:
            raise ValueError(message)
    require(data[:4] == b'FLhd' and data[14:18] == b'FLdt'
            and int.from_bytes(data[18:22], 'little') == len(data)-22, 'FLP header')
    count, ppq = struct.unpack_from('<HH', data, 10)
    items = list(events(data))
    require(items[0][2].startswith(b'26.2.3.') and ppq == 96, 'Unexpected version or PPQ')
    def fields(code):
        return [d for _, k, d in items if k == code]
    def numbers(code):
        return [int.from_bytes(d, 'little') for d in fields(code)]
    require(numbers(156) == [round(bpm*1000)], 'Tempo')
    require(numbers(64) == list(range(count)), 'Channel order')
    require(numbers(65) == list(range(1,count+2)), 'Pattern order')
    patterns = fields(224)
    require(len(patterns) == count+1, 'Missing notes')
    def rows(d):
        require(len(d) and len(d)%24 == 0, 'Invalid note block')
        for offset in range(0, len(d), 24):
            tick, flags, ch, length = struct.unpack_from('<IHHI', d, offset)
            require(ch < count and length and tick+length <= bars*4*ppq, 'Note bounds')
            yield d[offset:offset+24]
    full = Counter(rows(patterns[0]))
    parts = [list(rows(p)) for p in patterns[1:]]
    channels = [{r[6:8] for r in part} for part in parts]
    require(all(len(c)==1 for c in channels) and len(set.union(*channels)) == count, 'Part assignments')
    require(full == Counter(r for part in parts for r in part), 'Pattern and parts differ')
    clips = fields(233)
    require(len(clips)==1 and len(clips[0]) == count*88, 'Unexpected Playlist layout')
    lanes = set()
    for j in range(count):
        pos, base, ref, length, lane = struct.unpack_from('<IHHII', clips[0], j*88)
        require((pos,base,ref,length)==(0,20480,20482+j,bars*4*ppq), 'Clip timing or pattern')
        lanes.add(lane)
    require(len(lanes)==count, 'Layered clips')
    for sample in fields(196):
        f = Path(sample.decode('utf-16le').rstrip('\0'))
        require(f.is_file(), str(f))
    print(count, 'parts,', sum(full.values()), 'events. Structural check only.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('path', type=Path)
    parser.add_argument('--bars', type=int, required=True)
    parser.add_argument('--bpm', type=float, required=True)
    check(**vars(parser.parse_args()))
