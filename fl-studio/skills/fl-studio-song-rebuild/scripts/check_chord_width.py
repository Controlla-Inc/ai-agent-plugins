"""Compare two aligned stereo chord bounces using two-bar windows."""
import argparse
import numpy as np
from scipy.io.wavfile import read

def check(path, bpm, bars):
    rate, data = read(path, mmap=False)
    if data.ndim != 2 or data.shape[1] != 2:
        raise ValueError('Use stereo WAVs')
    print(path, 'bar, mono/stereo dB, side/stereo dB, L/R correlation')
    for bar in bars:
        i, j = [round(k * rate * 240 / bpm) for k in (bar - 1, bar + 1)]
        if i < 0 or j > len(data):
            raise ValueError(f'Incomplete passage at bar {bar}')
        x = data[i:j].astype(float)
        x -= x.mean(axis=0)
        rms = np.sqrt(np.mean(x*x))
        if rms < 1e-10 or min(x.std(axis=0)) < 1e-10:
            print(bar, 'silent channel')
            continue
        def db(y):
            return round(20*np.log10(max(y.std()/rms, 1e-9)), 2)
        print(bar, db(x.mean(axis=1)), db((x[:,0]-x[:,1])/2), round(np.corrcoef(x.T)[0,1], 2))

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('files', nargs='+')
    p.add_argument('--bpm', type=float, required=True)
    p.add_argument('--bars', nargs='+', type=int, required=True)
    args = p.parse_args()
    for path in args.files:
        check(path, args.bpm, args.bars)
