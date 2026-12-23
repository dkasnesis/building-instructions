"""Real-life photos for the cover, from Wikimedia Commons (free licences only).
usage: python real_photos.py search "bulldozer" WORK_FOLDER     downloads small candidates and makes a numbered sheet
       python real_photos.py use WORK_FOLDER 3 7               downloads those two for the cover"""
import io, json, os, re, sys, time, urllib.parse, urllib.request
from PIL import Image, ImageDraw
from sheet import font
sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')

def get(u):
    for k in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'building-instructions-script/1.0'}), timeout=40).read()
        except Exception as e:
            if k == 2: raise
            time.sleep(3*(k+1))

def search(words, work):
    q = dict(action='query', format='json', generator='search', gsrsearch=f'{words} filetype:bitmap', gsrnamespace=6, gsrlimit=40,
             prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=500)
    r = json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(q)))
    out = []
    for p in sorted(r.get('query', {}).get('pages', {}).values(), key=lambda p: p['index']):
        i = p['imageinfo'][0]; m = i['extmetadata']; g = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', '')).strip()
        lic = g('LicenseShortName'); free = bool(re.match(r'(cc0|public domain|pd)', lic, re.I))
        if i['width'] < 1000 or not (free or re.match(r'cc by(-sa)? [\d.]+', lic, re.I)): continue
        out.append(dict(title=p['title'], licence=lic, no_credit_needed=free, author=g('Artist')[:60], thumb=i['thumburl'],
                        big=re.sub(r'/500px-', '/1280px-', i['thumburl']), page=i['descriptionurl'], size=[i['width'], i['height']]))
    out = sorted(out, key=lambda x: not x['no_credit_needed'])[:12]; W = 420
    sh = Image.new('RGB', (W*4, 330*max(1, (len(out)+3)//4)), 'white'); d = ImageDraw.Draw(sh)
    for k, x in enumerate(out):
        try: im = Image.open(io.BytesIO(get(x['thumb']))).convert('RGB')
        except Exception as e: print(k+1, 'failed', e); continue
        im.thumbnail((W-8, 290)); sh.paste(im, (k % 4*W, k//4*330+34)); time.sleep(.3)
        d.text((k % 4*W+4, k//4*330+4), f"{k+1}  {x['licence'][:24]}", fill='red', font=font(22))
        print(k+1, x['licence'], '|', x['title'], x['size'])
    os.makedirs(work, exist_ok=True); sh.save(f'{work}/real_choices.jpg'); json.dump(out, open(f'{work}/real_choices.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{work}/real_choices.jpg' if out else 'Nothing found - try simpler English words')

def use(work, ns):
    c = json.load(open(f'{work}/real_choices.json', encoding='utf-8')); res = []
    for k, n in enumerate(ns, 1):
        x = c[int(n)-1]; f = f'{work}/real{k}.jpg'; Image.open(io.BytesIO(get(x['big']))).convert('RGB').save(f, quality=92)
        r = {'file': f'real{k}.jpg', 'source': x['page'], 'licence': x['licence']}
        if not x['no_credit_needed']: r['credit'] = f"{x['author']}, {x['licence']}, Wikimedia Commons"
        res.append(r)
    print('Put this in plan.json:\n"real": '+json.dumps(res, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    if sys.argv[1] == 'search': search(sys.argv[2], sys.argv[3])
    else: use(sys.argv[2], sys.argv[3:])
