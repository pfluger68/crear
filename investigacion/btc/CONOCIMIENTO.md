# Conocimiento acumulado sobre BTC

Memoria de la investigación diaria de BTC. Cada sesión la lee antes de empezar y la actualiza al terminar.
Las reglas de método son las de `investigacion/README.md`.

**Datos base:** BTC/USDT de Binance, velas de 1 h desde 2019, diarias desde 2017.
**Muestra:** 2019-01-01 → 2024-06-30. **Validación (fuera de muestra):** 2024-07-01 → hoy.
**Costo supuesto:** 10 pb por operación. Es más de 3 veces el del oro: cualquier ventaja tiene que superar eso.

## Hallazgos firmes

1. **Los costos mandan en BTC.** Las ideas intradía de 4–6 horas dan ventajas brutas de 2–9 pb, por debajo de los 10 pb que cuesta operar. Hay que buscar en horizontes de días o en movimientos grandes (B006, B007).
2. **En BTC, la ruptura del rango asiático durante Londres suele fallar** (B002), en ambos tramos, y en casi todos los años desde 2019. El oro hacía lo mismo hasta 2024. Hacer lo contrario no cubre los costos (B006), pero **sirve como filtro: no perseguir esas rupturas**.
3. **La volatilidad máxima está entre las 13 y las 16 UTC** (apertura de EE. UU.; ~50 pb por hora frente a ~31 pb a las 04 UTC). Sábado y domingo la volatilidad baja un tercio (B001).

## En seguimiento

- **B009 · Hora 21–22 UTC:** media positiva en la muestra (+4,3 pb, t=3,9) que se mantiene en la validación (+2,2 pb, t=2,0), pero es 5 veces menor que el costo: solo sirve como dato descriptivo, no como operación. Seguimiento en `seguimiento.json`.
- **Seguir rupturas de 20 días en vol alta (variante de B012):** media positiva en ambos tramos (+95 y +145 pb netos), pero sin significancia (p=0,46 y 0,26) y solo 26 casos en validación. Solo una pista; no usar.
- **Plan del 26-11:** las dos operaciones habrían tocado el SL (-1R cada una). Stops de ~1 ATR de 1 h parecen cortos para BTC; vigilar con más planes antes de cambiar `plan_diario.py`.

## Descartado

- **B003** · Reversión tras un día de rango extremo: sin ventaja.
- **B004** · "Gap de CME" del fin de semana: sin ventaja. Con 30 casos en la validación, ninguna dirección es significativa.
- **B005 y B007** · Seguir o desvanecer el impulso de la apertura de Wall Street: sin ventaja después de costos.
- **B012** · Régimen de volatilidad: seguir la ruptura de 20 días con vol de 7 días en percentil < 30 no da ventaja (bruta +0,3 pb en la muestra, -51 pb en validación). Invertida tampoco (p=0,58). Se probaron 6 variantes (bajo/alto/todos × seguir/desvanecer); ninguna significativa.

## Cómo usar esto en el plan diario

- Zonas por coincidencia de niveles (`plan_diario.py btc`), con el sesgo de las medias diarias.
- No perseguir rupturas tempranas de Londres.
- Con vol baja (percentil < 30), no esperar que una ruptura de 20 días continúe (B012).
- Los objetivos deben estar lejos: con un stop razonable, el beneficio esperado tiene que superar con holgura los costos.

## Registro de sesiones

- **2026-11-26** · Día 1:
  - Datos desde 2017.
  - Probadas B001–B007.
  - Lección de método: mirar la media bruta y la señal invertida (añadido al motor).
- **2026-11-30** · Día 2:
  - Datos descargados de nuevo (1 h hasta el 29-11 23Z).
  - Probada B012 (régimen de volatilidad): rechazada. Pruebas acumuladas: 8 hipótesis + 6 variantes en B012.
  - B009 medida en validación: signo estable, ventaja muy inferior al costo.
  - El plan del 26-11 habría perdido en las dos operaciones.
