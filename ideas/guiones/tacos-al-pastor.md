# Guion: Tacos al pastor caseros (sin trompo)
slug: `tacos-al-pastor` · Serie: **RedKid viaja: México** · Fecha: 2026-12-13
Fuente: `ideas/investigacion/tacos-al-pastor.md` · Corte de cerdo: **espaldilla** (decidido, no se reabre).

**Enfoque:** el pastor de taquería hecho en una sartén de casa. El chef italiano se horroriza con la piña
("¡en Italia eso es un crimen!")… y acaba rendido. El valor real lo pone el **doble dorado** de taquería.
Duración: 3,5 + 4,5 + **25** (pasos) + 3,5 + 2,5 = **39 s**.

---

## 1. Gancho (primer segundo)
- `tag`: `// receta mexicana · mexican recipe`
- Título: **TACOS** (negro) + **AL PASTOR** (rojo)
- Subtítulo EN: *Homemade al pastor tacos, no spit*
- Plato: `HERO.tacos_plate` (nuevo): 3 tacos en plato blanco, carne rojo-naranja con puntas tostadas,
  dados de piña amarilla, cebolla blanca, cilantro verde y medio limón. Sello rojo automático "5 PASOS".
- Por qué engancha: color rojo-naranja + piña se reconocen al instante, y "sin trompo" resuelve la duda
  de todo el que lo quiere hacer en casa.

## 2. Ingredientes (9)
| # | ES | EN | Icono |
|---|---|---|---|
| 1 | Cerdo (espaldilla) | Pork shoulder | **`pork` NUEVO** |
| 2 | Chiles y achiote | Chiles & achiote | **`chiles` NUEVO** |
| 3 | Ajo y especias | Garlic & spices | `garlic` |
| 4 | Vinagre | Vinegar | `water` |
| 5 | Piña | Pineapple | **`pineapple` NUEVO** |
| 6 | Tortillas de maíz | Corn tortillas | **`tortillas` NUEVO** |
| 7 | Cebolla | Onion | `onion` |
| 8 | Cilantro | Cilantro | `cilantro` |
| 9 | Limón | Lime | `lime` |

(La sal va en el adobo. La salsa queda fuera de la lista para no pasar de 9: se nombra en el paso 5.)

## 3. Pasos (5) — comanda

### Paso 1 · `dur` 5 · tag `el adobo`
- Título: **PREPARA EL** + **ADOBO** (14 letras) · EN: *Make the marinade*
- Acción: `make_adobo` (NUEVA, en `engine/actions_pastor.js`) · `sfx`: `sizzle`
  - 0–1,8 s: `flames` + `pan`, caen 4 chiles secos (dibujo nuevo `chile`), se voltean una vez (salto como `sear_chicken`).
  - 1,8–5 s: fundido a `bowl`; caen chiles, un ladrillito de achiote, ajo (`garlic`) y un chorro de líquido
    (`particlesFall` amarillo = vinagre/jugo de piña); remolino como en `pepiada_mix` y el interior pasa a rojo adobo (`#B8321E`).
- Comanda:
  | s | ES | EN |
  |---|---|---|
  | 0,9 | Tuesta 30 s, sin quemar | Toast 30 s, don't burn |
  | 2,5 | + achiote, vinagre, piña | + achiote, vinegar, pineapple |
  | 4,0 | Licúa y cuela | Blend & strain |

### Paso 2 · `dur` 4,5 · tag `el cerdo`
- Título: **MARINA EL** + **CERDO** (13 letras) · EN: *Marinate the pork*
- Acción: `marinate_pork` (NUEVA)
  - `board`; caen 3 filetes de cerdo crudo (dibujo nuevo `porkSlice`, rosado con veta blanca).
  - 1,3–3 s: cuchara (la de `stuff_arepa`) baña los filetes; pasan de rosado a rojo adobo.
  - 3,2 s: temporizador redondo (como el de `boil_pasta`) que marca **2 h** con un copito de nieve = nevera.
- Comanda:
  | s | ES | EN |
  |---|---|---|
  | 0,8 | Filetes de 0,5 cm | 0.5 cm slices |
  | 2,0 | Bien cubiertos | Fully coated |
  | 3,4 | 2 h en nevera (o noche) | 2 h in the fridge (or overnight) |

### Paso 3 · `dur` 5,5 · tag `a la plancha`
- Título: **A LA** + **PLANCHA** (10 letras) · EN: *Sear in batches*
- Acción: `sear_pastor` (NUEVA) · `sfx`: `sizzle`
  - `flames` + `pan` humeando (`steam` gris desde el segundo 0).
  - **Error de novato (0,2–1,2 s):** la sartén llena de filetes, sin chisporroteo, carne grisácea y una
    **X roja** grande encima. Fundido. (Si cuesta, se quita la X y queda solo el texto de la comanda.)
  - 1,3–3,5 s: solo 2 filetes; `sizzle`, se voltean y salen con bordes oscuros caramelizados.
  - 3,6 s: entran 2 rodajas de piña (dibujo nuevo `pineappleSlice`) y se doran.
  - **Humor de fusión (3,8 s):** bocadillo blanco tipo "¡toc toc!" del arepa, más ancho:
    **"¿Piña? ¡Mamma mia!"** (17 caracteres; `Lilita One` 46 px, burbuja ~420 px de ancho, a la derecha, y < 450 px no).
- Comanda:
  | s | ES | EN |
  |---|---|---|
  | 0,6 | Sartén muy caliente | Smoking hot pan |
  | 1,8 | Pocas, sin amontonar | Don't crowd the pan |
  | 3,6 | 2–3 min/lado + piña | 2–3 min per side + pineapple |
- (Línea 2 = **ERROR DE NOVATO**: llenar la sartén → la carne se cuece y sale gris.)

### Paso 4 · `dur` 5 · tag `el secreto`
- Título: **PICA Y** + **REDORA** (11 letras) · EN: *Chop & sear again*
- Acción: `chop_resear` (NUEVA) · `sfx`: `sizzle`
  - 0–2,2 s: `board` + `knife` picando rápido; los filetes se convierten en un montón de trocitos rojo-naranja
    (dibujo nuevo `pastorPile`, puede salir de `shredPile` con otro color y trozos más cuadrados).
  - 2,3–5 s: fundido a `pan` + `flames`; el montón cae a la sartén, `sizzle` fuerte, puntas que se oscurecen, `steam`.
- Comanda:
  | s | ES | EN |
  |---|---|---|
  | 0,8 | Pica fino | Chop finely |
  | 2,4 | De vuelta a la sartén | Back in the pan |
  | 3,8 | 1 min: puntas crujientes | 1 min: crispy edges |
- **🔒 SECRETO DE COCINA** (`at` 2,6): **"Doble dorado: pica y redora"** (27 caracteres) · EN: *Chop & sear again*
  — así se imita el último golpe de plancha del trompo en la taquería.

### Paso 5 · `dur` 5 · tag `a comer`
- Título: **ARMA LOS** + **TACOS** (12 letras) · EN: *Build the tacos*
- Acción: `build_tacos` (NUEVA)
  - `board`; 3 tortillas (dibujo nuevo `tortilla`) aparecen calientes con un poco de `steam`.
  - 1,0 s: cae la carne (`pastorPile` pequeño) en cada una; 2,2 s: dados de piña; 3,0 s: cebolla + cilantro con
    `particlesFall` blanco y verde (o `flecks`); 3,6 s: rodajas de `lime`.
  - 4,2–5 s: fundido a `HERO.tacos_plate` (como el final de `stuff_arepa`).
  - **Remate del humor (3,4 s):** bocadillo pequeño **"…¡Va bene!"** (el chef se rinde a la piña).
- Comanda:
  | s | ES | EN |
  |---|---|---|
  | 1,0 | Tortilla bien caliente | Warm tortilla |
  | 2,4 | Carne + piña | Pork + pineapple |
  | 3,8 | Cebolla, cilantro, salsa | Onion, cilantro, salsa |

## 4. La prueba
- `taste.say`: **"¡QUÉ CHIDO!"** (8 letras / 11 caracteres; nueva: no es "¡PERFETTO!" ni "¡QUÉ CHÉVERE!")
- `taste.sub`: *"¡Riquísimo! · So good!"*
- `taste.hold`: **`taco`** (NUEVO en `engine/chef.js`: tortilla doblada en U con carne roja y piña).
  Si en 3 intentos no queda bien: `fork`.
- Se descarta "¡ÓRALE, QUÉ CHIDO!" del informe: 18 caracteres, pasa del límite de 14.

## 5. Final
Automático: "Sígueme para más recetas".

---

## Qué hay que dibujar nuevo
Todo en `engine/props_pastor.js` (objetos) y `engine/actions_pastor.js` (acciones) + `<script>` en `index.html`.

**Objetos / iconos**
1. `porkSlice` → icono `pork`: filete rosado ondulado con veta blanca; con parámetro de color (crudo → adobo → dorado con bordes oscuros).
2. `chile` + `achiote` → icono `chiles`: 2 chiles secos granate arrugados + ladrillito naranja-rojo.
3. `pineappleSlice` (rodaja amarilla, centro y borde marrón; versión dorada) → icono `pineapple`: piña entera con corona verde.
4. `tortilla` → icono `tortillas`: pila de 3 círculos amarillo pálido con manchitas tostadas.
5. Adobo: solo un color (`#B8321E`) para el interior del `bowl` y para bañar el cerdo.
6. `pastorPile`: montón de trocitos rojo-naranja con puntas oscuras (variante de `shredPile`).
7. `HERO.tacos_plate`: 3 tacos en plato con carne, piña, cebolla, cilantro y limón.
8. `taco` para `taste.hold` en `chef.js` (si no, `fork`).
9. Bocadillo de texto ancho (el "¡toc toc!" de `griddle_arepas` con ancho según el texto).

**Acciones nuevas:** `make_adobo`, `marinate_pork`, `sear_pastor`, `chop_resear`, `build_tacos`.
**Se reutiliza:** `pan`, `flames`, `sizzle`, `steam`, `bowl`, `board`, `knife`, `particlesFall`, `flecks`,
`garlic`, `onion`, `lime`, `parsley` (cilantro), cuchara de `stuff_arepa`, temporizador de `boil_pasta`,
voltereta de `sear_chicken`, remolino de `pepiada_mix`, fundido final de `stuff_arepa`.

## Comprobación de originalidad (ADN.md)
1. **Comanda de cocina** con los 5 pasos tachados en rojo. ✔
2. **Chef RedKid** italiano en todas las escenas. ✔
3. **Bilingüe** ES grande / EN pequeño en todo el texto. ✔
4. **La prueba final** con frase mexicana nueva: "¡QUÉ CHIDO!". ✔
5. **🔒 Secreto de cocina**: doble dorado (paso 4). ✔
6. **Fusión con gracia**: "¿Piña? ¡Mamma mia!" → "…¡Va bene!". ✔
7. **Error de novato**: sartén amontonada = carne gris (paso 3). ✔
8. **Receta real**: cantidades y tiempos del informe (pendiente del visto bueno del creador; marcado "sin verificar"). ✔
→ 8 elementos (mínimo 3). Pasa.

## Notas para quien lo anime
- Bocadillos fuera de la zona del título (y > 450 px) y sin tapar la sartén: van a la derecha, arriba del chef.
- El sello del secreto sale en y = 500 como en el arepa; el bocadillo del paso 4 no existe para no chocar con él.
- Al revisar `--preview`: la carne tiene que leerse como "carne roja con puntas tostadas", no como salsa.
