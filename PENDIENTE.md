# Pendiente (para seguir en una sesión nueva)

## Nuevo rubro: talleres de botes (2026-12-16)
- Muestra hecha con Higgsfield (`tools/bote_v2.py` + plan JSON): acercamientos con enfoque, ambiente de atardecer, etiqueta "SAMPLE". Los videos viven en `out/bote/` (no se suben).
- Fotos de detalle listas sin usar (manos con llave, hélice al atardecer) para una versión 3.
- Lista de 10 talleres de botes y paquete del primero (video con su nombre, carta, propuesta y mensajes) en `out/ventas/botes/` (no se sube).
- Envío programado: jueves 17-dic 8:00 am (mensaje de texto) y, si no responden, martes 5-ene 8:00 am (segunda oportunidad). Hay recordatorios; enviar solo con "envíalo". Evitar del 22-dic al 2-ene.
- Muestras para 2 talleres más (motor/hélice con "40 years", y pulido de casco espejo) con carta, propuesta y mensajes, en `out/ventas/botes/`. Precio solo en la propuesta, nunca en el mensaje.
- **Respaldo permanente** (privado, no en git): artifact "Archivo RedKid Media" (https://claude.ai/artifact/7rkVoAzrp66SVqb4emZA7d), con videos, PDFs y mensajes de todos los clientes. Se arma con un script en el scratchpad que copia a `out/archivo/`.
- Talleres hidráulicos: 2 correos enviados el 2026-12-15; seguimiento en 2–3 días; a uno le falta el correo. Esperando respuesta del primer cliente.

## Cliente: taller de cilindros hidráulicos (todo en inglés)
Entregado en `entregas/cliente-hidraulica/`: animación 3D (38 s), reel antes/después (16 s), cilindro que se arma solo (10 s), propuestas PDF sin teléfono.
Página web (copia en `sitio/`, teléfono oculto): artifact "RedKid Media" (https://claude.ai/artifact/NutUcJ1Kz3qsWCkUa1tbhh). El creador comparte el enlace.

## En curso: video "proceso real" (~32 s, vertical, Blender 5 + Cycles)
Escenas en `tools/taller3d/` (base común: `comun.py`, regla 60-30-10):
1. `escena_fuga_desarmado.py` — 225 cuadros: fuga de aceite + desarmado.
2. `escena_inspeccion_brunido.py` — 240 cuadros: láser de medición + bruñido del barril.
3. `escena_cromo_sellos.py` — 225 cuadros: pulido/cromado en torno + sellos nuevos.
4. `escena_armado_prueba.py` — 270 cuadros: armado + prueba de presión (manómetro 3000 PSI). Lista.
Estado: 1 terminada y revisada; 4 terminada (render final en curso al cerrar la sesión); 2 y 3 hechas por agentes, revisar con `-- --prueba --frames N` antes del render final.

Faltan: render final de cada escena (`-- --res 1080 --muestras 16`, ~13 s por cuadro), voz en inglés (Azure en-US-AndrewNeural),
música/sonidos (`tools/audio_ensamble.py` como base), textos y montaje (`tools/post_ensamble.py` como base), y cambiarlo en la página web.
Guion de voz propuesto: "Is your hydraulic cylinder leaking?" · "We take it apart, piece by piece." · "Every part is measured. Every scratch, found." ·
"The barrel is honed to a perfect finish." · "The rod is polished and re-chromed, like new." · "New seals, the exact size." ·
"Then it's rebuilt... and pressure tested. Zero leaks." · "Hydraulic cylinder repair. Get a quote today."

## Instalar al empezar una sesión nueva (se borra al cerrar)
```
python3.13 -m venv /opt/bpyenv && /opt/bpyenv/bin/pip install bpy fonttools brotli pillow
python3.12 -m venv /opt/herramientas && /opt/herramientas/bin/pip install faster-whisper auto-editor scenedetect opencv-python-headless "rembg[cpu]"
```
Whisper necesita permiso para huggingface.co.

## Otros pendientes
- Poner el repositorio en privado (GitHub → Settings → Danger Zone → Change visibility); luego subir las propuestas con teléfono.
- Nombre de la empresa del cliente para la portada de la propuesta; confirmar precios.
- Videos de arepa (VE) y pollo Alfredo (IT) después de aprobar los tacos.
