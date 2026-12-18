"""Read ggwave messages (text sent as tones) from a WAV file.
   python read_ggwave.py sound.wav
Needs: pip install ggwave numpy scipy"""
import sys
import ggwave, numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
rate, x = wavfile.read(sys.argv[1])
x = x.astype(np.float32) / (np.iinfo(x.dtype).max if x.dtype.kind == 'i' else 1)
if x.ndim > 1: x = x.mean(1)
if rate != 48000: x = resample_poly(x, 48000, rate)
data = x.astype(np.float32).tobytes(); g = ggwave.init()
for i in range(0, len(data) - 4096, 4096):
    found = ggwave.decode(g, data[i:i + 4096])
    if found: print(f'{i / 4 / 48000:.1f} s: {found.decode(errors="replace")}')
ggwave.free(g)
