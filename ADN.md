# ADN RedKid — lo que nos hace originales

El formato "personaje animado + textos que aparecen" lo usa mucha gente: es un género,
no es de nadie. Lo que hace que RedKid **no se parezca a nadie** es esto, y **cada video
tiene que tener al menos 3 de estos elementos**:

## Sellos visuales (ya están en el motor)
- **La comanda de cocina**: los pasos salen en un ticket de comanda ("COMANDA #01 · MESA RK")
  sujeto con un imán, y se tachan con boli rojo como en el pase de una cocina real.
- **El chef RedKid**: italiano, panzón, bigote rizado, gorro con "RK". Siempre el mismo.
- **Bilingüe siempre**: español grande, inglés pequeño.
- **La prueba final**: el chef prueba el plato y suelta una frase del país de la receta
  ("¡Perfetto!", "¡Qué chévere!", "¡Órale, qué rico!"…). Nunca se repite la misma frase seguida.

## Sellos de contenido (los pone el equipo de agentes)
1. **"Secreto de cocina"**: un truco real de restaurante por video (ej.: "las arepas suenan
   huecas cuando están listas", "guarda el agua de la pasta"). Sale con la etiqueta **🔒 SECRETO DE COCINA**.
2. **Fusión con gracia**: un chef italiano cocinando comida latina (y al revés). El humor
   viene de ahí: le encanta, se sorprende, intenta decir palabras en español.
3. **"Error de novato"**: de vez en cuando, el chef enseña el error típico y cómo evitarlo.
4. **Recetas reales y probadas**: tiempos y cantidades de verdad. Si el creador tiene su
   propia versión de la receta (de su trabajo o de su familia), esa va primero.

## Series fijas (para que la gente vuelva)
- **"RedKid viaja"**: una receta de un país latino cada semana (Venezuela, México, Colombia, Perú…).
- **"Secretos de la cocina"**: videos de 15–20 s con un solo truco profesional.
- **"Lo pidieron ustedes"**: recetas que piden en los comentarios.

## Prohibido (para no parecer copia)
- Copiar guiones, frases, personajes, colores o música de otros creadores.
- Videos sobre "cómo hacer videos con IA" o "gana dinero con IA": RedKid es de **cocina**.
- Marcas o logos de otros en los dibujos.

## Formato 3D "La Orden" (desde dic-2026, motor en engine3d/)
Formato propio, nada que ver con otros creadores:
1. **Entra la orden**: la impresora térmica del pase escupe el ticket (ORDEN #, MESA, platos, notas).
2. **¡Oído!**: RedKid (chef joven, bandana roja, chaqueta negra con vivos rojos, pecas, guantes negros) arranca el ticket, lo lee y lo cuelga en el riel.
3. **POV**: las manos del espectador hacen la receta (mise en place con etiquetas ES/EN, adobo, picar).
4. **Planos de cine**: sartén de cerca, error de novato en rojo, sello "SECRETO", emplatado cenital.
5. **¡Servicio!**: plato al pase bajo las lámparas de calor, campana, ticket al pincho.
6. **El mesero se lo lleva**: entra su brazo, toma el plato "→ MESA X" y RedKid dice buen provecho.
7. **Cierre**: logo RedKid + "¿QUÉ ORDEN COCINO AHORA? Comenta la receta que quieres ver" + SÍGUEME + "PRÓXIMA ORDEN #0X → ?".
**País de la receta** (campo `pais` en engine3d/ordenes/X.json, ver engine3d/paises.js): las letras usan los colores de su bandera y el chef se viste como en esa cocina (MX taquero: filipina blanca, delantal de sarape, paliacate; IT: chaqueta blanca, gorro alto, pañuelo tricolor; VE: arepera con gorra tricolor).
Siempre visibles: chip del ticket arriba a la izquierda y cronómetro de la orden arriba a la derecha.
Letras: Unbounded (títulos), Archivo Black (subtítulos palabra a palabra), IBM Plex Mono (tickets/etiquetas).
Sonido: lo-fi de cocina propio (tools/audio3d.py) + impresora, campana, chisporroteo, cuchillo.
Producción: `python3 tools/voz3d.py engine3d/ordenes/X.json out/voz.wav out/tiempos.json` →
`TIEMPOS=out/tiempos.json node engine3d/render3d.js "orden.html?o=X" --video 41 out/X-video.mp4` →
`python3 tools/audio3d.py engine3d/ordenes/X.json out/voz.wav out/mezcla.wav` → unir con ffmpeg (loudnorm I=-16).

### Humor y "momentos" de cada orden (obligatorio desde la orden #07)
- **La Mesa 4**: el cliente más exigente de la casa. Es personaje fijo de la serie: abre el video ("la más exigente de la casa"),
  manda un ticket de "¿¡YA MERO!?" a mitad de la receta y al final pide "¿¡OTRAS 3!?" (RedKid, resignado: "...¡Oído!").
- **Un accidente real de cocina** por video, con lección útil (orden #07: la piña cae al piso → "¿Regla de los 5 segundos? ¡NO EXISTE!").
  Ideas para las siguientes: se quema la primera arepa, se corta la salsa, se pasa la pasta, olvida la sal y la Mesa 4 lo nota.
- **Zoom dramático a la cara** de RedKid (susto, gota de sudor, la música se corta en seco) y estallidos de cómic con los colores del país.
- Los chistes nunca se burlan de una nacionalidad ni usan estereotipos: el humor sale de la cocina y de la Mesa 4.

### Regla de color 60-30-10 (para llamar la atención)
- **60 % neutro**: la cocina (blanco, negro, acero). Descansa la vista.
- **30 % color del país**: tira LED, letrero de neón "RedKid · TAQUERÍA/TRATTORIA/AREPERA", ingredientes en los subtítulos.
- **10 % acento**: rojo para errores/peligro, dorado para secretos y momentos clave (¡Oído!, ¡Servicio!, sígueme).
- La palabra que se está diciendo salta con un recuadro de color; las palabras clave se definen en `palabras` del JSON de la orden.
- Cortes con barrido de la bandera, barra de progreso con la bandera arriba y la imagen un poco más saturada para que la comida "salte".

### RedKid es un chef SIN CARA (decisión del creador, dic-2026)
- Estilo canal profesional: el cuadro corta en el cuello (función `camTB` en orden.html). Nunca se ve la cabeza.
- Uniforme detallado: filipina con tela de sarga, bordado "RedKid · CHEF", botones discretos, trapo al hombro, mandil de lona oscura con franja del país y tirantes de cuero, guantes negros.
- Las reacciones se hacen con el cuerpo: manos arriba (incredulidad), dedo que dice "no", hombros caídos, pulgar arriba, golpe en la mesa al decir "¡Oído!".

## Logo / letrero (fijo)
- "El Chef RedKid": letras de **madera clara tipo rodillo** con el **neón como línea de contorno** alrededor (rojo del país en RedKid, acento en "El Chef").
- La R está hecha de utensilios: cuchillo (palo), cucharón (panza), batidor (pata).
- La regla 60-30-10 aplica siempre, en todo.
