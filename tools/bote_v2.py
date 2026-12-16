# Anuncio corto de 3 tomas con "acercamientos con enfoque" (estilo reel de referencia) → 1080x1920.
#   python3 tools/bote_v2.py plan.json salida.mp4
# plan.json: {"ambiente": "pista.mp3", "contacto": "...", "fin": {"l1","l2","sub"},
#   "tomas": [{"clip": "a.mp4", "dur": 3.4, "rapido": 0.35, "punch": [2.9, 0.23, 0.45], "enfoque": false,
#              "clics": [4.2, 4.9], "t1": "BOAT REPAIR", "t2": "FORT LAUDERDALE"}, ...]}
#  textos: [[inicio, fin, grande, chico], ...] en segundos globales · desde: segundo del clip donde empieza la toma
#  selecciones: [[ini, fin, x, y, ancho, alto, "ETIQUETA"], ...] (0-1) efecto de fijar objetivo
#  zooms: [[ini, fin, x, y, factor], ...] entra rápido, se queda y sale suave (sin cortar)
#  rampa: [[seg, velocidad], ...] dentro de la toma · destellos: [seg global, ...]
#  rapido: fracción inicial del clip que se pasa a 1.4x · punch: [segundo dentro de la toma, x, y] (0-1) del objetivo
#  gancho: {"en": seg, "dur": 0.9, "x": .5, "y": .5, "sonido": "rebobinar.mp3"} abre con el mejor momento y "rebobina" al inicio
#  sfx: [{"archivo": "x.mp3", "ini": seg, "fin": seg, "vol": .3, "desde": 0}, ...] sonidos reales (tiempos del cuerpo, sin el gancho)
# Textos fuera de la zona de botones (abajo ~330 px, derecha ~140 px). 60-30-10: azul marino · arena · turquesa.
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
PLAN, SAL = json.load(open(sys.argv[1])), sys.argv[2]
W, H, FPS, FIN = 1080, 1920, 24, 3.4
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ANTON = os.path.join(RAIZ, 'out', 'blender', 'Anton.ttf'); SEMI = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
TURQ, ARENA, MARINO, GRIS = (38, 198, 206), (244, 238, 226), (8, 22, 40), (196, 210, 224)
fA, fB, fS, fC = ImageFont.truetype(ANTON, 108), ImageFont.truetype(ANTON, 60), ImageFont.truetype(SEMI, 38), ImageFont.truetype(SEMI, 26)
CX = 500

def ease(x): x = min(1, max(0, x)); return 1 - 2 ** (-10 * x) if x < 1 else 1
def suave(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def cuadros(ruta):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', ruta, '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, H, W, 3)
def zoom(im, z, cx, cy):
    if z <= 1.001: return im
    w, h = W / z, H / z; x0 = min(max(cx * W - w / 2, 0), W - w); y0 = min(max(cy * H - h / 2, 0), H - h)
    return im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))
def texto(c, s, y, f, col, a):
    if a <= 0 or not s: return
    halo = Image.new('RGBA', c.size, (0, 0, 0, 0))           # halo oscuro difuminado: se lee aunque el fondo brille
    ImageDraw.Draw(halo).text((CX, y + 4), s, font=f, fill=(0, 0, 0, int(PLAN.get('halo', 170) * a)), anchor='mm', stroke_width=8)
    c.alpha_composite(halo.filter(ImageFilter.GaussianBlur(14)))
    capa = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.text((CX + 3, y + 4), s, font=f, fill=(0, 0, 0, int(150 * a)), anchor='mm'); d.text((CX, y), s, font=f, fill=(*col, int(255 * a)), anchor='mm')
    c.alpha_composite(capa)
def chip(c, a):
    if a <= 0: return
    capa = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    w = d.textlength('SAMPLE', font=fC) + 44; d.rounded_rectangle((60, 92, 60 + w, 146), 27, fill=(*MARINO, int(200 * a)))
    d.text((60 + w / 2, 119), 'SAMPLE', font=fC, fill=(*ARENA, int(255 * a)), anchor='mm'); c.alpha_composite(capa)
_g = np.zeros((H, W), np.uint8); _g[:640] = np.linspace(150, 0, 640)[:, None].astype(np.uint8)
SOMBRA = Image.new('RGBA', (W, H), (0, 0, 0, 0)); SOMBRA.putalpha(Image.fromarray(_g))
_x = np.linspace(0, 1, W)[None, :]; _y = np.linspace(0, 1, H)[:, None]
def seleccion(c, k, x, y, w, h, etiqueta):              # "brillo": resplandor suave + destello que barre el objeto + estrellita + etiqueta
    if k <= 0 or k >= 1: return
    a = ease(k / .25) * (1 - ease((k - .8) / .2)); cx, cy = x * W, y * H; rx, ry = w * W / 2, h * H / 2
    arr = np.asarray(c.convert('RGB')).astype(np.float32) / 255
    X, Y = np.meshgrid(np.arange(W), np.arange(H)); dx, dy = (X - cx) / rx, (Y - cy) / ry; r2 = dx * dx + dy * dy
    halo = np.exp(-r2 * 1.6) * .28 * a                                  # resplandor cálido alrededor del objeto
    pos = -1.4 + 2.8 * suave((k - .1) / .55)                            # banda de luz diagonal que cruza el objeto
    banda = np.exp(-((dx * .8 + dy * .6 - pos) ** 2) / .025) * np.exp(-r2 * .7) * .55 * (1 - ease((k - .7) / .2))
    m = (halo + banda)[..., None] * np.array([1.0, .93, .80])[None, None, :]
    out = 1 - (1 - arr) * (1 - np.clip(m, 0, 1))                       # modo pantalla
    c.paste(Image.fromarray((out * 255).astype(np.uint8)).convert('RGBA'))
    capa = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    est = ease((k - .3) / .12) * (1 - ease((k - .5) / .25))            # estrellita de 4 puntas donde pasa la luz
    if est > 0:
        sx, sy, L = cx + rx * .35, cy - ry * .35, 70 * est
        g = L * .09; col = (255, 250, 235, int(240 * est))
        d.polygon([(sx - L, sy), (sx, sy - g), (sx + L, sy), (sx, sy + g)], fill=col); d.polygon([(sx, sy - L), (sx + g, sy), (sx, sy + L), (sx - g, sy)], fill=col)
        d.ellipse((sx - 9 * est, sy - 9 * est, sx + 9 * est, sy + 9 * est), fill=(255, 255, 255, int(255 * est)))
    if k > .25:                                                         # etiqueta: texto arena con línea turquesa (sin recuadro)
        b = a * ease((k - .25) / .15); fE = ImageFont.truetype(ANTON, 58); tw = d.textlength(etiqueta, font=fE)
        ex = max(60, min(cx - tw / 2, 940 - tw)); ey = max(470, cy - ry - 90)
        for ox, oy in ((3, 4), (0, 3), (4, 0), (2, 6)): d.text((ex + ox, ey + oy), etiqueta, font=fE, fill=(0, 0, 0, int(120 * b)))
        d.text((ex, ey), etiqueta, font=fE, fill=(*ARENA, int(255 * b)))
        d.rounded_rectangle((ex, ey + 74, ex + tw * ease((k - .3) / .2), ey + 80), 3, fill=(*TURQ, int(255 * b)))
    c.alpha_composite(capa)
def luz(c, k):                                            # destello cálido que cruza de izquierda a derecha
    if not 0 < k < 1: return
    m = np.exp(-((_x - (-0.3 + 1.6 * k)) ** 2) / 0.05 - ((_y - 0.35) ** 2) / 0.4) * 0.22 * np.sin(np.pi * k)
    a = np.asarray(c.convert('RGB')).astype(np.float32) / 255; leak = np.array([1.0, 0.62, 0.25])[None, None, :]
    out = 1 - (1 - a) * (1 - m[..., None] * leak)          # modo "pantalla"
    c.paste(Image.fromarray((out * 255).astype(np.uint8)).convert('RGBA'))

# ---- toma por toma: índice de origen con rampa de velocidad ----
TOMAS = PLAN['tomas']; inicio, t0 = [], 0.0
for tm in TOMAS: inicio.append(t0); t0 += tm['dur']
CUERPO = t0; TOT = CUERPO + FIN
GCH = PLAN.get('gancho'); GD, GR = (GCH['dur'], .4) if GCH else (0, 0); G = GD + GR
NT = int(round((TOT + G) * FPS))
FR = [cuadros(tm['clip']) for tm in TOMAS]
def origen(tm, u, n):                                     # segundos de salida → cuadro del clip
    if tm.get('rampa'):                                   # rampa: [[desde_seg_salida, velocidad], ...] (acelera entre puntos, frena en lo importante)
        s, r = 0.0, tm['rampa']
        for j, (a0, v) in enumerate(r):
            a1 = r[j + 1][0] if j + 1 < len(r) else 1e9
            if u > a0: s += (min(u, a1) - a0) * v
        return min(int((s + tm.get('desde', 0)) * FPS), n - 1)
    a = tm.get('rapido', 0) * tm['dur'] / 1.4; s = 1.4 * u if u < a else 1.4 * a + (u - a)
    return min(int((s + tm.get('desde', 0)) * FPS), n - 1)
ultimo = None
def crudo(t):                                            # cuadro del clip en el tiempo t del cuerpo, sin efectos
    k = max(j for j in range(len(TOMAS)) if inicio[j] <= t + 1e-6); tm = TOMAS[k]
    return Image.fromarray(FR[k][origen(tm, t - inicio[k], len(FR[k]))])
def cuadro(i):
    t = i / FPS
    if t < G:                                             # gancho: el mejor momento primero y luego "rebobina" al inicio
        en, gx, gy = GCH['en'], GCH.get('x', .5), GCH.get('y', .5)
        if t < GD:
            q = t / GD; im = zoom(crudo(en + .5 * q), 1.04 + .1 * suave(q), gx, gy).convert('RGBA'); luz(im, q)
        else:
            q = suave((t - GD) / GR); im = zoom(crudo(en * (1 - q)), 1.12 - .12 * q, gx, gy)
            a = np.asarray(im).astype(np.float32); a = sum(np.roll(a, d, axis=0) for d in range(-30, 31, 10)) / 7
            im = Image.fromarray(np.clip(a * (1 + .25 * np.sin(np.pi * q)), 0, 255).astype(np.uint8)).convert('RGBA')
        chip(im, 1); return np.asarray(im.convert('RGB'))
    return cuerpo(t - G)
def cuerpo(t):
    global ultimo
    if t < CUERPO:
        k = max(j for j in range(len(TOMAS)) if inicio[j] <= t + 1e-6); tm = TOMAS[k]; u = t - inicio[k]
        im = Image.fromarray(FR[k][origen(tm, u, len(FR[k]))])
        if tm.get('punch'):
            tp, px, py = tm['punch']; im = zoom(im, 1 + 0.12 * ease((u - tp) / .35), px, py)
        for z0, z1, zx, zy, zf in PLAN.get('zooms', []):     # entra con zoom al detalle y vuelve a abrir, sin cortar
            if z0 <= t <= z1:
                k = (t - z0) / (z1 - z0); im = zoom(im, 1 + (zf - 1) * (ease(k / .3) if k < .5 else 1 - suave((k - .7) / .3)), zx, zy)
        if tm.get('enfoque') and u < .5: im = im.filter(ImageFilter.GaussianBlur(8 * (1 - ease(u / .5))))
        resta = tm['dur'] - u
        if resta < 2.5 / FPS and k < len(TOMAS) - 1:          # barrido de movimiento en los 2 cuadros antes del corte
            a = np.asarray(im).astype(np.float32); a = sum(np.roll(a, s, axis=1) for s in range(-12, 13, 4)) / 7; im = Image.fromarray(a.astype(np.uint8))
        ultimo = im; im = im.convert('RGBA')
        for td in PLAN.get('destellos', []): luz(im, (t - td) / .6)   # destello cálido de sol
        im.alpha_composite(SOMBRA)
        for s0, s1, sx_, sy_, sw, sh, et in PLAN.get('selecciones', []): seleccion(im, (t - s0) / (s1 - s0), sx_, sy_, sw, sh, et)
        for a0, a1, g, c in PLAN.get('textos', []):         # títulos en tiempo global (no cruzan cortes)
            texto(im, g, 300, fA, ARENA, ease((t - a0) / .4) * (1 - ease((t - a1) / .35))); texto(im, c, 410, fB, TURQ, ease((t - a0 - .2) / .4) * (1 - ease((t - a1) / .35)))
    else:                                                 # tarjeta final: último cuadro congelado con zoom lento
        u = t - CUERPO; im = zoom(ultimo, 1 + .04 * suave(u / FIN), .5, .45).convert('RGBA'); luz(im, u / .45)
        q = ease(u / .6); im.alpha_composite(Image.new('RGBA', (W, H), (*MARINO, int(192 * q))))
        f = PLAN['fin']
        texto(im, f['l1'], 680, ImageFont.truetype(ANTON, 116), ARENA, ease((u - .3) / .4)); texto(im, f['l2'], 805, ImageFont.truetype(ANTON, 116), TURQ, ease((u - .5) / .4))
        texto(im, f['sub'], 925, fS, ARENA, ease((u - .8) / .4)); texto(im, PLAN['contacto'], 1440, fS, GRIS, ease((u - 1.1) / .4))
        if u > FIN - .35: im.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * ease((u - FIN + .35) / .35)))))
    chip(im, (1 if G else ease((t - .3) / .5)) * (1 - ease((t - CUERPO) / .3)))
    return np.asarray(im.convert('RGB'))

# ---- sonido: ambiente que "respira" con cada toma + barridos, golpe suave y clics de herramienta ----
SR = 48000; n = int(TOT * SR); tt = np.arange(n) / SR
amb = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', PLAN['ambiente'], '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,dynaudnorm=f=150:g=15',
                                    '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
if G: amb = amb[int(3 * SR):]                            # con gancho el ambiente entra ya lleno (sin su fade-in)
if len(amb) < n: amb = np.concatenate([amb, amb[:n - len(amb)]])
amb = amb[:n] / (np.abs(amb).max() + 1e-6) * .6
env = np.ones(n)
for j, tm in enumerate(TOMAS):
    m = (tt >= inicio[j]) & (tt < inicio[j] + tm['dur']); x = (tt[m] - inicio[j]) / tm['dur']
    base = (.5 if G else .3) + .1 * j; env[m] = base + (1 - base) * x ** 1.4       # cada toma entra ~9 dB más baja y sube al acercarse
m = tt >= CUERPO; u = tt[m] - CUERPO; env[m] = np.minimum(1, (FIN - u) / 1.2)
fx = np.zeros(n); rng = np.random.default_rng(7)
def poner(seg, t):
    a = int(t * SR); b = min(n, a + len(seg));
    if a < n: fx[max(a, 0):b] += seg[max(0, -a):b - a]
ruido = rng.standard_normal(int(.3 * SR)); ruido = np.convolve(ruido, np.ones(40) / 40, 'same')
barrido = ruido * np.sin(np.pi * np.linspace(0, 1, len(ruido))) ** 2 * .35
for j in range(1, len(TOMAS)): poner(barrido, inicio[j] - .25)
for j, tm in enumerate(TOMAS):
    if tm.get('punch'):
        s = np.arange(int(.5 * SR)) / SR; poner(.08 * np.sin(2 * np.pi * 60 * s) * np.exp(-s * 9), inicio[j] + tm['punch'][0])
for s0, s1, *_ in PLAN.get('selecciones', []):            # "tic" suave al fijar cada objetivo
    s = np.arange(int(.12 * SR)) / SR; poner(.12 * np.sin(2 * np.pi * 1760 * s) * np.exp(-s * 45), s0 + .32 * (s1 - s0))
for j, tm in enumerate(TOMAS):
    for c in tm.get('clics', []):
        s = np.arange(int(.035 * SR)) / SR; clic = rng.standard_normal(len(s)) * np.exp(-s * 160) * .07
        for r in range(3): poner(clic, inicio[j] + c + r * .07)
mez = amb * env[:, None] + fx[:, None]
def leer(ruta):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', ruta, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    return a / (np.abs(a).max() + 1e-6)
for sx in PLAN.get('sfx', []):                             # sonidos reales: agua, pulidora, llave...
    a = leer(sx['archivo'])[int(sx.get('desde', 0) * SR):]; i0 = int(sx['ini'] * SR); L = min(int((sx['fin'] - sx['ini']) * SR), len(a), n - i0)
    fd = np.minimum(1, np.minimum(np.arange(L) / (.25 * SR), (L - np.arange(L)) / (.4 * SR)))
    mez[i0:i0 + L] += a[:L] * (fd * sx.get('vol', .3))[:, None]
if G:
    i0 = int(GCH['en'] * SR); L = int(G * SR); hk = mez[i0:i0 + L].copy()   # el ambiente sigue durante el rebobinado (sin hueco)
    if len(hk) < L: hk = np.concatenate([hk, np.zeros((L - len(hk), 2))])
    tk = np.arange(L) / SR; r_ = np.clip((tk - (GD - .1)) / (GR + .1), 0, 1); g = np.minimum(1, tk / .04) * (1 - .45 * r_ * r_ * (3 - 2 * r_))
    hk *= g[:, None]
    if GCH.get('sonido'):
        w = leer(GCH['sonido'])[: int((GR + .3) * SR)] * .25; a0 = int((GD - .15) * SR); m_ = min(len(w), len(hk) - a0); hk[a0:a0 + m_] += w[:m_]
    mez = np.concatenate([hk, mez])
wav = os.path.splitext(SAL)[0] + '.wav'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-17:TP=-2,alimiter=limit=0.8',
                '-ar', str(SR), wav], input=mez.astype(np.float32).tobytes(), check=True)
ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                       '-vf', 'colorbalance=rs=.03:bs=-.03:rh=.04:bh=-.04,noise=alls=5:allf=t,vignette=angle=PI/6',
                       '-af', 'volume=-2.3dB' if G else 'volume=-3.5dB', '-c:v', 'libx264', '-crf', '27', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', SAL], stdin=subprocess.PIPE)
for i in range(NT): ff.stdin.write(cuadro(i).tobytes())
ff.stdin.close(); ff.wait(); os.remove(wav); print('listo', SAL, f'{TOT + G:.1f}s')
