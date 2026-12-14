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


# --- Voces neurales con acento de cada país (Azure Speech). Se usan si hay clave; si no, Piper. ---
# Clave: variable AZURE_SPEECH_KEY (+ AZURE_SPEECH_REGION, p. ej. eastus). Cambia las voces aquí si quieres.
VOCES = {
    'es-MX': 'es-MX-JorgeNeural', 'es-VE': 'es-VE-SebastianNeural', 'es-CO': 'es-CO-GonzaloNeural',
    'es-PE': 'es-PE-AlexNeural', 'es-AR': 'es-AR-TomasNeural', 'es-CL': 'es-CL-LorenzoNeural',
    'es-DO': 'es-DO-EmilioNeural', 'es-CU': 'es-CU-ManuelNeural', 'es-PR': 'es-PR-VictorNeural',
    'es-ES': 'es-ES-AlvaroNeural', 'es-US': 'es-US-AlonsoNeural',
    'it-IT': 'it-IT-GiuseppeMultilingualNeural',   # italiano hablando español: acento del chef
    'en-US': 'en-US-AndrewNeural',                 # inglés (clientes de EE. UU.)
}
ACENTO = recipe.get('acento', 'es-US')
AZ_KEY = os.environ.get('AZURE_SPEECH_KEY'); AZ_REGION = os.environ.get('AZURE_SPEECH_REGION', 'eastus')
USE_AZURE = bool(AZ_KEY) or os.environ.get('VOZ_PROVEEDOR') == 'azure'

def synth_azure(text, rate):
    import urllib.request, html
    voice = VOCES.get(ACENTO, VOCES['es-US'])
    lang = 'es-ES' if voice.startswith('it-IT') else ACENTO
    ssml = (f"<speak version='1.0' xml:lang='{lang}' xmlns='http://www.w3.org/2001/10/synthesis'><voice name='{voice}'>"
            f"<lang xml:lang='{lang}'><prosody rate='{int(round((rate - 1) * 100)):+d}%'>{html.escape(text)}</prosody></lang></voice></speak>") if voice.startswith('it-IT') else \
           (f"<speak version='1.0' xml:lang='{lang}' xmlns='http://www.w3.org/2001/10/synthesis'><voice name='{voice}'>"
            f"<prosody rate='{int(round((rate - 1) * 100)):+d}%'>{html.escape(text)}</prosody></voice></speak>")
    req = urllib.request.Request(f'https://{AZ_REGION}.tts.speech.microsoft.com/cognitiveservices/v1', data=ssml.encode(), method='POST',
        headers={'Content-Type': 'application/ssml+xml', 'X-Microsoft-OutputFormat': 'riff-24khz-16bit-mono-pcm',
                 'Ocp-Apim-Subscription-Key': AZ_KEY or 'clave-inyectada-por-el-proxy', 'User-Agent': 'fabrica-redkid'})
    with tempfile.TemporaryDirectory() as d:
        raw = os.path.join(d, 'a.wav'); fx = os.path.join(d, 'fx.wav')
        import time, urllib.error
        for intento in range(6):   # el plan gratis (F0) limita peticiones por minuto: espera y reintenta
            try: open(raw, 'wb').write(urllib.request.urlopen(req, timeout=60).read()); break
            except urllib.error.HTTPError as e:
                if e.code != 429 or intento == 5: raise
                time.sleep(10 * (intento + 1))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-af', 'highpass=f=70,acompressor=threshold=-20dB:ratio=2.5,silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse',
                        '-ar', str(SR), '-ac', '1', fx], check=True)
        with wave.open(fx) as w: return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768

def synth(text, length_scale):
    if USE_AZURE: return synth_azure(text, 1 / length_scale)
    return synth_piper(text, length_scale)

def synth_piper(text, length_scale):
    with tempfile.TemporaryDirectory() as d:
        raw = os.path.join(d, 'v.wav'); fx = os.path.join(d, 'fx.wav')
        cmd = [PIPER, '-m', VOICE, '-f', raw, '--length_scale', str(length_scale), '--sentence_silence', '0.15']
        subprocess.run(cmd, input=text.encode(), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # carácter de RedKid: un pelín más grave y cálido, limpio y con presencia
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-af',
            'asetrate=16000*0.94,aresample=44100,atempo=1.0638,highpass=f=80,equalizer=f=200:t=q:w=1:g=2,equalizer=f=3000:t=q:w=1:g=3,acompressor=threshold=-18dB:ratio=3,silenceremove=start_periods=1:start_threshold=-45dB',
            '-ar', str(SR), '-ac', '1', fx], check=True)
        with wave.open(fx) as w: return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768

if not USE_AZURE and not os.path.exists(VOICE): sys.exit('Falta la voz: ejecuta  bash tools/instalar_voz.sh')
print('Voz:', f'Azure {VOCES.get(ACENTO)} ({ACENTO})' if USE_AZURE else 'Piper carlfm (sin acento regional)')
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
