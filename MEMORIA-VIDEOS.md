# Memoria de videos para negocios (RedKid Media)

Reglas que el creador fue dando. Se leen al empezar cada sesión (CLAUDE.md apunta aquí).
Cuando el creador dé una regla nueva, **agrégala aquí** en la sección que toque, con la fecha.

## Estilo de cámara (2026-12-16)
- **Acercamientos con enfoque**, como en el reel de referencia: la cámara se acomoda y entra con decisión hacia lo que importa
  (el motor, las manos del trabajador, la pieza terminada), se detiene a mostrar el trabajo y pasa al siguiente punto. Nada de solo un movimiento lento.
- Cada toma termina **más cerca** de lo que empezó; cada corte va un paso más adentro: general → trabajo → manos → resultado.
- Nunca repetir una imagen que ya se vio (dos clips que empiezan igual se sienten lentos).
- Primero se hacen **fotos fijas** de cada detalle (motor, manos, pieza) y después se animan; la IA no inventa bien un detalle que la imagen no tiene.
- La IA hace el movimiento suave; en edición se agregan el acercamiento rápido (máx. 1.12–1.20x), el enfoque que se aclara, los cortes y los textos.
- Cortar antes de que la IA deforme manos o herramientas (revisar los últimos 0.5 s de cada clip).

- **Una sola toma continua** cuando se pueda (2026-12-16): la cámara no corta en medio; sigue bajando/avanzando por la misma escena.
- **Estilo "tour" (2026-12-16):** el video recorre el producto como una visita guiada, parada por parada
  (ej. bote: motor → detalles del trabajo → hélice → casco). En cada parada el objeto se **ilumina**: resplandor cálido, una banda de luz que lo barre y una estrellita
  de brillo, con una etiqueta corta en inglés (ENGINE, PROPELLER, HULL...) subrayada en turquesa y un "tic" suave.
  **Nada de recuadros ni esquinas** alrededor de los objetos (el creador los pidió quitar el 2026-12-16). Mostrar lo bonito: brillo del metal, reflejos, acabado.
  Sirve igual para otros negocios (otro motor, otro producto): se cambian las paradas, la idea es la misma. Herramienta: `selecciones` en `tools/bote_v2.py`.
- **Zoom que entra y sale sin cortar (2026-12-16):** la cámara entra con zoom al detalle (motor brillando, manos), se queda un momento
  y vuelve a abrir para mostrar el conjunto, todo en la misma toma. Herramienta: `zooms` en `tools/bote_v2.py`.
- Darle "picante": rampas de velocidad (rápido entre paradas, lento en lo importante), acercamiento rápido con golpe suave, destello de sol.

## Colores (siempre, en todos los videos)
- **Regla 60-30-10 obligatoria** en todo lo que se agrega: 60% neutro (azul marino/oscuro), 30% arena/blanco, 10% acento (turquesa en marinas).
  Marcadores, etiquetas, letreros y tarjeta final usan solo esa paleta; el acento va en una sola palabra o detalle por letrero.

## Sonido (2026-12-16)
- **Nada de música tropical o infantil.** Para marinas, playa y negocios de Florida: **ambiente de atardecer** (olas, aves, fondo suave sin ritmo).
- El sonido **sube cada vez que la cámara se acerca** (cada toma entra más baja y crece) y baja un poco en cada corte.
- Un sonido real del trabajo (clics de llave, herramienta) suave por debajo; golpes y barridos muy discretos.
- Volumen final: -16 LUFS, pico real ≤ -1.5 dB.

## Textos (2026-12-16)
- Los videos de muestra **no mencionan IA**: solo una etiqueta "SAMPLE".
  (Si algún día se publica en redes, respetar la regla de cada plataforma sobre etiquetar contenido hecho con IA.)
- Una idea por letrero, 3–4 palabras, en inglés. Las tomas le hablan al cliente del negocio; solo la tarjeta final le habla al dueño.
- Colores 60-30-10 (azul marino · arena/blanco · turquesa u otro acento), y fuera de la zona de botones (abajo ~330 px, derecha ~140 px).

## Herramientas y costos (Higgsfield, plan Plus)
- Conectado por el conector de Higgsfield (no por clave). Fotos: `gpt_image_2_6` (~1.75 créditos). Video: Kling 4.5 (~12.5 créditos 5 s; mejor para manos
  y tomas con varios acercamientos), Seedance 2.5 (~35 créditos 5 s a 720p; cámara suave). Música/ambiente: ElevenLabs Music v2.5 (~2 créditos 15 s).
- Siempre calcular el costo antes de generar y decirlo. Si un solo paso pasa de ~60 créditos, preguntar primero.
- Montaje: `tools/bote_v2.py plan.json salida.mp4` (tomas, títulos, acercamientos, ambiente que sube, tarjeta final). Ejemplo de plan en el chat del bote.

## Forma de trabajar
- Antes de mandar un video al creador, pasarlo por el agente **revisor-video**. Para un video nuevo, pedir plan al agente **director-anuncios**.
- Correos a clientes: si el creador dice "muéstramelo", **no se envía** hasta que diga "envíalo".
- **Primer mensaje = primera impresión:** el primer texto o correo lleva el video adjunto Y la oferta (primer video real gratis, sin compromiso). Los precios en dólares van solo en la propuesta (PDF), nunca en el texto.
- **Oferta de inicio (botes, desde 2026-12-16):** primer video real GRATIS, sin compromiso; si sigue, plan Basic $450/mes. Se configura en la propuesta con textos precio, precio_sub, oferta, items, bonus, planes_titulo.
- Hablar con el creador en español; todo lo que ve el cliente, en inglés.
- El repositorio es **público**: aquí no van teléfonos, correos ni datos de clientes (eso vive en `out/`, que no se sube).

## Gancho y sonidos reales (2026-12-16)
- Todo video abre con un **gancho**: ~0.9 s del mejor momento y un "rebobinado" rápido (desenfoque vertical + whoosh suave) al inicio. Plan: `gancho`.
- **Sonidos reales** de Epidemic Sound vía Higgsfield (search_sound_effects / download_sound_effect): herramienta del oficio (pulidora, llave de trinquete) + agua del muelle, debajo del ambiente. Plan: `sfx`. La licencia pide **una descarga por pista y por video** (nunca reusar el archivo de otro video). Se guardan en `out/sfx/<cliente>/`.
