# Fábrica RedKid — voz para el formato 3D "orden de cocina".
#   python3 tools/voz3d.py engine3d/ordenes/receta.json salida.wav tiempos.json
# Reutiliza los sintetizadores de voz.py (Piper, o Azure con acento si hay clave) y guarda la duración real de cada frase
# para que los subtítulos y la boca del chef vayan sincronizados.
import json, os, sys, wave
import numpy as np
orden_path, out_wav, out_json = sys.argv[1:4]
orden = json.load(open(orden_path))
ROOT = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(ROOT, 'voz.py'), encoding='utf-8').read()
src = src[:src.index("if not USE_AZURE and not os.path.exists(VOICE)")]
src = src.replace("recipe = json.load(open(sys.argv[1])); ev = json.load(open(sys.argv[2])); out_wav = sys.argv[3]", "")
src = src.replace("voz = recipe.get('voz')\nif not voz: sys.exit('La receta no tiene \"voz\"')", "")
g = {'__file__': os.path.join(ROOT, 'voz.py'), 'recipe': {'acento': orden.get('acento', 'es-US')}}
exec(compile(src, 'voz.py', 'exec'), g)
if not g['USE_AZURE'] and not os.path.exists(g['VOICE']): sys.exit('Falta la voz: ejecuta  bash tools/instalar_voz.sh')
SR = g['SR']; total = orden['total']; track = np.zeros(int(total * SR) + SR); tiempos = []
for l in orden['voz']:
    room = l['dur']; ls = 1.0; sig = g['synth'](l['texto'], ls)
    while len(sig) / SR > room and ls > 0.72:
        ls = max(0.72, ls * room / (len(sig) / SR) * 0.98); sig = g['synth'](l['texto'], ls)
    if len(sig) / SR > room: sig = sig[:int(room * SR)]; sig[-2000:] *= np.linspace(1, 0, 2000)
    i = int((l['t'] + orden.get('intro', 0)) * SR); track[i:i + len(sig)] += sig; tiempos.append(round(len(sig) / SR, 3))
    print(f"{l['t']:5.1f}s  {len(sig)/SR:4.1f}/{room:.1f}s  x{1/ls:.2f}  {l['texto']}")
track = track[:int(total * SR)]; track = track / max(1e-9, np.abs(track).max()) * 0.95
with wave.open(out_wav, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((track * 32767).astype(np.int16).tobytes())
json.dump(tiempos, open(out_json, 'w'))
