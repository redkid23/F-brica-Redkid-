# Arma el video final del cilindro que se arma solo: vista técnica (alambre) que se barre hacia el render real,
# textos dentro de la zona segura (fuera de abajo ~330 px y derecha ~140 px), música y tarjeta final.
#   /opt/bpyenv/bin/python tools/post_ensamble.py out/blender out/cliente/Sample-3-Assembly.mp4 [--muestra]
import sys, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, SAL = sys.argv[1], sys.argv[2]; MUESTRA = '--muestra' in sys.argv
W, H, FPS, NF = 1080, 1920, 30, 300
ANTON = os.path.join(D, 'Anton.ttf'); SEMI = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
F = lambda p, s: ImageFont.truetype(p, s)
NAR, TINTA, GRIS = (255, 122, 26), (242, 242, 238), (159, 180, 198)
def ease(x): x = min(1, max(0, x)); return 1 - 2 ** (-10 * x) if x < 1 else 1   # expo.out
def io(x): x = min(1, max(0, x)); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2  # power3.inOut

def texto(img, s, xy, fnt, col, a=1., anchor='la', sombra=True):
    if a <= 0: return
    capa = Image.new('RGBA', img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(capa)
    if sombra:
        sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 4, xy[1] + 6), s, font=fnt, fill=(0, 0, 0, int(150 * a)), anchor=anchor)
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    g.text(xy, s, font=fnt, fill=(*col, int(255 * a)), anchor=anchor); img.alpha_composite(capa)
def subir(t, t0, dur=.6): q = ease((t - t0) / dur); return q, (1 - q) * 40    # revelado: opacidad y desplazamiento

def cuadro(i):
    t = i / FPS
    b = Image.open(f'{D}/b_{i + 1:04d}.jpg').convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA')
    # 0–2 s: vista técnica; barrido de arriba hacia abajo entre 1.0 y 2.0 s con línea naranja
    if i < 90 and os.path.exists(f'{D}/w_{i + 1:04d}.jpg'):
        w = Image.open(f'{D}/w_{i + 1:04d}.jpg').convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA')
        y = int(H * io((t - 1.0) / 1.0))
        if y < H:
            b.paste(w.crop((0, y, W, H)), (0, y))
            if 0 < y:
                g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle((0, y - 3, W, y + 3), fill=(*NAR, 255))
                b.alpha_composite(g.filter(ImageFilter.GaussianBlur(10))); b.alpha_composite(g)
            if t < 1.0: texto(b, '3D MODEL', (60, 150), F(SEMI, 30), GRIS, 1 - ease((t - .7) / .3), sombra=False)
    # gancho arriba
    if .4 <= t < 4.2:
        out = 1 - ease((t - 3.8) / .4)
        q, dy = subir(t, .4); texto(b, 'EVERY PART.', (W // 2, 150 + dy), F(ANTON, 118), TINTA, q * out, 'ma')
        q, dy = subir(t, .9); texto(b, 'EVERY SEAL.', (W // 2, 280 + dy), F(ANTON, 118), NAR, q * out, 'ma')
    # nombres de las piezas al llegar (esquina superior izquierda, discreto)
    PZ = [(36, 'BASE & MOUNT'), (60, 'BARREL'), (84, 'PISTON + SEALS'), (108, 'CHROME ROD'), (124, 'TIE RODS'), (164, 'GLAND + ROD SEAL')]
    act = [(f0, n, (PZ[k + 1][0] if k + 1 < len(PZ) else 200)) for k, (f0, n) in enumerate(PZ) if f0 - 3 <= i < (PZ[k + 1][0] - 3 if k + 1 < len(PZ) else 200)]
    if act and t > 4.0:
        f0, nombre, f1 = act[0]; a = ease((i - f0 + 3) / 9) * (1 - ease((i - f1 + 9) / 6))
        texto(b, nombre, (60, 1250), F(BLACK, 40), TINTA, a)
        ImageDraw.Draw(b).rectangle((60, 1310, 60 + int(120 * a), 1316), fill=(*NAR, int(255 * a)))
    # acción hidráulica
    if 6.8 <= t < 8.0:
        q, dy = subir(t, 6.8, .5); out = 1 - ease((t - 7.7) / .3)
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((0, 1120, W, 1420), fill=(8, 10, 13, int(150 * q * out)))
        b.alpha_composite(sh.filter(ImageFilter.GaussianBlur(40)))
        texto(b, 'REBUILT. TESTED.', (W // 2, 1150 + dy), F(ANTON, 104), TINTA, q * out, 'ma')
        texto(b, 'READY TO WORK.', (W // 2, 1270 + dy), F(ANTON, 104), NAR, q * out, 'ma')
    # tarjeta final (deja el cilindro a la vista en el centro)
    if t >= 8.0:
        q = ease((t - 8.0) / .6); sh = Image.new('RGBA', (W, H), (12, 14, 18, int(165 * q))); b.alpha_composite(sh)
        q1, dy = subir(t, 8.0); texto(b, 'HYDRAULIC CYLINDER', (W // 2, 140 + dy), F(ANTON, 92), TINTA, q1, 'ma')
        texto(b, 'REPAIR & REBUILD', (W // 2, 245 + dy), F(ANTON, 92), NAR, q1, 'ma')
        q2, dy = subir(t, 8.4)
        if q2 > 0:
            g = ImageDraw.Draw(b); x0, y0 = W // 2 - 230, 1180 + dy
            g.rounded_rectangle((x0, y0, x0 + 460, y0 + 110), 22, outline=(*TINTA, int(180 * q2)), width=3)
            texto(b, 'YOUR LOGO HERE', (W // 2, y0 + 55), F(BLACK, 40), TINTA, q2, 'mm', False)
        q3, dy = subir(t, 8.8)
        if q3 > 0:
            g = ImageDraw.Draw(b); x0, y0 = W // 2 - 220, 1330 + dy
            g.rounded_rectangle((x0, y0, x0 + 440, y0 + 100), 50, fill=(*NAR, int(255 * q3)))
            texto(b, 'GET A QUOTE', (W // 2, y0 + 50), F(BLACK, 44), (26, 13, 3), q3, 'mm', False)
    if MUESTRA: texto(b, 'SAMPLE', (W - 170, 60), F(SEMI, 26), (200, 200, 200), .55, 'ra', False)
    return b.convert('RGB')

ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', f'{D}/audio.wav', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                       '-af', 'loudnorm=I=-16:TP=-1.5', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', SAL], stdin=subprocess.PIPE)
for i in range(NF):
    ff.stdin.write(np.asarray(cuadro(i)).tobytes())
    if i % 60 == 0: print('cuadro', i, flush=True)
ff.stdin.close(); ff.wait(); print('listo', SAL)
