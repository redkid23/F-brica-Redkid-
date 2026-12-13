# Fábrica RedKid — banda sonora propia del formato 3D "orden de cocina":
# lo-fi de cocina (Rhodes + bajo + batería suave + crepitar de vinilo) y efectos sincronizados con los planos.
#   python3 tools/audio3d.py engine3d/ordenes/receta.json voz.wav salida.wav
import json, sys, wave
import numpy as np
SR = 44100
orden = json.load(open(sys.argv[1])); voz_path, out = sys.argv[2], sys.argv[3]
T = orden['total']; N = int(T * SR); rng = np.random.default_rng(7)
music = np.zeros(N); fx = np.zeros(N)
def env(n, a=.005, r=.3):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)
def put(buf, t, sig, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig)); 
    if i < N and j > i: buf[i:j] += sig[:j - i] * g
def tone(f, d, harm=(1, .5, .25), r=.6, vib=0):
    t = np.arange(int(d * SR)) / SR; s = sum(a * np.sin(2 * np.pi * f * (k + 1) * t + vib * np.sin(2 * np.pi * 5 * t)) for k, a in enumerate(harm)); return s * env(len(t), .01, r)
def noise(d): return rng.standard_normal(int(d * SR))
def lp(x, a):  # filtro paso bajo de 1 polo
    y = np.zeros_like(x); acc = 0.
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def hp(x, a): return x - lp(x, a)
# ---------- música: 88 BPM, Am7 – Dm7 – G7 – Cmaj7 ----------
bpm = 88; beat = 60 / bpm; bar = beat * 4
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
chords = [[57, 60, 64, 67], [50, 57, 60, 65], [55, 59, 62, 65], [48, 55, 59, 64]]
bass = [45, 38, 43, 36]
kick = np.sin(2 * np.pi * np.cumsum(np.linspace(120, 45, int(.25 * SR))) / SR) * env(int(.25 * SR), .002, .09)
snare = lp(noise(.2), .35) * env(int(.2 * SR), .001, .06) * .6 + tone(190, .2, (1,), .05) * .3
hat = hp(noise(.05), .5) * env(int(.05 * SR), .001, .012) * .35
start, end = 0.0, T - 0.2
nb = int((end - start) / bar) + 1
for b in range(nb):
    t0 = start + b * bar; c = chords[b % 4]
    for k, m in enumerate(c):  # Rhodes suave, acordes arpegiados apenas
        put(music, t0 + k * .015, tone(hz(m), bar * .95, (1, .35, .12, .05), 1.4, vib=.002), .08)
        put(music, t0 + beat * 2.5 + k * .015, tone(hz(m), beat * 1.4, (1, .35, .12), .5), .045)
    put(music, t0, tone(hz(bass[b % 4]), beat * 1.8, (1, .3), .5), .28); put(music, t0 + beat * 2.5, tone(hz(bass[b % 4] + 7), beat, (1, .3), .3), .2)
    if 3.8 <= t0 < T - 3.5:  # batería entra cuando el chef toma la orden
        for q in range(4): put(music, t0 + q * beat + (.03 if q % 2 else 0), hat, .7 if q % 2 else .5); put(music, t0 + q * beat + beat / 2 + .04, hat, .3)
        put(music, t0, kick, .55); put(music, t0 + beat * 2.5, kick, .4); put(music, t0 + beat, snare, .4); put(music, t0 + beat * 3, snare, .4)
    # melodía de guitarra pulsada (Karplus-Strong), un motivo propio cada 2 compases
    if b % 2 == 1 and 8 < t0 < T - 4:
        for q, m in enumerate([76, 74, 72, 69, 72]):
            n = int(.5 * SR); p = int(SR / hz(m)); buf = rng.uniform(-1, 1, p); outk = np.zeros(n)
            for i in range(n): outk[i] = buf[i % p]; buf[i % p] = .996 * .5 * (buf[i % p] + buf[(i + 1) % p])
            put(music, t0 + q * beat * .5, outk, .12)
music += lp(noise(T), .02)[:N] * .006 + (rng.random(N) > .9997) * rng.standard_normal(N) * .08  # crepitar de vinilo
music *= np.minimum(1, np.arange(N) / (SR * .8)) * np.minimum(1, (N - np.arange(N)) / (SR * 1.5))
# ---------- efectos ----------
for t in np.arange(.6, 3.2, .08):  # impresora térmica
    put(fx, t, np.sign(np.sin(2 * np.pi * 210 * np.arange(int(.06 * SR)) / SR)) * env(int(.06 * SR), .002, .02), .05)
put(fx, 4.95, hp(noise(.12), .3) * env(int(.12 * SR), .001, .04), .35)  # arranca el ticket
put(fx, 6.1, tone(880, .3, (1, .4), .12), .1)
for sh in [3.8, 8.6, 13, 17.5, 20.3, 24, 26.6, 29, 33.5, 37.5, 40.3]:  # whoosh en cada corte
    w = hp(noise(.3), .2) * np.sin(np.linspace(0, np.pi, int(.3 * SR))) ** 2; put(fx, sh - .15, w, .12)
for t in [9.0, 9.8, 10.4, 11.0, 11.6, 16.3]: put(fx, t, tone(620, .1, (1,), .03) + tone(930, .1, (1,), .02), .2)  # pops de etiqueta
put(fx, 17.8, np.sign(np.sin(2 * np.pi * 110 * np.arange(int(.35 * SR)) / SR)) * env(int(.35 * SR), .005, .2), .08)  # error
put(fx, 20.4, tone(1046, .4, (1, .3), .2) + np.concatenate([np.zeros(int(.09 * SR)), tone(1568, .31, (1, .3), .25)]), .12)  # correcto
def sizzle(a, b, g):
    n = noise(b - a); s = hp(n, .55) * (0.6 + .4 * lp(np.abs(noise(b - a)), .0008) * 4)
    s += (rng.random(len(n)) > .9985) * rng.standard_normal(len(n)) * 3; s *= np.minimum(1, np.arange(len(n)) / (SR * .3)) * np.minimum(1, (len(n) - np.arange(len(n))) / (SR * .3)); put(fx, a, s, g)
sizzle(17.5, 20.3, .025); sizzle(20.3, 24.0, .06); sizzle(26.6, 29.0, .07)
for t in np.arange(24.2, 26.3, np.pi / 14): put(fx, t, lp(noise(.06), .4) * env(int(.06 * SR), .001, .015) + tone(2400, .06, (1,), .01) * .3, .5)  # cuchillo
put(fx, 26.9, lp(noise(.2), .1) * env(int(.2 * SR), .001, .05) + tone(70, .2, (1,), .08), .6)  # sello
for t in [29.1, 29.25, 29.4, 29.8, 30.1, 30.4, 30.9, 31.5, 32.0, 32.5, 32.62]: put(fx, t, tone(500 + rng.random() * 300, .08, (1,), .03), .15)
bell = sum(a * np.sin(2 * np.pi * f * np.arange(int(2.5 * SR)) / SR) * np.exp(-np.arange(int(2.5 * SR)) / SR / d) for f, a, d in [(1870, 1, .9), (4920, .35, .4), (2950, .2, .6), (7400, .1, .2)])
put(fx, 34.72, bell, .3)
put(fx, 36.6, lp(noise(.08), .3) * env(int(.08 * SR), .001, .03), .4)  # ticket al pincho
put(fx, 38.25, hp(noise(.25), .4) * env(int(.25 * SR), .01, .08), .15)  # el mesero toma el plato
for i in range(3): put(fx, 41.2 + i * .25, tone(1200 + i * 200, .08, (1,), .03), .12)  # burbuja de comentario
# ---------- voz + ducking ----------
with wave.open(voz_path) as w: voz = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]
lvl = lp(np.abs(voz), .0015); duck = 1 - .55 * np.clip(lvl / (lvl.max() * .25 + 1e-9), 0, 1)
mix = music * duck * .9 + fx + voz * .9
mix = np.tanh(mix * 1.2) / 1.2
st = np.stack([mix, mix], 1)
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())
print('audio listo', out)
