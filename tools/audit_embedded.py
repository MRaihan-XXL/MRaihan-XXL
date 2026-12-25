import base64, glob, io, os, re
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for f in sorted(glob.glob(os.path.join(ROOT, 'assets/legends/*.svg'))):
    s = open(f, encoding='utf-8').read()
    imgs = re.findall(r'href="data:image/(\w+);base64,([^"]+)"', s)
    print('==', os.path.basename(f), 'imgs=', len(imgs), 'len=', len(s))
    for fmt, b64 in imgs:
        raw = base64.b64decode(b64)
        im = Image.open(io.BytesIO(raw))
        mode = im.mode
        alpha = None
        if 'A' in mode:
            a = im.getchannel('A')
            hist = a.histogram()
            total = im.width * im.height
            transparent = hist[0] / total
            alpha = round(transparent, 3)
        print('   ', fmt, im.size, mode, 'transparent_frac=', alpha)
