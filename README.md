# 🍳 Fábrica RedKid

Fábrica de videos de recetas animadas con **RedKid**, el chef italiano panzón.
Cada video es un archivo de receta (`recipes/*.json`) y la fábrica lo convierte en un
video vertical **1080×1920** (TikTok, Reels, Shorts), con textos en **español e inglés**,
música y efectos de sonido.

## Videos que ya hay
| Receta | Archivo | Duración |
|---|---|---|
| Pollo Alfredo | `recipes/pollo-alfredo.json` | 37 s |
| Arepa Reina Pepiada | `recipes/arepa-pepiada.json` | 42,5 s |

## Instalar (una sola vez)
Necesitas **Node.js 18+**, **Python 3 con numpy** y **ffmpeg**.
```bash
npm install                  # instala Playwright
npx playwright install chromium
pip install numpy
```
(Puedes pedirle a Claude Code: *"prepárame Node, Python con numpy y ffmpeg para esta carpeta"*.)

## 🎙️ Voz con IA
Los videos llevan narración con voz de IA (Piper, código abierto, voz en español "carlfm" de dominio público).
Se instala una vez con `bash tools/instalar_voz.sh` (Linux) o `pip install piper-tts` (Mac/Windows, con `PIPER_BIN=piper`).
El texto de cada escena va en el campo `voz` de la receta. Para generar sin voz: añade `--sin-voz`.
Si un día quieres una voz más realista (por ejemplo ElevenLabs, de pago), solo hay que cambiar `tools/voz.py`.

## Hacer un video
```bash
node tools/render.js recipes/arepa-pepiada.json --preview   # hoja de fotogramas para revisar
node tools/render.js recipes/arepa-pepiada.json             # video final -> out/arepa-pepiada.mp4
```

## 🤖 El equipo de agentes (tu "mejor versión")
Abre esta carpeta en Claude Code y escribe:
- **`/nuevo-video tacos al pastor`** → el equipo investiga, decide, dibuja, revisa y deja el video y la descripción listos.
- **`/semana`** → planifica y produce 3 videos de la semana con su calendario.

| Agente | Qué hace |
|---|---|
| `investigador` | Elige la receta y la investiga (versión auténtica, secreto de cocina, error de novato) |
| `director` | Decide el gancho y el enfoque, y comprueba la originalidad con `ADN.md` |
| `chef-guionista` | Escribe el archivo `recipes/<receta>.json` |
| `animador` | Dibuja en el motor lo que falte (objetos, acciones, iconos) |
| `revisor` | Control de calidad con `REGLAS.md`; aprueba o manda corregir |
| `productor` | Descripción, hashtags, guion de voz, calendario y registro de resultados |

Cómo piensan: `MENTE.md`. Qué nos hace originales: `ADN.md`. Ideas pendientes: `ideas/backlog.md`.
Solo te preguntan si hay una duda de cocina real, si hay que gastar dinero o si hay que publicar.

## Hacer una receta NUEVA a mano con Claude Code
Abre esta carpeta en Claude Code y escribe, por ejemplo:
> Lee REGLAS.md y haz el video de RedKid de **tacos al pastor**.

Claude crea `recipes/tacos-al-pastor.json`, dibuja las acciones que falten en
`engine/actions_*.js`, revisa la vista previa según las reglas y genera el video.

## Cómo está hecha
```
engine/
  index.html          página que dibuja el video (canvas)
  core.js             colores, utilidades, fondo, título y lista de pasos
  chef.js             el chef RedKid (poses: point, wave, taste, kiss)
  props.js            objetos: sartén, olla, tabla, cuchillo, plato de pasta...
  props_arepa.js      objetos: arepa, budare, bowl, aguacate, mayonesa...
  scenes.js           escenas comunes: gancho, ingredientes, paso, prueba, final + iconos
  actions_alfredo.js  animaciones de los pasos del pollo Alfredo
  actions_arepa.js    animaciones de los pasos de la arepa
recipes/              una receta = un video
tools/render.js       renderiza fotograma a fotograma y une todo con ffmpeg
tools/audio.py        música (tarantela) + efectos sincronizados
out/                  aquí salen los videos (no se guarda en git)
```
La música es generada por código y es libre de derechos. En TikTok o Instagram
conviene cambiarla por un audio en tendencia dentro de la app.
