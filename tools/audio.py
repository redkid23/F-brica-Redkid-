# Fábrica RedKid — música (tarantela sencilla) + efectos, sincronizados con los eventos del video
import numpy as np, json, wave, sys
SR = 44100
ev = json.load(open(sys.argv[1])); T = ev['total']
N = int(T * SR) + SR; out = np.zeros(N)
rng = np.random.default_rng(7)
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if j > i: out[i:j] += sig[:j - i] * g
def pluck(f, dur=0.45, decay=0.996):
    n = int(dur * SR); P = max(2, int(SR / f)); y = np.zeros(n); y[:P] = rng.uniform(-1, 1, P)
    for k in range(P, n, P):
        blk = y[k - P:k]; nxt = 0.5 * (blk + np.roll(blk, -1)) * decay; y[k:k + P] = nxt[:min(P, n - k)]
    tt = np.linspace(0, dur, n); return y * np.minimum(1, tt / 0.005) * np.exp(-tt * 3)
def tone(f, dur, a=0.002, d=8):
    t = np.linspace(0, dur, int(dur * SR), False); return np.sin(2 * np.pi * f * t) * np.minimum(1, t / a) * np.exp(-t * d)
def popfx():
    t = np.linspace(0, .09, int(.09 * SR), False); f = 900 - 6000 * t; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 45)
def whoosh():
    n = int(.35 * SR); x = np.convolve(rng.normal(0, 1, n), np.ones(30) / 30, 'same'); return x * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * 0.6
def sizzle(dur):
    n = int(dur * SR); x = rng.normal(0, 1, n); x = x - np.convolve(x, np.ones(8) / 8, 'same')
    crack = (rng.random(n) < 0.0015) * rng.uniform(1, 3, n); crack = np.convolve(crack, np.exp(-np.arange(200) / 30), 'same')
    tt = np.linspace(0, dur, n); e = np.minimum(1, tt / .3) * np.minimum(1, (dur - tt) / .3)
    return (x * 0.25 + crack * rng.normal(0, 1, n) * 0.3) * e
def bubbles(dur):
    b = np.zeros(int(dur * SR))
    for _ in range(int(17 * dur)):
        s = tone(rng.uniform(300, 900), .06, d=60); i = int(rng.uniform(0, dur - .1) * SR); b[i:i + len(s)] += s[:len(b) - i]
    return b
nf = lambda m: 440 * 2 ** ((m - 69) / 12)
chords = [(57, [57, 60, 64]), (52, [56, 59, 64]), (57, [57, 60, 64]), (52, [56, 59, 64]), (50, [57, 62, 65]), (57, [57, 60, 64]), (52, [56, 59, 64]), (57, [57, 60, 64])]
pat = [0, 1, 2, 3, 2, 1]; e8 = 0.125; t = 0.0; bar = 0
while t < T - 1.5:
    root, ch = chords[bar % 8]; notes = ch + [ch[0] + 12]
    for k, p in enumerate(pat): add(pluck(nf(notes[p] + 12), 0.35), t + k * e8, 0.10)
    add(pluck(nf(root - 12), 0.6, 0.998), t, 0.18); add(pluck(nf(root - 5), 0.4), t + 3 * e8, 0.10)
    t += 6 * e8; bar += 1
for m, g in [(69, .2), (57, .2), (45, .25)]: add(pluck(nf(m), 1.5, 0.999), T - 1.5, g)
for s in ev['scenes']:
    st = s['start']
    if st > 0: add(whoosh(), st - 0.12, 0.35)
    add(popfx(), st + 0.1, 0.35)
    if s['type'] == 'ingr':
        for i in range(ev['ingredients']): add(popfx(), st + 0.38 + i * 0.2, 0.3)
    for x in s['ticks']: add(tone(1568, .12, d=30), st + x, 0.18); add(tone(2093, .12, d=30), st + x + .05, 0.12)
    if s['sfx'] == 'sizzle': add(sizzle(s['dur'] - .6), st + .4, 0.45)
    if s['sfx'] == 'bubble': add(bubbles(s['dur'] - .6), st + .3, 0.25)
    if s['type'] == 'taste':
        add(tone(1318, 1.2, d=3) + 0.5 * tone(1976, 1.2, d=4), st + 1.5, 0.35)
        for i in range(6): add(tone(2637 + i * 200, .15, d=25), st + 1.7 + i * .08, 0.12)
        add(popfx(), st + 2.2, 0.4)
out = out[:int(T * SR)]; out /= max(1e-9, np.abs(out).max())
# voz con IA (opcional): la música y los efectos bajan cuando habla RedKid
if len(sys.argv) > 3:
    with wave.open(sys.argv[3]) as w: v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
    v = np.pad(v, (0, max(0, len(out) - len(v))))[:len(out)]
    env = np.convolve(np.abs(v), np.ones(4410) / 4410, 'same'); env = np.minimum(1, env / (env.max() * 0.15 + 1e-9))
    env = np.convolve(env, np.ones(8820) / 8820, 'same')
    out = out * (1 - 0.7 * env) * 0.55 + v
    out /= max(1e-9, np.abs(out).max())
out *= 0.85
w = wave.open(sys.argv[2], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
