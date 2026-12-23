"""Crop every photo in plan.json to the model and make its background white.
usage: python cut.py plan.json [name,name...]   redo only some pictures (p7, c7, final, cover)
       python cut.py plan.json --grid name      picture with a 0-1 grid, for drawing outlines"""
import hashlib, json, os, sys
from concurrent.futures import ProcessPoolExecutor
os.environ.setdefault('OMP_NUM_THREADS', str(max(1, (os.cpu_count() or 4)//3)))    # three AI copies share the processor
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy import ndimage as nd
from sheet import font
sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')

def jobs(plan):
    """name -> (photo entry, picture shape, padding, width). Entries with "drawn" are made by draw/draw.py."""
    e = lambda x: {'photo': x} if isinstance(x, str) else x
    J = {}
    for i, s in enumerate(plan['steps'], 1):
        P = s.get('parts') or []; P = P if isinstance(P, list) else [P]
        for k, p in enumerate(P): J[f'p{i}' + ('abcd'[k] if len(P) > 1 else '')] = (e(p), 1, .22, 900)
        J[f'c{i}'] = (e(s['build']), 1.05, .12, 1700)
    J['final'] = (e(plan['final']), 1.3, .10, 1700)
    J['cover'] = (e(plan.get('cover') or plan['final']), 1.05, .12, 1700)
    return J

def raw_colour(rgb):
    a = rgb.astype(np.float32); mx, mn = a.max(2), a.min(2)
    return np.maximum(np.clip(((mx-mn)/np.maximum(mx, 1)-.28)/.17, 0, 1), np.clip((92-mx)/30, 0, 1))

def colour(rgb):
    """Sharp mask of coloured and black parts. Works on light, plain backgrounds."""
    m = raw_colour(rgb); hard = nd.binary_opening(m > .5, iterations=2)
    l, n = nd.label(nd.binary_dilation(hard, iterations=4))
    if n:
        z = nd.sum(hard, l, np.arange(1, n+1)); m = m*np.isin(l, 1+np.where(z > .004*z.sum())[0])
    h = m > .5; inv, k = nd.label(~h)                       # glossy spots inside a part belong to the part
    if k: m[np.isin(inv, 1+np.where(nd.sum(~h, inv, np.arange(1, k+1)) < .0006*h.size)[0])] = 1
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)

def busy(rgb):
    """True when the background itself is coloured or dark, so colour cannot separate the model from it."""
    c = raw_colour(rgb) > .5; b = max(2, min(c.shape)//25)
    return np.median([c[:b].mean(), c[-b:].mean(), c[:, :b].mean(), c[:, -b:].mean()]) > .3

_S = None
def ai(im, work):
    """u2net's guess of what is the subject (0-1). Kept on disk, because it is the slow part."""
    global _S
    t = im.copy(); t.thumbnail((640, 640)); f = f"{work}/ai/{hashlib.md5(t.tobytes()).hexdigest()}.png"
    if not os.path.exists(f):
        from rembg import new_session, remove
        _S = _S or new_session('u2net'); os.makedirs(f'{work}/ai', exist_ok=True)
        q = f'{f}.{os.getpid()}.png'; remove(t, session=_S, only_mask=True).save(q); os.replace(q, f)
    return cv2.resize(np.asarray(Image.open(f).convert('L')), im.size, interpolation=cv2.INTER_CUBIC).astype(np.float32)/255

def subject(small, u):
    """Box around the model in the small photo."""
    keep = np.zeros(u.shape, bool)
    if not busy(small):
        a = small.astype(int); col = (a.max(2)-a.min(2)) > 55
        m = nd.binary_opening(col | (a.max(2) < 60), iterations=2)
        l, n = nd.label(nd.binary_dilation(m, iterations=6))
        if n:
            z = nd.sum(m, l, range(1, n+1)); c = nd.sum(col, l, range(1, n+1))
            keep |= np.isin(l, [i+1 for i in range(n) if z[i] > .02*max(z) and (c[i] > .1*z[i] or z[i] > .05*max(z))]) & m
    m = nd.binary_opening(u > .6, iterations=2); l, n = nd.label(m)
    if n:
        z = nd.sum(m, l, range(1, n+1)); keep |= np.isin(l, 1+np.where(z > .05*max(z))[0])
    if not keep.any(): return None
    ys, xs = np.where(keep); return xs.min(), ys.min(), xs.max()+1, ys.max()+1

def crop(plan, work, n):
    e, ar, pad, width = jobs(plan)[n]
    im = ImageOps.exif_transpose(Image.open(os.path.join(plan['folder'], e['photo']))).convert('RGB'); W, H = im.size
    if e.get('crop'): a, b, c, d = e['crop']; box = a*W, b*H, c*W, d*H
    else:
        s = im.resize((W//8, H//8)); box = subject(np.asarray(s), ai(s, work))
        if box is None: print(f'{n}: NO MODEL FOUND, whole photo used - set "crop"'); box = 0, 0, W/8, H/8
        box = [v*8 for v in box]
    x0, y0, x1, y1 = box
    bw = max((x1-x0)*(1+pad), (y1-y0)*(1+pad)*ar); bh = bw/ar
    # model in the middle, white outside the photo; but a model cut off on the right stays at the right edge
    l = W-bw if x1 > W-20 and x0 > 20 else (x0+x1)/2-bw/2; t = (y0+y1)/2-bh/2
    size = (width, round(width/ar)); L, U = round(l), round(t); R, D = L+round(bw), U+round(bh)
    a = np.asarray(im)[max(U, 0):min(D, H), max(L, 0):min(R, W)]
    fill = lambda kind, **k: Image.fromarray(cv2.copyMakeBorder(a, max(-U, 0), max(D-H, 0), max(-L, 0), max(R-W, 0), kind, **k)).resize(size, Image.LANCZOS)
    os.makedirs(f'{work}/crop', exist_ok=True); fill(cv2.BORDER_CONSTANT, value=(255, 255, 255)).save(f'{work}/crop/{n}.png')
    u = ai(fill(cv2.BORDER_REPLICATE), work)                # the AI is misled by a hard white border, so it sees the table continue
    np.save(f'{work}/crop/{n}.npy', (u.clip(0, 1)*255).astype(np.uint8))
    # white padding and the photo's own border, in picture coordinates
    z = width/bw; return dict(l=max(0, -l*z), t=max(0, -t*z), r=min(width, (W-l)*z), b=min(width/ar, (H-t)*z))

def polys(shape, P):
    m = np.zeros(shape, np.uint8)
    for p in P or []: cv2.fillPoly(m, [(np.array(p)*[shape[1], shape[0]]).astype(np.int32)], 1)
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2)

def cut(a):
    plan, work, n, edge = a; cv2.setNumThreads(1); e = jobs(plan)[n][0]
    rgb = np.asarray(Image.open(f'{work}/crop/{n}.png')); H, W = rgb.shape[:2]
    u = np.load(f'{work}/crop/{n}.npy').astype(np.float32)/255; us = np.clip((u-.45)/.35, 0, 1)
    inside = rgb[int(edge['t']):int(edge['b']), int(edge['l']):int(edge['r'])]
    mode = e.get('mode', 'auto'); mode = ('ai' if busy(inside) else 'both') if mode == 'auto' else mode
    c = np.zeros((H, W), np.float32) if mode == 'ai' else colour(rgb)
    # The AI misses thin axles and wheels at the border, so it may only veto weak colour (a part's glow on the table) ...
    a = rgb.astype(np.float32); mx = a.max(2); weak = ((mx-a.min(2))/np.maximum(mx, 1) < .5) & (mx > 92)
    c = c*np.where(weak & (u < .5), 0, 1).astype(np.float32)
    # ... and hairs and specks outside its guess: the weave of the table in a shadow. Axles are several times wider.
    c = np.where(u < .6, np.minimum(c, cv2.morphologyEx(c, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (W//110, W//110)))), c)
    if n[0] != 'p' and mode != 'ai':                        # ... and things that do not touch the model: marks on the table
        l, k = nd.label(cv2.dilate((c > .5).astype(np.uint8), np.ones((5, 5))))
        if k: c = c*np.isin(l, 1+np.where(nd.mean(u > .3, l, np.arange(1, k+1)) > .1)[0])
    plain = np.zeros((H, W), np.float32)                    # clear, white and grey parts, which colour cannot see
    if mode == 'ai': plain = us
    elif mode == 'both':
        r = max(5, W//75); k = lambda s: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*s+1, 2*s+1))
        only = ((us > .5) & (c < .5)).astype(np.uint8); core = cv2.morphologyEx(only, cv2.MORPH_OPEN, k(r))
        l, m = nd.label(core)
        if m: core = np.isin(l, 1+np.where(nd.sum(core, l, range(1, m+1)) > .0015*H*W)[0]).astype(np.uint8)
        near = cv2.dilate(core, k(3*r)) if core.any() else core
        gaps = cv2.morphologyEx((c > .5).astype(np.uint8), cv2.MORPH_CLOSE, k(2*r))     # clear plastic between coloured parts
        near = np.maximum(near, gaps)
        if ((us > .5) & (c < .5) & (near > 0)).mean() > .08: near[:] = 1    # mostly white or grey model: trust the AI for its thin parts too
        plain = us*cv2.GaussianBlur(near.astype(np.float32), (0, 0), 2)
    plain = np.maximum(plain, polys((H, W), e.get('outline')))
    m = np.maximum(c, plain)*(1-polys((H, W), e.get('erase')))
    photo = np.zeros((H, W), np.float32); photo[round(edge['t']):round(edge['b']), round(edge['l']):round(edge['r'])] = 1; m = m*photo
    f = rgb.astype(np.float32)
    if plain.max() > .5 and mode != 'ai':                   # the grey of the table shows through clear parts: lift it to white
        s = cv2.resize(f.mean(2), (W//8, H//8), interpolation=cv2.INTER_AREA)
        g = (cv2.resize(np.maximum(u, c), (W//8, H//8), interpolation=cv2.INTER_AREA) < .05).astype(np.float32)
        q = W/60; light = (cv2.GaussianBlur(s*g, (0, 0), q)+1e-3*(s*g).sum()/max(g.sum(), 1))/(cv2.GaussianBlur(g, (0, 0), q)+1e-3)
        gain = np.clip(248/np.maximum(cv2.resize(light, (W, H)), 1), 1, 1.8)
        f = f*(1+(gain-1)*(1-np.clip((raw_colour(rgb)-.1)/.4, 0, 1))*(c < .9))[..., None]
    m = m[..., None]; os.makedirs(f'{work}/cut', exist_ok=True)
    Image.fromarray((f*m+255*(1-m)).clip(0, 255).astype(np.uint8)).save(f'{work}/cut/{n}.jpg', quality=90)
    h = m[..., 0] > .5; I = lambda v: int(round(v)); off = []
    for side, line, size, atphoto in (('left', h[:, min(I(edge['l'])+3, W-1)], H, True), ('right', h[:, max(I(edge['r'])-4, 0)], H, True),
                                      ('top', h[min(I(edge['t'])+3, H-1)], W, True), ('bottom', h[max(I(edge['b'])-4, 0)], W, True)):
        if line.sum() > .02*size: off.append(side)
    return n, dict(entry=e, mode=mode, cut_off=off, plain=round(float(((plain > .5) & (c < .5)).mean()), 3), empty=bool(h.mean() < .005))

def grid(work, n):
    im = Image.open(f'{work}/crop/{n}.png'); im.thumbnail((1500, 1500)); d = ImageDraw.Draw(im); W, H = im.size
    for i in range(1, 50):
        big = i % 5 == 0; x, y = i*W/50, i*H/50; q = dict(fill='cyan' if big else (0, 140, 140), width=2 if big else 1)
        d.line([(x, 0), (x, H)], **q); d.line([(0, y), (W, y)], **q)
        if big:
            for p in ((x+2, 0), (0, y)): d.text(p, f'{i/50:.1f}', fill='red', font=font(20), stroke_width=2, stroke_fill='white')
    im.save(f'{work}/grid_{n}.png'); print(f'{work}/grid_{n}.png')

if __name__ == '__main__':
    plan = json.load(open(sys.argv[1], encoding='utf-8')); work = os.path.dirname(os.path.abspath(sys.argv[1]))
    if '--grid' in sys.argv: grid(work, sys.argv[-1]); sys.exit()
    J = jobs(plan); N = sys.argv[2].split(',') if len(sys.argv) > 2 else list(J)
    N = [n for n in N if n not in J or 'drawn' not in J[n][0]]
    if not N: sys.exit('Every picture in this plan is drawn: use draw/draw.py')
    lost = [e['photo'] for e, *_ in J.values() if 'photo' in e and not os.path.exists(os.path.join(plan['folder'], e['photo']))]
    if lost: sys.exit(f'Photos not in the folder: {lost}')
    if set(N)-set(J): sys.exit(f'Unknown names {sorted(set(N)-set(J))}. Known: {list(J)}')
    with ProcessPoolExecutor(min(3, len(N))) as ex: edges = dict(zip(N, ex.map(crop, [plan]*len(N), [work]*len(N), N)))
    with ProcessPoolExecutor(min(4, len(N))) as ex: new = dict(ex.map(cut, [(plan, work, n, edges[n]) for n in N]))
    f = f'{work}/info.json'; info = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    info = {k: v for k, v in {**info, **new}.items() if k in J}; json.dump(info, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for n in N:
        v = info[n]
        if v['cut_off']: print(f"{n}: model is cut off at the {', '.join(v['cut_off'])} of the photo {J[n][0]['photo']}")
        if v['empty']: print(f'{n}: ALMOST EMPTY - set "crop" or "mode"')
        if v['mode'] == 'ai': print(f'{n}: coloured or dark background, AI mask only')
        elif v['plain'] > .002: print(f"{n}: clear, white or grey area kept ({v['plain']:.1%}) - look at it closely")
    T, C = 420, 5                                           # before/after pairs to look at
    for k in range(0, len(N), 15):
        sh = Image.new('RGB', (T*C, T*2*((len(N[k:k+15])+C-1)//C)), (120, 120, 120)); d = ImageDraw.Draw(sh)
        for i, n in enumerate(N[k:k+15]):
            for j, q in enumerate((f'{work}/crop/{n}.png', f'{work}/cut/{n}.jpg')):
                im = Image.open(q).convert('RGB'); im.thumbnail((T-6, T-6)); sh.paste(im, (i % C*T, i//C*2*T+j*T))
            d.text((i % C*T+6, i//C*2*T+4), n, fill='blue', font=font(30), stroke_width=2, stroke_fill='white')
        sh.save(f'{work}/check{k//15+1}.jpg', quality=88); print(f'{work}/check{k//15+1}.jpg')
