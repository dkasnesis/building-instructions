"""Says what this computer still needs. Installs nothing."""
import importlib.util, os, shutil, sys
NEED = {'PIL': 'pillow', 'numpy': 'numpy', 'scipy': 'scipy', 'cv2': 'opencv-python-headless',
        'rembg': 'rembg[cpu]', 'onnxruntime': 'onnxruntime', 'pypdf': 'pypdf'}

def browser():
    """Edge or Chrome, used without a window to make the PDF and the check picture."""
    e = os.environ.get
    paths = [os.path.join(b, p) for b in (e('ProgramFiles(x86)'), e('ProgramFiles'), e('LOCALAPPDATA')) if b
             for p in (r'Microsoft\Edge\Application\msedge.exe', r'Google\Chrome\Application\chrome.exe')]
    paths += ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
              '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']
    for p in paths:
        if os.path.exists(p): return p
    for n in ('google-chrome', 'microsoft-edge', 'chromium', 'chromium-browser'):
        if shutil.which(n): return shutil.which(n)

def model():
    h = os.path.expanduser('~')
    dirs = [os.environ.get('U2NET_HOME'), f'{h}/.rembg/models/u2net', f'{h}/.u2net']
    return next((f'{d}/u2net.onnx' for d in dirs if d and os.path.exists(f'{d}/u2net.onnx')), None)

def lego():
    """BrickLink Studio's folder of LEGO part shapes (LDraw), only needed to draw steps from somebody else's video."""
    p = [os.environ.get('LDRAWDIR'), 'C:/Program Files/Studio 2.0/ldraw', 'C:/Program Files (x86)/Studio 2.0/ldraw', '/Applications/Studio 2.0/ldraw', os.path.expanduser('~/ldraw'), 'C:/LDraw']
    return next((x for x in p if x and os.path.exists(f'{x}/LDConfig.ldr')), None)

if __name__ == '__main__':
    miss = [p for m, p in NEED.items() if importlib.util.find_spec(m) is None]
    print('Python', sys.version.split()[0])
    if miss: print('MISSING packages. Install with:\n  python -m pip install ' + ' '.join(f'"{p}"' for p in miss))
    print('Browser:', browser() or 'MISSING - install Microsoft Edge or Google Chrome')
    print('Background model:', model() or 'NOT HERE YET - rembg downloads it once on first use (about 176 MB)')
    print('LEGO part shapes:', lego() or 'NOT HERE - only needed for online videos made by others. Free: BrickLink Studio')
    print('READY' if not miss and browser() else 'NOT READY')
