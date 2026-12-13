# Fábrica RedKid — banda sonora propia del formato 3D "La Orden":
# lo-fi de cocina (Rhodes + bajo + batería suave + vinilo) y efectos sincronizados con los planos del JSON.
#   python3 tools/audio3d.py engine3d/ordenes/receta.json voz.wav salida.wav
import json, sys, wave
import numpy as np
SR = 44100
orden = json.load(open(sys.argv[1])); voz_path, out = sys.argv[2], sys.argv[3]
T = orden['total']; N = int(T * SR); rng = np.random.default_rng(7)
I0 = orden.get('intro', 0)   # el intro (letrero de neón) va antes del plano 0
PL = {n: (a + I0, b + I0) for n, a, b in orden['planos']}
music = np.zeros(N); fx = np.zeros(N)
def env(n, a=.005, r=.3):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)
def put(buf, t, sig, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if 0 <= i < N and j > i: buf[i:j] += sig[:j - i] * g
def tone(f, d, harm=(1, .5, .25), r=.6, vib=0):
    t = np.arange(int(d * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * (k + 1) * t + vib * np.sin(2 * np.pi * 5 * t)) for k, a in enumerate(harm)) * env(len(t), .01, r)
def sweep(f0, f1, d, r=.3):
    n = int(d * SR); return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, n)) / SR) * env(n, .005, r)
def noise(d): return rng.standard_normal(int(d * SR))
def lp(x, a):  # filtro paso bajo de 1 polo
    y = np.empty_like(x); acc = 0.
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def hp(x, a): return x - lp(x, a)
def at(shot, u): return PL[shot][0] + u if shot in PL else None
# ---------- música: 88 BPM, Am7 – Dm7 – G7 – Cmaj7 ----------
bpm = 88; beat = 60 / bpm; bar = beat * 4
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
chords = [[57, 60, 64, 67], [50, 57, 60, 65], [55, 59, 62, 65], [48, 55, 59, 64]]; bass = [45, 38, 43, 36]
kick = np.sin(2 * np.pi * np.cumsum(np.linspace(120, 45, int(.25 * SR))) / SR) * env(int(.25 * SR), .002, .09)
snare = lp(noise(.2), .35) * env(int(.2 * SR), .001, .06) * .6 + tone(190, .2, (1,), .05) * .3
hat = hp(noise(.05), .5) * env(int(.05 * SR), .001, .012) * .35
stop = [PL[s] for s in ('caida', 'cara') if s in PL]     # la música se corta en el chiste (silencio cómico)
def muted(t): return any(a + .05 <= t < b - .3 for a, b in stop)
for b in range(int(T / bar) + 1):
    t0 = I0 + b * bar; c = chords[b % 4]
    if t0 >= T: break
    if muted(t0) and muted(t0 + bar * .5): continue
    for k, m in enumerate(c):
        put(music, t0 + k * .015, tone(hz(m), bar * .95, (1, .35, .12, .05), 1.4, vib=.002), .08)
        put(music, t0 + beat * 2.5 + k * .015, tone(hz(m), beat * 1.4, (1, .35, .12), .5), .045)
    put(music, t0, tone(hz(bass[b % 4]), beat * 1.8, (1, .3), .5), .28); put(music, t0 + beat * 2.5, tone(hz(bass[b % 4] + 7), beat, (1, .3), .3), .2)
    if I0 + 3.8 <= t0 < T - 5.5:
        for q in range(4): put(music, t0 + q * beat + (.03 if q % 2 else 0), hat, .7 if q % 2 else .5); put(music, t0 + q * beat + beat / 2 + .04, hat, .3)
        put(music, t0, kick, .55); put(music, t0 + beat * 2.5, kick, .4); put(music, t0 + beat, snare, .4); put(music, t0 + beat * 3, snare, .4)
    if b % 2 == 1 and I0 + 8 < t0 < T - 6:
        for q, m in enumerate([76, 74, 72, 69, 72]):
            n = int(.5 * SR); p = int(SR / hz(m)); buf = rng.uniform(-1, 1, p); o = np.zeros(n)
            for i in range(n): o[i] = buf[i % p]; buf[i % p] = .996 * .5 * (buf[i % p] + buf[(i + 1) % p])
            put(music, t0 + q * beat * .5, o, .12)
music += lp(noise(T), .02)[:N] * .006 + (rng.random(N) > .9997) * rng.standard_normal(N) * .08
mask = np.ones(N)
for a, b in stop:  # corte seco de la música durante el chiste
    i, j = int((a + .05) * SR), int((b - .3) * SR); mask[i:j] = 0; mask[j:j + int(.3 * SR)] = np.linspace(0, 1, len(mask[j:j + int(.3 * SR)]))
music *= mask * np.clip((np.arange(N) - I0 * SR) / (SR * .8), 0, 1) * np.minimum(1, (N - np.arange(N)) / (SR * 1.5))
# ---------- efectos ----------
def printer(t0, t1):
    for t in np.arange(t0, t1, .08): put(fx, t, np.sign(np.sin(2 * np.pi * 210 * np.arange(int(.06 * SR)) / SR)) * env(int(.06 * SR), .002, .02), .05)
def pop(t, f=620, g=.2): put(fx, t, tone(f, .1, (1,), .03) + tone(f * 1.5, .1, (1,), .02), g)
def thud(t, g=.6): put(fx, t, lp(noise(.2), .1) * env(int(.2 * SR), .001, .05) + tone(70, .2, (1,), .08), g)
def sizzle(a, b, g):
    n = noise(b - a); s = hp(n, .55) * (.6 + .4 * lp(np.abs(noise(b - a)), .0008) * 4)
    s += (rng.random(len(n)) > .9985) * rng.standard_normal(len(n)) * 3; s *= np.minimum(1, np.arange(len(n)) / (SR * .3)) * np.minimum(1, (len(n) - np.arange(len(n))) / (SR * .3)); put(fx, a, s, g)
for n, a, b in orden['planos'][1:]:  # whoosh en cada corte
    put(fx, a + I0 - .15, hp(noise(.3), .2) * np.sin(np.linspace(0, np.pi, int(.3 * SR))) ** 2, .12)
if 'print' in PL: printer(at('print', .6), at('print', 3.2))
if I0 > 0:  # neón que se enciende: chasquidos + zumbido de 120 Hz
    for c in (.18, .34, .5): put(fx, c, hp(noise(.04), .4) * env(int(.04 * SR), .001, .01), .35)
    d = I0 + .6; hum = tone(120, d, (1, .5, .3, .2), 9) * np.clip(np.arange(int(d * SR)) / SR - .5, 0, .1) * 10
    put(fx, .5, hum * np.minimum(1, (len(hum) - np.arange(len(hum))) / (SR * .5)), .05)
if 'take' in PL: put(fx, at('take', 1.15), hp(noise(.12), .3) * env(int(.12 * SR), .001, .04), .35); put(fx, at('take', 2.3), tone(880, .3, (1, .4), .12), .1)
if 'mise' in PL: [pop(at('mise', u)) for u in (.4, 1.2, 1.8, 2.4, 3.0)]
if 'adobo' in PL: pop(at('adobo', 3.0), 700)
if 'error' in PL:
    put(fx, at('error', .3), np.sign(np.sin(2 * np.pi * 110 * np.arange(int(.35 * SR)) / SR)) * env(int(.35 * SR), .005, .2), .08); sizzle(*PL['error'], .025)
if 'plancha' in PL:
    a, b = PL['plancha']; put(fx, a + .1, tone(1046, .4, (1, .3), .2) + np.concatenate([np.zeros(int(.09 * SR)), tone(1568, .31, (1, .3), .25)]), .12); sizzle(a, b, .06)
    put(fx, b - .5, sweep(1800, 300, .35, .2) + hp(noise(.35), .3) * env(int(.35 * SR), .01, .1) * .5, .14)   # disco rayado: ¡se escapa la piña!
if 'caida' in PL:
    thud(at('caida', .45), .7); put(fx, at('caida', .62), tone(330, .12, (1,), .04), .15)
    for i in range(5): put(fx, at('caida', .85 + i * .2), tone(1400, .05, (1,), .015), .25)   # tic-tac del contador
if 'cara' in PL:
    put(fx, at('cara', 0), tone(110, 1.2, (1, .5, .3), .5) + tone(116, 1.2, (1, .5), .5), .22)   # golpe dramático (zoom)
    put(fx, at('cara', .02), sweep(300, 1600, .25, .3), .06); thud(at('cara', 1.0), .7)
if 'yamero' in PL: printer(at('yamero', .15), at('yamero', 1.2)); [put(fx, at('yamero', 1.0 + i * .14), tone(1900, .09, (1,), .03), .18) for i in range(3)]
if 'pica' in PL:
    a, b = PL['pica']
    for t in np.arange(a + .2, b - .3, np.pi / 14): put(fx, t, lp(noise(.06), .4) * env(int(.06 * SR), .001, .015) + tone(2400, .06, (1,), .01) * .3, .5)
if 'redora' in PL: a, b = PL['redora']; sizzle(a, b, .07); thud(a + .3, .6)
if 'plato' in PL: [pop(at('plato', u), 500 + rng.random() * 300, .15) for u in (.1, .25, .4, .8, 1.1, 1.4, 1.9, 2.5, 3.0, 3.5, 3.62)]
if 'servicio' in PL:
    bell = sum(a * np.sin(2 * np.pi * f * np.arange(int(2.5 * SR)) / SR) * np.exp(-np.arange(int(2.5 * SR)) / SR / d) for f, a, d in [(1870, 1, .9), (4920, .35, .4), (2950, .2, .6), (7400, .1, .2)])
    put(fx, at('servicio', 1.22), bell, .3); put(fx, at('servicio', 3.1), lp(noise(.08), .3) * env(int(.08 * SR), .001, .03), .4)
if 'mesero' in PL: put(fx, at('mesero', .75), hp(noise(.25), .4) * env(int(.25 * SR), .01, .08), .15)
if 'otra' in PL:
    printer(at('otra', .1), at('otra', 1.1)); [put(fx, at('otra', .75 + i * .14), tone(1900, .09, (1,), .03), .18) for i in range(3)]
    put(fx, at('otra', 1.4), tone(98, 1.0, (1, .5, .3), .4), .22)
if 'fin' in PL: [put(fx, at('fin', 1.0 + i * .25), tone(1200 + i * 200, .08, (1,), .03), .12) for i in range(3)]
# ---------- voz + ducking ----------
with wave.open(voz_path) as w: voz = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]
lvl = lp(np.abs(voz), .0015); duck = 1 - .55 * np.clip(lvl / (lvl.max() * .25 + 1e-9), 0, 1)
mix = np.tanh((music * duck * .9 + fx + voz * .9) * 1.2) / 1.2
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(np.stack([mix, mix], 1), -1, 1) * 32767).astype(np.int16).tobytes())
print('audio listo', out)
