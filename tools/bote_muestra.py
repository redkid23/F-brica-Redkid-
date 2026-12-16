# Muestra corta para talleres de botes: 2 clips de IA (verticales) → 1080x1920 con títulos, fundido y tarjeta final.
#   python3 tools/bote_muestra.py clip1.mp4 clip2.mp4 salida.mp4 [--contacto "texto"] [--crf 27]
# Textos fuera de la zona de botones (abajo ~330 px, derecha ~140 px). 60-30-10: azul marino · arena/blanco · turquesa.
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
C1, C2, SAL = sys.argv[1], sys.argv[2], sys.argv[3]
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
CONTACTO, CRF = arg('--contacto', 'RedKid Media'), arg('--crf', '27')
W, H, FPS, FUNDE, FIN = 1080, 1920, 24, 0, 66   # FUNDE 0 = corte seco (los clips no coinciden en encuadre)          # FIN: 2.75 s de tarjeta final
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ANTON = os.path.join(RAIZ, 'out', 'blender', 'Anton.ttf'); SEMI = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
TURQ, ARENA, MARINO = (38, 198, 206), (244, 238, 226), (8, 22, 40)
fA, fB, fS, fC = ImageFont.truetype(ANTON, 112), ImageFont.truetype(ANTON, 60), ImageFont.truetype(SEMI, 38), ImageFont.truetype(SEMI, 26)
CX = W // 2 - 40                                          # centro corrido a la izquierda (botones a la derecha)

def ease(x): x = min(1, max(0, x)); return 1 - 2 ** (-10 * x) if x < 1 else 1
def cuadros(ruta):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', ruta, '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, H, W, 3)
def texto(c, s, y, f, col, a, x=CX):
    if a <= 0: return
    capa = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.text((x + 3, y + 4), s, font=f, fill=(0, 0, 0, int(150 * a)), anchor='mm'); d.text((x, y), s, font=f, fill=(*col, int(255 * a)), anchor='mm')
    c.alpha_composite(capa)
def chip(c, s, a):                                        # etiqueta "SAMPLE" arriba a la izquierda
    if a <= 0: return
    capa = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    w = d.textlength(s, font=fC) + 44; d.rounded_rectangle((60, 92, 60 + w, 146), 27, fill=(*MARINO, int(200 * a)))
    d.text((60 + w / 2, 119), s, font=fC, fill=(*ARENA, int(255 * a)), anchor='mm'); c.alpha_composite(capa)

A, B = cuadros(C1), cuadros(C2)
SOMBRA = Image.new('RGBA', (W, H), (0, 0, 0, 0))
_g = np.zeros((H, W), np.uint8); _g[:620] = (np.linspace(150, 0, 620)[:, None]).astype(np.uint8); SOMBRA.putalpha(Image.fromarray(_g))
N = len(A) + len(B) - FUNDE
def cuadro(i):
    if i < len(A) - FUNDE: f = A[i]
    elif i < len(A): k = (i - len(A) + FUNDE + 1) / (FUNDE + 1); f = (A[i] * (1 - k) + B[i - len(A) + FUNDE] * k).astype(np.uint8)
    else: f = B[min(i - len(A) + FUNDE, len(B) - 1)]
    im = Image.fromarray(f).convert('RGBA'); t = i / FPS
    im.alpha_composite(SOMBRA)                            # degradado oscuro arriba para que los títulos se lean
    chip(im, 'SAMPLE', ease((t - .3) / .5) * (1 - ease((i - N + 8) / 8)))
    if t < 3.6:                                           # título del primer clip
        sal = 1 - ease((t - 3.1) / .5)
        texto(im, 'BOAT REPAIR', 300, fA, ARENA, ease((t + .05) / .3) * sal); texto(im, 'FORT LAUDERDALE', 410, fB, TURQ, ease((t - .5) / .6) * sal)
    t2 = (i - len(A) + FUNDE) / FPS                       # rótulo del segundo clip
    if 0.3 < t2 < 4.2:
        sal = 1 - ease((t2 - 3.7) / .5)
        texto(im, 'ENGINES · HULLS · DETAIL', 300, fB, ARENA, ease((t2 - .3) / .6) * sal); texto(im, 'Show customers your work', 380, fS, ARENA, ease((t2 - .6) / .6) * sal)
    if i >= N - 14:                                       # tarjeta final sobre el último cuadro (oscurece antes del texto)
        q = ease((i - N + 8) / 18)
        im.alpha_composite(Image.new('RGBA', (W, H), (*MARINO, int(195 * ease((i - N + 14) / 12) * (1 - q))))); im.alpha_composite(Image.new('RGBA', (W, H), (*MARINO, int(195 * q))))
        texto(im, 'YOUR SHOP', 680, fA, ARENA, q); texto(im, 'ON VIDEO', 800, fA, TURQ, ease((i - N + 2) / 16))
        texto(im, 'Videos that bring customers in', 920, fS, ARENA, ease((i - N - 4) / 16))
        texto(im, CONTACTO, 1440, fS, (196, 210, 224), ease((i - N - 10) / 16))
    if i >= N + FIN - 10: im.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * ease((i - N - FIN + 10) / 10)))))
    return np.asarray(im.convert('RGB'))

# audio: con --musica usa esa pista (p. ej. tropical); si no, el ambiente de cada clip con fundido
TOT = (N + FIN) / FPS; d1 = len(A) / FPS; fu = FUNDE / FPS
wav = os.path.splitext(SAL)[0] + '.wav'
FIN_A = f'apad,atrim=0:{TOT},afade=t=in:d=0.3,afade=t=out:st={TOT - 1.6}:d=1.6,loudnorm=I=-16:TP=-1.5'
MUSICA = arg('--musica', None)
# el sonido sube mientras la cámara se acerca en cada toma y vuelve a bajar en el corte
d2 = len(B) / FPS
OLA = (f"volume='if(lt(t,{d1}),0.35+0.65*t/{d1},if(lt(t,{d1 + d2}),0.45+0.55*(t-{d1})/{d2},1))':eval=frame")
if MUSICA: ent, fil = ['-i', MUSICA], f'[0:a]silenceremove=start_periods=1:start_threshold=-45dB,aresample=48000,{FIN_A},{OLA},alimiter=limit=0.85,volume=-2.5dB[o]'
else: ent, fil = ['-i', C1, '-i', C2], (f'[0:a]aresample=44100,atrim=0:{d1}[a];[1:a]aresample=44100[b];[a][b]acrossfade=d={fu}[ab];[ab]{FIN_A}[o]')
subprocess.run(['ffmpeg', '-y', '-v', 'error', *ent, '-filter_complex', fil, '-map', '[o]', '-ac', '2', '-ar', '48000', wav], check=True)
ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                       '-c:v', 'libx264', '-crf', CRF, '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', SAL], stdin=subprocess.PIPE)
for i in range(N + FIN): ff.stdin.write(cuadro(i).tobytes())
ff.stdin.close(); ff.wait(); os.remove(wav); print('listo', SAL)
