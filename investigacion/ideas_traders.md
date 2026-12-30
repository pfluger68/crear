# Ideas de traders reconocidos, para probar con datos

Recopiladas el 2026-12-11. No son reglas: son hipótesis. Cada una se prueba igual que las demás
(muestra/validación, costos, azar sin mirar el futuro, señal invertida) y se registra en hipotesis.json
con su resultado, aunque sea negativo. Lo que dicen los traders famosos es lo que les funcionó a ellos;
mucho de lo publicado pierde ventaja cuando lo usa mucha gente.

## Principios que repiten casi todos (Market Wizards, Jack Schwager)
- **Cortar las pérdidas rápido y dejar correr las ganancias.** El error más común es al revés: tomar ganancias rápido y aguantar pérdidas.
- **Apuestas chicas** ("lo que creas que debería ser tu posición, cortala a la mitad", atribuido a Michael Marcus) y **achicar después de una racha mala**.
- **No hace falta acertar mucho**: con riesgo/beneficio asimétrico se gana acertando la mitad o menos.

## Ideas concretas para probar

| # | Idea | Fuente | Cómo probarla en Atalaya |
|---|---|---|---|
| T1 | **Riesgo/beneficio 5:1** (con 20 % de aciertos ya empata) | Paul Tudor Jones | En cada setup, comparar salidas a 2R, 3R y 5R y una salida con stop móvil (por ejemplo, al ganar 1R el stop pasa a la entrada y después sigue a 1 ATR). Ver qué R:B maximiza el R medio neto y el % de meses positivos. |
| T2 | **Filtro de la media de 200 días**: no ir largo debajo, jugar a la defensiva | Paul Tudor Jones | Filtrar las entradas del plan y las hipótesis por el lado de la media de 200 días (y de 50). ¿Mejoran las compras sobre la media y las ventas debajo? |
| T3 | **Momentum de serie temporal**: lo que subió en las últimas semanas o meses tiende a seguir | Moskowitz, Ooi y Pedersen (2012), con 58 mercados de futuros, oro incluido; confirmado fuera de muestra por Hurst, Ooi y Pedersen | Dirección de 20/60 días como sesgo para operaciones de 1-2 días con objetivo amplio. Encaja con H021 (tendencia de 5 días, débil pero positiva los 6 años) y con el régimen de continuación del oro. |
| T4 | **Momentum intradía: la primera media hora anticipa la última media hora** | Gao, Han, Li y Zhou (2018) en el S&P 500; luego en varios mercados | Oro: retorno de 13:30–14:00 UTC (apertura de NY) frente a 19:30–20:00 UTC. BTC: primera media hora del día de EE. UU. frente a la última. Distinto de H012, que miraba el resto de la sesión, no la última media hora. |
| T5 | **Ruptura de volatilidad**: entrar si el precio se aleja de la apertura más de un % del rango de ayer | Larry Williams (1982); Toby Crabel (rango de apertura) | Entrada en apertura ± k × rango de ayer (k = 0,3/0,5/0,7), stop en la apertura, salida al cierre o en la primera apertura con ganancia (la salida de Williams). Williams mismo dice que funciona peor en los últimos años: probar por año. |
| T6 | **Días de tendencia** (Linda Raschke): expansión del rango desde la apertura | Raschke | Detectar el día de tendencia temprano (rango de las primeras horas mayor que X ATR y cierre de hora en el extremo) y dejar correr hasta el cierre. |
| T7 | **Achicar después de una racha mala** | Marcus y otros | No es una señal: es gestión. Simular en las operaciones del plan y de las hipótesis "media posición tras 2 pérdidas seguidas" y medir la peor caída y el resultado. |

## Ya probadas acá (no repetir igual)
- NR7 en BTC (B022, rechazada). Ruptura del rango asiático en Londres (oro H003/H004 por régimen; BTC B002, rechazada).
- Reacción a la primera hora de NY (H012, rechazada). Seguir 5 días (H021, débil: en seguimiento).

## Fuentes
- Market Wizards, resúmenes: https://www.turtletrader.com/?p=1161 · https://newtraderu.com/2015/11/17/5-trading-lessons-van-k-tharp
- Paul Tudor Jones (5:1 y media de 200 días): https://25iq.com/2015/07/25/a-dozen-things-ive-learned-from-paul-tudor-jones-about-investing-and-trading · https://valuefund.substack.com/p/paul-tudor-jones-200-day-moving-average
- Momentum de serie temporal: https://papers.ssrn.com/abstract=2089463 · https://fairmodel.econ.yale.edu/ec439/hurst.pdf
- Momentum intradía: https://c.mql5.com/forextsd/forum/173/intraday_momentum_-_the_first_half-hour_return_predicts_the_last_half-hour_return.pdf · https://www3.nd.edu/~zda/intramom.pdf
- Ruptura de volatilidad: https://www.luxalgo.com/library/concept/volatility-breakout.md · https://www.traderslog.com/Volatility-Breakout-Systems · https://www.traderslog.com/?p=823
