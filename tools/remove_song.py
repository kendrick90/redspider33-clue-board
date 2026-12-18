"""Take a song away from a video's sound, to hear what was added.
   python remove_song.py video.wav song.wav result.wav
Needs: pip install numpy scipy, and two WAV files (Audacity or ffmpeg can make them).
Works when the song plays at its normal speed. If the match is poor, the song was probably slowed or sped up: fix that first."""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve, resample_poly

def load(path):
    rate, x = wavfile.read(path)
    x = x.astype(float) / (np.iinfo(x.dtype).max if x.dtype.kind == 'i' else 1)
    if x.ndim > 1: x = x.mean(1)
    return resample_poly(x, 44100, rate) if rate != 44100 else x

video, song = load(sys.argv[1]), load(sys.argv[2])
R = 44100; PIECE = 3 * R; TAPS = 15                          # 3-second pieces, so a looped song still lines up
power = np.r_[0, np.cumsum(song ** 2)]; size = np.sqrt(np.maximum(power[PIECE:] - power[:-PIECE], 1e-9))
padded = np.pad(song, TAPS); out = np.zeros_like(video); match = []
for start in range(0, len(video) - PIECE + 1, PIECE):
    v = video[start:start + PIECE]
    if np.abs(v).max() < 1e-4: continue
    c = fftconvolve(song, v[::-1], 'valid') / (size * np.sqrt((v ** 2).sum()))
    at = int(np.argmax(c)); match.append(c[at])               # where in the song this piece comes from
    copies = np.stack([padded[at + k:at + k + PIECE] for k in range(2 * TAPS + 1)], 1)
    fit = np.linalg.lstsq(copies, v, rcond=None)[0]           # small corrections to loudness and tone
    out[start:start + PIECE] = v - copies @ fit
print(f'match with the song: {np.median(match):.3f} (1 is perfect, below about 0.9 the result will be poor)')
left = (out ** 2).sum() / (video[:len(out)] ** 2).sum(); print(f'sound left over: {left * 100:.2f}%')
out /= np.percentile(np.abs(out), 99.9) + 1e-9
wavfile.write(sys.argv[3], R, (np.clip(out * .7, -1, 1) * 32767).astype(np.int16))
