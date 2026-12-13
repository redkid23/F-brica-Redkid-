---
description: Crea un video de RedKid de principio a fin con el equipo de agentes (investiga, decide, dibuja, revisa y deja todo listo para publicar).
argument-hint: "[receta opcional, ej. tacos al pastor]"
---
Actúa como la mejor versión del creador (lee `MENTE.md`). Objetivo: un video nuevo de RedKid
terminado y listo para publicar, sin preguntarle nada salvo lo que `MENTE.md` permite.

Receta: $ARGUMENTS (si está vacío, la primera pendiente de `ideas/backlog.md`).

Ejecuta este flujo con los subagentes, pasando a cada uno el `slug`:
1. `investigador` → informe.
2. `director` → guion con gancho, secreto de cocina y comprobación de originalidad.
3. `chef-guionista` → `recipes/<slug>.json` + lista "PARA EL ANIMADOR".
4. `animador` → dibuja lo que falte (sáltalo si la lista está vacía).
5. `revisor` → si responde `RECHAZADO`, manda los arreglos al agente que toque y vuelve a revisar
   (máximo 3 vueltas; después aplica lo más sencillo que pase las reglas).
6. `productor` → `publicar/<slug>.md`.
7. Marca la receta como hecha en `ideas/backlog.md` y haz commit con git (mensaje en español).

Al terminar, dale al creador **solo**: la ruta del video, la descripción para publicar y 1 línea con
la decisión creativa más importante que tomó el equipo.
