# Monta el recorrido 3D del apartamento (300 cuadros a 24 fps → 1080x1920) con título, tarjeta final y música suave.
#   /opt/bpyenv/bin/python tools/apartamento_tour.py out/apartamento/recorrido salida.mp4 [--contacto "texto"]
# Textos fuera de la zona de botones (abajo ~330 px, derecha ~140 px). 60-30-10: azul noche · blanco · naranja.
import sys, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D, SAL = sys.argv[1], sys.argv[2]
CONTACTO = sys.argv[sys.argv.index('--contacto') + 1] if '--contacto' in sys.argv else 'RedKid Media'
W, H, FPS, N, FIN = 1080, 1920, 24, 300, 60        # FIN: 2.5 s de tarjeta final sobre el último cuadro
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ANTON = os.path.join(RAIZ, 'out', 'blender', 'Anton.ttf'); SEMI = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
NAR, TINTA = (255, 122, 26), (242, 242, 238)
fA, fB, fS = ImageFont.truetype(ANTON, 104), ImageFont.truetype(ANTON, 56), ImageFont.truetype(SEMI, 36)
def ease(x): x = min(1, max(0, x)); return 1 - 2 ** (-10 * x) if x < 1 else 1
def texto(c, s, y, f, col, a):
    if a <= 0: return
    capa = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.text((W // 2 - 20 + 3, y + 4), s, font=f, fill=(0, 0, 0, int(140 * a)), anchor='mm'); d.text((W // 2 - 20, y), s, font=f, fill=(*col, int(255 * a)), anchor='mm')
    c.alpha_composite(capa)
def cuadro(i):
    k = min(i, N - 1) + 1; im = Image.open(os.path.join(D, f'f_{k:04d}.jpg')).convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA'); t = i / FPS
    if t < 3.2:
        a = ease((t - .2) / .6) * (1 - ease((t - 2.7) / .5))
        texto(im, 'MIAMI APARTMENT', 190, fA, TINTA, a); texto(im, '3D WALKTHROUGH', 300, fB, NAR, ease((t - .5) / .6) * (1 - ease((t - 2.7) / .5)))
    if i >= N - 6:
        q = ease((i - N + 6) / 20); ov = Image.new('RGBA', (W, H), (10, 16, 30, int(170 * q))); im.alpha_composite(ov)
        texto(im, '3D TOURS', 640, fA, TINTA, q); texto(im, 'FOR REAL ESTATE', 750, fB, NAR, ease((i - N) / 18))
        texto(im, 'Sell it before it is built', 860, fS, TINTA, ease((i - N - 6) / 18)); texto(im, CONTACTO, 1420, fS, (190, 205, 222), ease((i - N - 10) / 18))
    return np.asarray(im.convert('RGB'))
# música: acordes suaves (pad) con un golpe grave al entrar a la sala
sr = 44100; dur = (N + FIN) / FPS; t = np.arange(int(sr * dur)) / sr; mus = np.zeros_like(t)
acordes = [(220.0, 277.18, 329.63), (196.0, 246.94, 293.66), (174.61, 220.0, 261.63), (196.0, 246.94, 329.63)]
for j, ac in enumerate(acordes * 2):
    t0 = j * dur / 8; m = (t >= t0) & (t < t0 + dur / 8 + .6); tt = t[m] - t0; env = np.minimum(1, tt / .8) * np.exp(-tt / 6)
    for f in ac: mus[m] += .06 * env * (np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * f * 2 * tt))
g = (t > 11.5) & (t < 13.5); tt = t[g] - 11.5; mus[g] += .35 * np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 3)
mus *= np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 1.5); mus = mus / np.abs(mus).max() * .7
wav = os.path.splitext(SAL)[0] + '.wav'
with wave.open(wav, 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mus * 32767).astype(np.int16).tobytes())
ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                       '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', SAL], stdin=subprocess.PIPE)
for i in range(N + FIN): ff.stdin.write(cuadro(i).tobytes())
ff.stdin.close(); ff.wait(); os.remove(wav); print('listo', SAL)
