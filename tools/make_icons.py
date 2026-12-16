"""Draw the app icons (red slanted bar over two white speed stripes): python -I tools/make_icons.py"""
import pathlib
from PIL import Image, ImageDraw
here = pathlib.Path(__file__).resolve().parent.parent / 'web/icons'


def mark(size, scale=1.0, rounded=False):
    n = size * 4
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    g.rounded_rectangle((0, 0, n - 1, n - 1), radius=n * 7 / 32 if rounded else 0, fill=(10, 10, 12, 255))
    k = n / 32 * scale
    off = (n - 32 * k) / 2
    for x, y, w, h, c in ((5, 7, 20, 8, (225, 6, 0)), (5, 17.5, 15, 3.2, (255, 255, 255)), (5, 22.5, 9, 3.2, (255, 255, 255))):
        o = h * .45
        g.polygon([(off + a * k, off + b * k) for a, b in ((x + o, y), (x + w + o, y), (x + w, y + h), (x, y + h))], fill=c)
    return im.resize((size, size), Image.LANCZOS)


mark(192, rounded=True).save(here / 'icon-192.png')
mark(512, rounded=True).save(here / 'icon-512.png')
mark(512, .74).save(here / 'icon-maskable-512.png')
mark(180, .9).convert('RGB').save(here / 'apple-touch-icon.png')
