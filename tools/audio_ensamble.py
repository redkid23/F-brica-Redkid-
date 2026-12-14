# Audio original (numpy) para el cilindro que se arma solo: pulso grave, silbidos de llegada, golpes metálicos y siseo hidráulico.
#   python3 tools/audio_ensamble.py salida.wav
import sys, wave
import numpy as np
SR, DUR, FPS = 44100, 10.0, 30
rng = np.random.default_rng(7)
N = int(DUR * SR); mus = np.zeros(N); fx = np.zeros(N)
def env(n, a=.005, r=.3): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)
def put(b, t, s, g=1.):
    i = int(t * SR); s = s[:max(0, N - i)]; b[i:i + len(s)] += s * g
def noise(d): return rng.standard_normal(int(d * SR))
def lp(x, a):
    y = np.zeros_like(x); acc = 0.
    for i, v in enumerate(x): acc += a * (v - acc); y[i] = acc
    return y
def hp(x, a): return x - lp(x, a)
def metal(d=.9):
    t = np.arange(int(d * SR)) / SR
    return sum(np.sin(2 * np.pi * f * t) * np.exp(-t / r) * g for f, r, g in [(310, .35, .5), (745, .22, .35), (1290, .12, .25), (2210, .07, .18), (3870, .04, .1)])
def clank(t, g=.5):
    c = metal(); k = lp(noise(.12), .25) * env(int(.12 * SR), .001, .02); c[:len(k)] += k * 1.5
    put(fx, t, c, g); put(fx, t, np.sin(2 * np.pi * 55 * np.arange(int(.4 * SR)) / SR) * env(int(.4 * SR), .002, .12), g * .9)  # golpe grave
def whoosh(t, d=.5):
    n = int(d * SR); s = hp(noise(d), .15) * np.sin(np.linspace(0, np.pi, n)) ** 3
    put(fx, t - d * .8, s, .12)
# pulso grave a 100 BPM con sub y tic metálico suave
beat = 60 / 100
for k in range(int(DUR / beat) + 1):
    t0 = k * beat; n = int(.5 * SR); tt = np.arange(n) / SR
    put(mus, t0, np.sin(2 * np.pi * (48 + 30 * np.exp(-tt * 30)) * tt) * env(n, .002, .18), .55)
    if k % 2: put(mus, t0, hp(noise(.05), .5) * env(int(.05 * SR), .001, .012), .08)
# colchón oscuro que sube hasta el final
t = np.arange(N) / SR; pad = sum(np.sin(2 * np.pi * f * t + p) for f, p in [(55, 0), (82.4, 1), (110.2, 2), (164.8, .5)])
mus += pad * .05 * np.clip(t / 6, .25, 1) * np.minimum(1, (DUR - t) / .8)
# llegadas de piezas (frames del script de Blender)
for f in [36, 60, 84, 108, 124, 130, 136, 142, 164, 182]:
    ts = f / FPS; whoosh(ts); clank(ts, .55 if f in (36, 60, 108, 164) else .35)
# acción hidráulica: siseo + zumbido mientras sale el vástago
for a, b in [(205 / FPS, 240 / FPS), (270 / FPS, 300 / FPS)]:
    n = int((b - a) * SR); h = lp(noise(b - a), .3) * np.sin(np.linspace(0, np.pi, n)) ** .5
    hum = np.sin(2 * np.pi * np.cumsum(np.linspace(90, 140, n)) / SR) * np.sin(np.linspace(0, np.pi, n))
    put(fx, a, h * .25 + hum * .12)
clank(240 / FPS, .4)
out = mus * .8 + fx
out = np.tanh(out * 1.2) / np.tanh(1.2); out *= np.minimum(1, (DUR - t) / .4)
pcm = (out / max(1e-9, np.abs(out).max()) * .9 * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('audio listo', sys.argv[1])
