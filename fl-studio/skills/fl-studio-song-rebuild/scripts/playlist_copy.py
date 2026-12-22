"""Experimental FL 26.2.3 conversion for the paired ten-channel rebuild template only."""
import argparse
import struct
import wave
from pathlib import Path
from fpc_test import events, size
from check_chorus import check

def require(value, why):
    if not value:
        raise ValueError(why)

def var(k, d):
    return bytes([k])+size(len(d))+d

def make(src, dest, bars, bpm, printed):
    require(src.resolve().parent == dest.resolve().parent, 'Keep project files together')
    check(src, bars, bpm)
    b = src.read_bytes()
    e = list(events(b))
    def fields(k):
        return [d for _, key, d in e if key == k]
    def num(d):
        return int.from_bytes(d, 'little')
    require(list(map(num,fields(21))) == [0,2,2,2]+[0]*6, 'Unexpected generator order')
    routes = fields(104)
    require(list(map(num,routes)) == [4,3,6,7,8,5,10,11,2,9], 'Unexpected routing')
    names = fields(203)
    require(len(names)==10 and len(fields(213))==3,'Unexpected channel data')
    start = [j for j,(_,k,_) in enumerate(e) if k==64]
    stop = next(j for j,(_,k,_) in enumerate(e) if k==99)
    blocks = [e[a:z] for a,z in zip(start,start[1:]+[stop])]
    raw = {a:b[a:z] for (a,_,_),(z,_,_) in zip(e,e[1:]+[(len(b),0,None)])}
    live = [] if printed else [1,2,3]
    waves = {1:'FPC.wav',2:'Bass.wav',3:'Palm.wav'}
    channels = bytearray()
    for c, block in enumerate(blocks):
        if c in live:
            channels.extend(b''.join(raw[p] for p,k,d in block))
            continue
        for p,k,d in (blocks[0] if c in waves else block):
            v = raw[p]
            if k == 64: v = struct.pack('<BH',64,c)
            if k == 21: v = bytes([21,4])
            if k == 143: v = struct.pack('<BI',143,2)
            if k == 104: v = bytes([104])+routes[c]
            if k == 203: v = var(203,names[c] if c not in waves else (waves[c][:-4]+' print\0').encode('utf-16le'))
            if k == 196:
                f = src.resolve().parent/waves[c] if c in waves else Path(d.decode('utf-16le').rstrip('\0'))
                require(f.resolve().parent==src.resolve().parent,'External audio')
                with wave.open(str(f)) as w:
                    require(w.getnchannels()==2 and abs(w.getnframes()-round(240*bars*w.getframerate()/bpm))<=1,'Check length '+f.name)
                v = var(196,(str(f)+'\0').encode('utf-16le'))
            channels.extend(v)
    pats = fields(224)[1:]
    clips = bytearray(fields(233)[0])
    seq = bytearray()
    for j,d in enumerate(pats):
        c = num(d[6:8])
        off = j*88
        require(num(routes[c])==j+2 and num(clips[off+12:off+16])==500-j-2,'Clip route mismatch')
        if c in live:
            pin = live.index(c)+1
            seq.extend(struct.pack('<BH',65,pin)+var(224,d))
            ref = 20480+pin
        else:
            ref = c
            # Untrimmed Audio Clips use two float -1 sentinels. A beat
            # count as the source end truncates recordings to milliseconds.
            struct.pack_into('<ff',clips,off+24,-1.0,-1.0)
        struct.pack_into('<H',clips,off+6,ref)
    out = bytearray(b[:22])
    for j,(a,k,d) in enumerate(e):
        if j == start[0]: out.extend(channels)
        if start[0]<=j<stop or k==224: continue
        if k==65:
            if num(d)==1: out.extend(seq)
            continue
        if k==233: out.extend(var(k,clips))
        elif k==9: out.extend(bytes([9,1]))
        else: out.extend(raw[a])
    struct.pack_into('<I',out,18,len(out)-22)
    e = list(events(bytes(out)))
    require(fields(9)==[b'\x01'] and fields(233)==[clips], 'Playlist check')
    require(len(fields(196))==10-len(live) and len(fields(213))==len(live),'Generator count')
    require(fields(224)==[pats[num(routes[c])-2] for c in live],'Note mismatch')
    require(fields(104)==routes,'Routing changed')
    for off in range(0,len(clips),88):
        start,base,ref,length = struct.unpack_from('<IHHI',fields(233)[0],off)
        if ref<base:
            require(start==0 and length==bars*384,'Wrong audio placement')
            require(struct.unpack_from('<ff',fields(233)[0],off+24)==(-1.,-1.),'Audio source is trimmed')
    with dest.open('xb') as f: f.write(out)

if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('src',type=Path)
    p.add_argument('dest',type=Path)
    p.add_argument('--bars',required=True,type=int)
    p.add_argument('--bpm',required=True,type=float)
    p.add_argument('--printed',action='store_true')
    make(**vars(p.parse_args()))
