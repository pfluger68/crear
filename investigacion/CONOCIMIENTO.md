# Conocimiento acumulado sobre el oro

Memoria de la investigación diaria. Cada sesión la lee antes de empezar y la actualiza al terminar.
Solo se escribe aquí lo que los datos sostienen. Las ideas sin probar van en `hipotesis.json` como pendientes.

**Datos base:** PAXG/USDT de Binance (oro tokenizado), velas de 1 h desde 2021 (2020 se excluye por baja liquidez).
**Muestra:** 2021-01-01 → 2024-06-30. **Validación (fuera de muestra):** 2024-07-01 → hoy.
**Costo supuesto:** 3 pb por operación (≈ 1 USD por onza).

## Hallazgos firmes

1. **El oro cambió de régimen a mediados de 2024** (H003 y H004). Entre 2021 y mediados de 2024 los excesos se revertían:
   - Las rupturas del rango asiático durante Londres fallaban: −5,6 pb por operación antes de costos, t ≈ −3,1. (El t = −4,7 que se citó al principio incluía el costo; corregido el 26-11.)
   - Los días de rango extremo se corregían al día siguiente.

   Desde mediados de 2024 pasa lo contrario: las rupturas tienden a continuar (+6,7 pb antes de costos) y los días extremos también.
   **Consecuencia:** ninguna regla fija de "ruptura" o "reversión" es estable. Primero hay que saber en qué régimen está el mercado (ver H006).
2. **La volatilidad se concentra entre las 12 y las 15 UTC** (H001). Es la apertura de Nueva York y los datos de EE. UU.: el movimiento medio por hora es ~19 pb, frente a 10–13 pb en Asia.
   - Sábado y domingo la volatilidad cae a la mitad (~9 pb), porque solo cotiza el oro tokenizado.
   - Las medias horarias de retorno son pequeñas y no se usan como señal: serían ruido.

## En seguimiento (prometedoras o débiles, se verifican con datos nuevos)

- **H005 · Reversión del fin de semana de PAXG.** Si PAXG se mueve más de 0,4 % entre el viernes 21 UTC y el domingo 21 UTC, a la reapertura del oro físico revierte en las 3 h siguientes.
  - Muestra: +21,6 pb por operación, 70 % de aciertos, t = 2,35.
  - Validación: +16,1 pb, 55 % de aciertos, t = 1,15 (no significativo).
  - Con 12 h no funciona.
  - En vivo: 3 fines de semana medidos (27→29-11 +0,12 %; 04→06-12 −0,06 %; 11→13-12 +0,22 %), ninguno con señal. Casos con señal: 0 de los 30 necesarios.
  - **Cada domingo:** anotar en `seguimiento.json` si hubo señal y el resultado.

- **H018 · Detector de régimen por autocorrelación reciente (2026-12-03), débil.** Sobre la base de H017 (movimiento de 22→11 UTC), seguir o revertir según lo que rindió "seguir" en los últimos 120 casos ya cerrados; solo días con |m| ≥ p75 de 60 días; entrada 12 UTC, salida 20 UTC.
  - Muestra (2023-01 → 2024-06, n = 99; el arranque exige 120 casos previos): +7,5 pb bruto, +4,5 neto con 3 pb (t 0,6), +7,0 con Exness (t 0,94); le gana al azar de otros días a las 12 UTC en el 86 %.
  - Validación (n = 177): +9,1 pb bruto, +6,1 neto con 3 pb (t 0,83), +8,6 con Exness (t 1,17); azar 92 %. Invertida: negativa en ambos tramos.
  - Primera regla del oro que **no cambia de signo** entre tramos, porque se adapta: en 2023-24 elige revertir casi siempre y en 2026 seguir el 100 %. Pero no es significativa y fue la mejor de 10 variantes; las otras 9 dan ≈ 0 o negativo en la muestra (también la de Londres/H003).
  - No cumple el criterio de "prometedora". Se mide en vivo (`seguimiento.json`, H018): ≈ 3 casos por mes. Hoy la regla diría "seguir"; umbral ≈ 113 pb.
  - En vivo: 2 casos. 03-12: +205 pb de 22 a 11 UTC → compra a las 12 UTC, +34 pb brutos a las 20 UTC. 04-12 (NFP): −218 pb → venta, −326 pb brutos (el dato giró el oro). 2 de 30; media −146 pb. Los días de NFP/IPC quizá deban excluirse, pero decidirlo ahora sería ajustar a un caso: solo se anota. 07, 08 y 09-12 sin señal (09-12: +42 pb, umbral 116; la Fed llegó a las 19 UTC, fuera de la ventana). 10-12: −123 pb (umbral 116) → venta 12 UTC 3.761,9 → 20 UTC 3.685,0: +206,5 pb brutos. 3 de 30; media −28 pb.

  - Actualización 14-12: 4 casos con señal (+34,3, −325,6, +206,5 y −39,7 pb brutos; media −31,1). El 11-12: +121 pb de 22 a 11 UTC → compra 3.714,5, salida 20 UTC 3.699,8.
  - 14-12 y 15-12 sin señal (−88,6 y +101,1 pb; umbral ≈ 117).
  - 16-12: −125,5 pb (umbral ≈ 118) → venta 12 UTC 3.642,86 → 20 UTC 3.632,79: +27,7 pb brutos. 5 casos con señal (+34,3, −325,6, +206,5, −39,7, +27,7); media −19,4 pb. 5 de 30.

- **H021 · Tendencia de varios días como dirección para la sesión de Nueva York (2026-12-09), débil.** Signo del retorno de PAXG de L días hábiles (5, 20 o 60) medido a las 12 UTC; entrar a las 12 UTC a favor o en contra; salida 20 UTC o 12 UTC del día siguiente; con o sin filtro |z| ≥ 1. 24 variantes (12 pares espejo).
  - Elegida en la muestra (mejor t con Exness y mismo signo en las dos mitades): seguir la tendencia de 5 días, 12 → 12 UTC del día siguiente (n = 859): +4,1 pb bruto, +1,1 neto con 3 pb (t 0,36), +3,6 con Exness (t 1,21); azar de otros días con las mismas direcciones 89 %.
  - Validación (n = 635): +8,4 pb bruto, +5,4 neto con 3 pb (t 1,05), +7,9 con Exness (t 1,54); azar 92 %. Invertida: negativa en ambos tramos (−4,1 / −8,4 pb brutos).
  - Positiva en los 6 años (2021 +3,2 · 2022 +4,4 · 2023 +4,5 · 2024 +6,8 · 2025 +7,2 · 2026 +9,0 pb): la primera regla de dirección del oro que **no cambia de signo** con el régimen sin necesidad de adaptarse. Pero no es significativa, y las variantes de 20 y 60 días o con filtro |z| ≥ 1 dan ≈ 0 o negativo (los filtros de tendencia fuerte, peor).
  - No cumple el criterio de "prometedora". Se mide en vivo (`seguimiento.json`, H021): un caso por día hábil, 30 casos en ≈ 6 semanas. Hoy diría compra.
  - En vivo: 09-12 compra a las 12 UTC en 3.756,06 (5 días: 3.629,6 → 3.756,0); se cierra a las 12 UTC del 10-12 y se mide en la próxima sesión. 09-12: +17,0 pb brutos (3.755,5 → 3.761,9). 10-12: compra en 3.761,9 (5 días alcista), abierta durante la caída del 10-12 (≈ −310 pb provisional a las 06 UTC del 11-12); se cierra a las 12 UTC del 11-12. 1 de 30 medidos.
  - Actualización 14-12: 2 cerrados (09-12 +17,0; 10-12 −126,1 pb brutos; media −54,5). 11-12 compra 3.714,5 abierta hasta las 12 UTC del 14-12 (≈ −65 pb provisional a las 06 UTC).
  - Actualización 16-12: 4 cerrados (+17,0, −126,1, −113,5, −25,3 pb; media −62,0). 15-12 venta 3.681,86 abierta hasta las 12 UTC del 16-12 (+40 pb provisional).
  - Actualización 17-12: 5 cerrados (+17,0, −126,1, −113,5, −25,3, +106,5 pb; media −28,3). 16-12 venta 3.642,86 abierta hasta las 12 UTC del 17-12 (≈ −54 pb provisional a las 06 UTC).
  - Actualización 22-12: 8 cerrados (+17,0, −126,1, −113,5, −25,3, +106,5, −53,2, +88,8, +25,2 pb; media −10,1). 21-12 venta 3.620,82 abierta hasta las 12 UTC del 22-12. 8 de 30.

## Descartado

- **H006 · Detector de régimen por ratio de varianzas (VR(4), 30 días):** rechazado. En el oro de 1 h el VR está casi siempre por debajo de 1 (96 % de las rupturas en muestra, 83 % en validación), así que el umbral 1 no separa regímenes; en validación la regla pierde (−0,8 pb bruto). La variante adaptativa (dirección de las últimas 20 rupturas) tampoco es significativa.
  - Pista no confirmada: en ambos tramos las rupturas con VR > 1 rinden más que con VR < 1, pero con solo 22 casos en muestra. Un umbral relativo ya estaría contaminado por haber visto la validación: solo podría confirmarse en vivo.
- **H012 · Firma de la apertura de Nueva York:** rechazada (27-11). El movimiento de 13:30–14:30 UTC no predice el resto de la sesión (14:30–20:00).
  - Datos de 15 m de PAXG, que solo existen desde 2023: la muestra es 2023-01 → 2024-06 (354 días); validación 617 días.
  - Continuación: muestra −3,3 pb bruto (−6,3 neto, t = −2,45; casi todo el "significado" es el costo), validación +3,2 pb bruto, t ≈ 0. Correlación apertura→resto: −0,12 en muestra y +0,03 en validación.
  - Invertida (revertir la apertura): +3,3 pb bruto en muestra (no significativo) y −3,2 pb en validación. Lo contrario tampoco funciona.
  - Filtro de movimiento grande (proxy de datos macro) y ventana en hora de NY: tampoco pasan. Encaja con el cambio de régimen: antes de 2024 los movimientos de la apertura tendían a revertir; desde entonces, nada.
- **H010 · Compresión antes de la expansión (2026-11-30):** rechazada. Tras 6 h con rango en el percentil 10 de sus 60 días (días laborables, 511 casos):
  - A, seguir la tendencia de 4 h durante 12 h: muestra −3,4 pb bruto (n = 313); validación +8,4 pb bruto, t = 1,3 (n = 119).
  - B, seguir la ruptura de la caja durante 6 h: muestra −4,2 pb bruto (t neto −3,1); validación +1,8 pb bruto, sin significación.
  - Las invertidas tampoco ganan en ambos tramos. Es la cuarta prueba (tras H003, H004 y H012) en que el signo cambia entre tramos: la compresión sola no da dirección.
- **H016 · Velas horarias extremas (2026-12-01):** rechazada. Tras una vela de 1 h con |z| ≥ 3 o 4 (z = retorno / desviación de las 720 h previas; días laborables), seguir, revertir o decidir con un filtro adaptativo (dirección que rindió en las últimas 10 velas extremas ya resueltas). 18 variantes (3 reglas × H 4/12/24 h × umbral 3/4).
  - Elegida en la muestra: revertir, H = 4 h, |z| ≥ 3 (n = 322): +5,9 pb bruto, +2,9 neto con 3 pb (t 0,85), +5,4 con Exness (t 1,6); le gana al azar de otros días (99,8 %).
  - Validación (n = 293): −7,7 pb bruto, −10,7 neto 3 pb (t −2,34), −8,2 con Exness; peor que el azar (0,8 %).
  - Invertida (seguir): −5,9 / +7,7 pb bruto; en validación t 1,0 neto 3 pb: no significativa.
  - El filtro adaptativo pierde en la muestra en las 6 variantes: mirar las últimas extremas no detecta el régimen.
  - Quinto caso del mismo patrón: reversión antes de 2024-07, continuación débil después.
- **H017 · Momentum intradía, Asia + Londres → Nueva York (2026-12-02):** rechazada. Movimiento de 22 UTC (ayer) a 12 UTC; entrar a las 12 UTC siguiendo o revirtiendo, salida a las 16, 20 o 12 UTC del día siguiente, con filtro de tamaño (todos, ≥ p50 o ≥ p75 de los 60 días previos). 18 variantes.
  - Todas las de "seguir" pierden en la muestra (bruto −1 a −10,5 pb).
  - Elegida en la muestra: revertir, 12→20 UTC, |m| ≥ p75 (n = 219): +10,5 pb bruto, +7,5 neto con 3 pb (t 1,38), +10,0 con Exness (t 1,84); le gana al azar de otros días a las 12 UTC (95,8 %).
  - Validación (n = 177): −11,3 pb bruto, −14,3 neto con 3 pb (t −1,95), −11,8 con Exness; peor que el azar (2,4 %).
  - Invertida (seguir) en validación: +11,3 pb bruto, t neto 1,13: no significativa, y elegida después de mirar.
  - Por año (revertir): 2021 +25, 2022 +6, 2023 +4, 2024 +2, 2025 −12, 2026 −12 pb. El cambio no es en julio de 2024 sino gradual y nítido desde 2025.
  - Sexto caso del mismo patrón de régimen.
- **H019 · Reacción al informe de empleo, NFP (2026-12-04):** rechazada. Calendario por regla de la BLS (con enero desplazado, feriados de julio y el cierre de 2025), comprobado por volatilidad: la vela de la publicación (12 UTC en verano de EE. UU., 13 UTC en invierno) tiene una mediana de 2 veces el rango normal de esa hora. 69 casos (41 muestra, 28 validación).
  - Reacción de la primera hora: 46 pb de media (mediana 32): el movimiento sí es grande frente al costo.
  - 12 variantes (reacción de 1 o 2 h × salida 2, 6 o 24 h × seguir/revertir). Las intradía (2-6 h) dan entre −8 y +8 pb brutos en la muestra: nada.
  - Elegida en la muestra: seguir la reacción de 2 h y mantener 24 h: +20,7 pb bruto, +17,7 neto con 3 pb (t 1,48, no significativa), +20,2 con Exness.
  - Validación (n = 28): +6,8 pb bruto, +3,8 neto 3 pb (t 0,32), +6,3 Exness (t 0,53); el azar de otros días con las mismas direcciones la iguala (57 %). Invertida: negativa en ambos tramos.
  - Por año: 2021 −12, 2022 +10, 2023 +49, 2024 +19, 2025 +16, 2026 +6 pb. Sin ventaja aprovechable; el día de NFP solo sirve como aviso de volatilidad (no abrir en la hora del dato).
- **H007 · Barrida del máximo/mínimo de ayer, como señal de 1 día (2026-12-07):** rechazada. Primera vela de 1 h del día (Londres 07-11 o NY 12-19 UTC) que supera el máximo/mínimo del día hábil anterior y cierra dentro; revertir o seguir; salida 8 h, 24 h o stop en el extremo de la barrida con objetivo 2 R. 12 variantes.
  - Revertir (la idea original de "barrida de liquidez") **pierde en ambos tramos**: NY 8 h −3,7 pb bruto en la muestra (t neto −2,5) y −2,9 en la validación. Ni siquiera en el régimen de reversión de 2021-24 funciona.
  - Elegida en la muestra: seguir en NY, salida 8 h (n = 415): +3,7 pb bruto, +0,7 neto con 3 pb (t 0,27), +3,2 con Exness (t 1,2); azar de otros días 91 %.
  - Validación (n = 248): +2,9 pb bruto, −0,1 neto con 3 pb (t 0), +2,4 con Exness (t 0,56); azar 76 %. Mismo signo en las dos mitades de la muestra y en 5 de 6 años, pero el tamaño no da para operar.
  - Con stop corto y 2 R todo pierde (seguir NY −1,9 pb, t −2,9): el ruido saca el stop.
  - Consecuencia práctica: no vender una barrida del máximo (ni comprar la del mínimo) solo porque la vela cerró dentro.
- **H020 · Rango asiático (00-07 UTC) con salida al cierre de Nueva York (2026-12-08):** rechazada. Días hábiles; ruptura del rango asiático (primera vela de 1 h que cierra fuera entre 07 y 11 UTC) o deriva 00→07 UTC (|m| ≥ p50 de 60 días); seguir o revertir; salida 16 UTC, 20 UTC o 20 UTC con stop al otro lado del rango. 12 variantes.
  - La ruptura **no da nada ni antes de costos** en la muestra (entre −2 y +2 pb brutos; con stop, peor). Dejar correr hasta las 20 UTC no cambia H003.
  - Elegida en la muestra: revertir la deriva asiática, entrada 07 UTC y salida 20 UTC (n = 421): +4,5 pb bruto, +1,5 neto con 3 pb (t 0,4), +4,0 con Exness (t 1,05); azar de otros días 86 %.
  - Validación (n = 315): −12,7 pb bruto, −15,7 neto con 3 pb (t −2,4), −13,2 con Exness; peor que el azar (2,3 %).
  - Invertida (seguir la deriva): −4,5 / +12,7 pb bruto; en validación t neto 1,5 (Exness 1,9): no significativa y elegida después de mirar.
  - Por año (revertir): 2021 +1,7, 2022 +7,1, 2023 +0,9, 2024 −5,3, 2025 −9,8, 2026 −11,3 pb. Séptimo caso del patrón de régimen; la continuación de la deriva asiática desde 2025 es candidata solo para seguimiento en vivo, no regla (sería elegir mirando la validación).
- **H022 · El día después de la Fed y los shocks de la tarde de Nueva York (2026-12-10):** rechazada. Reacción de 17 → 21 UTC el día de la decisión de la Fed (calendario de 2021-2026; la vela de la decisión mide 2,9 veces el rango normal de esa hora, 48 reuniones) o cualquier día hábil con |m| ≥ p90 de 60 días ("shock", n = 94 en la muestra); al día hábil siguiente entrar a las 00 o a las 12 UTC, seguir o revertir, salida 20 UTC. 8 variantes.
  - Ninguna variante tuvo el mismo signo en las dos mitades de la muestra (todas: positiva en 2021-22, negativa en 2023-24).
  - Elegida en la muestra: seguir la reacción a la Fed desde las 00 UTC (n = 27): +24,0 pb bruto, +21,0 neto con 3 pb (t 1,28), +23,5 con Exness (t 1,43); azar de otros días 94 %.
  - Validación (n = 19): −4,4 pb bruto, −7,4 neto con 3 pb, −4,9 con Exness (t −0,14); azar 45 %. Invertida: −24,0 / +4,4 pb brutos: nada.
  - Por año: 2021 +64, 2022 +50, 2023 −6, 2024 −51, 2025 +35, 2026 −18 pb (7-8 casos por año: ruido). Los shocks generales: +8 pb (00 UTC) y +2 pb (12 UTC) brutos en la muestra, con mitades de signo opuesto.
  - Consecuencia práctica: el día después de la Fed es volátil, pero la dirección de la reacción no dice nada del día siguiente. Usar solo las zonas, con stops que aguanten el ATR de 1 h.
- **H023 · Stop corto (< 1 ATR de 1 h) en las A y B del plan del oro (2026-12-11):** rechazada. Réplica de B026 (BTC) en el oro: plan rehecho desde 2023 (PAXG, 07 UTC, rechazo en 15 m, TP1 o stop, máx. 48 h), stop original vs ampliado a ≥ 1 y ≥ 1,5 ATR de 1 h, × {A, A+B, A+B con stop < 1 ATR}: 9 variantes. El 84-87 % de las operaciones tienen stop < 1 ATR (mediana 0,75).
  - Elegida en la muestra: stop ≥ 1 ATR · solo A (n = 253): +1,6 pb bruto, −1,4 neto con 3 pb (t −0,41), +1,1 con Exness (t 0,33); azar −2,5 (diferencia +4,1, t 1,2). Con el stop original las A daban +1,5: ampliar no cambia nada.
  - Validación (n = 316): +1,3 pb bruto, −1,7 neto con 3 pb (t −0,46), +0,8 con Exness (t 0,22); azar +0,8 (diferencia +0,5). Invertida: −4,3 pb netos con 3 pb.
  - Los stops cortos del plan rindieron peor en la muestra (−2,3 vs +9,5 pb brutos con stop ≥ 1 ATR) y **mejor** en la validación (+3,4 vs −5,4): el efecto cambia de signo. A > B en la muestra (+1,5 / −3,7), B > A en la validación (+1,1 / +3,0).
  - Consecuencia práctica: el stop corto no explica que las A del seguimiento en vivo vayan mal (−1,54 R con rechazo, −5,82 R con orden pendiente, 6 y 9 casos: ruido). Ampliar el stop solo cambia el tamaño, no la ventaja; si se amplía, reducir lotes para arriesgar lo mismo. Coincide con B026 en BTC.
- **H002 · Martillo diario tras caída:** sin ventaja. No usar un martillo diario como razón para comprar.
- **H003 y H004 como reglas fijas:** ver el cambio de régimen en "Hallazgos firmes".

- **H024 · Ruptura del máximo/mínimo de ayer a favor del momentum de 20 días (réplica de B027 en el oro, 2026-12-14):** rechazada. Reglas de B027 fijadas de antemano (T3 o T23 con SMA200; orden stop en el extremo de ayer; stop 0,5 ATR14 diario; salidas 2R/3R/5R/móvil; máx. 48 h; cierre forzado el viernes 20 UTC; días hábiles). 8 variantes, ≈ 2,6 operaciones por semana.
  - Elegida con la muestra: T3·2R (la menos mala). Muestra (n 374): aciertos 29,9 % (equilibrio 41,3 %), R:B 1,42, R bruto −0,25, neto 3 pb −0,29R, **neto Exness −0,26R (t −4,5)**, −17 pb brutos, peor racha 19, semanas + 28 %, meses + 24 %; negativa los 4 años (2021-2024).
  - Validación (n 328): aciertos 42,1 % (equilibrio 36,8 %), R:B 1,72, neto 3 pb +0,09R, neto Exness +0,12R (t 1,7), +11,7 pb brutos, peor racha 13, semanas + 45 %, meses + 60 %.
  - Todas las variantes pierden en la muestra (−0,26 a −0,34R) y ganan en la validación (+0,12 a +0,44R; la mejor, T23·5R). Azar sin mirar el futuro −0,05 / +0,05R; invertida −0,32 / −0,05R (pierde en los dos tramos).
  - Mismo cambio de signo por régimen que H003, H010, H017 y H020: no replica la pista de B027 de BTC. Lección T1: en el oro, con stop de 0,5 ATR el R:B efectivo queda en 1,4-2,4 aunque el objetivo sea 5R (casi todo termina en stop). La ruptura a favor del momentum es "continuación", y en el oro la continuación solo paga desde 2024-07.
- **H025 · Primera media hora de Nueva York con objetivo amplio (T4 + T1 + T2, 2026-12-15):** rechazada. Entrada 10:00 ET a favor del retorno de 09:30–10:00 ET (PAXG 15 m, desde 2023), stop en el otro extremo de esa media hora (≈ 40-55 pb), objetivo 3R/5R o stop móvil, cierre 16:00 ET; filtros |r30| ≥ p75 de 60 días y lado de la media de 200 días. 12 variantes.
  - Muestra: todas pierden salvo p75 + MA200 (elegida 5R: n 41, 0,5/semana, aciertos 46 %, R:B 1,27, +0,03 R neto Exness, t 0,15, meses + 47 %). Sin filtros: −0,25 R (t −3,4).
  - Validación (n 77, 0,6/semana): aciertos 42,9 % (equilibrio 42,5 %), R:B efectivo 1,35, −0,004 R neto Exness (+3,7 pb brutos, +0,7 neto 3 pb, +3,2 neto Exness), peor racha 5, semanas + 44 %, meses + 56 %. Igual al azar (−0,03 R; p95 +0,20). Invertida −0,30 / −0,21 R (no simétrica).
  - Lección T1 de nuevo: el objetivo de 5R se toca en 0-2 % de los casos; en el oro intradía la salida real es por tiempo y el R:B efectivo queda en ≈ 1,3. Coincide con B030 en BTC: la primera media hora no anticipa el resto del día en estos activos.
- **H026 · Swing de 1-2 días a favor de la tendencia de 5 días con stop en el extremo de estructura (2026-12-16):** rechazada. Dirección de H021 (signo de 5 días a las 11 UTC), entrada 12 UTC, stop en el mínimo/máximo de 1 o 3 días (hasta las 11 UTC), objetivo 3R/5R o stop móvil, salida a 24/48 h; filtro "retroceso" (stop ≤ 0,5 ATR diario). PAXG 1 h, 24 variantes.
  - Elegida en la muestra: extremo de 3 días + retroceso + 5R + 48 h (n 85, 0,47 por semana): 34,1 % de aciertos con R:B 2,8 (equilibrio 26,3 %), +0,256 R neto Exness (t 1,19), +12,5 pb netos; pero solo 46 % de meses positivos, peor racha 22 pérdidas.
  - Validación (n 50, 0,39 por semana): 26 % de aciertos con R:B 1,81 (equilibrio 35,6 %), −0,275 R neto Exness (−0,334 con 3 pb; −17,2 pb brutos), 28 % de meses y 27 % de semanas positivas, peor racha 13; azar +0,037 R. Invertida también negativa (−0,43 R). Por año: 2024 −0,46, 2025 −0,01, 2026 −0,42 R.
  - Lectura: comprar en un retroceso cerca del mínimo de 3 días (o vender cerca del máximo) pone el stop donde el mercado barre; ni a favor ni en contra sirve. La versión sin filtro (todas, stop medio 189 pb) estaba cerca de cero en la muestra (+0,06 R, t 1,96, 4,9 por semana): no se miró su validación para no elegir dos veces.
  - Confirma la pista del 15-12: con stop de estructura y objetivo 5R solo el 6-14 % de las operaciones llega al objetivo en 48 h; el R:B efectivo queda en 1,8-2,8, no en 5.
- **H027 · El día después de un rango extremo, a favor del cierre, con stop en la mitad de ese día (2026-12-17):** rechazada. Día hábil (lun-jue) con rango ≥ 1,5 o 2 ATR de 14 días; al día siguiente, entrada a las 00 o 07 UTC del lado del cierre (respecto de la mitad del rango), stop en la mitad del día extremo, objetivo 3R/5R o stop móvil, salida a 24/48 h. 24 variantes.
  - Elegida en la muestra (mejor R neto Exness con n ≥ 30 y mismo signo en las dos mitades): umbral 1,5 ATR, entrada 07 UTC, 3R, 24 h (n 80, 0,45 por semana): 40 % de aciertos con R:B 1,59 (equilibrio 38,6 %), +0,020 R neto Exness (t 0,14; −0,025 con 3 pb; −3,3 pb brutos), peor racha 5, 36 % de semanas y 42 % de meses positivos; azar −0,08 R (p95 +0,14). Invertida ≈ 0 (−0,005 R). En la muestra casi todas las variantes eran negativas (el régimen de reversión anterior a 2024-07).
  - Validación (n 61, 0,48 por semana): 50,8 % de aciertos con R:B 1,28 (equilibrio 43,9 %), +0,126 R neto Exness (t 0,84; +0,090 con 3 pb; +37,9 pb brutos), peor racha 8, 50 % de semanas y 52 % de meses positivos; azar −0,05 R (p95 +0,18). Por año: 2024 −0,62, 2025 +0,25, 2026 +0,40. Invertida −0,404 R (t −3,2; 20 % de meses +).
  - No pasa: en la muestra los meses positivos son 42 % y no supera el p95 del azar en ningún tramo. Solo el 7-10 % llega a 3R: el R:B efectivo es 1,3-1,6 (de nuevo la salida es por tiempo). Lo único firme es negativo: ir **contra** el día extremo desde 2024-07 pierde (t −3,2), coherente con el hallazgo 1 (régimen de continuación).

## Lecciones de método

- **H028 · Filtro de régimen de volatilidad (ATR5/ATR60) sobre el plan del oro (2026-12-18):** rechazada. El plan rehecho desde 2023 (`backtest_plan.correr`, rechazo en 15 m, TP1, sin tocar zonas ni stops), filtrado por el ATR de 5 días / ATR de 60 días del día anterior: no operar si > 1,25 o < 0,80, o solo ≤ 1 o ≥ 1, × {A+B, todas}: 10 variantes.
  - Elegida en la muestra: A+B, no operar si ratio < 0,80 (n 238, 3,2 por semana): 45,8 % de aciertos con R:B 1,15 (equilibrio 46,4 %), −0,029 R neto Exness (−0,104 con 3 pb; +0,86 pb brutos), peor racha 6, 42 % de semanas y 50 % de meses positivos; no supera al filtro al azar (p95 +0,012). Validación (n 299, 2,3 por semana): 45,5 % con R:B 1,39 (equilibrio 41,8 %), +0,073 R neto Exness (t 0,96; +0,006 con 3 pb), peor racha 7, 50 % de semanas y 62 % de meses +; pero el plan A+B **sin filtro** da lo mismo (+0,072 R, 60 % de meses) y los días excluidos también (+0,070): el filtro no separa nada. Azar del backtest −0,09 / −0,00 R.
  - Dato de contexto (no es hallazgo): en la validación el plan A+B sin filtro rinde +0,07 R por operación con Exness (t 1,1; ≈ 0 con 3 pb) y su R:B efectivo es 1,35, no 3: casi todo termina antes de TP1 por stop. La volatilidad relativa no decide cuándo no operarlo.
- Antes de elegir hipótesis, hacer `git pull` y releer el registro: el 30-11 se repitió por error H012, que ya se había probado el 27-11 (se descartó el duplicado).
- Patrón repetido (H003, H004, H010, H012, H016, H017, H020; H018 lo confirma desde el otro lado: una regla que se adapta a los últimos 120 casos mantiene el signo): reglas de continuación pierden antes de 2024-07 y ganan poco después. Cualquier regla nueva de continuación/reversión debe mirarse con esta sospecha; el valor está en detectar el régimen, no en la regla.

- Mirar siempre la media **bruta** (antes de costos), no solo la neta. Una señal "muy negativa" puede ser solo el costo.
- Si una señal sale negativa, probar la **invertida** antes de concluir que "lo contrario funciona".

## Prueba hacia atrás del plan diario (2026-11-30)

`backtest_plan.py oro` rehace el plan de cada día hábil desde 2023 (PAXG, plan a las 07 UTC) y simula sus operaciones con la regla de rechazo en 15 m, stop o TP1, y salida a las 48 h; 3 pb de costo. Resultados en `backtest_plan.json`.

- **El plan, tal cual, no gana después de costos**: −3,5 pb por operación en la muestra y −2,4 pb en la validación (≈ 0 antes de costos). Sin ventaja absoluta.
- **Sí le gana al azar**: la misma operación abierta en un momento al azar del día rinde 5,8 pb peor en la muestra (t 2,6) y 4,5 pb peor en la validación (t 2,1). Zonas y confirmación aportan algo, pero no alcanza para cubrir el costo.
- **Las C son claramente peores** (−8,3 y −12,2 pb; t −2,3 en validación). A y B no se distinguen; la ★ no es mejor que cualquier A.
- **Contra el sesgo y ventas: peor** en los dos tramos. A favor del sesgo y compras quedan cerca de cero en la validación.
- Pendiente (seguimiento, no regla): probar dejar correr hasta TP2 o con stop móvil, coherente con el régimen de continuación; descartar las C.
- **Formas de salir (probado el mismo día): ninguna lo vuelve rentable.** Todo a TP2: −8,5 pb en la muestra (t −3,2) y +1,7 en la validación (t 0,5). Stop a la entrada al tocar TP1 y apuntar a TP2: −9,8 / −0,3. Mitad en TP1 y resto a TP2: −6,7 / −1,3. Sin las C y a favor del sesgo, lo mejor de la validación es +2,5 pb (no significativo). Que TP2 pase de muy malo a levemente bueno encaja con el cambio de régimen, pero no alcanza.
- **Lectura:** el plan opera *rechazos* en zonas (apuesta a que el precio rebota), y desde 2024 el oro premia la *continuación*. La idea a probar es la inversa: operar la ruptura de la zona.
- **Corrección (mismo día):** la comparación con el azar sorteaba momentos del mismo día, incluso antes de que el precio llegara a la zona, y eso miraba el futuro. Con el azar bien hecho (velas de cualquier día del mismo tramo) **el plan no le gana al azar** en el oro (+2,0 pb en la muestra, t 0,9; −0,1 en la validación).
- **Ruptura de las zonas** (`backtest_ruptura.py`, cerrar en 15 m del otro lado y operar a favor; 1,5 · 2 · 3 R; filtros por sesgo, horario y peso): **rechazada**: pierde más que el azar en los dos tramos (todas, 2 R: −10,8 pb, t −4,7 en la muestra; −7,6, t −3,0 en la validación). El régimen de continuación del oro no se aplica a romper zonas intradía.
- **Falsa ruptura** (`backtest_falsa_ruptura.py`, en contra apenas rompe, o al volver a cerrar dentro en menos de 2 h): **rechazada**: inversa 2 R −1,6 / −0,9 pb; falla −6,3 / −3,6. Le gana al azar por poco y sin significancia.
- **Conclusión del 30-11 (≈ 45 variantes): operar las zonas del plan en 15 m no tiene ventaja después de costos, ni a favor ni en contra.** El plan sirve como mapa, no como sistema. No gastar más sesiones en ajustar zonas intradía; buscar ventajas en plazos más largos (días o semanas), donde el costo pesa menos.
- **Costo real: el usuario opera en Exness (CFD).** Medido en su app el 30-11: el oro cuesta ≈ 0,5 pb (spread 0,02 USD + tarifa 0,13 USD por onza), no 3. Recalculado con 0,5 pb, el plan del oro sigue en cero: −1,0 / +0,1 pb (todas), +1,0 / +0,2 (A). **En el oro el problema no es el costo: antes de costos las zonas ya dan ≈ 0.** Informar desde ahora neto con 3 pb y con `costo_broker` (motor.ACTIVOS).
- Corrección del objetivo (30-11): el usuario busca trading diario e intradía (de minutos a 1-2 días); el retiro lo maneja aparte. Buscar ideas intradía con movimiento grande frente al costo, no en plazos de semanas.

## Cómo usar esto en el plan diario

- El plan mecánico (`plan_diario.py`) da zonas por coincidencia de niveles.
- Mientras no exista un detector de régimen validado (H006 falló el 26-11), se mantiene la regla prudente: **a favor del sesgo diario y con confirmación en 15 m**.
- Desde julio de 2024 el régimen premia la continuación. Los días de ruptura fuerte, no apostar contra el movimiento.

## Ideas de traders para probar (11-12)

Ver `investigacion/ideas_traders.md`: R:B 5:1 y stop móvil (T1), filtro de la media de 200 días (T2), momentum de 20/60 días (T3), primera media hora → última media hora (T4), ruptura de volatilidad de Williams (T5), días de tendencia de Raschke (T6) y achicar tras rachas malas (T7). Son candidatas prioritarias para las próximas sesiones; probarlas con las mismas reglas y anotar el resultado. **Probadas en el oro:** T1 + T2/T3 (H024, 14-12: rechazada, cambio de signo por régimen). T4 (H025, 15-12: rechazada). Stop de estructura con salida de 1-2 días (H026, 16-12: rechazada). Día después de un rango extremo con stop en su mitad (H027, 17-12: rechazada). Filtro ATR5/ATR60 para no operar el plan (H028, 18-12: rechazada). T6 como continuación en retroceso a la EMA 20 de 1 h (H029, 18-12: rechazada, gana solo desde 2024-07) y salida a 1,5R sobre el plan (H030, 18-12: rechazada). T5 ruptura de volatilidad de Williams (H031, 21-12: rechazada, cambio de signo por régimen). Siguiente: T7 (achicar tras rachas), pero necesita antes una regla con ventaja. Ruptura del extremo de 20 días a favor (H035, 25-12: rechazada, meses + 44 % en la muestra).

## 18-12 · Continuación y R:B 1,5

Dos preguntas, con separación estricta muestra / validación, azar de otros días con la misma geometría (200 repeticiones, p95) y señal invertida. Ninguna pasa el criterio (R neto positivo en los dos tramos, aciertos sobre el equilibrio, mayoría de meses + y mejor que el azar).

- **H029 · Continuación en retroceso a la EMA 20 de 1 h (T6 de Raschke): rechazada.** Días de tendencia (sesgo EMA20/EMA50 diario del plan o momentum de 20 días); vela de 1 h que toca la EMA 20 de 1 h y cierra a favor, tras un impulso de ≥ 1 ATR de 1 h; stop en el extremo del retroceso; 1,5R/2R/3R/móvil, 24/48 h; 16 variantes. Elegida en la muestra: sesgo EMA · 3R · 24 h.
  - Muestra (2021 → 2024-06): n 482 (2,7/semana), aciertos 33,6 % con R:B 1,94 (equilibrio 34,1 %), −0,012R bruto, −0,101R neto 3 pb, **−0,027R neto Exness** (−1,8 pb bruto, −4,8 neto 3 pb, −2,3 Exness), peor racha 14, semanas + 36 %, **meses + 43 %**; azar media −0,149, p95 −0,060 (sí lo supera).
  - Validación: n 342, aciertos 37,7 % con R:B 2,23 (equilibrio 30,9 %), +0,21R bruto, +0,129R neto 3 pb, **+0,196R neto Exness (t 2,2)** (+3,9 pb bruto, +0,9 neto 3 pb, +3,4 Exness), peor racha 14, semanas + 47 %, meses + 53 %; supera el p95 del azar (0,15). Invertida −0,19 / −0,11R.
  - Por año: 2021 −0,29 · 2022 +0,13 · 2023 +0,11 · 2024 −0,05 · 2025 +0,21 · 2026 +0,34. Es la primera regla del oro que le gana al azar en los dos tramos, pero en la muestra no cubre el costo y en ningún tramo hay mayoría clara de meses +. Las otras 15 variantes, todas negativas en la muestra (el momentum de 20 días, peor: −0,10 a −0,16R).
- **H030 · El plan, solo a favor del sesgo con rechazo, salida a 1,5R: rechazada.** Mismo plan rehecho desde 2023 (sin tocar zonas ni stops), 48 h.
  - 1,5R muestra (2023 → 2024-06): n 273 (3,7/semana), aciertos 39,2 % con R:B 1,39 (equilibrio 41,9 %), −0,063R bruto, −0,159 neto 3 pb, **−0,079R Exness**, peor racha 9, meses + 39 %; bajo el p95 del azar (0,077).
  - 1,5R validación: n 347 (2,7/semana), aciertos 45,2 % con R:B 1,43 (equilibrio 41,2 %), +0,098R bruto, +0,014 neto 3 pb, **+0,084R Exness** (+2,3 pb bruto, −0,7 neto 3 pb, +1,8 Exness), peor racha 9, semanas + 55 %, meses + 63 %; bajo el p95 del azar (0,105). Invertida −0,001 / −0,095R.
  - Comparación (a favor): 2R −0,176 / +0,142R; **TP1 del plan −0,053 / +0,102R**. Por nota, 1,5R: A −0,064 / +0,110 (n 235 / 275); B −0,171 / −0,015 (n 38 / 72). Contra el sesgo, 1,5R: +0,052 / +0,006.
  - Lectura: con el stop del plan, el objetivo de 1,5R sube los aciertos a 45 % pero el R:B efectivo baja a 1,4 y el resultado queda **por debajo del TP1 que el plan ya usa**. "Acertar más con objetivo más corto" no da nada nuevo; el problema sigue siendo la muestra 2023-24 (régimen de reversión), no la salida.
- **20-12 · H029 pasa a seguimiento en vivo (pedido del usuario), sin dinero real y sin cambiar sus reglas** (ema · 3R · 24 h). Medidor: `python3 investigacion/seguimiento_h029.py` (después de `datos.py oro`); guarda los casos en la clave "H029" de seguimiento.json desde el 18-12 15 UTC. No es un hallazgo: no pasó el criterio (muestra −0,027R, meses + 43 %). Se revisa con ≥ 30 casos en vivo. Referencia, no cuenta como vivo: en el backtest, del 14 al 18-12 dio +3, −1, +3, −1 y +0,85R. En vivo al 22-12: 1 cerrada (venta 21-12, +2,99R Exness), 1 de 30.
- **Conclusión del día:** la continuación (H029, H030) vuelve a ganar solo desde 2024-07. Lo único consistente con el régimen actual es operar a favor y dejar algo de recorrido (2R-3R), pero sin una muestra positiva no es una regla: no se cambia el plan. Cuenta de variantes del oro: ≈ 264.

## 21-12 · Ruptura de volatilidad de Williams (T5)

- **H031 · Orden stop en la apertura ± k·rango de ayer, intradía con 3R o stop móvil: rechazada.** Apertura 00 o 07 UTC, k 0,5/0,8, primera ruptura antes de las 20 UTC, stop en la apertura o a mitad, objetivo 3R o móvil, máximo 24 h; 16 variantes. En la vela de entrada solo cuenta el stop si el cierre lo cruza (la primera corrida contaba mínimos anteriores a la entrada; corregido antes de validar).
  - Las 16 variantes pierden en la muestra (−0,16 a −0,80R neto Exness). Elegida: 00 UTC · k 0,8 · stop en la apertura · 3R.
  - Muestra (2021 → 2024-06): n 345 (1,9/semana), aciertos 40,0 % con R:B 1,01 (equilibrio 49,8 %), −0,154R bruto, −0,190 neto 3 pb, **−0,160R neto Exness (t −3,2)** (−18,6 pb bruto, −21,6 neto 3 pb, −19,1 Exness), peor racha 8, semanas + 38 %, **meses + 29 %**; azar −0,033 (p95 +0,056).
  - Validación: n 279 (2,2/semana), aciertos 52,0 % con R:B 1,45 (equilibrio 40,8 %), +0,185R bruto, +0,155 neto 3 pb, **+0,180R neto Exness (t 2,8)** (+16,5 pb bruto, +13,5 neto 3 pb, +16,0 Exness), peor racha 10, semanas + 55 %, meses + 67 %; supera el p95 del azar (0,128). Por año: 2021 −0,20 · 2022 −0,10 · 2023 −0,18 · 2024 −0,19/−0,02 · 2025 +0,31 · 2026 +0,16.
  - Invertida: +0,073R en la muestra (meses + 62 %) y −0,194R en la validación: **el mismo cambio de signo por régimen** que H003, H024, H029. El objetivo de 3R se toca solo en el 2-5 % de los casos: el R:B efectivo vuelve a quedar en 1-1,5.
  - Lectura: es la cuarta regla de continuación (H024, H029, H031) que gana con fuerza desde 2025 y pierde con la misma fuerza en 2021-24. No pasa el filtro. Si alguna vez se valida un detector de régimen, estas reglas serían las candidatas a encender con él. Cuenta de variantes del oro: ≈ 280.

## 22-12 · Detector de régimen sobre la ruptura de Williams

- **H032 · Encender o invertir la ruptura de H031 según un detector que solo mira el pasado: rechazada.** Geometría fija de H031 (00 UTC · k 0,8 · stop en la apertura · 3R · 24 h; no se re-optimiza). Detectores: R medio de las últimas 20/40/80 rupturas ya cerradas, autocorrelación de orden 1 de los retornos de 1 h (20 días) o diarios (60 días). Modos: filtro (solo continuación) o adaptativo (en reversión se opera en contra). 10 variantes.
  - Elegida en la muestra: autocorrelación de 1 h · adaptativo. Muestra (2021 → 2024-06): n 345 (1,9/semana), aciertos 51,0 % con R:B 1,22 (equilibrio 45,1 %), +0,093R bruto, +0,057 neto 3 pb, **+0,087R neto Exness (t 1,6)** (+9,9 pb bruto, +6,9 neto 3 pb, +9,4 Exness), peor racha 6, semanas + 50 %, meses + 62 %; supera el p95 del azar (0,069).
  - Validación: n 279 (2,2/semana), aciertos 42,7 % con R:B 0,99 (equilibrio 50,1 %), −0,109R bruto, −0,139 neto 3 pb, **−0,114R neto Exness (t −2,1)** (−12,7 pb bruto, −15,7 neto 3 pb, −13,2 Exness), peor racha 11, semanas + 38 %, **meses + 37 %**; azar +0,043 (p95 0,162). Invertida: −0,174 / +0,100R.
  - Lectura: la autocorrelación de 1 h del oro es negativa casi siempre (97 % de los días en la muestra, 76 % en la validación), así que el detector apenas enciende la continuación y en la práctica es la señal invertida de H031: hereda su cambio de signo. Los detectores por rendimiento reciente (rendN) quedan ≈ 0 en la muestra y el modo filtro casi nunca opera. Un detector de régimen "barato" no resuelve el problema de H024/H029/H031. Cuenta de variantes del oro: ≈ 290.

## 22-12 · Detector de régimen de H018 sobre H029 y H031

- **H032 (pedido del usuario): débil.** Sin tocar las reglas base (H029 ema·3R·24h; H031 00h·k0,8·apertura·3R), la regla se opera, se apaga o se invierte según la media del R bruto de sus últimas N operaciones ya cerradas (cierre = entrada + 24 h; sin mirar el futuro). N 30/60/120 × apagar/invertir × 2 reglas = 12 variantes; elegida una por regla en la muestra; validación mirada una vez. Azar = detector al azar con la misma fracción de casos encendidos.
  - **H029 + apagar, N 120:** muestra n 240 (2,6/semana), aciertos 34,2 % con R:B 2,11 (equilibrio 32,2 %), +0,057R bruto, −0,044 neto 3 pb, **+0,040R neto Exness (t 0,4)**, peor racha 9, semanas + 38 %, **meses + 45 %**; azar +0,069 (p95 0,156). Validación n 207 (1,75/semana), 41,1 % con R:B 2,18 (equilibrio 31,5 %), +0,293R bruto, +0,222 neto 3 pb, **+0,282R Exness (t 2,4)**, peor racha 12, semanas + 53 %, meses + 62 %; azar +0,201 (p95 0,319). En la muestra el detector invertido rinde más (+0,114): el detector no separa nada. **Rechazada.**
  - **H031 + invertir, N 120:** muestra n 225 (1,9/semana), aciertos 48,0 % con R:B 1,26 (equilibrio 44,2 %), +0,060R bruto, +0,022 neto 3 pb, **+0,054R Exness (t 0,8)** (+5,5 pb bruto, +2,5 neto 3 pb, +5,0 Exness), peor racha 6, semanas + 47 %, **meses + 57 %**. Validación n 279 (2,2/semana), 49,5 % con R:B 1,47 (equilibrio 40,5 %), +0,150R bruto, +0,120 neto 3 pb, **+0,145R Exness (t 2,2)** (+13,1 pb bruto, +10,1 neto 3 pb, +12,6 Exness), peor racha 10, semanas + 51 %, meses + 63 %. Pasa el filtro mínimo (R neto + en los dos tramos, aciertos sobre el equilibrio, mayoría de meses +), **pero no le gana al azar**: en la muestra el detector dijo "invertir" el 100 % de las veces (es la H031 invertida, sin detección real) y en la validación encendió el 71 % y rinde menos que operar siempre (+0,180) y que el p95 del azar (0,155). Tardó 5 meses en pasar a "seguir" (27-11-2024; en H029, 10-09-2024): 2024 queda en −0,05R.
  - Lectura: el detector reconoce el cambio de régimen, pero tarde y sin ventaja sobre el azar; el R:B efectivo sigue en 1,3-2,2, no 3. No es una regla ni se pone en el plan. Hoy los dos detectores dicen "seguir" (media de las últimas 120: H029 +0,30R, H031 +0,19R). Cuenta de variantes del oro: ≈ 292.

## 23-12 · Sopa de tortugas (falsa ruptura del extremo de varias semanas)

- **H033 · Falsa ruptura del mínimo/máximo de 10 o 20 días (Raschke y Connors), en contra, con 3R o stop móvil: rechazada.** Extremo de los N días previos con ≥ 4 días de antigüedad; perforación en 1 h y vuelta a cerrar dentro en ≤ 6 velas; entrada en la apertura siguiente; stop tras el nuevo extremo − 0,1 ATR de 1 h; 3R o móvil; 24/48 h; 8 variantes. Familia distinta de H007 (extremo de ayer) y de las zonas del plan.
  - Las 8 variantes pierden en la muestra (−0,22 a −0,46R neto Exness), incluso en el régimen de reversión de 2021-24. Elegida: N 10 · móvil · 24 h.
  - Muestra: n 76 (0,4/semana), aciertos 44,7 % con R:B 0,71 (equilibrio 58,4 %), −0,211R bruto, −0,293 neto 3 pb, **−0,224R Exness (t −2,1)** (−6,2 pb bruto, −9,2 neto 3 pb, −6,7 Exness), peor racha 9, semanas + 42 %, **meses + 33 %**; azar −0,096 (p95 +0,085).
  - Validación: n 51 (0,4/semana), aciertos 33,3 % con R:B 1,08 (equilibrio 48 %), −0,284R bruto, −0,379 neto 3 pb, **−0,300R Exness (t −2,1)** (−16,7 pb bruto, −19,7 neto 3 pb, −17,2 Exness), peor racha 6, semanas + 33 %, meses + 33 %; azar −0,02 (p95 0,31).
  - Invertida (seguir la ruptura del extremo de 10 días): −0,111R en la muestra (meses + 46 %) y **+0,586R en la validación** (n 51, aciertos 61 %, R:B 1,8, meses + 63 %). Es el mismo cambio de signo por régimen que H024/H029/H031, no "lo contrario funciona".
  - Lectura: tampoco la reversión en extremos de varias semanas tiene ventaja; el R:B alto no aparece en ninguna familia probada. Cuenta de variantes del oro: ≈ 300.

## 24-12 · Imán de números redondos (H009 → H034)

- **H034 · Hacia el múltiplo redondo aún no tocado, con objetivo en el nivel y R:B 3: débil (no pasa el filtro).** PAXG 1 h, lunes a viernes, señal al cierre de 07 a 15 UTC; nivel = múltiplo de S (50/100 USD) más cercano no tocado desde las 00 UTC, a 0,5-1,5 o 1-3 ATR de 1 h; entrada en la apertura siguiente hacia el nivel; objetivo en el nivel, stop a 1/3 de la distancia; máx. 8/24 h; una por día. 8 variantes; controles: azar de otros días (misma geometría), la misma regla con la rejilla desplazada 2..48 USD (25 rejillas) e invertida.
  - Elegida en la muestra: S 50 · 1-3 ATR · 24 h. Las bandas cortas (0,5-1,5 ATR) pierden mucho (−0,43 a −0,46R): con el stop a 1/3 de una distancia corta el ruido lo saca.
  - Muestra (2021 → 2024-06): n 530 (2,9/semana), aciertos 27,0 % con R:B 2,64 (equilibrio 27,5 %), −0,017R bruto, −0,164 neto 3 pb, **−0,042R neto Exness (t −0,6)** (+0,3 pb bruto, −2,7 neto 3 pb, −0,2 Exness), peor racha 12, semanas + 43 %, **meses + 36 %**; azar −0,224 (p95 −0,129) y rejillas desplazadas −0,195 de media: **el redondo queda por encima de las 25 rejillas**.
  - Validación: n 522 (4,0/semana), aciertos 29,3 % con R:B 2,88 (equilibrio 25,7 %), +0,138R bruto, −0,010 neto 3 pb, **+0,113R neto Exness (t 1,45)** (+2,4 pb bruto, −0,6 neto 3 pb, +1,9 Exness), peor racha 13, semanas + 45 %, meses + 60 %; azar −0,043 (p95 0,070) y rejillas −0,026: otra vez por encima de las 25.
  - Por año: 2021 −0,26 · 2022 +0,20 · 2023 +0,12 · 2024 −0,25/+0,17 · 2025 +0,36 · 2026 −0,11. Invertida (alejarse del nivel): −0,21 / −0,10R. No es el patrón de cambio de signo por régimen (2022-23 positivos).
  - Lectura: es el primer efecto del oro que aparece en **los dos tramos frente a sus controles** (≈ +0,15-0,18R sobre niveles al azar y sobre el azar de otros días), pero en términos absolutos no gana en 2021-24 y la mayoría de los meses de la muestra son negativos: no sirve como regla. Ojo: PAXG cotiza ≈ 0,5-0,7 % bajo Hyperliquid/contado, así que sus redondos no coinciden con los del mercado; que igual aparezca algo es curioso, no una base para operar. Cuenta de variantes del oro: ≈ 308.

## 25-12 · Ruptura del extremo de 20 días a favor de la tendencia (H035)

- **H035 · Primera vela de 1 h que cierra fuera del máximo/mínimo de 20 días, a favor de la tendencia, 3R: rechazada.** Equivalente de B042 (BTC). Nivel de 20 días de PAXG diario (sin hoy); una señal por lado y día, lunes a viernes; filtro opcional del sesgo EMA20/EMA50 de ayer; entrada en la apertura siguiente; stop en el extremo de 4 velas ∓ 0,1 ATR o a 1,5 ATR de 1 h; objetivo 3R; 24/48 h; cierre forzado el viernes 20 UTC. 8 variantes.
  - En la muestra solo las dos con filtro de tendencia y stop de 1,5 ATR quedan apenas positivas (+0,04/+0,05R); sin filtro o con stop de estructura, todas negativas (−0,01 a −0,21R). Elegida: ema · 1,5 ATR · 48 h.
  - Muestra (2021 → 2024-06): n 84 (0,47/semana), aciertos 33,3 % con R:B 2,21 (equilibrio 31,1 %), +0,063R bruto, 0,000 neto 3 pb, **+0,052R neto Exness (t 0,3)** (−2,1 pb bruto, −5,1 neto 3 pb, −2,6 Exness: el R es positivo solo porque las ganancias caen en días de stop más corto), peor racha 9, semanas + 37 %, **meses + 44 %**; azar −0,139 (p95 +0,095): no lo supera. Por año: 2021 +0,14 · 2022 −0,38 · 2023 +0,31 · 2024 +0,47.
  - Validación: n 92 (0,72/semana), aciertos 41,3 % con R:B 2,37 (equilibrio 29,7 %), +0,383R bruto, +0,313 neto 3 pb, **+0,372R neto Exness (t 2,0)** (+12,4 pb bruto, +9,4 neto 3 pb, +11,9 Exness), peor racha 7, semanas + 51 %, meses + 60 %; azar +0,061 (p95 0,347): lo supera por muy poco. Por año: 2024 −0,20 · 2025 +0,56 · 2026 +0,35.
  - Invertida: −0,032 / −0,297R. El objetivo de 3R se toca en el 17 % / 28 % de los casos.
  - Lectura: a diferencia de H024/H031, en la muestra no pierde (2023-24 positivos), pero no alcanza: meses + 44 %, t 0,3 y bajo el azar. Pocas entradas (≈ 3 por mes) y R:B ≈ 2,2-2,4 efectivo. Igual que B042 en BTC: algo de R, pocos meses positivos. No es regla; no se pone en seguimiento. Cuenta de variantes del oro: ≈ 316.

## 27-12 · Cartera de reglas: oro y BTC juntas (cartera_reglas.py)

Pedido del usuario: ver si las reglas candidatas operadas juntas dan meses más parejos. Conjunto fijado antes de mirar
(sin elegir nada): H029 + H035 + B042 (las tres en seguimiento en vivo), y para comparar, con B027 y solo las dos rupturas
de 20 días. 1 R por operación, netos de Exness. Meses sin operaciones cuentan como no positivos.

| Cartera | Tramo | Op./mes | R/año | Meses + | Trimestres + | Peor mes | Peor caída |
|---|---|---|---|---|---|---|---|
| H029 + H035 + B042 | muestra | 17,5 | +8,5 | 55 % | 43 % | −16,6 R | −62,6 R |
| H029 + H035 + B042 | validación | 19,0 | +60,5 | 67 % | 70 % | −11,1 R | −38,0 R |
| Rupturas 20 días (H035 + B042) | muestra | 6,0 | +12,3 | 36 % | 64 % | −8,2 R | −24,0 R |
| Rupturas 20 días (H035 + B042) | validación | 7,4 | +32,2 | 60 % | 80 % | −7,1 R | −11,9 R |
| Con B027 | muestra | 32,7 | +19,2 | 55 % | 64 % | −21,3 R | −79,3 R |
| Con B027 | validación | 33,9 | +79,4 | 60 % | 80 % | −20,3 R | −52,3 R |

- **Las reglas casi no se mueven juntas:** correlación mensual entre oro y BTC entre −0,18 y +0,27 (validación ≈ 0).
  Por eso juntarlas sí empareja: ninguna sola pasa del 53 % de meses positivos y la cartera principal llega al 67 %
  en validación. B027 y B042 sí se parecen (0,68-0,69): son casi la misma apuesta y no conviene sumarlas.
- **La más sana es la de las dos rupturas de 20 días:** positiva en los dos tramos, 64-80 % de trimestres positivos
  y la menor caída. Pero en la muestra los meses positivos son solo 36 % (muchos meses chicos o sin operaciones).
- **H029 pesa en la muestra:** −13 R y una caída de −50 R en 2021-24; es la que hace la caída de −62,6 R de la cartera
  principal. En validación es la que más aporta. Hay que ver en vivo cuál de las dos caras es la real.
- **El riesgo por operación tiene que bajar si se juntan:** con 1 % cada una, la peor caída de la cartera principal
  habría sido −62 % de la cuenta y la de las rupturas −24 %. Para quedar por debajo de ≈ −10/−12 % harían falta
  ≈ 0,5 % por operación en las rupturas y ≈ 0,2 % en la principal. Esto pasa a los criterios de junio.
- **Conclusión honesta:** juntar reglas mejora la consistencia y es el camino correcto para el objetivo mensual,
  pero no convierte reglas débiles en firmes: en la muestra sigue sin haber mayoría de meses positivos con riesgo
  aceptable. Se evalúa en junio como cartera, con los casos en vivo.

## 28-12 · Robustez de H035 a parámetros vecinos (h035r_robustez_vecinos.py)

Misma regla de H035 (sesgo EMA20/EMA50 de ayer, entrada en la apertura siguiente, 3R, 48 h, cierre el viernes 20 UTC),
cambiando solo los días del extremo (10/15/20/25/30/55) y el stop (1,0/1,5/2,0 ATR de 1 h). Rejilla fijada antes; no se
elige ninguna. R neto Exness (meses +):

| Días | Stop 1,0 muestra / validación | Stop 1,5 muestra / validación | Stop 2,0 muestra / validación |
|---|---|---|---|
| 10 | −0,12 (35 %) / −0,03 (39 %) | +0,03 (49 %) / +0,19 (50 %) | −0,06 (43 %) / +0,43 (57 %) |
| 15 | −0,02 (42 %) / +0,12 (48 %) | +0,11 (52 %) / +0,33 (59 %) | −0,04 (45 %) / +0,52 (67 %) |
| **20** | −0,17 (34 %) / +0,19 (56 %) | **+0,05 (44 %) / +0,37 (60 %)** | −0,13 (38 %) / +0,58 (68 %) |
| 25 | −0,16 (35 %) / +0,16 (57 %) | −0,03 (42 %) / +0,39 (65 %) | −0,13 (35 %) / +0,61 (74 %) |
| 30 | −0,18 (37 %) / +0,14 (55 %) | −0,07 (40 %) / +0,40 (65 %) | −0,16 (37 %) / +0,68 (75 %) |
| 55 | −0,22 (39 %) / +0,12 (50 %) | −0,09 (43 %) / +0,27 (61 %) | −0,09 (43 %) / +0,59 (67 %) |

n por tramo: 55-131 (más días → menos casos). Señal invertida negativa en las 36 celdas (−0,03 a −0,46 R).

- **Validación: robusta.** 17 de 18 vecinos positivos (mediana +0,35 R, meses + 60 %); con stop 2,0 ATR todos entre
  +0,43 y +0,68 R. En el régimen de 2024-26, romper el extremo de varias semanas a favor de la tendencia funciona
  con casi cualquier parámetro: no es un accidente de 20 días.
- **Muestra: no robusta.** 15 de 18 negativos (mediana −0,09 R, meses + 41 %); solo 10/15/20 días con 1,5 ATR quedan
  apenas positivos (t < 0,7). El +0,05 R de la elegida en 2021-24 fue suerte de parámetros (el stop de 1,5 ATR es
  el mejor de la muestra en todos los días, un pico local que no se ve en la validación, donde gana 2,0).
- **Lectura:** H035 es una regla **de régimen** (tendencia fuerte del oro desde 2024), no una regla de siempre. Si el
  oro vuelve a un régimen de rango como 2021-23, hay que esperar pérdidas pequeñas (≈ −0,1 R por operación). El
  seguimiento en vivo mide justamente eso. No se cambia la regla (20 días, 1,5 ATR) aunque 2,0 ATR luzca mejor en la
  validación: elegirlo ahora sería optimizar sobre la validación. Propuesta para el usuario (no aplicada): en junio,
  exigir a H035 además un detector de régimen probado antes de operarla, o aceptar que tendrá años negativos.
- Cuenta de variantes del oro: ≈ 334 (18 de estabilidad, no son reglas nuevas).

## 29-12 · Robustez de H029 a parámetros vecinos y por qué perdió en 2021-24 (h029r_robustez_vecinos.py)

Misma regla de H029 (sesgo EMA20/EMA50 diario de ayer, vela de 1 h que toca la EMA de 1 h y cierra a favor, impulso
previo en 12 velas, stop en el extremo de 4 velas ± 0,1 ATR, 24 h, una por día, lunes a viernes), cambiando solo la EMA
de 1 h (15/20/25/30), el impulso (0,75/1,0/1,25/1,5 ATR) y el objetivo (2,5/3/3,5R): 48 celdas fijadas antes, sin
elegir. R neto Exness por operación (meses +), objetivo 3R · muestra 2021 → 2024-06 / validación 2024-07 → hoy:

| EMA 1 h | impulso 0,75 | impulso 1,0 | impulso 1,25 | impulso 1,5 |
|---|---|---|---|---|
| 15 | −0,12 (45 %) / +0,16 (67 %) | −0,11 (45 %) / +0,20 (60 %) | −0,02 (45 %) / +0,25 (63 %) | −0,05 (45 %) / +0,19 (67 %) |
| **20** | −0,08 (45 %) / +0,14 (53 %) | **−0,03 (43 %) / +0,20 (53 %)** | −0,00 (45 %) / +0,15 (53 %) | −0,00 (38 %) / +0,11 (60 %) |
| 25 | −0,05 (43 %) / +0,09 (50 %) | −0,03 (40 %) / +0,11 (53 %) | +0,01 (43 %) / +0,09 (50 %) | +0,03 (45 %) / +0,02 (63 %) |
| 30 | −0,04 (40 %) / +0,08 (57 %) | −0,05 (36 %) / +0,09 (50 %) | +0,03 (40 %) / +0,06 (50 %) | +0,05 (57 %) / −0,03 (37 %) |

n por tramo: muestra 280-566, validación 240-410. Aciertos medios 31-33 % (muestra) y 35-38 % (validación) con R:B
efectivo 1,9-2,3 (el objetivo de 3R casi nunca se toca entero en 24 h). t de la muestra −2,4 a +0,8; de la validación
−0,3 a +3,0. Objetivo 2,5R / 3R / 3,5R casi idénticos (mediana −0,03 / +0,11-0,13 R): la salida no importa.
Señal invertida negativa en 83 de 96 casos (muestra ≈ −0,19 R).

- **Validación: positiva en 46 de 48** (mediana +0,11 R, meses + 57 %), pero más débil que H035 (+0,35 R) y con
  el mismo patrón: cuanto más corta la EMA y más chico el impulso, más gana en 2024-26 y más pierde en 2021-24.
- **Muestra: negativa en 36 de 48** (mediana −0,03 R, meses + 45 %); las 12 positivas son EMA 25-30 con impulso
  1,25-1,5 (+0,01 a +0,07 R, t < 0,8), y esas son justo las más flojas de la validación. **Positivas en los dos
  tramos: 10 de 48**, ninguna con t > 1 en la muestra. No es robusta: es una regla de régimen, como H035.
- **Por qué perdió en 2021-24 (descriptivo).** Por año, R medio: 2021 −0,29 · 2022 +0,13 · 2023 +0,11 · 2024 −0,05 ·
  2025 +0,21 · 2026 +0,35. Por trimestre (24), el R de la regla se mueve con la tendencia **del mismo trimestre**:
  correlación +0,49 con la eficiencia de tendencia (|retorno| / suma de |retornos diarios|) y +0,48 con la
  autocorrelación de 1 h. Trimestres de eficiencia alta: +0,27 R (75 % positivos); baja: −0,16 R (25 % positivos).
  Pierde en rango (2021-T3, 2022-T2, 2023-T3) y en reversión intradía fuerte (2024-T2, autocorr. 1 h −0,38: el
  oro subía pero cada retroceso a la EMA seguía de largo). Desde 2025-T3 la autocorrelación de 1 h está en ≈ 0 (antes
  −0,1 a −0,2): por eso gana. **Pero no se puede anticipar:** con el trimestre anterior la correlación es −0,14
  (eficiencia) y +0,20 (autocorr.). Coincide con H032 (22-12): el detector llega tarde.
- **Lectura:** H029 y H035 son dos versiones de "operar a favor del oro cuando tiene tendencia ordenada"; ganan en el
  régimen de 2024-26 con casi cualquier parámetro y pierden poco pero seguido en rango. No son independientes entre
  sí (mismo régimen), así que en la cartera no se diversifican tanto como parece. No se cambia ninguna regla. Propuesta
  para el usuario (no aplicada): para junio, tratar H029 y H035 como **una apuesta al régimen**, con riesgo conjunto
  (no 1 % cada una) y una regla de parada fijada antes (p. ej. −8 R en un trimestre → se apagan hasta el siguiente).
- Cuenta de variantes del oro: ≈ 382 (48 de estabilidad, no son reglas nuevas).

## 30-12 · Ruptura de 20 días y H029 en otros mercados (h035m_otros_mercados.py)

Reglas exactas de H035 (ruptura del extremo de 20 días a favor del sesgo EMA20/EMA50, stop 1,5 ATR, 3R, 48 h) y de H029
(retroceso a la EMA 20 de 1 h, stop de estructura, 3R, 24 h), sin tocar nada, en las cuatro materias primas de
Hyperliquid con velas, fijadas antes de mirar: **plata** (xyz:SILVER), platino, cobre y petróleo (xyz:CL). Descarga en
`datos_extra.py`. **Limitación grande:** Hyperliquid lista estos contratos desde fines de 2025 y solo entrega 5000 velas
de 1 h → período 2026-06-05 → 2026-12-30 (≈ 7 meses), todo después del corte: **no hay muestra propia**, es una sola
ventana del régimen actual. Binance no tiene plata y otras fuentes no están permitidas en la red. Costo supuesto 3 pb
(no hay costo medido en Exness para estos mercados; con 10 pb, en paréntesis). Oro en la misma ventana como referencia.

| Mercado | H035 n | aciertos % | R neto | t | invertida | H029 n | aciertos % | R neto | t | invertida |
|---|---|---|---|---|---|---|---|---|---|---|
| Plata | 22 | 40,9 | +0,52 (+0,46) | 1,25 | −0,05 | 72 | 34,7 | +0,03 (−0,04) | 0,16 | −0,03 |
| Platino | 23 | 43,5 | +0,61 (+0,54) | 1,49 | +0,10 | 83 | 32,5 | −0,07 (−0,16) | −0,39 | −0,25 |
| Cobre | 17 | 23,5 | −0,20 (−0,30) | −0,53 | +0,22 | 79 | 35,4 | −0,08 (−0,21) | −0,48 | −0,17 |
| Petróleo | 21 | 38,1 | +0,28 (+0,21) | 0,72 | −0,11 | 74 | 43,2 | +0,26 (+0,17) | 1,34 | −0,09 |
| Oro PAXG (ref.) | 20 | 35,0 | +0,16 | 0,42 | −0,17 | 72 | 36,1 | +0,23 | 1,16 | −0,02 |
| Oro Hyperliquid (ref.) | 19 | 47,4 | +0,61 | 1,47 | −0,37 | 71 | 35,2 | +0,14 | 0,71 | +0,18 |

R:B efectivo 2,0-2,8. Azar (misma geometría en otros días): media −0,12 a +0,03 R, p95 +0,19 a +0,65 R; con ≈ 20 casos
ninguna celda lo supera de forma clara. Meses positivos poco informativos (7 meses).

- **H035 se sostiene fuera del oro, pero débil.** Positiva en 3 de 4 mercados (juntos: 83 casos, ≈ +0,34 R por
  operación, t ≈ 1,8), invertida negativa en 2 de 4. Con los metales preciosos (plata y platino) es donde mejor anda,
  lo que encaja con una idea de "tendencia de varias semanas en metales". Igual que B042 en las criptos (30-12), la
  ruptura del extremo de 20 días a favor de la tendencia parece una idea general, no un accidente del oro. Pero con
  ≈ 20 casos por mercado y una sola ventana de 7 meses del régimen actual, es apoyo, no confirmación.
- **H029 no se sostiene fuera del oro.** Plata ≈ 0, platino y cobre negativos, solo el petróleo positivo (juntos: 308
  casos, ≈ +0,03 R, t ≈ 0,4). En la misma ventana el oro da +0,14/+0,23 R. Es una **alarma suave para H029**: su
  ventaja en 2024-26 puede ser propia del oro de este período (no de la idea de comprar retrocesos), lo que suma a la
  muestra negativa (29-12). Se sigue midiendo en vivo sin cambios.
- **Correlación semanal con el oro:** H029 plata–oro +0,52 (la misma apuesta); H035 plata–oro −0,36 (en estos 7 meses
  las rupturas de plata y oro cayeron en semanas distintas). Pocas semanas con caso: no usarlo para diversificar.
- Propuesta para el usuario (no aplicada): si en junio se habilita H035, considerar seguir sin dinero H035 en plata
  (XAGUSD en Exness, medir antes su costo real) como hizo B042 con ETH, para tener más casos en vivo de la idea.
- Cuenta de variantes del oro: ≈ 382 (este estudio no agrega reglas nuevas: 2 reglas × 4 mercados de confirmación).

## Registro de sesiones

- **2026-11-26** · Día 1:
  - Infraestructura creada.
  - Probadas H001–H005.
  - Hallazgo principal: cambio de régimen a mediados de 2024.
  - Siguiente paso: H006 (detector de régimen).
- **2026-11-26** · Sesión 2:
  - Probada H006 (detector de régimen por ratio de varianzas): rechazada; el VR de 1 h del oro casi nunca supera 1.
  - Plan del día revisado: venta a favor del sesgo bajista pero contra el fuerte rebote de ayer; se exige confirmación. Acción de Gracias en EE. UU.
  - Seguimiento H005: sin datos nuevos (próxima medición el lunes 30-11, con el domingo 29-11).
  - Siguiente paso: H012 (firma de la apertura de Nueva York) o H010 (compresión antes de la expansión).
- **2026-11-27** · Sesión 3:
  - Probada H012 (firma de la apertura de Nueva York): rechazada en las 5 variantes; ni continuación ni reversión.
  - Plan del día revisado: subida fuerte de ≈125 (más que el ATR) rompiendo el máximo de ayer; la venta en 3.670 va contra el movimiento del día y se marca como de tamaño reducido. Viernes tras Acción de Gracias, poca liquidez.
  - Seguimiento H005: sin datos nuevos (próxima medición el lunes 30-11).
  - Lección: los datos de 15 m empiezan en 2023, así que las pruebas intradía tienen una muestra más corta.
  - Siguiente paso: H010 (compresión antes de la expansión) o H007 (barrida del máximo/mínimo de ayer).
- **2026-11-30** · Sesión 4 (lunes):
  - Plan del oro revisado (Hyperliquid 3.662,9, sesgo bajista): zonas sin cambios; notas añadidas.
  - Seguimiento H005: fin de semana 27→29-11 sin señal (+0,12 %).
  - Probada H010 (compresión antes de la expansión): rechazada; mismo cambio de signo entre tramos.
  - Siguiente paso: H008 (quién lidera, PAXG o Hyperliquid) o H007 (barrida del máximo/mínimo de ayer).
- **2026-12-01** · Sesión 5 (martes):
  - Plan del oro revisado (Hyperliquid 3.645,2, sesgo bajista): zonas sin cambios; mejor entrada la venta A en 3.670–3.690; la compra B en 3.607–3.612 va contra el sesgo (tamaño reducido). ISM de EE. UU. a las 15 UTC.
  - Plan del 30-11 medido (`seguimiento.json`, clave `planes`): la venta A no entró (máximo 3.666); la compra C entró con rechazo y tocó el stop (−1 R). Casos acumulados: 1 C perdedora, 0 A cerradas.
  - Seguimiento H005: sin medición nueva (próxima el domingo 6-12).
  - Probada H016 (velas horarias extremas: seguir, revertir o filtro adaptativo; 18 variantes): rechazada; la elegida en muestra (revertir 4 h) cambia de signo en la validación. Cuenta de variantes del oro: 30-11 ≈ 45, 01-12 18.
  - Siguiente paso: H007 (barrida del máximo/mínimo de ayer) solo si se plantea como señal de 1-2 días y no como zona; o una idea de días de datos de EE. UU. (calendario) con salida que deje correr.
- **2026-12-02** · Sesión 6 (miércoles):
  - Plan del oro revisado (Hyperliquid 3.608,5, sesgo bajista): zonas sin cambios; mejor entrada la venta A en 3.620–3.624 (pivote, zona débil); si la rompe, la zona fuerte de venta es 3.637–3.654. La compra B en 3.588–3.592 va contra el sesgo y ya fue perforada de madrugada (mínimo 3.572).
  - Plan del 01-12 medido: la venta A entró con rechazo a 3.663 y llegó a TP1 (+1,46 R); la compra B tocó el stop (−1 R). Acumulado: A +1,46 R (1), B −1 R (1), C −1 R (1).
  - Seguimiento H005: sin medición nueva (próxima el domingo 6-12).
  - Probada H017 (momentum intradía Asia + Londres → Nueva York; 18 variantes): rechazada; la elegida en muestra (revertir 12→20 UTC tras movimientos grandes) cambia de signo en la validación. Cuenta de variantes del oro: 30-11 ≈ 45, 01-12 18, 02-12 18.
  - Lectura: seis pruebas seguidas (H003, H004, H010, H012, H016, H017) muestran reversión antes y continuación débil después; ninguna regla fija de dirección es estable. Lo que falta es un detector de régimen que no use la fecha (H006 falló); cualquier candidato debe probarse con la muestra partida en dos, no solo con el corte de 2024-07.
  - Siguiente paso: un detector de régimen por autocorrelación de los retornos de 12→20 UTC de los últimos 60-120 días (solo pasado), probado sobre H017 y H003 a la vez; o días de datos de EE. UU. (calendario) con salida que deje correr.
- **2026-12-03** · Sesión 7 (jueves):
  - Plan del oro revisado (Hyperliquid 3.669,6, sesgo bajista): zonas sin cambios; mejor entrada la venta A en 3.678–3.691 (máximo de ayer); la compra A en 3.639–3.655 va contra el sesgo y se trata como B. Subsidios 13:30 UTC; viernes NFP 13:30 UTC.
  - Plan del 02-12 medido: la venta A entró con rechazo a 3.621 y tocó el stop (−1 R); el precio siguió subiendo hasta 3.680. La compra B no entró. Acumulado: A +0,46 R (2), B −1 R (1), C −1 R (1).
  - Seguimiento H005: sin medición nueva (próxima el domingo 6-12).
  - Probada H018 (detector de régimen por autocorrelación de los últimos 60/120 casos, sobre H017 y H003; 10 variantes): débil. La elegida (12→20 UTC, |m| ≥ p75, N = 120) tiene el mismo signo en ambos tramos (+7,5 / +9,1 pb bruto) pero sin significación. Pasa a seguimiento en vivo, no a regla. Cuenta de variantes del oro: 30-11 ≈ 45, 01-12 18, 02-12 18, 03-12 10.
  - Siguiente paso: días de datos de EE. UU. (NFP, IPC; calendario fijo) con entrada tras la primera vela de 15 m y salida que deje correr; con 15 m solo desde 2023 habrá pocos casos, así que usar 1 h desde 2021.
- **2026-12-04** · Sesión 8 (viernes, NFP 13:30 UTC):
  - Plan del oro revisado (Hyperliquid 3.640,2, sesgo neutral; caída de ≈100 en la madrugada, de 3.743 a 3.642): zonas sin cambios; mejor entrada la venta A en 3.672–3.690 (zona fuerte); la compra A en 3.607–3.612 (zona débil, stop corto, contra la caída) se trata como B. No abrir entre 13:00 y 14:30 UTC.
  - Plan del 03-12 medido: la venta A no entró con rechazo (el precio atravesó la zona y subió hasta 3.780; con orden pendiente, −1 R); la compra A (tratada como B) entró con rechazo y llegó a TP1 (+1 R). Acumulado con rechazo: A +1,46 R (3), B −1 R (1), C −1 R (1).
  - Seguimiento: H018 primer caso en vivo (03-12, +34 pb brutos); H005 sin medición (próxima el domingo 6-12).
  - Probada H019 (reacción al NFP, seguir o revertir; 12 variantes): rechazada; la elegida (seguir 24 h) baja de +21 a +7 pb brutos en la validación, igual que el azar. Cuenta de variantes del oro: 30-11 ≈ 45, 01-12 18, 02-12 18, 03-12 10, 04-12 12.
  - Siguiente paso: el rango asiático (00-07 UTC) en el régimen de continuación con salida que deje correr hasta el cierre de Nueva York, probado por año y con la muestra partida en dos; o H007 como señal de 1-2 días.
- **2026-12-07** · Sesión 9 (lunes):
  - Plan del oro revisado (Hyperliquid 3.765,9, sesgo neutral; caída en la reapertura de 3.819 a 3.755): zonas sin cambios; mejor entrada la venta A en 3.779–3.785 (zona fuerte, mínimo de ayer como techo); la compra B en 3.752–3.760 va contra la caída (tamaño reducido). Sin C.
  - Plan del 04-12 medido: con rechazo no entró ninguna (con orden pendiente, la venta A −1 R por el salto del NFP a las 13:30). Acumulado con rechazo sin cambios: A +1,46 R (3), B −1 R (1), C −1 R (1).
  - Seguimiento: H005 fin de semana 04→06-12 sin señal (−0,06 %); H018 segundo caso (04-12, NFP) −326 pb brutos: 2 de 30, media −146 pb.
  - Probada H007 (barrida del máximo/mínimo de ayer, señal de 1 día; 12 variantes): rechazada. Revertir la barrida pierde en los dos tramos; seguirla da ≈ +3 pb brutos en ambos, sin significación. Cuenta de variantes del oro: 30-11 ≈ 45, 01-12 18, 02-12 18, 03-12 10, 04-12 12, 07-12 12.
  - Siguiente paso: el rango asiático (00-07 UTC) en el régimen de continuación con salida al cierre de Nueva York, por año y con la muestra partida en dos; o H008 (quién lidera, PAXG o Hyperliquid) con datos de 15 m.
- **2026-12-08** · Sesión 10 (martes):
  - Plan del oro revisado (Hyperliquid 3.789,0, sesgo neutral; dentro del rango de ayer 3.747–3.824): zonas sin cambios; mejor entrada la venta A en 3.805–3.809 (zona débil, stop corto); compra A en 3.759–3.764. Zonas fuertes detrás: venta 3.819–3.824 (máximo de ayer) y compra 3.742–3.753 (mínimo de ayer). Sin C.
  - Plan del 07-12 medido: la venta A no entró con rechazo (con orden pendiente, −1 R); la compra B entró con rechazo y llegó a TP1 (+1,56 R). Acumulado con rechazo: A +1,46 R (3), B +0,56 R (2), C −1 R (1).
  - Seguimiento: H018 sin señal el 07-12 (−106 pb, umbral 117); sigue 2 de 30. H005 sin medición (próxima el domingo 13-12).
  - Probada H020 (rango asiático con salida al cierre de NY; 12 variantes): rechazada; la elegida (revertir la deriva asiática 07→20 UTC) cambia de signo en la validación. Cuenta de variantes del oro: 30-11 ≈ 45, 01-12 18, 02-12 18, 03-12 10, 04-12 12, 07-12 12, 08-12 12 (≈ 127).
  - Siguiente paso: H008 (quién lidera, PAXG o Hyperliquid, con datos de 15 m), o un detector de régimen tipo H018 aplicado a la deriva asiática, probado solo en vivo.
- **2026-12-09** · Sesión 11 (miércoles):
  - Plan del oro revisado (Hyperliquid 3.759,9, sesgo neutral; cerca del mínimo de ayer 3.751): zonas sin cambios; mejor entrada la compra A en 3.747–3.753 (mínimo de ayer, stop corto); venta A en 3.775–3.780, zona fuerte de venta en 3.798–3.808. Sin C. Semana de IPC y Fed: no abrir en la hora del dato.
  - Plan del 08-12 medido: la venta A no entró; la compra A entró con rechazo y tocó el stop (−1 R). Acumulado con rechazo (nota original): A +0,46 R (4), B +0,56 R (2), C −1 R (1).
  - Seguimiento: H018 sin señal el 08-12 (+4 pb); sigue 2 de 30. H005 sin medición (próxima el domingo 13-12).
  - Probada H021 (tendencia de 5/20/60 días como dirección para 12→20 UTC o 12→12 UTC; 24 variantes): débil; la elegida (seguir 5 días, 24 h) da +4,1 / +8,4 pb brutos en muestra y validación, positiva los 6 años, sin significación. Pasa a seguimiento en vivo. Cuenta de variantes del oro: ≈ 151.
  - Siguiente paso: H008 (quién lidera, PAXG o Hyperliquid, 15 m), o combinar H021 con días sin dato de EE. UU. solo como observación en vivo (no ajustar).
- **2026-12-10** · Sesión 12 (jueves, día después de la Fed):
  - Plan del oro revisado (Hyperliquid 3.781,3, sesgo neutral; ayer la Fed barrió 3.719 y subió a 3.853): mejor entrada la compra A en 3.714–3.724 (mínimo de la Fed), stop corto (0,75 ATR de 1 h) y objetivo realista TP2 3.793; venta B en 3.848–3.858 (máximo de ayer, EMA 50 diaria 3.840). Sin C. Desempleo semanal a las 13:30 UTC.
  - Plan del 09-12 medido: la venta A entró con rechazo y tocó el stop en 30 min (−1 R); la compra A no entró con rechazo (con orden pendiente, stop en la vela de la Fed). Acumulado con rechazo (nota original): A −0,54 R (5), B +0,56 R (2), C −1 R (1); con orden pendiente las A suman −7 R.
  - Seguimiento: H018 sin señal el 09-12 (+42 pb); sigue 2 de 30. H021: compra del 09-12 abierta, se mide el 11-12.
  - Probada H022 (día después de la Fed y shocks de 17→21 UTC; 8 variantes): rechazada; elegida +24 pb brutos en muestra (n 27, mitades +63/−12), −4,4 en validación. Cuenta de variantes del oro: ≈ 159.
  - Siguiente paso: H008 necesita más historia de 15 m de Hyperliquid (hoy ≈ 52 días): ir guardando velas y probarla en vivo; o probar stops ≥ 1 ATR de 1 h en el plan (las A con stop corto llevan −7 R con orden pendiente), como hizo BTC.
- **2026-12-11** · Sesión 13 (viernes):
  - Plan del oro revisado (Hyperliquid 3.672,9, sesgo bajista tras caer ≈ 4,7 % el 10-12 de 3.847 a 3.664): única operación la venta B en 3.719–3.725 (pivote; stop 0,8 ATR de 1 h, TP1 3.701,75), con rechazo en 15 m. Sin compras (no hay zona debajo; no comprar la caída). Zona fuerte de venta más arriba en 3.736–3.774. Viernes: cerrar antes del fin de semana o pagar swap triple.
  - Plan del 10-12 medido: la venta B no entró; la compra A entró con rechazo a las 17:45 UTC y tocó el stop (−1 R). Acumulado con rechazo (nota original): A −1,54 R (6: 2 TP, 4 SL), B +0,56 R (2), C −1 R (1); con orden pendiente las A suman −5,82 R (1 TP, 8 SL).
  - Seguimiento: H018 dio señal el 10-12 (venta, +206,5 pb brutos); 3 de 30, media −28 pb. H021: 09-12 +17 pb; la compra del 10-12 queda abierta en la caída (≈ −310 pb provisional), se mide en la próxima sesión.
  - Probada H023 (stop corto en las A/B del plan, réplica de B026; 9 variantes): rechazada. Ampliar el stop no cambia la media (A: +1,5 → +1,6 pb en la muestra; +1,3 en la validación, ≈ azar); el efecto del stop corto cambia de signo entre tramos. Cuenta de variantes del oro: ≈ 168.
  - Siguiente paso: dejar de tocar stops y zonas del plan (ya van 3 pruebas sin ventaja: 30-11, B026, H023). Probar H008 en vivo (guardar 15 m de Hyperliquid) o una idea nueva de momento intradía tras días de rango extremo (el 10-12 cayó 4,7 % y H018/H021 se contradijeron).
- **2026-12-14** · Sesión 14 (lunes):
  - Plan del oro revisado (Hyperliquid 3.716,1, sesgo neutral; el domingo fue muy estrecho, 3.725–3.741, y la semana abrió debajo): mejor entrada la venta A 3.730,35 (zona fuerte 3.724–3.736), stop 3.742,15, TP1 3.640,2 (R:B 7,6), objetivo realista TP2 3.695 (R:B 3,0); compra B 3.640,2 (zona débil, stop corto, R:B 12): tamaño reducido. Ambas R:B ≥ 3. Sin C.
  - Plan del 11-12 medido: la venta B no entró con rechazo (con orden pendiente, −1 R). Acumulado con rechazo sin cambios: A −1,54 R (6), B +0,56 R (2), C −1 R (1).
  - Seguimiento: H005 fin de semana 11→13-12 sin señal (+0,22 %); H018 señal el 11-12 (compra, −39,7 pb): 4 de 30, media −31,1; H021 10-12 −126,1 pb (2 cerrados, media −54,5), 11-12 abierto.
  - Probada H024 (réplica de B027: ruptura del extremo de ayer a favor del momentum de 20 días, 8 variantes): rechazada; muestra −0,26R neto Exness (t −4,5, meses + 24 %), validación +0,12R (meses + 60 %). Cambio de signo por régimen; no replica a BTC. Cuenta de variantes del oro: ≈ 176.
  - Siguiente paso: T4 (primera media hora de NY → última media hora) o T7 (achicar tras rachas) sobre el plan; evitar otra regla de continuación pura salvo que traiga un detector de régimen ya probado (H018).
- **2026-12-15** · Sesión 15 (martes):
  - Plan del oro (Hyperliquid 3.706,2, sesgo bajista; el 14-12 cayó de 3.748 a 3.653): mejor entrada la venta A 3.728,65 (zona fuerte 3.717–3.740), stop 3.747,76, TP1 3.686,8 (R:B 2,2), TP2 3.654,5 (R:B 3,9: el objetivo que cumple 1:3); compra B 3.686,82 contra el sesgo, zona débil, stop corto: tamaño reducido. Sin C.
  - Plan del 14-12 medido: ninguna entró (el máximo 3.748 fue antes de publicar). Acumulado con rechazo sin cambios: A −1,54 R (6), B +0,56 R (2), C −1 R (1).
  - Seguimiento: H018 14-12 sin señal (−88,6 pb < ≈ 116); H021 11-12 cerrado −113,5 pb (3 cerrados, media −74,2), 14-12 venta abierta (≈ −17 pb provisional).
  - Probada H025 (T4 primera media hora de NY con objetivo 3R/5R/móvil y filtros p75 y MA200, 12 variantes): rechazada; validación −0,004 R neto Exness, aciertos 42,9 % con R:B efectivo 1,35, meses + 56 %, igual al azar. Cuenta de variantes del oro: ≈ 188.
  - Siguiente paso: T7 (achicar tras rachas) sobre el plan o un setup con stop a un extremo de estructura más lejano y salida de varios días (el R:B alto intradía no aparece: los objetivos ≥ 3R casi no se tocan antes del cierre).
- **2026-12-16** · Sesión 16 (miércoles):
  - Plan del oro (Hyperliquid 3.678,8, sesgo bajista; ayer rango 3.657,8–3.726,5): mejor entrada la venta A 3.693,96 (zona débil 3.692–3.696, pivote), stop 3.703,26, TP1 3.656,48 (R:B 4,0); el TP2 automático quedó antes que TP1 (error de orden del generador, anotado: usar solo TP1). Compra B 3.656,48 contra el sesgo, stop corto: tamaño reducido y sin orden pendiente. Sin C.
  - Plan del 15-12 medido: venta A con rechazo +0,93 R (TP1 a las 01:15 UTC); compra B solo entró con orden pendiente (−1 R). Acumulado con rechazo: A −0,61 R (7; 3 TP, 4 SL), B +0,56 R (2), C −1 R (1).
  - Seguimiento: H018 15-12 sin señal (+101 pb < 117); H021 14-12 cerrado −25,3 pb (4 cerrados, media −62,0), 15-12 venta abierta (+40 pb provisional).
  - Probada H026 (swing de 1-2 días a favor de la tendencia de 5 días, stop en el extremo de 1-3 días, objetivo 3R/5R/móvil, 24/48 h; 24 variantes): rechazada; validación 26 % de aciertos con R:B 1,81 (equilibrio 35,6 %), −0,275 R neto Exness, 28 % de meses +; invertida también negativa. Cuenta de variantes del oro: ≈ 212.
  - Siguiente paso: el R:B alto no aparece ni dentro del día (H025) ni a 48 h con stop de estructura (H026). Probar un filtro de régimen de volatilidad (ATR de 5 días frente al de 60) que decida cuándo NO operar, o el día después de un rango extremo con stop en la mitad de ese día; no repetir rupturas del rango asiático (H003, H010, H020).
- **2026-12-17** · Sesión 17 (jueves):
  - Plan del oro (Hyperliquid 3.681,3, sesgo bajista; ayer rango 3.614,9–3.704,0, cierre 3.661,3): mejor entrada la venta A 3.704,62 (máximo de ayer + EMA 50 de 4 h + R1), stop 3.713,59, TP1 3.674,80 (R:B 3,3), TP2 3.657,19. Compra B 3.674,80 contra el sesgo con stop corto: opcional, tamaño reducido y sin orden pendiente. Sin C.
  - Plan del 16-12 medido: venta A no entró; compra B (contra el sesgo) −1 R con rechazo y con orden. Acumulado con rechazo: A −0,61 R (7; 3 TP, 4 SL), B −0,44 R (3), C −1 R (1).
  - Seguimiento: H018 16-12 venta +27,7 pb (5 casos, media −19,4); H021 15-12 cerrado +106,5 pb (5 cerrados, media −28,3), 16-12 venta abierta (≈ −54 pb provisional).
  - Probada H027 (día después de un rango extremo, a favor del cierre, stop en la mitad del día extremo, 3R/5R/móvil, 24/48 h; 24 variantes): rechazada; validación 50,8 % de aciertos con R:B 1,28 (equilibrio 43,9 %), +0,126 R neto Exness (t 0,84), 52 % de meses +, pero la muestra solo 42 % de meses + y ningún tramo supera el p95 del azar. La invertida pierde con fuerza en validación (−0,40 R, t −3,2). Cuenta de variantes del oro: ≈ 236.
  - Siguiente paso: los objetivos de 3R+ casi nunca se tocan en 24-48 h en el oro (H024-H027): el R:B efectivo queda en 1,3-1,8. Probar el filtro de régimen de volatilidad (ATR5/ATR60) que decida cuándo NO operar el plan existente, sin re-optimizarlo, o aceptar R:B ≈ 1,5 con más aciertos.
- **2026-12-18** · Sesión 18 (viernes):
  - Plan del oro (Hyperliquid 3.671,2, sesgo bajista; ayer rango 3.653,3–3.719,4, cierre 3.691,0): mejor entrada la venta A 3.687,80 (pivote + giro de 1 h, zona débil), stop 3.697,45, TP1 3.657,45 (R:B 3,2), TP2 3.641,68. Compra B 3.657,45 contra el sesgo: no operar (tres B contra el sesgo seguidas en stop). Sin C. Viernes: cerrar todo antes del cierre semanal.
  - Plan del 17-12 medido: venta A no entró con rechazo (con orden, stop); compra B −1 R. Acumulado con rechazo: A −0,61 R (7; 3 TP, 4 SL), B −1,44 R (4; 1 TP, 3 SL), C −1 R (1).
  - Seguimiento: H018 17-12 sin señal (+47 pb < 118); H021 16-12 cerrado −53,2 pb (6 cerrados, media −32,4), 17-12 venta abierta (≈ +14 pb provisional).
  - Probada H028 (filtro ATR5/ATR60 para no operar el plan, 10 variantes): rechazada; elegida A+B sin días de ratio < 0,80: muestra −0,029 R neto Exness (50 % meses +), validación +0,073 R (62 % meses +) igual que sin filtro (+0,072) y que la invertida (+0,070). Cuenta de variantes del oro: ≈ 246.
  - Siguiente paso: tampoco hay un "cuándo no operar" por volatilidad. Lo que sí se repite en vivo es que las B contra el sesgo fallan (coherente con el backtest del 30-11): seguir midiendo A a favor del sesgo con rechazo. Para R:B alto, probar entradas de continuación tras un retroceso a la EMA 20 de 1 h en días de tendencia (T6 de Raschke), no repetidas aún.
- **2026-12-18** · Sesión 18b (investigación, viernes): Probadas H029 (continuación en retroceso a la EMA 20 de 1 h, T6; 16 variantes) y H030 (plan a favor del sesgo con salida a 1,5R; 2 variantes): rechazadas. H029 3R·24h: muestra −0,027R neto Exness (meses + 43 %), validación +0,196R (t 2,2, supera al azar); H030 1,5R: −0,079 / +0,084R, bajo el azar, peor que el TP1 del plan. Cuenta de variantes del oro: ≈ 264. Siguiente paso: dejar de probar salidas nuevas sobre el plan; anotar H029 en vivo solo como observación (no es regla) y buscar una regla que gane también en 2021-24 o un detector de régimen probado.
- **2026-12-20** · H029 (retroceso a la EMA 20 de 1 h) pasa a seguimiento en vivo a pedido del usuario; nuevo medidor investigacion/seguimiento_h029.py. Sin casos en vivo todavía (tendencia bajista, solo ventas).
- **2026-12-21** · Sesión 19 (lunes, semana de Navidad):
  - Plan del oro (Hyperliquid 3.650,6, sesgo bajista; domingo 3.651–3.678, reapertura con subida a ≈ 3.680 en PAXG-equivalente y vuelta abajo en 2 h): mejor entrada la venta A 3.668,94 (pivote + nodo de volumen, cerca de la EMA 20 de 1 h de Hyperliquid ≈ 3.661), stop 3.676,57, TP1 3.641,80 (R:B 3,6), con rechazo en 15 m. Compra B 3.641,80 contra el sesgo: no operar. Sin C. Mitad de tamaño toda la semana; nada abierto antes del 24-12 ni del 31-12.
  - Plan del 18-12 medido: nada entró con rechazo; la compra B (marcada no operar) habría tocado el stop con orden pendiente. Acumulado con rechazo sin cambios: A −0,61 R (7; 3 TP, 4 SL), B −1,44 R (4), C −1 R (1).
  - Seguimiento: H018 señal el 18-12 (venta, −12,3 pb; 6 casos, media −18,2); H021 17-12 +88,8 pb (7 cerrados, media −15,1), 18-12 venta abierta hasta hoy 12 UTC; H005 fin de semana 18→20-12 sin señal (−0,14 %). **H029 en vivo: 0 casos cerrados (0 aciertos, 0 R)**; hoy solo ventas, EMA 20 de 1 h PAXG 3.637,1 / Hyperliquid ≈ 3.661,1, ATR 1 h 10,8.
  - Probada H031 (ruptura de volatilidad de Williams, T5; 16 variantes): rechazada; muestra −0,160R neto Exness (t −3,2; meses + 29 %), validación +0,180R (t 2,8; meses + 67 %). Cambio de signo por régimen. Cuenta de variantes del oro: ≈ 280.
  - Siguiente paso: no probar más reglas de continuación sueltas (ya son cuatro con el mismo patrón). Lo que falta es un detector de régimen que hubiera apagado la continuación en 2021-24 sin mirar el resultado (por ejemplo, la autocorrelación de H018 aplicada a H029/H031), probado con la misma separación; o T7 sobre H029 en vivo cuando haya casos.
- **2026-12-22** · Sesión diaria:
  - Plan del oro (Hyperliquid 3.600,3, sesgo bajista, ayer 3.613,5–3.689,5): única operación la venta B 3.614,20 (zona 3.612,6–3.615,8, con la EMA 20 de 1 h de Hyperliquid ≈ 3.620 dentro del tramo entrada–stop), stop 3.622,36; TP1 3.601,95 (R:B 1,5, no cumple 1:3) → si se opera, solo con rechazo, mitad de tamaño y a TP2 3.589,71 (R:B 3,0). Sin compras ni C.
  - Plan del 21-12 medido: la venta A no entró (el precio cayó sin volver a la zona); la compra B contra el sesgo (no operar) tocó el stop con rechazo (−1 R). Acumulado con rechazo: A −0,61 R (7; 3 TP, 4 SL), B −2,44 R (5; 1 TP, 4 SL), C −1 R (1). B contra el sesgo: 0 de 5.
  - Seguimiento: H018 sin señal el 21-12 (−30 pb; umbral ≈ 124); H021 18-12 +25,2 pb (8 cerrados, media −10,1), 21-12 venta abierta (≈ +115 pb provisional). **H029 en vivo: 1 cerrada, 1 acierto, +2,99 R** (venta 21-12 06 UTC 3.636,27 → objetivo 3.593,43 en 15 h); hoy solo ventas, EMA 20 de 1 h PAXG 3.601,0 / Hyperliquid ≈ 3.620,3, ATR 1 h 11,1.
  - Probada H032 (detector de régimen sobre la ruptura de Williams; 10 variantes): rechazada; muestra +0,087R neto Exness (meses + 62 %), validación −0,114R (meses + 37 %). Cuenta de variantes del oro: ≈ 290.
  - Siguiente paso: los detectores simples (VR en H006, autocorrelación en H018/H032, rendimiento reciente) no separan el régimen. Antes de más reglas de continuación, probar una idea de otra familia con pocas entradas y R:B alto (p. ej. días de dato macro de EE. UU. en la franja 12-15 UTC con objetivo ≥ 3R, o el rango de los días previos a festivos) y seguir midiendo H029 en vivo.
- **2026-12-22** · Pedido del usuario: probado H032 (detector de régimen de H018 sobre H029 y H031; 12 variantes): débil. H029 + apagar N120: +0,040 / +0,282R neto Exness (meses + 45 % / 62 %), bajo el azar: rechazada. H031 + invertir N120: +0,054 / +0,145R (aciertos 48 % / 49,5 %, meses + 57 % / 63 %): pasa el filtro mínimo pero no supera al azar y en la validación rinde menos que operar siempre. H029 en vivo sin cambios (0 casos). Cuenta de variantes del oro: ≈ 292.
- **2026-12-23** · Sesión diaria (semana de Navidad):
  - Plan del oro (Hyperliquid 3.595,2, sesgo bajista; ayer 3.571,1–3.628,7, cierre 3.607,7): mejor entrada la venta A 3.603,94 (pivote + nodo de volumen, con la EMA 20 de 1 h de Hyperliquid ≈ 3.600 justo debajo), stop 3.611,12, TP1 3.571,10 (R:B 4,6), con rechazo en 15 m y mitad de tamaño. Compra B 3.571,10 contra el sesgo: no operar. Sin C. Nada abierto antes del cierre anticipado del 24-12; 25-12 cerrado.
  - Plan del 22-12 medido: la venta B no entró con rechazo (con orden pendiente, stop). Acumulado con rechazo sin cambios: A −0,61 R (7), B −2,44 R (5), C −1 R (1).
  - Seguimiento: H018 sin señal el 22-12 (−74 pb; umbral ≈ 124); H021 21-12 +128,1 pb (9 cerrados, media +5,3), 22-12 venta abierta. **H029 en vivo: 1 cerrada, 1 acierto, +2,99 R; 1 abierta** (venta 22-12 16 UTC 3.585,51 PAXG, +0,32 R provisional, vence 23-12 16 UTC); hoy solo ventas, EMA 20 de 1 h PAXG 3.582,9 / Hyperliquid ≈ 3.599,8, ATR 1 h 10,1.
  - Probada H033 (sopa de tortugas, 8 variantes): rechazada; −0,224 / −0,300R neto Exness, meses + 33 % en ambos tramos; invertida −0,11 / +0,59R (cambio de signo por régimen). Cuenta de variantes del oro: ≈ 300.
  - Siguiente paso: ni continuación ni reversión fija tienen ventaja en los dos tramos. Quedan H009 (números redondos como imán) o H013 (mechas acumuladas) como ideas no direccionales por régimen; y seguir acumulando casos de H029 en vivo.
- **2026-12-24** · Sesión diaria (Nochebuena, cierre anticipado):
  - Plan del oro (Hyperliquid 3.650,6, sesgo bajista; subida nocturna de ≈ 1 % desde 3.619; ayer 3.571,0–3.632,6, cierre 3.619,3): mejor entrada la venta B 3.689,50 (giros de 1 h y 4 h, sobre la EMA 20 diaria ≈ 3.680), stop 3.697,64, TP1 3.644,53 (R:B 5,5), solo con rechazo, entrada hasta 14 UTC y todo cerrado a las 16:30 UTC. Compra B 3.644,53 contra el sesgo: no operar. Sin C.
  - Plan del 23-12 medido: la venta A no entró con rechazo (orden: stop); la compra B contra el sesgo (no operar) tocó TP1, +1,43 R. Acumulado con rechazo: A −0,61 R (7), B −1,01 R (6), C −1 R (1).
  - Seguimiento: H018 sin señal el 23-12 (−17 pb); H021 22-12 −31,0 pb (10 cerrados, media +1,7), 23-12 venta abierta hasta hoy 12 UTC (≈ −127 pb provisional). **H029 en vivo: 2 cerradas, 2 aciertos, +3,92 R** (la venta del 22-12 16 UTC cerró por tiempo con +0,93 R); hoy solo ventas, EMA 20 de 1 h PAXG 3.602,4 / Hyperliquid ≈ 3.623,9, ATR 1 h 11,1; precio ≈ 2,9 ATR por encima.
  - Probada H034 (imán de números redondos con R:B 3; 8 variantes): débil; −0,042 / +0,113R neto Exness (meses + 36 % / 60 %), pero supera al azar y a 25 rejillas desplazadas en los dos tramos. Cuenta de variantes del oro: ≈ 308.
  - Siguiente paso: el efecto relativo de los redondos merece una prueba con el oro de Hyperliquid (precio real del mercado) cuando haya historia suficiente; mientras tanto, H013 (mechas acumuladas) y seguir acumulando H029 en vivo.
- **2026-12-25** · Sesión diaria (Navidad, oro cerrado en Exness):
  - Plan publicado como «25-12 feriado: no se opera»; zonas de referencia para la reapertura del 26-12 (liquidez muy baja, tamaño reducido, nada abierto el fin de semana): venta 3.651 y 3.664, compra 3.609; sesgo bajista. Los stops del plan (≈ 1,2 USD) salen del ATR de 1 h de las velas planas del feriado y no son utilizables. Hyperliquid quieto el 25-12 (3.638-3.640).
  - Plan del 24-12 medido: la venta B (mejor entrada) no llegó a la zona; la compra B contra el sesgo (no operar) tocó el stop, −1 R. Acumulado con rechazo: A −0,61 R (7), B −2,01 R (7), C −1 R (1).
  - Seguimiento: H018 sin señal el 24-12 (+37,5 pb); H021 23-12 −92,6 pb (10 cerrados, media −4,5), 24-12 venta abierta hasta el 25-12 12 UTC (feriado, solo PAXG). **H029 en vivo: 2 cerradas, 2 aciertos, +3,92 R**; una venta abierta en PAXG desde el 24-12 22 UTC (−0,2 R), con Exness ya cerrado: se cuenta por regla, pero no era ejecutable.
  - Probada H035 (ruptura del extremo de 20 días a favor de la tendencia, 8 variantes): rechazada; +0,052 / +0,372R neto Exness, meses + 44 % / 60 %, bajo el azar en la muestra. Cuenta de variantes del oro: ≈ 316.
  - Siguiente paso: reapertura tras feriados y fines de semana largos (gap y primera hora en Hyperliquid/PAXG, distinto de H005) o H013 (mechas acumuladas); seguir acumulando H029 en vivo.
- **2026-12-28** · Sesión diaria (lunes, reapertura tras Navidad):
  - Plan: sesgo bajista; venta A 3.625,59 (zona 3.621,6–3.629,6, coincide con la EMA 20 de 1 h de Hyperliquid ≈ 3.627), SL 3.638,26, TP1 3.606,58, TP2 3.587,57, solo con rechazo en 15 m. Sin compras ni C. Reapertura con caída de ≈ 3.648 a 3.588 y rebote a ≈ 3.606 (Hyperliquid).
  - Plan del 25-12 (feriado) sin operaciones. Acumulado con rechazo sin cambios: A −0,61 R (7), B −2,01 R (7), C −1 R (1).
  - **H029 en vivo: 4 cerradas, 2 aciertos, +2,17 R.** Resuelto el caso abierto: la venta del 24-12 22 UTC tocó el stop (−1,03 R); otra venta el 26-12 00 UTC cerró por tiempo (−0,72 R). Ambas con Exness cerrado: cuentan por regla, no eran ejecutables. Observación (no cambio de regla): H029 no tiene filtro de feriados ni de fin de semana; dos de cuatro casos cayeron fuera del horario de Exness. **H035 en vivo: 0 casos** (mínimo de 20 días 3.553,1 PAXG, ≈ 3.575 Hyperliquid; solo ventas).
  - Estudio a) robustez de H035 a parámetros vecinos (18 combinaciones, sin elegir): validación positiva en 17/18 (mediana +0,35 R), muestra negativa en 15/18 (mediana −0,09 R). Regla de régimen, no de siempre; el +0,05 R de la muestra fue suerte de parámetros. Cuenta ≈ 334.
  - Siguiente paso: estudio b) robustez de H029 a parámetros vecinos y por qué perdió en 2021-24.
- **2026-12-29** · Sesión diaria (martes): plan bajista, mejor entrada venta A 3.639,28 con rechazo en 15 m (SL 3.650,97, TP1 3.586,65, R:B 4,5); compra C 3.586,65 no operar. Plan del 28-12: la venta A 3.625,59 no entró. Acumulado con rechazo sin cambios: A −0,61 R (7), B −2,01 R (7), C −1 R (1).
  - **H029 en vivo: 4 cerradas, 2 aciertos, +2,17 R** (sin casos nuevos; EMA 20 de 1 h PAXG 3.585,7 / Hyperliquid ≈ 3.607,4, ATR 1 h 8,9; solo ventas). **H035 en vivo: 0 casos** (mínimo de 20 días 3.553,1 PAXG, ≈ 3.575 Hyperliquid; solo ventas).
  - Estudio b) robustez de H029 a parámetros vecinos (48 combinaciones, sin elegir): validación positiva en 46/48 (mediana +0,11 R), muestra negativa en 36/48 (mediana −0,03 R), positivas en ambos 10/48 (t muestra < 1). Regla de régimen: el R trimestral sigue a la tendencia del mismo trimestre (corr. +0,49) pero el trimestre anterior no la anticipa (−0,14). H029 y H035 son la misma apuesta al régimen. Cuenta ≈ 382.
  - Siguiente paso: estudio c) ruptura de 20 días y H029 en otros mercados (plata y otro de Hyperliquid/Binance, en datos_extra.py).
- **2026-12-30** · Sesión diaria (miércoles): plan bajista, mejor entrada venta A 3.569,93 con rechazo en 15 m (SL 3.576,01, TP1 3.540,70, R:B 4,8; stop corto de 0,7 ATR); compra C 3.540,70 no operar. Plan del 29-12: venta A no entró, compra C (no operar) tocó el stop. Acumulado con rechazo: A −0,61 R (7), B −2,01 R (7), C −2 R (2).
  - **H029 en vivo: 4 cerradas, 2 aciertos, +2,17 R**; venta abierta del 29-12 (3.574,73 PAXG, +0,73 R provisional). **H035 en vivo: primer caso**, venta del 29-12 16 UTC en 3.546,01 PAXG (bajo el mínimo de 20 días), abierta, −0,31 R provisional. Bloque H029+H035 en 2026-T4: +2,17 R cerradas (parada en −8 R).
  - Estudio c) H035 y H029 en plata, platino, cobre y petróleo (Hyperliquid, solo 2026-06 → hoy): H035 positiva en 3 de 4 (≈ +0,34 R juntas, t ≈ 1,8), H029 ≈ 0 (+0,03 R). La ruptura de 20 días se sostiene fuera del oro (como B042 en criptos); H029 no: alarma suave. Sin cambios de reglas.
  - Siguiente paso: estudio d) cartera con riesgo ajustado (bloque H029+H035 con parada −8 R por trimestre + B042).
