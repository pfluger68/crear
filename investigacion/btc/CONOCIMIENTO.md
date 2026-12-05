# Conocimiento acumulado sobre BTC

Memoria de la investigación diaria de BTC. Cada sesión la lee antes de empezar y la actualiza al terminar.
Las reglas de método son las de `investigacion/README.md`.

**Datos base:** BTC/USDT de Binance, velas de 1 h desde 2019, diarias desde 2017.
**Muestra:** 2019-01-01 → 2024-06-30. **Validación (fuera de muestra):** 2024-07-01 → hoy.
**Costo supuesto:** 10 pb por operación. Es más de 3 veces el del oro: cualquier ventaja tiene que superar eso.

## Hallazgos firmes

1. **Los costos mandan en BTC.** Las ideas intradía de 4–6 horas dan ventajas brutas de 2–9 pb, por debajo de los 10 pb que cuesta operar. Hay que buscar en horizontes de días o en movimientos grandes (B006, B007).
   Pero alargar el horizonte **no basta por sí solo** (B008): con señales diarias de 3–5 días, el ruido crece más que la ventaja.
2. **En BTC, la ruptura del rango asiático durante Londres suele fallar** (B002), en ambos tramos, y en casi todos los años desde 2019. El oro hacía lo mismo hasta 2024. Hacer lo contrario no cubre los costos (B006), pero **sirve como filtro: no perseguir esas rupturas**.
3. **La volatilidad máxima está entre las 13 y las 16 UTC** (apertura de EE. UU.; ~50 pb por hora frente a ~31 pb a las 04 UTC). Sábado y domingo la volatilidad baja un tercio (B001).


## En seguimiento

- **B009 · Sesgo alcista de 20 a 23 UTC (filtro de tiempo, no señal):** El bloque de 3 h es positivo en bruto los 8 años (2019–2026). Frente al resto de horas (≈0 pb) suma ≈+10 pb en la muestra y ≈+6 pb en la validación; la señal invertida pierde con t = −8 y −6. Pero no cubre los 10 pb de costo como operación sola (neta +0,8 / −4,8 pb) y se debilita (2026: +1,4 pb). Uso: **no abrir cortos de 20 a 23 UTC**. Aún no tiene 30 casos nuevos en seguimiento. Se cuenta en `seguimiento.json` el retorno bruto de cada bloque desde 2026-11-28 (al 05-12: 7 casos, media −45,7 pb; el 03-12 +450 y el 04-12 −584, días de caída extrema: todavía es ruido, y con vol extrema la franja no protegió de nada).

- **B019 · No ir en contra de la ruptura del rango 13-15 UTC (filtro, no señal):** rango de las velas de 13 y 14 UTC; entrar de 15 a 22 UTC en la primera ruptura con stop en el extremo opuesto. A favor da ≈ +10 pb brutos en los dos tramos (salida 24 UTC: +10,1 / +9,3; t bruta ≈ 4 / 2), pero no cubre 10 pb; con Exness (2 pb) +8,1 / +7,3 (t 1,6 en la validación, no basta). **En contra pierde con fuerza en los dos tramos** (neta −19,5 / −18,3 pb, t −5,1 / −4,5). Uso: **no desvanecer la ruptura del rango de la apertura de EE. UU.** Se cuenta en `seguimiento.json` desde el 03-12 (caso 1, 03-12: largo a 53.798, stop a las 20 UTC, −460 pb, rango de 4,5 %; caso 2, 04-12: corto a 51.048, salida 24 UTC a 45.500, +1.150 pb; ir en contra habría perdido. 2 casos, media +345 pb).

## Descartado

- **B003** · Reversión tras un día de rango extremo: sin ventaja.
- **B004** · "Gap de CME" del fin de semana: sin ventaja. Con 30 casos en la validación, ninguna dirección es significativa.
- **B005 y B007** · Seguir o desvanecer el impulso de la apertura de Wall Street: sin ventaja después de costos.
- **B008** · Horizonte de 3–5 días con velas diarias (tendencia EMA 20/50, ruptura del rango de 7 días, reversión tras caída > 1,5 ATR): ninguna pasa, ni invertida.
  - La tendencia EMA dio +80 pb brutos en la muestra (p = 0,07), pero +1 pb en la validación.
  - Lección: en BTC, la muestra 2019–2024 contiene la gran tendencia 2020–21, y eso infla cualquier regla de seguir la tendencia. Ojo con el azar de referencia (p95 ≈ 50 pb a 5 días): un umbral de "ventaja" en BTC diario tiene que ser alto.

- **B011** · El oro (PAXG) no adelanta a BTC. La correlación de 1 h es solo de la misma hora (0,12 en la muestra; 0,20 en la validación, en aumento), y cae a ~0 desde la hora siguiente. Seguir a BTC en la dirección de un movimiento extremo del oro en 24 h (> 125 pb) no da nada: −5 pb netos en la muestra y 0 pb en la validación. La invertida también pierde.
- **B012** · Régimen de volatilidad (vol de 7 días frente al año previo): seguir la ruptura de cierres de 20 días con vol en percentil < 30, 5 días, no da ventaja (bruta +0,3 pb en la muestra; −51 pb en la validación). Invertida tampoco (p = 0,58). De 6 variantes (vol baja/alta/todas × seguir/desvanecer), ninguna significativa. La única con el mismo signo en los dos tramos, seguir la ruptura con vol alta (+95 / +145 pb netos), tiene p = 0,46 / 0,26 y solo 26 casos en validación: solo una pista, no se usa. Lección: la compresión de volatilidad no predice que una ruptura continúe.
- **B010** · Barridas del máximo/mínimo de la semana anterior (supera el extremo y vuelve a cerrar dentro en ≤ 4 h; 1 h). Operar en contra hacia la mitad del rango semanal (stop en el extremo + 0,5 ATR de 1 h, máx. 48 h): bruta −5,8 pb en la muestra (n = 160) y +10,1 en la validación (n = 82); neta con 10 pb −15,8 / +0,1; con Exness (2 pb) −7,8 / +8,1; t −0,7 / 0,0; acierta solo el 30 % (objetivo medio 5 % contra stop 1,7 %). El azar sin mirar el futuro da +0,4 / +3,6 pb. La invertida a 24 h (seguir la barrida) parecía buena en la muestra (+55 pb brutos, p 0,02, casi todo en barridas del máximo durante la tendencia 2020-21) y **cambió de signo en la validación (−10,7 pb)**. 5 variantes. Lección: otra vez, la muestra de BTC con 2020-21 infla todo lo que sigue la tendencia.

- **B015** · Cascada de liquidaciones: vela de 1 h con |retorno| > 4 desvíos (168 h previas) y volumen > 3× la mediana (465 casos, ≈ 290 pb de movimiento medio). Elegida con la muestra: seguirla 12 h (la mejor de 4 variantes, pero ya con p 0,56). Bruta +20,6 pb en la muestra (n = 319) y +11,0 en la validación (n = 146); neta con 10 pb +10,6 / +1,0; con Exness +18,6 / +9,0 (t 1,0 / 0,5). El azar sin mirar el futuro da −1,6 / +1,3 pb (p95 ≈ 21 pb): no lo supera. Desvanecerla (la invertida) tampoco: 4 h −7,5 / −27,6 pb netos (t −2,0 en la validación: perder, no ganar), 12 h −30,6 / −21,0. Lección: tras una cascada, BTC no tiene un rebote sistemático en horas; si acaso tiende a seguir. **Pista contaminada** (corte hecho tras ver ambos tramos, pendiente B017): seguir solo las cascadas **alcistas** dio +27,9 / +37,6 pb brutos a 12 h; las bajistas no (+14,5 / −9,8). No se usa.
- **B018** · El fin de semana anticipa el lunes (retorno sáb+dom en UTC; seguirlo o desvanecerlo el lunes 00-24 UTC, 1 h; |W| medio ≈ 212 pb, |lunes| ≈ 259 pb: movimiento grande frente al costo). 4 variantes (seguir 24 h, desvanecer 24 h, seguir solo fines grandes, seguir 13-24 UTC). Elegida con la muestra: seguir 24 h, bruta +45,5 pb (n = 286; t 1,5 neta), por encima del p95 del azar (+32 pb), **pero casi toda tras fines alcistas** (+87 pb; tras bajistas −0,9): era la deriva alcista 2020-21. Validación (n = 127): bruta +2,9 pb; neta con 10 pb −7,1 (t −0,3); con Exness +0,9 (t 0,0); azar −/+ 1,8 pb (p95 34). Pasa la noche: suma 1 swap de Exness. La invertida tampoco (−2,9 bruta). Rechazada. Lección: tercera vez que la muestra de BTC premia seguir la subida (B008, B010, B018).

- **B019** · Ruptura del rango de apertura de EE. UU. (velas 13-14 UTC; entrada con orden stop de 15 a 22 UTC, stop en el extremo opuesto; rango medio 1,6 % / 1,4 %; 1.838 casos en la muestra y 829 en la validación). 4 variantes (salida 24 UTC, dejar correr 24 h, objetivo 2R, inversa). Elegida con la muestra: dejar correr 24 h, bruta +15,4 pb (neta 10 pb +5,4, t 0,8; azar +0,8, p95 9,5). Validación: bruta +11,0; neta con 10 pb +1,0 (t 0,2); con Exness +9,0 (t 1,4); azar +0,6 (p95 9,8). Pasa la noche: 1 swap de Exness, que se come la ventaja. Objetivo 2R tampoco (−1,2 / −2,3 netos). Rechazada como operación; la invertida pierde (ver En seguimiento). Esta vez el sesgo no es solo alcista: en la validación los cortos dieron +12,1 pb brutos y los largos +6,7.

- **B020** · Impulso o reversión intradía con volatilidad alta (vol de 24 h > p90 de los 90 días previos; señal = signo del retorno de 6 h; 1 h; entrada en la apertura siguiente; 962 casos en la muestra y 464 en la validación). 4 variantes (seguir/desvanecer × 6/12 h). Elegida con la muestra: desvanecer 6 h, bruta +14,5 pb (neta 10 pb +4,5, t 0,5; Exness +12,5, t 1,3), casi todo comprando tras caídas (largos +31,7). **Validación: cambió de signo**: bruta −9,5; neta 10 pb −19,5 (t −2,3); Exness −11,5 (t −1,4). Azar sin mirar el futuro (misma hora, otra fecha): +0,3 pb (p95 8,4). La invertida (seguir 6 h) −14,5 / +9,5 bruta: tampoco estable. A 12 h ninguna supera el p95 del azar (≈ 16 pb). Rechazada. Lección: con vol alta el movimiento es grande, pero su dirección no se predice con lo que pasó en las 6 h previas; **no comprar solo porque cayó mucho** (se suma a B008 y B015).

## Prueba hacia atrás del plan diario (2026-11-30)

`backtest_plan.py btc` rehace el plan de cada día desde 2023 (plan a las 00 UTC) y simula sus operaciones con la regla de rechazo en 15 m, stop o TP1, y salida a las 48 h; 10 pb de costo. Resultados en `backtest_plan.json`.

- **El plan, tal cual, no gana después de costos**: −9,5 pb por operación en la muestra y +0,1 pb en la validación (≈ +10 pb antes de costos, no significativo).
- **Sí le gana al azar, con fuerza**: la misma operación abierta en un momento al azar del día rinde 13,5 pb peor en la muestra (t 3,0) y 20,2 pb peor en la validación (t 5,8).
- **La confirmación en 15 m importa**: entrar directo con orden límite rinde −6,7 pb en la validación, contra +0,1 con confirmación.
- **Notas**: en la validación A +3,0 pb, B −3,3, C −5,4. Las C siempre son las peores; la ★ no supera a las A.
- **Ventas: peor que compras** en los dos tramos (validación: compras +3,7, ventas −3,7).
- Pendiente (seguimiento, no regla): solo A con confirmación; probar TP2 o stop móvil.
- **Formas de salir (probado el mismo día): ninguna mejora la de TP1.** Todo a TP2: −4,8 / −6,0 pb. Stop a la entrada al tocar TP1 y apuntar a TP2: −8,4 / −3,0. Mitad en TP1: −9,0 / −1,5. Solo A con TP1 sigue siendo lo menos malo de la validación (+3,0 pb, t 0,5), pero en la muestra pierde.
- **Corrección (mismo día):** la comparación con el azar sorteaba momentos del mismo día, incluso antes de que el precio llegara a la zona, y eso miraba el futuro. Con el azar bien hecho (velas de cualquier día del mismo tramo) **el plan no le gana al azar** en la muestra (−0,8 pb) y sí en la validación (+8,9 pb, t 2,2): no es estable.
- **Ruptura de las zonas** (`backtest_ruptura.py`, cerrar en 15 m del otro lado y operar a favor; 1,5 · 2 · 3 R; filtros por sesgo, horario y peso): **rechazada**: todas, 1,5 R: −6,3 pb en la muestra y −13,2 (t −3,7) en la validación, peor que el azar. Coincide con B003 (las rupturas fallan en BTC).
- **Falsa ruptura** (`backtest_falsa_ruptura.py`, en contra apenas rompe, o al volver a cerrar dentro en menos de 2 h): **rechazada**: inversa 1,5 R −15,2 (t −3,5) / −1,8 pb; falla −11,8 / −2,6.
- **Conclusión del 30-11 (≈ 45 variantes): operar las zonas del plan en 15 m no tiene ventaja después de costos, ni a favor ni en contra.** El plan sirve como mapa, no como sistema. No gastar más sesiones en ajustar zonas intradía; buscar ventajas en plazos más largos (días o semanas), donde el costo pesa menos.
- **Costo real: el usuario opera en Exness (CFD).** Medido en su app el 30-11: BTC cuesta ≈ 2 pb (tarifa 0,09 USD por 0,01 BTC, spread casi 0 en ese momento), no 10; más swap si queda abierta de noche (triple el viernes). Con 2 pb: plan todas −1,5 / +8,1 pb; solo A −0,3 / +11,0. Nada estable en los dos tramos. Informar desde ahora neto con 10 pb y con `costo_broker` (motor.ACTIVOS).
- Corrección del objetivo (30-11): el usuario busca trading diario e intradía (de minutos a 1-2 días); el retiro lo maneja aparte.

## Cómo usar esto en el plan diario

- Zonas por coincidencia de niveles (`plan_diario.py btc`), con el sesgo de las medias diarias.
- No perseguir rupturas tempranas de Londres.
- El stop debe ser de al menos 1 ATR de 1 h: con stops más cortos, el ruido normal los saca antes de que importe la dirección.
- No desvanecer la ruptura del rango 13-15 UTC (B019).
- No usar el oro como aviso previo para BTC (B011).
- Con vol extrema (como 03/04-12-2026), ampliar el stop a ≥ 1 ATR de 1 h y bajar el tamaño; no comprar caídas sin señal (B020).
- Con vol baja (percentil < 30), no esperar que una ruptura de 20 días continúe (B012).
- Los objetivos deben estar lejos: con un stop razonable, el beneficio esperado tiene que superar con holgura los costos.

## Registro de sesiones

- **2026-11-26** · Día 1:
  - Datos desde 2017.
  - Probadas B001–B007.
  - Lección de método: mirar la media bruta y la señal invertida (añadido al motor).
- **2026-11-27** · Día 2: B008 (horizonte largo, 3 variantes) rechazada en ambos sentidos. Probadas: 8 hipótesis de BTC; con tantas pruebas, el umbral efectivo sube.
- **2026-11-28** · Día 3: B009 (20–23 UTC) probada: sesgo real y estable por años, pero no cubre costos; pasa a filtro de tiempo. Repliqué B008 por error (no había leído la sesión del 27): mismo resultado, +80 pb brutos en muestra y +1 pb en validación; además, el rebote tras caídas diarias > 3 ATR solo tiene 6 casos (insuficiente). Lección: hacer `git pull` antes de elegir hipótesis.
- **2026-11-29** · Día 4: Plan bajista (59.286; ventas 59.490–60.010; el stop de la venta es menor que 1 ATR de 1 h, así que se recomienda ampliarlo). Otra vez repliqué B008 por partir de una copia sin actualizar (el `git status` local decía "al día"). La lección: hacer `git fetch` y `git pull` **antes** de leer la memoria. Probé B011 (el oro adelanta a BTC): rechazada. Nueva pendiente B016 (continuación tras subida de 3 ATR, idea contaminada). B009 en vivo: 1 caso (+12,6 pb brutos).
- **2026-11-30** · Día 5: Plan bajista (60.059; ventas 60.266–61.006; compras 59.396–59.915). Esta vez la copia local estaba 10 commits atrasada y no lo vi hasta el push: comprobé que B012 seguía pendiente en el remoto, así que no hubo duplicado. Probé B012 (régimen de volatilidad): rechazada, 6 variantes. Plan del 29-11: venta +2,8R; compra −1R. B009 en vivo: 2 casos (+12,6 y −176,8 pb). Lección repetida: `git fetch` + `git pull` es el primer paso.
- **2026-12-01** · Día 6: Plan bajista (59.547; venta A 60.266–61.000, compra B 58.765–59.127 con stop corto: ampliarlo a ≥ 1 ATR). Probé B010 (barridas del máximo/mínimo semanal, 5 variantes): rechazada en ambos sentidos; la invertida a 24 h cambió de signo fuera de muestra. Plan del 30-11: venta A +1,31R y compra B +1,54R (las dos a TP1, día de rango; sin comprobar el rechazo). B009 en vivo: 3 casos (+12,6, −176,8 y +208,8 pb; media +14,9). Total de hipótesis de BTC probadas: 12 (más las ≈ 45 variantes del plan del 30-11).
- **2026-12-02** · Día 7: Plan bajista (59.814; mejor venta B 60.323–60.475 con stop corto, ampliarlo a ≈ 60.910; compra C 59.517–59.711: no operar). Probé B015 (cascadas de liquidación en 1 h, 4 variantes): rechazada en ambos sentidos; queda la pista B017 (seguir solo las alcistas), contaminada. Plan del 01-12: venta A −1R (stop a las 11:00 UTC); compra B sin activar. B009 en vivo: 4 casos (media −21,6 pb; el 01-12, −131,1). Total de hipótesis de BTC probadas: 13.
- **2026-12-03** · Día 8: Plan bajista (59.053; venta A 59.495–59.750, entrada 59.623, stop corto: ampliarlo a ≈ 60.036; compra B 58.764–58.935). Probé B018 (el fin de semana anticipa el lunes, 4 variantes): rechazada; la muestra solo reflejaba la deriva alcista 2020-21. Resultados con rechazo en 15 m desde el 30-11: A −0,72R (1 TP, 1 SL), B +2,73R (2 TP), C +1,10R (no operar). B009 en vivo: 5 casos (media −37,3 pb; el 02-12, −100). Total de hipótesis de BTC probadas: 14.
- **2026-12-04** · Día 9: tras la caída del 03-12 (≈ 13 %, mínimo 50.855, ATR de 1 h 1.474). Plan bajista (52.618; venta A 58.055, lejana, y compra B 50.855 en el mínimo de ayer; stops ampliados a ≈ 1 ATR de 1 h, R:B 4,9). Probé B019 (ruptura del rango 13-15 UTC con stop, 4 variantes): rechazada como operación (validación +11 pb brutos, +1 neta con 10 pb, +9 con Exness, t 1,4), pero la invertida pierde con t −4,5 / −5,1: pasa a filtro en seguimiento. Plan del 03-12: venta A +1,43R; compra B sin entrar (con orden límite habría sido −1R). Con rechazo desde el 30-11: A +0,71R (2 TP, 1 SL), B +2,73R (2 TP), C +1,10R. B009 en vivo: 6 casos, media +44,0 pb (el 03-12, +450). Total de hipótesis de BTC probadas: 15.
- **2026-12-05** · Día 10 (sábado): BTC cayó otro ≈ 14 % el 04-12 (mínimo 42.000, cierre ≈ 45.500; ATR de 1 h 1.542). Plan bajista sin zona de compra; única operación: venta B 51.178, lejana (≈ 12 %), stop ampliado a 52.720 (1 ATR de 1 h), objetivo práctico TP2 47.434. Probé B020 (impulso o reversión de 6 h con vol alta, 4 variantes): rechazada, la elegida cambió de signo en la validación. Plan del 04-12: venta A no entró; compra B con rechazo −1R. Con rechazo desde el 30-11: A +0,71R (2 TP, 1 SL), B +1,73R (2 TP, 1 SL), C +1,10R. B009 en vivo: 7 casos, media −45,7 pb (04-12: −584). B019 en vivo: 2 casos (04-12: corto +1.150 pb). Total de hipótesis de BTC probadas: 16.
