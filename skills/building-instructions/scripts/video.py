"""Look through a video FILE and take pictures from it.
usage: python video.py steps VIDEO WORK_FOLDER                 finds the moments where the picture stands still, as numbered sheets
       python video.py look VIDEO WORK_FOLDER FROM TO EVERY    every EVERY seconds between two times (to find the exact moment)
       python video.py grab VIDEO WORK_FOLDER 12.5 31 ...      saves the sharpest full-size frame near each time in WORK_FOLDER/frames"""
import os, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageDraw
from sheet import font
sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')

def opened(f):
    v = cv2.VideoCapture(f)
    if not v.isOpened(): sys.exit(f'Cannot open the video: {f}')
    return v

def length(f):
    v = opened(f); fps = v.get(cv2.CAP_PROP_FPS) or 30; n = v.get(cv2.CAP_PROP_FRAME_COUNT); return n/fps, fps

def frames(f, times, width):
    """Small frames at these times. Three readers; frames close together are read in a row, because every jump is slow."""
    def some(ts):
        v = opened(f); out = []; fps = v.get(cv2.CAP_PROP_FPS) or 30; at = None
        for t in ts:
            if at is None or not 0 <= t-at < 90/fps: v.set(cv2.CAP_PROP_POS_MSEC, t*1000); at = t
            while at < t-.5/fps and v.grab(): at += 1/fps
            ok, a = v.read(); at += 1/fps
            out.append((t, cv2.resize(a, (width, round(width*a.shape[0]/a.shape[1])), interpolation=cv2.INTER_AREA) if ok else None))
        return out
    parts = [p.tolist() for p in np.array_split(np.array(times), 3) if len(p)]
    with ThreadPoolExecutor(3) as ex: return [x for p in ex.map(some, parts) for x in p if x[1] is not None]

def sheets(fr, work, name):
    W, C = 480, 4
    for k in range(0, len(fr), 16):
        part = fr[k:k+16]; h = part[0][1].shape[0]*W//part[0][1].shape[1]
        sh = Image.new('RGB', (W*C, (h+30)*((len(part)+C-1)//C)), 'white'); d = ImageDraw.Draw(sh)
        for i, (t, a) in enumerate(part):
            x, y = i % C*W, i//C*(h+30); sh.paste(Image.fromarray(a[..., ::-1]).resize((W-6, h)), (x+3, y+28)); d.text((x+4, y+1), f'{t:.1f} s', fill='red', font=font(22))
        f = f'{work}/{name}{k//16+1}.jpg'; sh.save(f, quality=88); print(f)

def steps(f, work):
    D, _ = length(f); st = max(.5, D/600); fr = frames(f, np.arange(st/2, D, st), 480)
    g = [cv2.GaussianBlur(cv2.cvtColor(cv2.resize(a, (96, 54), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY), (0, 0), 1).astype(int) for _, a in fr]
    moved = lambda a, b: (np.abs(a-b) > 18).mean()
    runs, cur = [], [0]
    for i in range(1, len(fr)):
        if moved(g[i-1], g[i]) < .012: cur.append(i)
        else: runs.append(cur); cur = [i]
    runs.append(cur); keep = []
    for r in runs:
        i = r[len(r)//2]
        if len(r) >= 2 and (not keep or moved(g[keep[-1]], g[i]) > .004): keep.append(i)
    print(f'{D:.0f} s long, looked every {st:.2f} s, {len(keep)} still moments')
    if len(keep) < max(4, D/40):
        print('The camera or hands hardly ever stop, so these are evenly spaced frames instead'); keep = list(range(0, len(fr), max(1, len(fr)//64)))
    if len(keep) > 160: print('Very many: read the sheets quickly, or use look on part of the video')
    sheets([fr[i] for i in keep], work, 'moments')

def grab(f, work, times):
    os.makedirs(f'{work}/frames', exist_ok=True)
    for t in times:
        v = opened(f); v.set(cv2.CAP_PROP_POS_MSEC, max(0, t-.25)*1000); best = (-1, None)
        for _ in range(max(1, int((v.get(cv2.CAP_PROP_FPS) or 30)*.5))):
            ok, a = v.read()
            if not ok: break
            s = cv2.Laplacian(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
            if s > best[0]: best = (s, a)
        if best[1] is None: print(f'{t}: no picture there'); continue
        n = f't{t:07.1f}.jpg'; Image.fromarray(best[1][..., ::-1]).save(f'{work}/frames/{n}', quality=95); print(n, best[1].shape[1], 'x', best[1].shape[0])

if __name__ == '__main__':
    cmd, f, work, *r = sys.argv[1:]; os.makedirs(work, exist_ok=True)
    if cmd == 'steps': steps(f, work)
    elif cmd == 'look': a, b, s = map(float, r); sheets(frames(f, np.arange(a, b+1e-6, s), 640), work, 'look')
    elif cmd == 'grab': grab(f, work, list(map(float, r)))
    else: sys.exit(__doc__)
