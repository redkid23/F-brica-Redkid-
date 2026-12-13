# Fibonacci en trading: guía completa y lo que dicen los datos del oro

## 1. De dónde salen los números
- Sucesión de Fibonacci: 0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89… Cada número dividido entre el siguiente tiende a **0,618** y entre el anterior a **1,618** (la razón áurea).
- Los niveles que se usan en trading:

| Nivel | De dónde sale | Uso |
|---|---|---|
| 0,236 | 0,618³ | Retroceso muy débil (tendencia muy fuerte) |
| 0,382 | 0,618² | Retroceso sano en tendencia fuerte |
| 0,5 | **No es Fibonacci** (viene de la teoría de Dow) | Divide el tramo en zona "cara" (premium) y "barata" (discount) |
| 0,618 | Razón áurea | El nivel clave: el "golden pocket" va de 0,618 a 0,65 |
| 0,705 | Punto medio de la zona OTE (ICT) | La "entrada óptima" del concepto OTE (0,62–0,79) |
| 0,786 | √0,618 | Último retroceso profundo antes de invalidar |
| 0,886 | √0,786 (patrones armónicos) | Stop técnico o entrada armónica |
| 1,272 / 1,618 | √1,618 / razón áurea | **Extensiones**: objetivos más allá del 0 |

En TradingView las extensiones aparecen como 1,272 y 1,618 del lado del origen, o como −0,272 y −0,618 si se miden más allá del 0. En tu gráfico están las dos cosas: 1,272 en 3.743,62 y 1,618 en 3.751,49.

## 2. Cómo se traza bien
1. **Elige un impulso claro**: un movimiento fuerte, con velas grandes, que haga un máximo o mínimo nuevo y **rompa estructura** (BOS). Un rango lateral no sirve.
2. **Dirección**: en una caída se traza del **máximo (1) al mínimo (0)** y se busca vender el retroceso, como en tu foto. En una subida, del mínimo (1) al máximo (0) y se busca comprar.
3. **Mechas o cuerpos**: lo más común es usar mechas. Sea cual sea tu elección, úsala siempre igual.
4. **Contexto de estructura**:
   - Para vender: máximos más bajos (LH) y mínimos más bajos (LL). Tu indicador marca "LH".
   - Para comprar: mínimos más altos (HL) y máximos más altos (HH).
5. **Temporalidad**: el impulso se ve mejor en 1 h o 4 h. En 1 o 5 minutos hay muchísimos tramos falsos.

## 3. La entrada
- **Agresiva**: orden límite en el 0,618 (o en el 0,705 si usas OTE).
- **Conservadora**: esperar a que el precio llegue a la zona 0,618–0,786 y salga una **vela de rechazo** (estrella fugaz o envolvente bajista para vender; martillo o envolvente alcista para comprar).
- **Confluencias** que suben la probabilidad:
  - un soporte o resistencia anterior en la misma zona
  - un order block o un FVG (desequilibrio)
  - la toma de liquidez de un máximo o mínimo anterior
  - el RSI girando o con divergencia
  - la EMA 200 a favor
  - la sesión de Londres o Nueva York

## 4. Stop y objetivo
- **Stop**:
  - **Ajustado**: un poco más allá del 0,786 (0,82–0,886). Da mejor relación riesgo/beneficio, pero te saca más veces.
  - **Estructural**: más allá del 1,0 (el origen del impulso). Si el precio llega ahí, la idea queda invalidada.
- **Objetivo**:
  - el 0, que es volver al extremo del tramo
  - o las extensiones −0,272 y −0,618, que buscan un extremo nuevo a favor de la tendencia.
- **Cuánto tienes que acertar** (sin contar costos):

| Entrada | Stop | Objetivo | Ganas / arriesgas | Acierto para empatar |
|---|---|---|---|---|
| 0,618 | 0,886 | 0 | 2,3 R | 30 % |
| 0,618 | 1,0 | 0 | 1,6 R | 38 % |
| 0,618 | 1,0 | −0,272 | 2,3 R | 30 % |
| 0,705 | 1,0 | 0 | 2,4 R | 29 % |

## 5. Lo que hay que saber (sin cuento)
- Fibonacci **no tiene una base física** en el mercado. Si funciona, es porque muchos traders miran los mismos niveles, ponen sus órdenes ahí y eso concentra liquidez.
- Con tantos niveles (0,236 / 0,382 / 0,5 / 0,618 / 0,705 / 0,786), **casi siempre "se respeta" alguno**. Por eso, mirando el gráfico después, parece infalible: es sesgo de confirmación.
- La única forma de saber si sirve es fijar las reglas antes y probarlas en muchos años. Eso es lo que hicimos.

> ⚠️ **Corrección (13-dic-2026):** el resultado positivo de la versión de 1 hora venía de un error del backtest: cuando una misma vela tocaba la entrada y el stop, la operación se descartaba en vez de contarse como pérdida. Ya corregido, la versión de 1 hora da **−0,006 R** por operación, es decir, empata antes de los costos del bróker. Solo 5 de 72 variantes salen positivas. TradingView mostró lo mismo en 2025–2026: 22,8 % de acierto y PF 0,89. **Ninguna versión de Fibonacci resultó rentable en el oro.** La tabla de abajo es la original, sin corregir.

## 6. Lo que dicen 12 años de oro (2014–2026, costo $0,35/oz)

| Versión | Temporalidad | Resultado |
|---|---|---|
| Tu versión simple (0,618 → stop 0,886 → objetivo 0) | 5 min | Pierde todos los años |
| Versión experta (LH/HL + BOS + golden pocket/OTE + vela de rechazo + RSI) | 5 min | 572 variantes, ninguna gana en las dos mitades |
| Versión experta | 15 min | Casi en cero |
| **Versión experta, orden en el 0,618, stop en el 1,0, objetivo −0,272** | **1 hora** | **+0,15 R por operación; 109 de 120 variantes vecinas ganan** |
| Versión experta | 2 h / 4 h | Positivo pero más débil |

**La configuración que mejor aguantó (1 hora):**
- Pivotes de 3 velas a cada lado, con un tramo de al menos el 0,5 % del precio.
- Para comprar: mínimo más alto (HL) y ruptura del máximo anterior (BOS). Para vender: al revés.
- Orden límite en el **0,618**, stop en el **1,0** y objetivo en la extensión **−0,272**. La orden se cancela si el precio toca el 0 o el 1 antes de entrar, o si pasan 60 velas.

Sus números:
- 1.148 operaciones (unas 90 al año), con un acierto del 32 %.
- Cuando gana, gana de media +2,8 R; cuando pierde, −1,07 R.
- Tanto 2014–2021 (+0,11 R) como 2022–2026 (+0,21 R) salieron positivos. 8 de 13 años en positivo.
- Con un riesgo del 1 % por operación: el capital se multiplica ×4,5, con una caída máxima del −27 %. Con un riesgo del 0,5 %: ×2,3, con una caída del −15 %.
- La peor racha fue de **17 pérdidas seguidas** y 2024 perdió −21 R. Hay que tener estómago.
- **Las compras aportan casi todo** (+0,26 R). Las ventas apenas empatan (+0,05 R), porque el oro estuvo en tendencia alcista. Por eso el código trae la opción "solo compras".
- Si el costo sube a $0,80/oz, el resultado baja a +0,06 R. Necesitas un bróker con spread bajo en el oro.
- Advertencia: se probaron más de 2.000 combinaciones en total. Que la versión de 1 hora gane en casi todas sus vecinas es buena señal, pero úsala primero en **demo**.

Código: `oro_fibonacci_1h_pro.pine`.
