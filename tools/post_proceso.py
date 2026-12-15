# Monta el video del proceso de reparación (34.5 s, 1080x1920) con las 4 escenas de tools/taller3d, títulos de cada paso,
# subtítulos de la voz, contador de PSI y tarjeta final. Textos fuera de la zona de botones (abajo ~330 px, derecha ~140 px).
#   /opt/bpyenv/bin/python tools/post_proceso.py out/taller3d out/cliente/Sample-4-Repair-Process.mp4 [--muestra] [--desde 0 --hasta 34.5]
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, SAL = sys.argv[1], sys.argv[2]; MUESTRA = '--muestra' in sys.argv
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
W, H, FPS = 1080, 1920, 30
# --paseo: un solo recorrido continuo (tools/taller3d/paseo.py, 960 cuadros, mismas duraciones por estación)
ESC = [('paseo', 960)] if '--paseo' in sys.argv else [('fuga_desarmado', 225), ('inspeccion_brunido', 240), ('cromo_sellos', 225), ('armado_prueba', 270)]
HOLD = 75                                           # 2.5 s más sobre el último cuadro (tarjeta final)
NF = sum(n for _, n in ESC) + HOLD
def opt(k, d): return float(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
F0, F1 = int(opt('--desde', 0) * FPS), min(NF, int(opt('--hasta', NF / FPS) * FPS))
ANTON = os.path.join(RAIZ, 'out', 'blender', 'Anton.ttf'); SEMI = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
_f = {}
def F(p, s): return _f.setdefault((p, s), ImageFont.truetype(p if os.path.exists(p) else SEMI, s))
NAR, TINTA, GRIS, ROJO = (255, 122, 26), (242, 242, 238), (159, 180, 198), (229, 50, 45)
GUION = json.load(open(os.path.join(RAIZ, 'engine3d', 'ordenes', 'proceso-cilindro-en.json')))
TIEMPOS = json.load(open(os.path.join(D, 'tiempos-en.json')))
CLAVE = set(GUION['palabras'])
# --cliente datos.json: tarjeta final con el nombre, teléfono y colores del cliente (el archivo vive en out/, fuera de git)
CLI = json.load(open(sys.argv[sys.argv.index('--cliente') + 1])) if '--cliente' in sys.argv else None
def hexrgb(h): h = h.lstrip('#'); return tuple(int(h[k:k + 2], 16) for k in (0, 2, 4))
def ease(x): x = min(1, max(0, x)); return 1 - 2 ** (-10 * x) if x < 1 else 1
def io(x): x = min(1, max(0, x)); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2

DEMO = '--demo' in sys.argv          # avance: si falta un cuadro final, usa el cuadro de prueba más cercano
def _cercano(nombre, k):
    ruta = os.path.join(D, nombre, f'f_{k:04d}.jpg')
    if os.path.exists(ruta) or not DEMO: return ruta
    cand = [(abs(int(f[2:6]) - k), c, f) for c in (nombre, nombre + '-prueba') if os.path.isdir(os.path.join(D, c)) for f in os.listdir(os.path.join(D, c)) if f.startswith('f_')]
    if cand: _, c, f = min(cand); return os.path.join(D, c, f)
    return ruta
def fuente(i):
    """Cuadro global i → (imagen de escena, zoom extra en la pausa final)."""
    for nombre, n in ESC:
        if i < n: return _cercano(nombre, i + 1), 0
        i -= n
    return _cercano(*ESC[-1]), i / HOLD

def texto(img, s, xy, fnt, col, a=1., anchor='la', sombra=True):
    if a <= 0: return
    if sombra:
        sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 3, xy[1] + 6), s, font=fnt, fill=(0, 0, 0, int(170 * a)), anchor=anchor)
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    c = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(c).text(xy, s, font=fnt, fill=(*col, int(255 * a)), anchor=anchor); img.alpha_composite(c)
def caja(img, xyxy, r, fill=None, borde=None, ancho=2, a=1.):
    c = Image.new('RGBA', img.size, (0, 0, 0, 0)); g = ImageDraw.Draw(c)
    g.rounded_rectangle(xyxy, r, fill=(*fill[:3], int(fill[3] * a)) if fill else None, outline=(*borde[:3], int(borde[3] * a)) if borde else None, width=ancho)
    img.alpha_composite(c)
def check(img, cx, cy, s, col, a=1.):
    c = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(c).line([(cx - s * .38, cy), (cx - s * .1, cy + s * .28), (cx + s * .4, cy - s * .3)], fill=(*col, int(255 * a)), width=int(s * .16), joint='curve'); img.alpha_composite(c)

PASOS = [(3.5, 7.5, '1', 'DISASSEMBLY'), (7.5, 11.5, '2', 'INSPECTION'), (11.5, 15.5, '3', 'HONING'), (15.5, 19.5, '4', 'POLISH & CHROME'),
         (19.5, 23.0, '5', 'NEW SEALS'), (23.0, 27.4, '6', 'REASSEMBLY'), (27.4, 30.8, '7', 'PRESSURE TEST')]
def paso(img, t):
    for a, b, n, nombre in PASOS:
        if a <= t < b:
            q = ease((t - a) / .5) * (1 - ease((t - b + .3) / .3)); dy = (1 - q) * 30
            caja(img, (70, 150 + dy, 160, 240 + dy), 14, fill=(*NAR, 255), a=q)
            texto(img, n, (115, 195 + dy), F(ANTON, 66), (26, 13, 3), q, 'mm', False)
            texto(img, nombre, (190, 195 + dy), F(ANTON, 80), TINTA, q, 'lm')
            barra = int(q * 120); caja(img, (190, 250 + dy, 190 + barra, 256 + dy), 3, fill=(*GRIS, 160), a=q)

def subtitulos(img, t):
    for i, l in enumerate(GUION['voz']):
        d = TIEMPOS[i]
        if l['t'] <= t < l['t'] + d + .25:
            q = ease((t - l['t']) / .25) * (1 - ease((t - l['t'] - d) / .25))
            palabras = l['texto'].split(); f = F(BLACK, 54); lineas, ln = [], []
            for w in palabras:
                if f.getlength(' '.join(ln + [w])) > 820 and ln: lineas.append(ln); ln = [w]
                else: ln.append(w)
            lineas.append(ln)
            for k, ln in enumerate(lineas):
                y = 1380 + k * 70; total = f.getlength(' '.join(ln)); x = (W - 150 + 40) / 2 - total / 2 + 20
                for w in ln:
                    limpio = w.strip('.,?!').lower(); col = NAR if limpio in CLAVE else TINTA
                    texto(img, w, (x, y), f, col, q); x += f.getlength(w + ' ')

def cuadro(i):
    t = i / FPS; ruta, z = fuente(i)
    b = Image.open(ruta).convert('RGB')
    if b.size != (W, H): b = b.resize((W, H), Image.LANCZOS)
    if z > 0:                                           # pausa final: acercamiento lento
        s = 1 + .05 * io(z); w2, h2 = int(W / s), int(H / s); b = b.crop(((W - w2) // 2, (H - h2) // 2 - int(40 * io(z)), (W + w2) // 2, (H + h2) // 2 - int(40 * io(z)))).resize((W, H), Image.LANCZOS)
    b = b.convert('RGBA')
    # gancho
    if t < 3.5:
        out = 1 - ease((t - 3.1) / .4)
        q = ease((t - .25) / .6); texto(b, 'IS YOUR CYLINDER', (W // 2, 160 + (1 - q) * 40), F(ANTON, 100), TINTA, q * out, 'ma')
        q = ease((t - .6) / .6); texto(b, 'LEAKING OIL?', (W // 2, 280 + (1 - q) * 40), F(ANTON, 128), NAR, q * out, 'ma')
    paso(b, t)
    # inspección: el láser encuentra el rayón (cuadro 66 de la escena → 9.7 s)
    if 9.7 <= t < 11.4:
        q = ease((t - 9.7) / .4) * (1 - ease((t - 11.1) / .3)); y = 300
        caja(b, (70, y, 640, y + 86), 16, fill=(16, 19, 23, 235), borde=(*ROJO, 200), a=q)
        texto(b, 'SCRATCH DEPTH', (96, y + 43), F(SEMI, 30), GRIS, q, 'lm', False)
        texto(b, '0.012 in', (614, y + 43), F(MONO, 38), ROJO, q, 'rm', False)
    if 13.8 <= t < 15.4:
        q = ease((t - 13.8) / .4) * (1 - ease((t - 15.1) / .3)); y = 300
        caja(b, (70, y, 560, y + 86), 16, fill=(16, 19, 23, 235), borde=(255, 255, 255, 40), a=q)
        texto(b, 'BORE', (96, y + 43), F(SEMI, 30), GRIS, q, 'lm', False); check(b, 520, y + 43, 44, NAR, q)
        texto(b, 'TRUE & SMOOTH', (180, y + 43), F(BLACK, 32), TINTA, q, 'lm', False)
    # prueba de presión: contador que sigue a la aguja (cuadros 150→196 de la escena de armado = 28.0→29.53 s)
    if 27.6 <= t < 30.8:
        q = ease((t - 27.6) / .4) * (1 - ease((t - 30.5) / .3))
        psi = 3000 * io((t - 28.0) / 1.53) if t < 29.53 else 3000
        texto(b, f'{int(round(psi / 10) * 10):,}', (W // 2 - 40, 330), F(ANTON, 140), TINTA, q, 'ra')
        texto(b, 'PSI', (W // 2 - 20, 384), F(ANTON, 70), NAR, q, 'la')
        if t >= 29.6:
            q2 = ease((t - 29.6) / .4) * (1 - ease((t - 30.5) / .3))
            caja(b, (W // 2 - 190, 520, W // 2 + 170, 610), 45, fill=(*NAR, 255), a=q2)
            check(b, W // 2 - 140, 565, 40, (26, 13, 3), q2); texto(b, 'ZERO LEAKS', (W // 2 + 20, 565), F(BLACK, 42), (26, 13, 3), q2, 'mm', False)
    if t < 30.8: subtitulos(b, t)
    # tarjeta final
    if t >= 30.9 and CLI: tarjeta_cliente(b, t)
    elif t >= 30.9:
        q = ease((t - 30.9) / .7); b.alpha_composite(Image.new('RGBA', (W, H), (12, 14, 18, int(150 * q))))
        q1 = ease((t - 30.9) / .6); dy = (1 - q1) * 40
        texto(b, 'HYDRAULIC CYLINDER', (W // 2 - 20, 150 + dy), F(ANTON, 96), TINTA, q1, 'ma')
        texto(b, 'REPAIR & REBUILD', (W // 2 - 20, 260 + dy), F(ANTON, 96), NAR, q1, 'ma')
        q2 = ease((t - 31.4) / .6); dy = (1 - q2) * 40
        caja(b, (W // 2 - 250, 1150 + dy, W // 2 + 210, 1260 + dy), 22, borde=(*TINTA, 190), ancho=3, a=q2)
        texto(b, 'YOUR LOGO HERE', (W // 2 - 20, 1205 + dy), F(BLACK, 40), TINTA, q2, 'mm', False)
        q3 = ease((t - 31.8) / .6); dy = (1 - q3) * 40
        caja(b, (W // 2 - 240, 1300 + dy, W // 2 + 200, 1400 + dy), 50, fill=(*NAR, 255), a=q3)
        texto(b, 'GET A QUOTE', (W // 2 - 20, 1350 + dy), F(BLACK, 46), (26, 13, 3), q3, 'mm', False)
        texto(b, '(000) 000-0000  ·  yourcompany.com', (W // 2 - 20, 1460 + dy), F(SEMI, 34), GRIS, q3, 'mm', False)
    if MUESTRA: texto(b, 'SAMPLE', (W - 160, 70), F(SEMI, 26), (200, 200, 200), .5, 'ra', False)
    return b.convert('RGB')

def tarjeta_cliente(b, t):
    """Regla 60-30-10 con los colores del cliente: 60 fondo, 30 color de marca (nombre), 10 acento (botón y línea).
    JSON: empresa, colores{fondo, marca, acento}, subtitulo (opcional), contacto [línea principal, línea secundaria]."""
    c = CLI['colores']
    FON = hexrgb(c.get('fondo') or c['fondo_cafe_oscuro']); MEN = hexrgb(c.get('marca') or c['verde_menta']); LIM = hexrgb(c.get('acento') or c['verde_lima'])
    q = ease((t - 30.9) / .7); b.alpha_composite(Image.new('RGBA', (W, H), (*FON, int(205 * q))))
    cx = W // 2 - 20
    q1 = ease((t - 30.9) / .6); dy = (1 - q1) * 40
    texto(b, 'HYDRAULIC CYLINDER', (cx, 150 + dy), F(ANTON, 92), TINTA, q1, 'ma')
    texto(b, 'REPAIR & REBUILD', (cx, 255 + dy), F(ANTON, 92), LIM, q1, 'ma')
    q2 = ease((t - 31.3) / .6); dy = (1 - q2) * 40
    pal = CLI['empresa'].split(); y0 = 1192 - len(pal) * 104
    for k, p_ in enumerate(pal):
        texto(b, p_, (cx, y0 + k * 104 + dy), F(ANTON, 96), MEN, q2, 'mm')
    caja(b, (cx - 150, 1158 + dy, cx + 150, 1162 + dy), 2, fill=(*LIM, 255), a=q2)
    sub = CLI.get('subtitulo', '& FORKLIFT MAINTENANCE')
    if sub: texto(b, sub, (cx, 1205 + dy), F(SEMI, 32), TINTA, q2, 'mm', False)
    q3 = ease((t - 31.8) / .6); dy = (1 - q3) * 40
    oscuro = sum(LIM) > 380
    caja(b, (cx - 220, 1262 + dy, cx + 220, 1362 + dy), 50, fill=(*LIM, 255), a=q3)
    texto(b, 'GET A QUOTE', (cx, 1312 + dy), F(BLACK, 46), (30, 26, 22) if oscuro else TINTA, q3, 'mm', False)
    if 'contacto' in CLI: l1, l2 = (CLI['contacto'] + ['', ''])[:2]
    else: l1 = (CLI['principal']['etiqueta'] + ' ' + CLI['principal']['numero']) if 'principal' in CLI else 'Office ' + CLI['telefonos']['office']; l2 = CLI.get('email', '')
    if l1: texto(b, l1, (cx, 1425 + dy), F(BLACK, 40), TINTA, q3, 'mm', False)
    if l2: texto(b, l2, (cx, 1482 + dy), F(SEMI, 30), MEN, q3, 'mm', False)

if __name__ == '__main__':
    if SAL.endswith('.jpg'):                           # revisión rápida: --desde = segundo del cuadro
        cuadro(F0).save(SAL, quality=90); sys.exit()
    audio = os.path.join(D, 'mezcla-en.wav')
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-ss', str(F0 / FPS), '-i', audio, '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                           '-af', 'loudnorm=I=-16:TP=-1.5', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', SAL], stdin=subprocess.PIPE)
    for i in range(F0, F1):
        ff.stdin.write(np.asarray(cuadro(i)).tobytes())
        if i % 90 == 0: print('cuadro', i, flush=True)
    ff.stdin.close(); ff.wait(); print('listo', SAL)
