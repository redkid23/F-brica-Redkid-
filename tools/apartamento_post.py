# Arma la muestra del apartamento: imagen vertical "modelo 3D → final" y un video corto con barrido de gris a real.
#   /opt/bpyenv/bin/python tools/apartamento_post.py out/apartamento
# Textos fuera de la zona de botones (abajo ~330 px, derecha ~140 px). 60-30-10: azul noche · blanco · naranja.
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = sys.argv[1]; W, H, FPS = 1080, 1920, 30
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ANTON = os.path.join(RAIZ, 'out', 'blender', 'Anton.ttf'); SEMI = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
NAR, TINTA, FON = (255, 122, 26), (242, 242, 238), (12, 18, 32)
gris, real = Image.open(os.path.join(D, 'gris.jpg')).convert('RGB'), Image.open(os.path.join(D, 'real.jpg')).convert('RGB')

def redondo(im, r=28):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *im.size), r, fill=255); o = im.convert('RGBA'); o.putalpha(m); return o
def chip(d, xy, txt, f, fondo=(20, 24, 30, 215)):
    x, y = xy; w = d.textlength(txt, font=f); d.rounded_rectangle((x, y, x + w + 36, y + 50), 25, fill=fondo); d.text((x + 18, y + 25), txt, font=f, fill=TINTA, anchor='lm')
def sombra(base, box, r=28):
    s = Image.new('RGBA', base.size, (0, 0, 0, 0)); ImageDraw.Draw(s).rounded_rectangle(box, r, fill=(0, 0, 0, 150)); base.alpha_composite(s.filter(ImageFilter.GaussianBlur(22)))
def titulo(d):
    fa = ImageFont.truetype(ANTON, 92); fs = ImageFont.truetype(SEMI, 34)
    d.text((W // 2 - 20, 120), 'MIAMI APARTMENT', font=fa, fill=TINTA, anchor='mm')
    d.text((W // 2 - 20, 215), 'FROM 3D MODEL TO FINAL RENDER', font=fa.font_variant(size=52), fill=NAR, anchor='mm')
    d.text((W // 2 - 20, 1560), 'RedKid Media · 3D for real estate', font=fs, fill=(170, 186, 204), anchor='mm')

# imagen vertical estilo comparación
tw = W - 80 - 60; th = round(tw * gris.height / gris.width)
lienzo = Image.new('RGBA', (W, H), FON); d = ImageDraw.Draw(lienzo); titulo(d)
for i, (im, et) in enumerate(((gris, '3D model'), (real, 'Final render'))):
    y = 300 + i * (th + 40); box = (40, y, 40 + tw, y + th); sombra(lienzo, box)
    lienzo.alpha_composite(redondo(im.resize((tw, th), Image.LANCZOS)), (40, y)); chip(d, (64, y + 22), et, ImageFont.truetype(SEMI, 28))
lienzo.convert('RGB').save(os.path.join(D, 'Miami-Apartment-Before-After.jpg'), quality=93)

# video 10 s: gris → barrido → real con acercamiento lento
gw = W - 60; gh = round(gw * gris.height / gris.width)
def cuadro(t):
    z = 1 + .06 * t / 10; cw, ch = int(gris.width / z), int(gris.height / z); ox, oy = (gris.width - cw) // 2, (gris.height - ch) // 2
    a = gris.crop((ox, oy, ox + cw, oy + ch)).resize((gw, gh), Image.LANCZOS); b = real.crop((ox, oy, ox + cw, oy + ch)).resize((gw, gh), Image.LANCZOS)
    p = min(1, max(0, (t - 3.2) / 2.2)); p = p * p * (3 - 2 * p); corte = int(gw * p)
    img = a.copy(); img.paste(b.crop((0, 0, corte, gh)), (0, 0))
    c = Image.new('RGBA', (W, H), FON); dd = ImageDraw.Draw(c); titulo(dd); y = (H - gh) // 2 - 40
    sombra(c, (30, y, 30 + gw, y + gh)); c.alpha_composite(redondo(img), (30, y))
    if 0 < corte < gw: dd.rectangle((30 + corte - 3, y, 30 + corte + 3, y + gh), fill=NAR)
    chip(dd, (54, y + 22), 'Final render' if p > .5 else '3D model', ImageFont.truetype(SEMI, 28))
    return np.asarray(c.convert('RGB'))
sal = os.path.join(D, 'Miami-Apartment-3D.mp4')
ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', sal], stdin=subprocess.PIPE)
for i in range(10 * FPS): ff.stdin.write(cuadro(i / FPS).tobytes())
ff.stdin.close(); ff.wait(); print('listo', sal)
