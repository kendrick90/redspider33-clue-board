"""Find text that flashes up for a frame or two.
   python frame_diff.py video.mp4 141.0 1.0 sheet.png      1 second of frames from 141.0 seconds
Needs: ffmpeg, and pip install numpy pillow. Each frame has the typical (median) frame taken away, so only what changed is left."""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
path, start, length, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
W, H = 640, 480
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-t', str(length), '-i', path, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], capture_output=True).stdout
f = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(float)
typical = np.median(f, 0); tiles = []
for i, x in enumerate(f):
    d = Image.fromarray(np.clip(128 + (x - typical) * 4, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))
    ImageDraw.Draw(d).text((8, 8), f'{start + i * length / len(f):.2f}', fill=255); tiles.append(np.array(d))
while len(tiles) % 4: tiles.append(np.zeros((H, W), np.uint8))
Image.fromarray(np.vstack([np.hstack(tiles[k:k + 4]) for k in range(0, len(tiles), 4)])).save(out)
change = np.abs(f - typical).mean((1, 2)); print('frames that differ most (seconds):', ', '.join(f'{start + i * length / len(f):.2f}' for i in np.argsort(change)[::-1][:5]))
