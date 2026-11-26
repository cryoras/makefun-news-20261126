"""Offline fallback for hosts whose socket restrictions prevent Chromium startup.

Read the editorial content and original vector icons from poster.html, then
paint the fixed newspaper layout with the locally installed librsvg/Cairo.
"""
import ctypes as C
import html
from pathlib import Path
import re
import subprocess
from PIL import Image, ImageFont

ROOT = Path(__file__).resolve().parent.parent
source = (ROOT / 'build/poster.html').read_text()
PAPER, INK, RED = '#f7f3ea', '#141414', '#b3202c'
parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024"><rect width="1024" height="1024" fill="{PAPER}"/>']

def content(pattern):
    return html.unescape(re.search(pattern, source, re.S).group(1))

def text(x, y, value, size, family='Arial, Helvetica, sans-serif', bold=False, color=INK, anchor='start', spacing=0):
    parts.append(f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}" text-anchor="{anchor}" letter-spacing="{spacing}">{html.escape(value)}</text>')

def line(x1, y1, x2, y2, opacity=1):
    parts.append(f'<path d="M{x1} {y1}H{x2}" stroke="{INK}" stroke-opacity="{opacity}"/>' if y1 == y2 else f'<path d="M{x1} {y1}V{y2}" stroke="{INK}" stroke-opacity="{opacity}"/>')

def font(family, size, bold=False):
    path = subprocess.check_output(['fc-match', '-f', '%{file}', family + (':style=Bold' if bold else '')], stderr=subprocess.DEVNULL, text=True)
    return ImageFont.truetype(path, size)

def check_lines(lines, size, family, bold=False, spacing=0):
    face = font(family, size, bold)
    assert len(lines) <= 2
    for value in lines:
        width = face.getlength(value) + max(0, len(value) - 1) * spacing
        if width > 452:
            raise ValueError(f'Text width {width:.1f}px exceeds 452px: {value}')

text(40, 35, 'THE DAILY PICTURE', 10, bold=True, spacing=1.8)
text(984, 35, '6 STORIES · 1 WORLD', 10, bold=True, anchor='end', spacing=1.8)
text(512, 88, content(r'<h1>(.*?)</h1>'), 44, 'Georgia, serif', True, anchor='middle', spacing=-1.6)
text(512, 149, content(r'<p class="date">(.*?)</p>'), 48, bold=True, color=RED, anchor='middle', spacing=-1.5)
text(512, 176, content(r'<p class="subline">(.*?)</p>'), 12, bold=True, anchor='middle', spacing=1.6)
line(40, 196, 984, 196)
line(40, 199, 984, 199)
line(512, 219, 512, 938, .25)

deck_size = int(re.search(r'\.deck\s*\{[^}]*font-size:\s*(\d+)px', source).group(1))
for index, article in enumerate(re.findall(r'<article class="story">(.*?)</article>', source, re.S)):
    x = 40 + (index % 2) * 492
    y = 200 + (index // 2) * (757 / 3)
    kicker = html.unescape(re.search(r'<span class="kicker">(.*?)</span>', article).group(1))
    headline = [html.unescape(v) for v in re.search(r'<h2>(.*?)</h2>', article).group(1).split('<br>')]
    deck = [html.unescape(v) for v in re.search(r'<p class="deck">(.*?)</p>', article).group(1).split('<br>')]
    check_lines(headline, 30, 'Georgia', True, -.65)
    check_lines(deck, deck_size, 'Arial', spacing=-.22)
    chip_width = font('Arial', 11, True).getlength(kicker) + (len(kicker) - 1) * 1.3 + 16
    parts.append(f'<rect x="{x}" y="{y+24}" width="{chip_width}" height="23" fill="{RED}"/>')
    text(x+8, y+40, kicker, 11, bold=True, color=PAPER, spacing=1.3)
    icon = re.search(r'<svg .*?</svg>', article, re.S).group(0)
    icon = icon.replace('class="symbol"', f'x="{x+398}" y="{y+15}" width="54" height="42" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"')
    icon = icon.replace('class="accent"', f'stroke="{RED}"').replace('class="solid"', f'fill="{RED}" stroke="none"')
    parts.append(icon)
    for i, value in enumerate(headline):
        text(x, y+91+i*33.6, value, 30, 'Georgia, serif', True, spacing=-.65)
    for i, value in enumerate(deck):
        text(x, y+159+i*deck_size*1.29, value, deck_size, spacing=-.22)
    if index < 4:
        line(x, y+757/3, x+452, y+757/3, .4)
    print(f'{kicker}: {len(headline)} headline lines, {len(deck)} deck lines; width check passed.')

parts.append(f'<rect x="40" y="957" width="944" height="45" fill="{INK}"/>')
footer_size = int(re.search(r'footer\s*\{[^}]*font-size:\s*(\d+)px', source).group(1))
text(512, 984, content(r'<footer>(.*?)</footer>'), footer_size, color=PAPER, anchor='middle', spacing=.15)
parts.append('</svg>')
vector = ''.join(parts).encode()
(ROOT / 'build/poster.svg').write_bytes(vector)

rsvg, cairo, gobject = C.CDLL('librsvg-2.so.2'), C.CDLL('libcairo.so.2'), C.CDLL('libgobject-2.0.so.0')
rsvg.rsvg_handle_new_from_data.argtypes = [C.c_char_p, C.c_size_t, C.c_void_p]
rsvg.rsvg_handle_new_from_data.restype = C.c_void_p
rsvg.rsvg_handle_render_cairo.argtypes = [C.c_void_p, C.c_void_p]
rsvg.rsvg_handle_render_cairo.restype = C.c_int
cairo.cairo_image_surface_create.argtypes = [C.c_int, C.c_int, C.c_int]
cairo.cairo_image_surface_create.restype = C.c_void_p
cairo.cairo_create.argtypes = [C.c_void_p]
cairo.cairo_create.restype = C.c_void_p
cairo.cairo_surface_write_to_png.argtypes = [C.c_void_p, C.c_char_p]
cairo.cairo_surface_write_to_png.restype = C.c_int
cairo.cairo_destroy.argtypes = [C.c_void_p]
cairo.cairo_surface_destroy.argtypes = [C.c_void_p]
gobject.g_object_unref.argtypes = [C.c_void_p]
handle = rsvg.rsvg_handle_new_from_data(vector, len(vector), None)
if not handle:
    raise RuntimeError('Cannot parse generated SVG')
surface = cairo.cairo_image_surface_create(0, 1024, 1024)
context = cairo.cairo_create(surface)
if not rsvg.rsvg_handle_render_cairo(handle, context):
    raise RuntimeError('Cannot render generated SVG')
if cairo.cairo_surface_write_to_png(surface, str(ROOT / 'entry.png').encode()):
    raise RuntimeError('Cannot save PNG')
cairo.cairo_destroy(context)
cairo.cairo_surface_destroy(surface)
gobject.g_object_unref(handle)
with Image.open(ROOT / 'entry.png') as image:
    image.convert('RGB').save(ROOT / 'entry.png', optimize=True)
print('Rendered entry.png (1024 × 1024) using offline SVG fallback.')
