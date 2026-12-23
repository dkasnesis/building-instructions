"""Pages from plan.json and the cut pictures.
usage: python build.py plan.json            preview (HTML) + overview.png to look at
       python build.py plan.json --pdf      the PDF, from the same pages
Both go into "exports" beside the plan. save.py then asks the user where to save them."""
import base64, html, io, json, os, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageOps
from check_setup import browser

def old_pictures(plan, work):
    """Pictures cut from another photo or with other settings than the plan now says."""
    from cut import jobs
    f = work/'info.json'; info = json.load(open(f, encoding='utf-8')) if f.exists() else {}
    look = lambda e: {k: v for k, v in e.items() if k != 'count'}
    return [n for n, (e, *_) in jobs(plan).items() if n not in info or look(info[n]['entry']) != look(e) or not (work/'cut'/f'{n}.jpg').exists()]
sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
CSS = '''*{box-sizing:border-box;margin:0}body{background:#6b7076;font-family:"Segoe UI",Arial,sans-serif;padding:24px 12px;color:#1b1b1b}
.page{container-type:inline-size;position:relative;width:min(100%,1100px);aspect-ratio:297/210;margin:0 auto 24px;background:#fff;overflow:hidden;box-shadow:0 2px 10px #0005}
img{display:block;object-fit:contain}
.n{position:absolute;left:3cqw;top:2cqw;font-weight:800;font-size:4.4cqw;line-height:1.2}
.parts{position:absolute;left:3cqw;top:9.5cqw;width:24cqw;height:24cqw;border:.35cqw solid var(--line);border-radius:1.4cqw;overflow:hidden;background:#fff;display:grid}
.parts.g2{grid-template-rows:1fr 1fr}.parts.g3,.parts.g4{grid-template:1fr 1fr/1fr 1fr}
.c{position:relative;min-width:0;min-height:0}.c img{width:100%;height:100%}
.g1 .drawn{padding:.6cqw .6cqw 2.2cqw}.g2 img{padding:.6cqw 3.6cqw .6cqw .6cqw}.g3 img,.g4 img{padding:.5cqw .5cqw 2.6cqw}
.x{position:absolute;right:1cqw;bottom:.6cqw;font-weight:800;font-size:3cqw}.g3 .x,.g4 .x{font-size:2.4cqw;right:.6cqw;bottom:.2cqw}
.note{position:absolute;left:3cqw;top:35.2cqw;width:24cqw;font-size:1.75cqw;line-height:1.35;font-weight:600}
.turn{position:absolute;left:20.6cqw;top:1.7cqw;width:6.4cqw;height:6.4cqw}
.build{position:absolute;right:3cqw;top:3cqw;width:67.8cqw;height:64.7cqw}.edge .build{right:0;object-position:right center}
.done{position:absolute;left:10cqw;top:3cqw;width:80cqw;height:61.5cqw}
.logo{position:absolute;z-index:1;left:3cqw;bottom:3cqw;width:20cqw}
.cover{background:var(--c)}.cover h1{position:absolute;left:4cqw;top:0;width:63cqw;height:15.5cqw;display:flex;align-items:center;font-weight:900;line-height:1.1;color:var(--ink)}
.plate{position:absolute;right:4cqw;top:3.6cqw;background:#fff;border-radius:1.4cqw;padding:1.1cqw 1.4cqw}.plate .logo{position:static;width:22cqw}
.row{position:absolute;left:4cqw;right:4cqw;top:15.5cqw;height:51cqw;display:flex;gap:2cqw}.hero{background:#fff;width:53.5cqw;height:100%;border-radius:1.4cqw}
.slots{flex:1;min-width:0;display:flex;flex-direction:column;gap:2cqw}.real{flex:1;min-height:0;width:100%;border-radius:1.4cqw;object-fit:cover}
.credit{position:absolute;right:4cqw;bottom:.9cqw;font-size:1cqw;color:var(--ink)}
@page{size:297mm 210mm;margin:0}@media print{body{padding:0;background:none}.page{width:297mm;height:210mm;aspect-ratio:auto;margin:0;box-shadow:none;break-after:page;break-inside:avoid}.page:last-of-type{break-after:auto}*{print-color-adjust:exact;-webkit-print-color-adjust:exact}}'''
TURN = '''<svg class="turn" viewBox="0 0 100 100" role="img" aria-label="Γύρισέ το από την άλλη πλευρά"><rect x="2" y="2" width="96" height="96" rx="16" fill="var(--c)"/><path d="M20 44 C20 72 80 72 80 44" fill="none" stroke="var(--ink)" stroke-width="7" stroke-linecap="round"/><path d="M68 48 L81 26 L94 48Z" fill="var(--ink)"/></svg>'''
FLIP = TURN.replace('Γύρισέ το από την άλλη πλευρά', 'Γύρισέ το ανάποδα').replace('M20 44 C20 72 80 72 80 44', 'M36 24 C82 22 82 76 40 74').replace('M68 48 L81 26 L94 48Z', 'M36 60 L18 77 L42 86Z')

def uri(b, kind='jpeg'): return f'data:image/{kind};base64,'+base64.b64encode(b).decode()

def pages(plan, work):
    info = json.load(open(work/'info.json', encoding='utf-8')); esc = html.escape; T = esc(plan['title'])
    pic = lambda n, cls, alt: f'<img class="{cls}" src="{uri((work/"cut"/f"{n}.jpg").read_bytes())}" alt="{esc(alt)}">'
    logo = f'<img class="logo" src="{uri((HERE.parent/"assets/logo.png").read_bytes(), "png")}" alt="IT Experts">'
    words = plan['title'].split(); one = 63/(.67*len(plan['title']))    # biggest size that fits beside the logo
    size = min(9, one) if one >= 5.6 or len(words) == 1 else min(5.8, 63/(.67*max(map(len, words))), 126/(.75*len(plan['title'])))
    real = ''
    for k, r in enumerate(plan.get('real') or [], 1):
        im = ImageOps.exif_transpose(Image.open(work/r['file'])).convert('RGB')
        im = ImageOps.fit(im, (1200, 805), Image.LANCZOS, centering=tuple(r.get('centre', (.5, .5)))); b = io.BytesIO(); im.save(b, 'JPEG', quality=88)
        real += f'<img class="real" src="{uri(b.getvalue())}" alt="Πραγματική φωτογραφία {k}">'
    credit = ' · '.join(r['credit'] for r in plan.get('real') or [] if r.get('credit'))
    slots = f'<div class="slots">{real}</div>' if real else ''; wide = '' if real else ' style="width:100%"'
    out = [f'<section class="page cover"><h1 style="font-size:{size:.2f}cqw">{T}</h1><div class="plate">{logo}</div><div class="row">'
           + pic('cover', 'hero', plan['title']).replace('<img', f'<img{wide}') + slots + '</div>'
           + (f'<div class="credit">{esc(credit)}</div>' if credit else '') + '</section>']
    for i, s in enumerate(plan['steps'], 1):
        P = s.get('parts') or []; P = P if isinstance(P, list) else [P]; cells = ''
        for k, p in enumerate(P):
            q = p.get('count') if isinstance(p, dict) else None
            cells += '<div class="c">'+pic(f'p{i}'+('abcd'[k] if len(P) > 1 else ''), 'drawn' if isinstance(p, dict) and 'drawn' in p else '', f'Κομμάτια για το βήμα {i}')+(f'<span class="x">{esc(q)}</span>' if q else '')+'</div>'
        edge = ' edge' if s.get('bleed', 'right' in info[f'c{i}']['cut_off']) else ''
        out.append(f'<section class="page step{edge}">{logo}<div class="n">{i}</div>' + (f'<div class="parts g{len(P)}">{cells}</div>' if P else '')
                   + (FLIP if s.get('flip') else TURN if s.get('turn') else '') + (f'<div class="note">{esc(s["note"])}</div>' if s.get('note') else '') + pic(f'c{i}', 'build', f'Βήμα {i}') + '</section>')
    out.append(f'<section class="page end">{logo}<div class="n">{len(plan["steps"])+1}</div>{pic("final", "done", plan["title"])}</section>')
    return out

def doc(plan, body, extra='', name=''):
    c = plan.get('color', '#f7c51e').lstrip('#'); v = [int(c[i:i+2], 16) for i in (0, 2, 4)]; lum = (.299*v[0]+.587*v[1]+.114*v[2])/255
    line = '#'+''.join(f'{int(x*(.8 if lum > .85 else .96)):02x}' for x in v)
    root = f':root{{--c:#{c};--line:{line};--ink:{"#1b1b1b" if lum > .5 else "#fff"}}}'
    return (f'<!DOCTYPE html><html lang="el"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            f'<title>{html.escape(plan["title"]+name)}</title><style>{root}{CSS}{extra}</style>{"".join(body)}</html>')

def run_browser(src, *args):
    b = browser() or sys.exit('No Edge or Chrome found')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as prof:
        subprocess.run([b, '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--user-data-dir={prof}', *args, Path(src).resolve().as_uri()],
                       timeout=150, capture_output=True)

if __name__ == '__main__':
    A = sys.argv[1:]; plan = json.load(open(A[0], encoding='utf-8')); work = Path(A[0]).resolve().parent
    out = work/'exports'; out.mkdir(exist_ok=True); pdf = out/f'{plan["title"]} - Οδηγίες.pdf'
    old = old_pictures(plan, work)
    drawn = [n for n in old if 'drawn' in __import__('cut').jobs(plan)[n][0]]
    if drawn: sys.exit(f'Drawings missing or old ({", ".join(drawn[:6])}): run draw/draw.py again')
    if old: sys.exit(f'The plan changed. First run: python cut.py "{A[0]}" {",".join(old)}')
    body = pages(plan, work)
    if '--pdf' in A:
        (work/'print.html').write_text(doc(plan, body), encoding='utf-8'); new = work/'new.pdf'; new.unlink(missing_ok=True)
        run_browser(work/'print.html', '--no-pdf-header-footer', f'--print-to-pdf={new}')
        from pypdf import PdfReader
        r = PdfReader(new); mm = {tuple(round(float(x)/72*25.4) for x in p.mediabox[2:]) for p in r.pages}
        few = [i for i, p in enumerate(r.pages, 1) if len(p.images) < 2]
        if len(r.pages) != len(body) or mm != {(297, 210)} or few: sys.exit(f'PDF IS WRONG: {len(r.pages)} pages (expected {len(body)}), sizes {mm}, pages without pictures {few}')
        del r; os.replace(new, pdf)
        print(f'{pdf}\n{len(body)} pages, A4 landscape, {pdf.stat().st_size/1e6:.1f} MB')
    else:
        pdf.unlink(missing_ok=True)                         # an older PDF no longer matches the new pages
        f = out/f'{plan["title"]} - preview.html'; f.write_text(doc(plan, body, name=' - preview'), encoding='utf-8'); print(f)
        for old in work.glob('overview*.png'): old.unlink()
        g = 'body{padding:8px;display:grid;grid-template-columns:repeat(4,470px);gap:8px}.page{width:470px;margin:0}'
        for k in range(0, len(body), 20):
            part = body[k:k+20]; (work/'overview.html').write_text(doc(plan, part, g), encoding='utf-8'); png = work/f'overview{k//20+1}.png'
            run_browser(work/'overview.html', f'--window-size=1920,{(len(part)+3)//4*341+16}', f'--screenshot={png}')
            print(png if png.exists() else 'NO OVERVIEW PICTURE - open the preview in a browser and check it there')
