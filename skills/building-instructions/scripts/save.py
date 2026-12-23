"""Asks in a window where to save the finished files, and copies them there.
usage: python save.py plan.json [START_FOLDER]             opens the window
       python save.py plan.json --to FOLDER [--replace]    no window: a folder the user already named
Copies the preview and, if it was made, the PDF. Copies nothing when a file with that name is already there (EXISTS), unless --replace."""
import filecmp, json, os, shutil, sys
from pathlib import Path
from pick import choose
sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')

if __name__ == '__main__':
    A = sys.argv[1:]
    if not A: sys.exit(__doc__)
    plan = json.load(open(A[0], encoding='utf-8')); src = Path(A[0]).resolve().parent/'exports'
    F = [f for f in (src/f'{plan["title"]} - Οδηγίες.pdf', src/f'{plan["title"]} - preview.html') if f.exists()]
    if not F: sys.exit(f'Nothing to save in {src}: run build.py first')
    if '--to' in A: to = A[A.index('--to')+1]
    else:
        start = A[1] if len(A) > 1 and os.path.isdir(A[1]) else os.path.expanduser('~')
        try: to = choose('save', os.path.abspath(start))
        except Exception as e: sys.exit(f'NO WINDOW ({e}): ask for the folder in the chat, then use --to')
        if not to: print(f'CANCELLED, nothing copied. The files are in {src}'); sys.exit()
    to = Path(to); print('FOLDER', to)
    there = [f.name for f in F if (to/f.name).exists() and not filecmp.cmp(f, to/f.name, shallow=False)]
    if there and '--replace' not in A: sys.exit(f'EXISTS, nothing copied: {there}. Ask the user, then: --to "{to}" --replace')
    try:
        to.mkdir(parents=True, exist_ok=True)
        for f in F: shutil.copyfile(f, to/f.name); print('SAVED', to/f.name)
    except OSError as e: sys.exit(f'COULD NOT SAVE ({e}). If the PDF is open in another program, ask the user to close it; otherwise another folder')
