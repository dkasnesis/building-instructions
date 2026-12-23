"""Opens the computer's own window for choosing the photo folder (or a video file) and prints the choice.
usage: python pick.py folder [START_FOLDER]
       python pick.py video [START_FOLDER]
Waits until the user chooses. Prints CANCELLED when they close the window, NO WINDOW when none can be opened."""
import os, sys
sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
EXT = ('.jpg', '.jpeg', '.png', '.webp', '.heic', '.bmp')           # photos; this file needs nothing installed, so it works on a new computer
VIDEO = ('.mp4', '.mov', '.m4v', '.avi', '.mkv', '.webm', '.wmv', '.3gp')

def choose(kind, start):
    import tkinter as tk
    from tkinter import filedialog
    try: import ctypes; ctypes.windll.shcore.SetProcessDpiAwareness(1)     # sharp text on Windows
    except Exception: pass
    r = tk.Tk(); r.title('IT Experts'); r.geometry(f'1x1+{r.winfo_screenwidth()//4}+{r.winfo_screenheight()//5}')
    r.attributes('-alpha', 0); r.attributes('-topmost', True); r.update(); r.focus_force()    # opens in front of the chat
    q = dict(parent=r, initialdir=start)
    if kind == 'video': p = filedialog.askopenfilename(title='Διάλεξε το βίντεο', filetypes=[('Βίντεο', ' '.join('*'+x for x in VIDEO)), ('Όλα τα αρχεία', '*.*')], **q)
    else: p = filedialog.askdirectory(title='Πού να αποθηκευτούν οι οδηγίες;' if kind == 'save' else 'Διάλεξε τον φάκελο με τις φωτογραφίες', mustexist=True, **q)
    r.destroy(); return p

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in ('folder', 'video'): sys.exit(__doc__)
    start = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 and os.path.isdir(sys.argv[2]) else '.')
    try: p = choose(sys.argv[1], start)
    except Exception as e: sys.exit(f'NO WINDOW ({e}): ask for the path in the chat')
    if not p: print('CANCELLED'); sys.exit()
    print('CHOSEN', p)
    if sys.argv[1] == 'folder':
        n = lambda d: sum(f.lower().endswith(EXT) for f in os.listdir(d))
        print(n(p), 'photos in it')
        for d in sorted(os.scandir(p), key=lambda d: d.name):
            try:
                if d.is_dir() and n(d.path): print(f'  subfolder {d.name}: {n(d.path)} photos')
            except OSError: pass
