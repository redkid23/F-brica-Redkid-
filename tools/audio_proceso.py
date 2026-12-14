# Música y efectos originales (numpy) para el video del proceso de reparación (34.5 s), sincronizados con las escenas de tools/taller3d.
#   python3 tools/audio_proceso.py voz.wav salida.wav
import sys, wave
import numpy as np
SR, DUR = 44100, 34.5
rng = np.random.default_rng(11)
N = int(DUR * SR); mus = np.zeros(N); fx = np.zeros(N)
t = np.arange(N) / SR
def env(n, a=.005, r=.3): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / r)
def put(b, t0, s, g=1.):
    i = int(t0 * SR)
    if i >= N: return
    s = s[:N - i]; b[i:i + len(s)] += s * g
def noise(d): return rng.standard_normal(int(d * SR))
def lp(x, a):  # filtro simple de un polo (vectorizado por bloques no hace falta: señales cortas)
    y = np.empty_like(x); acc = 0.
    for i, v in enumerate(x): acc += a * (v - acc); y[i] = acc
    return y
def hp(x, a): return x - lp(x, a)
def metal(d=.9, base=310):
    x = np.arange(int(d * SR)) / SR
    return sum(np.sin(2 * np.pi * base * k * x) * np.exp(-x / r) * g for k, r, g in [(1, .35, .5), (2.4, .22, .35), (4.16, .12, .25), (7.1, .07, .18)])
def clank(t0, g=.5, base=310):
    c = metal(base=base); k = lp(noise(.1), .25) * env(int(.1 * SR), .001, .02); c[:len(k)] += k * 1.5
    put(fx, t0, c, g); put(fx, t0, np.sin(2 * np.pi * 55 * np.arange(int(.35 * SR)) / SR) * env(int(.35 * SR), .002, .1), g * .8)
def whoosh(t0, d=.55, g=.13):
    n = int(d * SR); put(fx, t0 - d * .75, hp(noise(d), .15) * np.sin(np.linspace(0, np.pi, n)) ** 3, g)
def zumbido(a, b, f0, f1, g, ruido=.0):
    n = int((b - a) * SR); x = np.arange(n) / SR; fr = np.linspace(f0, f1, n)
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(fr) / SR)
    if ruido: s += lp(noise(b - a), .2) * ruido
    put(fx, a, s * np.minimum(1, np.minimum(x / .25, (b - a - x) / .3)), g)
def gota(t0): put(fx, t0, np.sin(2 * np.pi * np.cumsum(np.linspace(1500, 700, int(.09 * SR))) / SR) * env(int(.09 * SR), .002, .03), .14)
def bip(t0): put(fx, t0, np.sin(2 * np.pi * 1760 * np.arange(int(.12 * SR)) / SR) * env(int(.12 * SR), .003, .05), .12)
def clic(t0): put(fx, t0, hp(noise(.03), .4) * env(int(.03 * SR), .001, .006), .35); put(fx, t0, metal(.25, 900), .12)

# ---- música: pulso grave a 96 BPM que crece por secciones, colchón oscuro y final abierto ----
beat = 60 / 96
for k in range(int(DUR / beat)):
    t0 = k * beat
    if t0 > 32.5: break
    n = int(.5 * SR); x = np.arange(n) / SR; g = .35 if t0 < 3.5 else (.5 if t0 < 23 else .6)
    put(mus, t0, np.sin(2 * np.pi * (46 + 30 * np.exp(-x * 30)) * x) * env(n, .002, .17), g)
    if k % 2 and t0 > 3.5: put(mus, t0, hp(noise(.05), .5) * env(int(.05 * SR), .001, .012), .07)
    if t0 > 23 and k % 4 == 2: put(mus, t0, hp(noise(.12), .3) * env(int(.12 * SR), .002, .05), .1)
pad = sum(np.sin(2 * np.pi * f * t + p) for f, p in [(55, 0), (82.4, 1), (110, 2), (164.8, .5), (220, 1.3)])
mus += pad * .045 * np.clip(t / 8, .3, 1) * np.minimum(1, (DUR - t) / 1.2)
put(mus, 30.7, np.sin(2 * np.pi * 41.2 * np.arange(int(3.5 * SR)) / SR) * env(int(3.5 * SR), .01, 1.4), .45)   # golpe final

# ---- efectos por escena ----
for f in (41, 59, 75, 90, 104, 116): gota(f / 30)                       # gotas de aceite
for f in (106, 110, 114, 118): zumbido(f / 30, f / 30 + .6, 700, 900, .025)   # tuercas que giran
for f, g in [(124, .4), (146, .3), (162, .25), (176, .35)]: whoosh(f / 30); clank(f / 30 + .25, g, 260)
for c in (7.5, 11.53, 15.5, 19.53, 23.0): whoosh(c, .5, .16)            # cortes entre escenas
bip(7.5 + 66 / 30); bip(7.5 + 70 / 30)                                   # el láser encuentra el rayón
zumbido(7.6, 11.4, 180, 190, .03)                                        # cabezal láser
zumbido(11.6, 15.4, 95, 105, .06, ruido=.6)                              # bruñidora
zumbido(15.5, 19.5, 140, 150, .07, ruido=1.0)                            # pulidora + chispas
for k in range(30): put(fx, 15.6 + k * .13 + rng.random() * .05, hp(noise(.02), .6) * env(int(.02 * SR), .001, .005), .1)
for f in (173, 189, 206): clic(15.5 + f / 30)      # sellos que encajan (cuadros de la escena)
for f in (22, 40, 58, 74, 106, 116): whoosh(23 + f / 30); clank(23 + f / 30, .45)
for k in range(4): clank(23 + (86 + 4 * k) / 30, .2, 520)
zumbido(23 + 150 / 30, 23 + 196 / 30, 70, 160, .12, ruido=.5)            # presión subiendo
clank(23 + 196 / 30, .35)

# ---- mezcla: la música baja cuando habla la voz ----
vz, sr = None, SR
with wave.open(sys.argv[1]) as w:
    sr = w.getframerate(); vz = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    if w.getnchannels() == 2: vz = vz[::2]
if sr != SR: vz = np.interp(np.arange(int(len(vz) * SR / sr)) * sr / SR, np.arange(len(vz)), vz)
voz = np.zeros(N); voz[:min(N, len(vz))] = vz[:N]
envv = np.convolve(np.abs(voz), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); duck = 1 - .55 * np.clip(envv / (envv.max() * .25 + 1e-9), 0, 1)
out = mus * .75 * duck + fx * .9 + voz * 1.6
out = np.tanh(out * 1.1) / np.tanh(1.1); out *= np.minimum(1, (DUR - t) / .5)
pcm = (out / max(1e-9, np.abs(out).max()) * .9 * 32767).astype(np.int16)
with wave.open(sys.argv[2], 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('audio listo', sys.argv[2])
