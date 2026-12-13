# Fábrica RedKid — voz con IA (Piper). Genera la pista de narración sincronizada con las escenas.
#   python3 tools/voz.py receta.json eventos.json salida.wav
import json, os, subprocess, sys, tempfile, wave
import numpy as np
SR = 44100
ROOT = os.path.dirname(os.path.abspath(__file__))
PIPER = os.environ.get('PIPER_BIN', os.path.join(ROOT, 'voz', 'piper', 'piper'))
VOICE = os.environ.get('PIPER_VOICE', os.path.join(ROOT, 'voz', 'es-carlfm-x-low.onnx'))
recipe = json.load(open(sys.argv[1])); ev = json.load(open(sys.argv[2])); out_wav = sys.argv[3]
voz = recipe.get('voz')
if not voz: sys.exit('La receta no tiene "voz"')
if not os.path.exists(VOICE): sys.exit('Falta la voz: ejecuta  bash tools/instalar_voz.sh')

def synth(text, length_scale):
    with tempfile.TemporaryDirectory() as d:
        raw = os.path.join(d, 'v.wav'); fx = os.path.join(d, 'fx.wav')
        cmd = [PIPER, '-m', VOICE, '-f', raw, '--length_scale', str(length_scale), '--sentence_silence', '0.15']
        subprocess.run(cmd, input=text.encode(), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # carácter de RedKid: un pelín más grave y cálido, limpio y con presencia
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-af',
            'asetrate=16000*0.94,aresample=44100,atempo=1.0638,highpass=f=80,equalizer=f=200:t=q:w=1:g=2,equalizer=f=3000:t=q:w=1:g=3,acompressor=threshold=-18dB:ratio=3,silenceremove=start_periods=1:start_threshold=-45dB',
            '-ar', str(SR), '-ac', '1', fx], check=True)
        with wave.open(fx) as w: return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768

texts = {'hook': voz['hook'], 'ingr': voz['ingr'], 'taste': voz['taste'], 'outro': voz['outro']}
total = ev['total']; track = np.zeros(int(total * SR) + SR); step_i = 0; report = []
for s in ev['scenes']:
    if s['type'] == 'step': text = voz['steps'][step_i]; step_i += 1
    else: text = texts[s['type']]
    lead = 0.15 if s['type'] in ('hook',) else 0.25
    room = s['dur'] - lead - 0.2
    ls = 1.0; sig = synth(text, ls)
    while len(sig) / SR > room and ls > 0.72:          # si no cabe, habla un poco más rápido
        ls = max(0.72, ls * room / (len(sig) / SR) * 0.98); sig = synth(text, ls)
    if len(sig) / SR > room: sig = sig[:int(room * SR)]; sig[-2000:] *= np.linspace(1, 0, 2000)
    i = int((s['start'] + lead) * SR); track[i:i + len(sig)] += sig
    report.append(f"{s['type']:6} {len(sig)/SR:4.1f}s / {s['dur']:.1f}s  (velocidad {1/ls:.2f}x)  {text}")
track = track[:int(total * SR)]
track = track / max(1e-9, np.abs(track).max()) * 0.95
with wave.open(out_wav, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((track * 32767).astype(np.int16).tobytes())
print('\n'.join(report))
