# Backtest: Estrategia del oro, ruptura del rango 9:30 de Nueva York

**Resultado: con las reglas del video la estrategia NO es rentable.** Perdió dinero 12 de 13 años.

## Cómo se probó
- Datos: XAUUSD en 1 minuto de HistData, de enero de 2014 a noviembre de 2026 (4,5 millones de velas), pasados a hora de Nueva York (comprobado: hay picos de volatilidad a las 8:30, 9:30 y 10:00).
- Reglas: rango de la vela 9:30–9:35; entrada en la apertura de la vela siguiente a un cierre de 1 minuto fuera del rango; SL al otro lado del rango; TP 2R; solo se entra hasta las 12:00; cierre forzado a las 15:55; 1 operación al día; riesgo del 1 % con interés compuesto.
- Costo: $0,35 por onza ida y vuelta (spread más comisión, típico del oro). Si en una misma vela se tocan el SL y el TP, se cuenta como pérdida (criterio conservador).
- Se probaron 640 variantes (objetivo de 1 a 3R o sin objetivo, stop, confirmación en 1 o 5 minutos, horario, tamaño mínimo del rango, filtros de tendencia y entrada en retesteo), separando 2014–2021 (optimización) de 2022–2026 (validación).

## Variantes principales
| cfg                                                |    n |   win |   avgR |   PF |   totR |   cagr_eq |   maxDD |   OOS22_26 |
|:---------------------------------------------------|-----:|------:|-------:|-----:|-------:|----------:|--------:|-----------:|
| Video (1 min, SL lado opuesto, TP 2R, hasta 12:00) | 3253 |  36.3 | -0.132 | 0.82 | -428.2 |      0.01 |   -99.1 |     -0.093 |
| Igual pero TP 1R                                   | 3253 |  49.6 | -0.159 | 0.72 | -516.6 |      0    |   -99.6 |     -0.104 |
| Igual pero TP 3R                                   | 3253 |  31.3 | -0.105 | 0.86 | -341.7 |      0.02 |   -98.7 |     -0.074 |
| Confirmando con vela de 5 min                      | 3242 |  37.8 | -0.091 | 0.86 | -294.5 |      0.04 |   -97.4 |     -0.036 |
| Stop en mitad del rango                            | 3253 |  33.4 | -0.298 | 0.65 | -969.2 |      0    |  -100   |     -0.195 |
| Solo rangos >= $4                                  |  879 |  37   | -0.073 | 0.88 |  -64.4 |      0.49 |   -59.5 |     -0.085 |
| Al revés (vender la ruptura falsa)                 | 3253 |  36.1 | -0.169 | 0.78 | -548.7 |      0    |   -99.7 |     -0.03  |
| Video SIN costos (irreal)                          | 3253 |  36.7 |  0.03  | 1.05 |   97.3 |      1.97 |   -48.5 |     -0.006 |

*avgR = ganancia media por operación medida en riesgos (R). PF = factor de beneficio. cagr_eq = capital final por cada $1 al arriesgar el 1 %.*

## Año por año (reglas del video)
|    y |   ops |   acierto |   R_total |
|-----:|------:|----------:|----------:|
| 2014 |   254 |      39.4 |     -16   |
| 2015 |   256 |      43   |      11.2 |
| 2016 |   257 |      38.5 |     -26.6 |
| 2017 |   256 |      32.4 |     -94.7 |
| 2018 |   256 |      35.5 |     -71   |
| 2019 |   258 |      37.2 |     -51.2 |
| 2020 |   257 |      35   |     -24.3 |
| 2021 |   257 |      34.2 |     -43.5 |
| 2022 |   255 |      32.9 |     -39.8 |
| 2023 |   206 |      40.8 |      -1.3 |
| 2024 |   259 |      34.4 |     -42.1 |
| 2025 |   258 |      34.5 |     -23.4 |
| 2026 |   224 |      34.8 |      -5.5 |

## Conclusiones
1. Sin costos queda casi en cero (+0,03 R por operación). El spread y la comisión se comen ese poco, porque el stop suele ser pequeño ($2,8 de mediana).
2. El "gana 7 de cada 10" no se cumple: el acierto real es de 36 % con TP 2R y de 50 % con TP 1R. En ningún caso es rentable.
3. Solo 5 de las 640 variantes ganaron tanto en 2014–2021 como en 2022–2026, y lo hicieron con unos +0,01 R por operación. Eso es ruido estadístico, no una ventaja real. Las variantes que mejor salían en el pasado (por ejemplo, filtrar a favor del día anterior y sin TP fijo) perdieron en 2022–2026.
4. Limitaciones: los datos son solo de precio bid y de un único proveedor. Un bróker con spread menor de $0,20 mejora un poco el resultado, pero tampoco lo vuelve rentable de forma clara.

---

# Búsqueda de una estrategia del oro que sí sea rentable (mismos datos 2014–2026)

| Estrategia | Resultado |
|---|---|
| Ruptura del rango de NY (la del video) y 640 variantes | Pierde |
| Comprar en la sesión asiática (19:00→22:00 NY) | Casi cero hasta 2021; solo gana desde 2023. No es confiable |
| RSI(2) de reversión en diario | +1,4 %/año, Sharpe 0,25. Muy débil |
| Media 50/100/200 y Donchian, solo compras | +4,5 % a +7,9 %/año, rentables en las dos mitades |
| **Momentum de 6 meses, solo compras** | **x2,9 el capital, caída máx. -23 %, Sharpe 0,68 (2014–21: 0,42; 2022–26: 0,99)** |
| Comprar y mantener oro (referencia) | x3,2 el capital, caída máx. -28 %, Sharpe 0,63 |

Lo único que gana de forma estable es **seguir la tendencia en gráfico diario**. Gana más o menos lo mismo que tener oro comprado, pero sale en las caídas largas. Por eso la caída máxima es menor.
Funciona igual con 90, 105, 126 o 150 días, así que no es un número afinado a la suerte.
Su límite: depende de que el oro siga teniendo tendencias de varios meses y no sirve para operar intradía. → `oro_tendencia_6m.pine`

---

# Fibonacci 0,618 (la estrategia propia del creador), 5 min, 2014–2026

Reglas: último tramo con pivotes confirmados, orden límite en el 0,618, stop en el 0,886 (un poco más allá del 0,786) y objetivo en el 0. Se canceló si el precio rompía el 0 antes de entrar.
Se probaron 648 variantes: fuerza del pivote 5/10/20, tramo mínimo en $ y en % del precio, stop 0,836/0,886/1,0, objetivo 0 o 0,382, entrada límite o con vela de rechazo, filtro EMA 200 y horario de Londres/NY.

- Versión base: acierto de alrededor del 24 % (necesita ~30 % para empatar con objetivo a 2,3R) y pérdidas todos los años.
- Solo 3 de 432 variantes (con el tramo medido en %) ganaron en las dos mitades, y lo hicieron con unos +0,01 R por operación. Es ruido.
- Conclusión: tampoco tiene ventaja estadística en el oro. → `oro_fibonacci_0618.pine` (para estudiar / demo).

---

# Corrección: Fibonacci PRO 1h
El +0,15 R era un error del backtest: las velas que tocaban la entrada y el stop a la vez se cancelaban en lugar de contar como pérdida. Corregido, da −0,006 R (2014–2021: −0,07; 2022–2026: +0,09), con solo 5 de 72 variantes positivas. TradingView coincide: 2025–2026, 294 operaciones, 22,8 % de acierto, PF 0,89.
**De todo lo probado, la única estrategia que sigue siendo rentable en las dos mitades es la de tendencia de 6 meses en diario** (`oro_tendencia_6m.pine`). Esa no tiene este error, porque decide al cierre diario y entra al día siguiente.

---

# El método Fibonacci del creador, programado (5 min, 2014–2026)
Reglas: Fibonacci automático en 5 min marcado desde los cuerpos; dirección con la EMA de 4 h; entrada al cierre de la vela que toca el 0,618 y cierra de vuelta a favor; stop en el 1,0; objetivo en el 0; horario de Nueva York; 1 operación al día; sin días de noticias (vela de las 8:30 anormal). Se probaron 380 combinaciones.

| Tamaño del impulso | Operaciones | Acierto | R por operación | 2014–21 / 2022–26 |
|---|---|---|---|---|
| Cualquiera (sin mínimo) | muchas | — | pierde (mediana −0,21) | — |
| ≥ 0,5 % del precio | 436 | 53 % | +0,04 | −0,02 / +0,10 |
| ≥ 0,75 % | 181 | 50 % | +0,04 | −0,12 / +0,16 |
| **≥ 1 % (por defecto)** | **69** | **55 %** | **+0,18** | **+0,22 / +0,17** |

Patrones claros: cuanto **más fuerte es el impulso**, mejor; la **tendencia de 4 h** ayuda; **saltar las noticias** ayuda; el **stop en el 1,0** funciona mejor que justo pasado el 0,786. El filtro de RSI no mejoró los resultados.
Limitación: solo 69 operaciones en 12 años (t = 1,7). Es prometedor, pero todavía no es una prueba estadística firme. → `mgc_mi_fibonacci_5m.pine`

## Estrategia "10 AM manipulación" (video NQ, dic-2026)
Regla probada: a partir de las 10:00 NY, barrido del máximo/mínimo (rango 9:30–10:00 o día anterior),
vela que cierra de vuelta adentro → entrada en contra, stop en el extremo del barrido, 1 operación/día.
108 variantes por instrumento (objetivo liquidez contraria / línea 10 AM / 1–3R, hasta 11:00–13:00, largo/corto/ambos).

| Instrumento | Variantes con ganancia | Versión del video | Mejor variante |
|---|---|---|---|
| NQ 2014–2026 | 0 de 108 | −0.24R por operación, 2.921 ops, 2 años positivos de 13 | −0.002R (≈0) |
| Oro 2014–2026 | 0 de 108 | −0.38R por operación, 0 años positivos | −0.11R |

Conclusión: no es rentable. No supera ni al momentum diario ni al Fibonacci del usuario.
