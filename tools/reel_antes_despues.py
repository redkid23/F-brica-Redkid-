# Plantilla de reel "ANTES / DESPUÉS" para clientes de taller (1080x1920, 30 fps).
# Sirve con clips del celular (verticales u horizontales): los recorta a vertical, pone textos, transiciones,
# música original y una tarjeta final con el logo y los datos del cliente.
#
#   python3 tools/reel_antes_despues.py --antes a.mp4 --despues d.mp4 \
#       --proceso desarme.mp4:DESARMADO pulido.mp4:PULIDO sellos.mp4:"SELLOS NUEVOS" \
#       --nombre "Hidráulica Ejemplo" --tel "(000) 000-0000" --web "ejemplo.com" [--logo logo.png] [--muestra] \
#       --salida reel.mp4
#
# Colores 60-30-10: grafito/blanco (60) · azul acero (30) · naranja de seguridad (10). Rojo solo para "ANTES".
import argparse, os, subprocess, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
NAR, AZUL, ROJO, TINTA, OSCURO = (255, 122, 26), (75, 106, 132), (229, 50, 45), (242, 242, 238), (14, 17, 20)
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
FM = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
f = lambda p, s: ImageFont.truetype(p, s)

ap = argparse.ArgumentParser()
ap.add_argument('--antes', required=True); ap.add_argument('--despues', required=True)
ap.add_argument('--proceso', nargs='*', default=[], help='clip.mp4:TEXTO')
ap.add_argument('--nombre', default='NOMBRE DE LA EMPRESA'); ap.add_argument('--tel', default='(000) 000-0000'); ap.add_argument('--web', default='')
ap.add_argument('--servicio', default='REPARACIÓN DE CILINDROS HIDRÁULICOS')
ap.add_argument('--gancho', default='ASÍ LLEGÓ...'); ap.add_argument('--final', default='...Y ASÍ SALIÓ')
ap.add_argument('--logo'); ap.add_argument('--muestra', action='store_true', help='marca de agua MUESTRA')
ap.add_argument('--salida', required=True)
ap.add_argument('--lang', default='es', choices=['es', 'en'], help='idioma de los textos')
A = ap.parse_args()
EN = A.lang == 'en'; tr = lambda es, en: en if EN else es
if EN:   # valores por defecto en inglés si no se pasaron
    if A.nombre == 'NOMBRE DE LA EMPRESA': A.nombre = 'COMPANY NAME'
    if A.servicio == 'REPARACIÓN DE CILINDROS HIDRÁULICOS': A.servicio = 'HYDRAULIC CYLINDER REPAIR'
    if A.gancho == 'ASÍ LLEGÓ...': A.gancho = 'CAME IN LIKE THIS...'
    if A.final == '...Y ASÍ SALIÓ': A.final = '...WENT OUT LIKE THIS'
tmp = tempfile.mkdtemp()

def ffprobe_dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode().strip())
def shadow_text(d, xy, s, font, fill, anchor='mm', sw=10):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(8, 10, 12, 235))
def fit(d, txt, size=110, width=900):   # baja el tamaño hasta que la frase quepa en el ancho seguro
    while size > 40 and d.textlength(txt, font=f(FB, size)) > width: size -= 4
    return f(FB, size)
def pill(d, box, col, r=40): d.rounded_rectangle(box, r, fill=col)
def check(d, cx, cy, s, col):   # ícono dibujado (no glifo ✓)
    d.line([(cx - s * .38, cy), (cx - s * .1, cy + s * .28), (cx + s * .4, cy - s * .3)], fill=col, width=int(s * .16), joint='curve')
def base():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(0, 420):   # degradado arriba para que el texto se lea sobre cualquier video
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * (1 - y / 420))))
    if A.muestra: d.text((W - 40, 60), tr('MUESTRA', 'SAMPLE'), font=f(FM, 28), fill=(255, 255, 255, 120), anchor='ra')
    return im, d
def tag(d, txt, col, y=150):
    fnt = f(FB, 56); w = d.textlength(txt, font=fnt) + 80; pill(d, (60, y, 60 + w, y + 96), col, 48); d.text((60 + w / 2, y + 48), txt, font=fnt, fill=(255, 255, 255) if col != NAR else (26, 13, 3), anchor='mm')

segs = []   # (clip, dur, overlay_png)
def overlay_antes():
    im, d = base(); tag(d, tr('ANTES', 'BEFORE'), ROJO); shadow_text(d, (W / 2, 1250), A.gancho, fit(d, A.gancho), TINTA); return im
def overlay_paso(i, n, txt):
    im, d = base(); pill(d, (60, 150, 200, 290), NAR, 22); d.text((130, 220), str(i), font=f(FB, 92), fill=(26, 13, 3), anchor='mm')
    shadow_text(d, (230, 220), txt.upper(), f(FB, 76), TINTA, anchor='lm'); d.text((232, 290), tr(f'PASO {i} / {n}', f'STEP {i} / {n}'), font=f(FM, 30), fill=(170, 190, 206), anchor='lm'); return im
def overlay_despues():
    im, d = base(); tag(d, tr('DESPUÉS', 'AFTER'), NAR); shadow_text(d, (W / 2, 1250), A.final, fit(d, A.final), TINTA)
    fnt = f(FB, 60); tw = d.textlength(tr('CERO FUGAS', 'ZERO LEAKS'), font=fnt); w = tw + 150; x0 = (W - w) / 2; pill(d, (x0, 1340, x0 + w, 1445), NAR, 52)
    check(d, x0 + 62, 1392, 44, (26, 13, 3)); d.text((x0 + 105 + tw / 2, 1394), tr('CERO FUGAS', 'ZERO LEAKS'), font=fnt, fill=(26, 13, 3), anchor='mm'); return im
def tarjeta_final():
    im = Image.new('RGB', (W, H), (16, 19, 23)); d = ImageDraw.Draw(im)
    for y in range(H): d.line([(0, y), (W, y)], fill=(int(16 + 12 * y / H), int(19 + 16 * y / H), int(23 + 22 * y / H)))
    d.rectangle((0, 0, W, 14), fill=NAR)
    if A.logo and os.path.exists(A.logo):
        lg = Image.open(A.logo).convert('RGBA'); lg.thumbnail((640, 420)); im.paste(lg, ((W - lg.width) // 2, 560 - lg.height // 2), lg)
    else:
        d.rounded_rectangle((250, 400, 830, 720), 26, outline=(255, 255, 255), width=4); d.text((W / 2, 545), tr('TU LOGO AQUÍ', 'YOUR LOGO HERE'), font=f(FB, 58), fill=TINTA, anchor='mm')
    d.text((W / 2, 860), A.nombre.upper(), font=f(FB, 64), fill=TINTA, anchor='mm')
    words, lines, cur = A.servicio.upper().split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if d.textlength(t, font=f(FB, 50)) > 900 and cur: lines.append(cur); cur = w_
        else: cur = t
    lines.append(cur)
    for i, l in enumerate(lines): d.text((W / 2, 960 + i * 64), l, font=f(FB, 50), fill=(150, 178, 200), anchor='mm')
    pill(d, (240, 1230, 840, 1350), NAR, 60); d.text((W / 2, 1290), tr('COTIZA HOY', 'GET A QUOTE'), font=f(FB, 70), fill=(26, 13, 3), anchor='mm')
    d.text((W / 2, 1460), A.tel, font=f(FB, 64), fill=TINTA, anchor='mm')
    if A.web: d.text((W / 2, 1540), A.web, font=f(FM, 40), fill=(170, 190, 206), anchor='mm')
    if A.muestra: d.text((W - 40, 60), tr('MUESTRA', 'SAMPLE'), font=f(FM, 28), fill=(255, 255, 255, 120), anchor='ra')
    return im

pasos = [p.split(':', 1) if ':' in p else [p, tr('PROCESO', 'PROCESS')] for p in A.proceso]
segs.append((A.antes, min(3.5, ffprobe_dur(A.antes)), overlay_antes()))
for i, (c, t) in enumerate(pasos): segs.append((c, min(2.2, ffprobe_dur(c)), overlay_paso(i + 1, len(pasos), t)))
segs.append((A.despues, min(4.2, ffprobe_dur(A.despues)), overlay_despues()))
card = os.path.join(tmp, 'card.png'); tarjeta_final().save(card)

# 1) cada segmento: recorte vertical + textos
parts = []
for i, (clip, dur, ov) in enumerate(segs):
    png = os.path.join(tmp, f'ov{i}.png'); ov.save(png); o = os.path.join(tmp, f's{i}.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', clip, '-loop', '1', '-i', png, '-t', f'{dur}', '-filter_complex',
        f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},eq=saturation=1.08:contrast=1.05[v];[v][1:v]overlay=0:0:shortest=1,format=yuv420p',
        '-an', '-c:v', 'libx264', '-crf', '18', o], check=True); parts.append((o, dur))
o = os.path.join(tmp, 'card.mp4'); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-i', card, '-t', '3.2', '-vf', f'fps={FPS},format=yuv420p', '-c:v', 'libx264', '-crf', '18', o], check=True); parts.append((o, 3.2))
# 2) transiciones
X = .3; inputs = sum([['-i', p] for p, _ in parts], []); fc = []; last = '[0:v]'; t = parts[0][1]; cuts = []
for i in range(1, len(parts)):
    tr = 'wiperight' if i == len(parts) - 2 else ('fadeblack' if i == len(parts) - 1 else 'slideleft')
    off = t - X; fc.append(f'{last}[{i}:v]xfade=transition={tr}:duration={X}:offset={off:.3f}[x{i}]'); last = f'[x{i}]'; cuts.append(off + X / 2); t = off + parts[i][1]
total = t; vid = os.path.join(tmp, 'video.mp4')
subprocess.run(['ffmpeg', '-y', '-v', 'error', *inputs, '-filter_complex', ';'.join(fc), '-map', last, '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', vid], check=True)
# 3) música original + efectos en los cortes
SR = 44100; N = int(total * SR); rng = np.random.default_rng(5); mus = np.zeros(N)
def env(n, a=.003, r=.2): tt = np.arange(n) / SR; return np.minimum(1, tt / a) * np.exp(-tt / r)
def put(t, s, g):
    i = int(t * SR); j = min(N, i + len(s))
    if 0 <= i < N: mus[i:j] += s[:j - i] * g
def tone(fr, d, r=.2): tt = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * fr * tt) + .4 * np.sin(4 * np.pi * fr * tt)) * env(len(tt), .005, r)
beat = 60 / 100; kick = np.sin(2 * np.pi * np.cumsum(np.linspace(140, 42, int(.3 * SR))) / SR) * env(int(.3 * SR), .002, .1)
hat = np.diff(rng.standard_normal(int(.04 * SR) + 1)) * env(int(.04 * SR), .001, .01)
roots = [82.4, 82.4, 98, 73.4]
for b in range(int(total / (beat * 4)) + 1):
    t0 = b * beat * 4
    for q in range(4): put(t0 + q * beat, kick, .6); put(t0 + q * beat + beat / 2, hat, .25)
    for q in range(8): put(t0 + q * beat / 2, tone(roots[b % 4], beat * .45, .1), .25)
for c in cuts: put(c - .15, np.diff(rng.standard_normal(int(.3 * SR) + 1)) * np.sin(np.linspace(0, np.pi, int(.3 * SR))) ** 2, .12)
put(cuts[-2] + .3, tone(1320, .6, .3) + tone(1980, .6, .25), .2)   # "ding" al revelar el después
mus *= np.minimum(1, (N - np.arange(N)) / (SR * 1.2)); mus = np.tanh(mus * 1.1) * .8
wav = os.path.join(tmp, 'm.wav')
with wave.open(wav, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([mus, mus], 1) * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', vid, '-i', wav, '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', A.salida], check=True)
print(f'reel listo: {A.salida} ({total:.1f} s)')
