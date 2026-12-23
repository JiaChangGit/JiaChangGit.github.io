"""Drawing helpers for narrow pictures that stay readable on a phone."""
from html import escape


def text(x, y, value, size=14, anchor='middle', weight=400):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}">'
            f'{escape(value)}</text>')


def rect(x, y, width, height, role='object', heavy=False):
    changed = ' v-changed' if heavy else ''
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="6" class="v-{role}{changed}"/>'


def line(points, dashed=False, tip=True):
    (px, py), (x, y) = points[-2:]
    if x != px:
        side = 7 if x < px else -7
        head = f'M{x+side},{y-5} L{x},{y} L{x+side},{y+5}'
    else:
        side = 7 if y < py else -7
        head = f'M{x-5},{y+side} L{x},{y} L{x+5},{y+side}'
    dash = ' stroke-dasharray="5 4"' if dashed else ''
    return (f'<path d="M' + ' L'.join(f'{a},{b}' for a, b in points) + f'" class="v-line"{dash}/>'
            + (f'<path d="{head}" class="v-line"/>' if tip else ''))


def figure(title, caption, elements, height):
    return ('<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 ' + str(height)
            + '" role="img"><title>' + escape(title) + '</title><desc>'
            + escape(caption) + '</desc>' + ''.join(elements) + '</svg></div><figcaption>' + escape(caption)
            + '</figcaption></figure>')
