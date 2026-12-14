# Banda sonora "industrial" para videos de clientes de taller (música original, sin derechos de terceros).
#   python3 tools/audio_industrial.py guion.json voz.wav salida.wav
import json, sys, wave
import numpy as np
SR = 44100
G = json.load(open(sys.argv[1])); voz_path, out = sys.argv[2], sys.argv[3]
T = G['total']; N = int(T * SR); rng = np.random.default_rng(11)
PL = {n: (a, b) for n, a, b in G['planos']}
music = np.zeros(N); fx = np.zeros(N)
def env(n, a=.005, r=.3): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)
def put(buf, t, sig, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if 0 <= i < N and j > i: buf[i:j] += sig[:j - i] * g
def tone(f, d, harm=(1, .5, .25), r=.6): t = np.arange(int(d * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(harm)) * env(len(t), .005, r)
def noise(d): return rng.standard_normal(int(d * SR))
def lp(x, a):
    from itertools import accumulate
    y = np.empty_like(x); acc = 0.
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def hp(x, a): return x - lp(x, a)
def at(s, u): return PL[s][0] + u
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
bpm = 96; beat = 60 / bpm; bar = beat * 4
kick = np.sin(2 * np.pi * np.cumsum(np.linspace(140, 42, int(.3 * SR))) / SR) * env(int(.3 * SR), .002, .1)
clap = hp(noise(.18), .3) * env(int(.18 * SR), .001, .05)
hat = hp(noise(.04), .6) * env(int(.04 * SR), .001, .01)
metal = sum(np.sin(2 * np.pi * f * np.arange(int(.4 * SR)) / SR) for f in (523, 1307, 2211, 3133)) * env(int(.4 * SR), .001, .09) * .25
roots = [40, 40, 43, 38]   # Mi menor – Sol – Re: oscuro pero con empuje
for b in range(int(T / bar) + 1):
    t0 = b * bar; r = roots[b % 4]
    for q in range(8): put(music, t0 + q * beat / 2, tone(hz(r), beat * .45, (1, .6, .3, .15), .12), .22 if q % 2 == 0 else .14)   # bajo en corcheas
    put(music, t0, tone(hz(r + 24), bar, (1, .3, .2), 1.2) + tone(hz(r + 31), bar, (1, .3), 1.2), .05)                               # pad
    if t0 >= 3.2 and t0 < T - 5:
        for q in range(4): put(music, t0 + q * beat, kick, .6); put(music, t0 + q * beat + beat / 2, hat, .4)
        put(music, t0 + beat, clap, .35); put(music, t0 + beat * 3, clap, .35)
        if b % 2: put(music, t0 + beat * 3.5, metal, .5)
music *= np.minimum(1, np.arange(N) / (SR * .5)) * np.minimum(1, (N - np.arange(N)) / (SR * 2))
def whoosh(t): put(fx, t - .15, hp(noise(.3), .2) * np.sin(np.linspace(0, np.pi, int(.3 * SR))) ** 2, .14)
def clank(t, g=.5): c = metal * 1.6; c[:int(.15 * SR)] += lp(noise(.15), .2) * env(int(.15 * SR), .001, .03); put(fx, t, c, g)
def drip(t): put(fx, t, np.sin(2 * np.pi * np.cumsum(np.linspace(900, 1700, int(.08 * SR))) / SR) * env(int(.08 * SR), .002, .02), .12)
for n, a, b in G['planos'][1:]: whoosh(a)
for s in ('gancho', 'falla'):
    for u in np.arange(.4, PL[s][1] - PL[s][0], .8): drip(at(s, u))
for u in np.arange(.2, 1.3, .09): put(fx, at('desarmado', u), hp(noise(.02), .5) * env(int(.02 * SR), .001, .006), .25)   # trinquete
clank(at('desarmado', 2.5)); clank(at('desarmado', 3.7), .35)
for u in (.8, 1.8, 2.6): put(fx, at('inspeccion', u), tone(1760, .12, (1,), .05), .12)
for u in np.arange(.3, 3.4, .5): put(fx, at('inspeccion', u), tone(2400, .04, (1,), .01), .04)
g = noise(3.6); g = hp(g, .35) * (1 + .5 * np.sin(2 * np.pi * 37 * np.arange(len(g)) / SR)); g *= np.minimum(1, np.arange(len(g)) / (SR * .2)) * np.minimum(1, (len(g) - np.arange(len(g))) / (SR * .3)); put(fx, at('pulido', 0), g, .09)
for i, u in enumerate((.25, .45, .65)): put(fx, at('sellos', u), hp(noise(.12), .3) * env(int(.12 * SR), .001, .04), .2)
for i, u in enumerate((1.0, 1.15, 1.3)): put(fx, at('sellos', u), tone(700 + i * 120, .1, (1,), .03), .22)
clank(at('prueba', .9), .3); 
h = hp(noise(1.2), .4) * np.linspace(0, 1, int(1.2 * SR)); put(fx, at('prueba', 2.4), h, .08)
put(fx, at('prueba', 3.6), tone(1320, .5, (1, .3), .25) + tone(1980, .5, (1,), .2), .18)
put(fx, at('final', .1), metal * 2, .4)
with wave.open(voz_path) as w: voz = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]
lvl = lp(np.abs(voz), .0015); duck = 1 - .6 * np.clip(lvl / (lvl.max() * .25 + 1e-9), 0, 1)
mix = np.tanh((music * duck * .8 + fx + voz * .95) * 1.2) / 1.2
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(np.stack([mix, mix], 1), -1, 1) * 32767).astype(np.int16).tobytes())
print('audio listo', out)
