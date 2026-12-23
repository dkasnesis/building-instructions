"""Contact sheets of a photo folder, in the order the photos were taken.
usage: python sheet.py PHOTO_FOLDER WORK_FOLDER"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
try:
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError: pass
sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
from pick import EXT

def font(n):
    for f in ('arial.ttf', 'Arial.ttf', 'DejaVuSans.ttf'):
        try: return ImageFont.truetype(f, n)
        except OSError: pass
    return ImageFont.load_default()

def taken(p):
    try:
        e = Image.open(p).getexif(); t = e.get_ifd(0x8769).get(36867) or e.get(306)
        return re.sub(r'\D', '', str(t))[:14] if t else ''
    except Exception: return None

if __name__ == '__main__':
    src, work = sys.argv[1:3]; os.makedirs(work, exist_ok=True)
    fs = [f for f in os.listdir(src) if f.lower().endswith(EXT)]
    t = {f: taken(os.path.join(src, f)) for f in fs}
    bad = [f for f in fs if t[f] is None]
    if bad: print('CANNOT OPEN (HEIC needs: python -m pip install pillow-heif):', bad)
    natural = lambda f: [int(x) if x.isdigit() else x.lower() for x in re.split(r'(\d+)', f)]
    fs = sorted((f for f in fs if t[f] is not None), key=lambda f: (not t[f], t[f], natural(f)))
    W, ft = 560, font(26)
    for k in range(0, len(fs), 9):
        sh = Image.new('RGB', (W*3, W*3), 'white'); d = ImageDraw.Draw(sh)
        for i, f in enumerate(fs[k:k+9]):
            im = ImageOps.exif_transpose(Image.open(os.path.join(src, f))).convert('RGB'); im.thumbnail((W-8, W-40))
            x, y = i % 3*W, i//3*W; sh.paste(im, (x+4, y+36))
            d.text((x+6, y+2), f'{k+i+1}. {f}' + ('' if t[f] else ' (no time)'), fill='red', font=ft)
        sh.save(f'{work}/sheet{k//9+1}.jpg', quality=88); print(f'{work}/sheet{k//9+1}.jpg')
    print(json.dumps(fs, ensure_ascii=False))
