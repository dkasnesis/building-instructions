"""Draws a LEGO model step by step from a model file (see references/drawing.md).
usage: python draw.py find WORDS...             part numbers whose name has all the words ("plate 2 x 4"); the first search takes about a minute
       python draw.py show 3001:4 3020:322      draws parts (number:colour) to compare with the video -> parts.png here
       python draw.py sheet MODEL.py [FROM TO]  contact sheet of the steps, new parts outlined red
       python draw.py count MODEL.py            how many of each part, to compare with a parts list
       python draw.py final MODEL.py PLAN.json  all page pictures; fills in steps, final and cover in the plan"""
import collections, importlib.util, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
from dsl import *
import ld
from sheet import font
sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
Z = np.zeros(3)

def model(f):
    s = importlib.util.spec_from_file_location('model_file', f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

def items(st):
    it = [(*x, 0) for x in st['old']]+[(*x, 1) for x in st['new']]; F = None
    if st['k'].get('flip'): F = np.diag([1., -1, -1])
    if st['k'].get('up'): F = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
    return it if F is None else [(n, c, F@r, F@t, q) for n, c, r, t, q in it]

def angle(st): return (-30 if st['k'].get('up') else st['az']), st['el'] or 25

def capped(it, w, h, az, el, cap=8., **k):
    b, s = build(it, w, h, az, el, **k); return build(it, w, h, az, el, scale=cap, **k)[0] if s > cap else b

def paste(jobs, cols, w, h, out):
    """jobs: [(label, bytes maker)] -> one sheet"""
    d = os.path.join(ld.CACHE, 'tmp'); os.makedirs(d, exist_ok=True); fs = {f'{d}/{os.getpid()}_{i}.png': j for i, (_, j) in enumerate(jobs)}; render(fs)
    S = Image.new('RGB', (cols*w, (len(jobs)+cols-1)//cols*h), 'white'); D = ImageDraw.Draw(S)
    for i, f in enumerate(fs):
        im = Image.open(f); S.paste(im, (i % cols*w, i//cols*h), im); D.text((i % cols*w+6, i//cols*h+2), jobs[i][0], fill='black', font=font(24)); im.close(); os.remove(f)
    S.save(out); print(out)

def find_part(words):
    f = os.path.join(ld.CACHE, 'names.json')
    if not os.path.exists(f):
        fs = [(e.name[:-4], e.path) for d in (ld.D[0], ld.D[2]) if os.path.isdir(d) for e in os.scandir(d) if e.name.endswith('.dat')]
        def first(x):
            with open(x[1], encoding='utf8', errors='ignore') as h: return x[0], h.readline()[2:].strip()
        with ThreadPoolExecutor(16) as ex: names = dict(ex.map(first, fs))
        os.makedirs(ld.CACHE, exist_ok=True); json.dump(names, open(f, 'w', encoding='utf-8'))
    N = json.load(open(f, encoding='utf-8')); w = [x.lower() for x in words]
    ok = lambda k, v: k == ' '.join(w) or f' {" ".join(w)} ' in f' {v} ' or all((x in v.split()) if x[0].isdigit() or x == 'x' else (x in v) for x in w)
    hit = [(k, v) for k, v in N.items() if v[:1] not in '~=_' and ok(k.lower(), ' '.join(v.split()).lower())]
    for k, v in sorted(hit, key=lambda x: (f' {" ".join(w)} ' not in f' {" ".join(x[1].split()).lower()} ', len(' '.join(x[1].split()))))[:40]: print(k, '|', ' '.join(v.split()))
    print(len(hit), 'found')

def part_jobs(b):
    """pictures for the parts box: [(file ending, plan entry, maker)]"""
    if b and b[0] == 'asm': it = [(*x, 0) for x in b[1]]; return [({'drawn': 'group'}, lambda: capped(it, 1040, 940, b[2], b[3], 11, lw=3, ss=2))]
    C = list(collections.Counter(b).items()); k = len(C)
    if k > 4: sys.exit(f'A step has {k} different parts; four fit in the box. Split it: {b}')
    w, h = [(1040, 880), (1040, 450), (516, 450), (516, 450)][k-1]; fit = []
    for (n, c), _ in C: q = part(n)['P'].reshape(-1, 3)@view(-40, 28).T; d = np.ptp(q, axis=0); fit.append(min(w*.92/d[0], h*.92/d[1]))
    return [({'drawn': f'{n}:{c}', 'count': f'×{q}'}, lambda n=n, c=c, s=min(f, min(fit)*1.7, 8.4): build([(n, c, I, Z, 0)], w, h, -40, 28, scale=s, lw=3, ss=2)[0]) for ((n, c), q), f in zip(C, fit)]

def pictures(mod):
    """page pictures {name: maker} and the plan's steps"""
    S = [s for s in mod.m.steps if not s['k'].get('final')]; J, P, last = {}, [], {}; whole = [(*x, 0) for x in mod.m.steps[-1]['old']+mod.m.steps[-1]['new']]
    for i, st in enumerate(S, 1):
        az, el = angle(st); J[f'c{i}'] = lambda st=st, az=az, el=el: capped(items(st), 1360, 1298, az, el, hl=4 if st['old'] and st['new'] else 0, lw=1.9, ss=2)
        B = part_jobs(st['box']); e = {'parts': [x for x, _ in B], 'build': {'drawn': f'step {i}'}}
        for k, (_, j) in enumerate(B): J[f'p{i}'+('abcd'[k] if len(B) > 1 else '')] = j
        if st['note']: e['note'] = st['note']
        fl = bool(st['k'].get('flip')); key = lambda x: (x[0], x[1], *np.round(x[3], 1)); o = key(st['old'][0]) if st['old'] else None       # has the model been turned since its last page?
        if o in last:
            f0, a0 = last[o]
            if f0 != fl: e['flip'] = True
            elif abs((st['az']-a0+180) % 360-180) >= 75: e['turn'] = True
        elif fl: e['flip'] = True
        last[key((st['old'] or st['new'])[0])] = fl, st['az']; P.append(e)
    hero = getattr(mod, 'HERO', (-35, 22)); side = getattr(mod, 'SIDES', [(35, 20), (145, 24)])
    J['final'] = lambda: build(whole, 1760, 1350, *hero, pad=.02, lw=2, ss=2)[0]; J['cover'] = lambda: build(whole, 1180, 1120, *hero, lw=1.8, ss=2)[0]
    for k in (0, 1): J[f'side{k+1}'] = lambda k=k: build(whole, 1200, 805, *side[k], lw=1.8, ss=2)[0]
    return J, P

def share(f, work, k, n):
    J, _ = pictures(model(f)); d = f'{work}/drawn'; N = list(J)[k::n]; render({f'{d}/{x}.png': J[x] for x in N}, timeout=280)
    for x in N:
        im = Image.open(f'{d}/{x}.png').convert('RGBA'); w = Image.new('RGBA', im.size, 'white'); w.alpha_composite(im)
        w.convert('RGB').save(f'{work}/{x}.jpg' if x.startswith('side') else f'{work}/cut/{x}.jpg', quality=92)

if __name__ == '__main__':
    A = sys.argv[1:]
    if not A: sys.exit(__doc__)
    if A[0] == 'find': find_part(A[1:])
    elif A[0] == 'show': paste([(a, lambda a=a: build([(a.split(':')[0], int(a.split(':')[1]), I, Z, 0)], 300, 240, -40, 28)[0]) for a in A[1:]], min(6, len(A)-1), 300, 240, os.path.abspath('parts.png'))
    elif A[0] == 'count':
        S = model(A[1]).m.steps; C = collections.Counter((n, c) for n, c, *_ in S[-1]['old']+S[-1]['new'])
        for (n, c), q in sorted(C.items()): print(f'{q} x {n}:{c}')
        print(sum(C.values()), 'pieces,', sum(not s['k'].get('final') for s in S), 'steps')
    elif A[0] == 'sheet':
        S = model(A[1]).m.steps; a, b = (int(A[2]), int(A[3])) if len(A) > 3 else (1, len(S))
        for q in range(a, min(b, len(S))+1, 24):
            paste([(str(i), lambda st=S[i-1]: build(items(st), 420, 320, *angle(st), hl=1.6 if st['old'] and st['new'] else 0, lw=.8)[0]) for i in range(q, min(q+24, b+1, len(S)+1))], 6, 420, 320, os.path.join(os.path.dirname(os.path.abspath(A[1])), f'steps{q}.png'))
    elif A[0] == 'share': share(A[1], A[2], int(A[3]), int(A[4]))
    elif A[0] == 'final':
        f, pf = map(os.path.abspath, A[1:3]); work = os.path.dirname(pf); [os.makedirs(f'{work}/{d}', exist_ok=True) for d in ('drawn', 'cut')]
        J, P = pictures(model(f)); R = [subprocess.Popen([sys.executable, __file__, 'share', f, work, str(k), '3']) for k in range(3)]
        if any(p.wait() for p in R): sys.exit('Drawing failed')
        plan = json.load(open(pf, encoding='utf-8')); plan.update(steps=P, final={'drawn': 'finished'}, cover={'drawn': 'finished'}); plan.setdefault('folder', work)
        if not plan.get('real'): plan['real'] = [{'file': 'side1.jpg'}, {'file': 'side2.jpg'}]
        json.dump(plan, open(pf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        from cut import jobs
        json.dump({n: dict(entry=e, mode='drawn', cut_off=[], plain=0, empty=False) for n, (e, *_) in jobs(plan).items()}, open(f'{work}/info.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'{len(P)} steps drawn and written into {pf}')
