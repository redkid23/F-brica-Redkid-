# Reglas RedKid (para Claude Code)

Lee también MENTE.md (cómo decidir) y ADN.md (originalidad).

Sigue estas reglas cada vez que crees o cambies un video.

## Marca
- El protagonista es siempre **RedKid**: chef italiano panzón, bigote rizado, gorro con "RK",
  pañuelo rojo. No cambies su diseño (`engine/chef.js`) salvo que el usuario lo pida.
- Colores: crema `#FBF3E8`, tinta `#1D1D1F`, rojo `#E0312B`. Tipos: Anton (títulos), Lilita One (marca), Inter (inglés).
- Todo texto va **en español (grande) + inglés (pequeño)**.

## Estructura de cada video (la pone el motor solo)
1. **Gancho (3,5 s)**: nombre de la receta + plato terminado + "N PASOS". Tiene que enganchar en el **primer segundo**.
2. **Ingredientes (4,5 s)**: máximo **9**, cada uno con icono de `ICON` en `engine/scenes.js`.
3. **Pasos**: entre **4 y 6**, de **4–6 s** cada uno, con **3 puntos** en la comanda (`check`), cada uno con su segundo de aparición. Al menos un paso lleva `secreto` (sello SECRETO DE COCINA, texto ≤ 32 letras).
4. **La prueba (3,5 s)**: frase corta del chef (`taste.say`, ≤ 14 letras) y qué sostiene (`taste.hold`: `fork` o `arepa`, o una nueva).
5. **Final (2,5 s)**: "Sígueme para más recetas".
- Duración total ideal: **35–45 s**.

## Voz
- Cada receta lleva `voz`: `hook`, `ingr`, `steps` (una frase por paso), `taste` y `outro`.
- Frases cortas, habladas y naturales: lo que se ve en esa escena. Números escritos con letra ("dos horas", no "2 h").
- Cada frase debe caber en su escena: `tools/voz.py` acelera como máximo 1,4x; si la recorta, acórtala.

## Receta nueva
1. Crea `recipes/<slug>.json` copiando el formato de `recipes/arepa-pepiada.json`.
2. Para cada paso, reutiliza una acción que ya exista (`ACT.*`) o crea una nueva en
   `engine/actions_<receta>.js` (y añade su `<script>` en `engine/index.html`). Objetos nuevos van en `engine/props_<tema>.js`.
3. Los iconos de ingredientes que falten se añaden a `ICON` en `engine/scenes.js`.
4. Crea un `HERO.<nombre>` con el plato terminado para el gancho.
5. Las animaciones se dibujan en función del tiempo (`lt`), nunca con estado guardado,
   para que cualquier fotograma se pueda dibujar solo.
6. La receta tiene que ser **real y correcta** (tiempos, cantidades, técnica). Si dudas, pregunta al usuario: él trabaja en cocina.

## Revisión (obligatoria antes de entregar)
Ejecuta `node tools/render.js recipes/<slug>.json --preview`, mira la hoja y corrige hasta que:
- [ ] Nada tapa el **título** ni la zona de arriba (y < 450 px) salvo el propio título.
- [ ] Los iconos no tapan los nombres de los ingredientes.
- [ ] Ningún texto de la lista se sale de su tarjeta ni toca al chef.
- [ ] La comida se reconoce a primera vista.
- [ ] El chef no tapa la acción principal.
- [ ] No hay errores en la consola (el render se para si los hay).
Después genera el video final y revisa unos fotogramas del `.mp4`.

## Nunca
- Usar marcas, logos o personajes de otros (escribe "harina de maíz", no el nombre de una marca).
- Prometer resultados ("hazte viral", "gana dinero") en los textos del video.
