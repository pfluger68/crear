# Análisis final · junio de 2027

Acordado el 27-12-2026: en junio de 2027 se decide, con los datos en vivo, qué se opera en real en Exness.
Estos criterios se fijan **hoy**, antes de ver los resultados, para que la decisión no se acomode a lo que salga.

## Qué se evalúa

| Qué | Dónde se mide | Desde |
|---|---|---|
| Plan diario del oro, por nota (A/B/C), con rechazo | atalaya/resultados-oro.json | 30-11-2026 |
| Plan diario de BTC, por nota y lado (compras / ventas sin operar) | atalaya/resultados-btc.json | 30-11-2026 |
| H029 · oro · retroceso a la EMA 20 de 1 h | investigacion/seguimiento.json → H029 | 18-12-2026 |
| H035 · oro · ruptura del extremo de 20 días | investigacion/seguimiento.json → H035 | 25-12-2026 |
| B042 · BTC · ruptura del extremo de 20 días | investigacion/btc/seguimiento.json → B042 | 24-12-2026 |
| B042 en ETH · misma regla exacta, para juntar casos (no se suma como regla aparte) | investigacion/btc/seguimiento.json → B042_ETH | 30-12-2026 |
| B027 / B032 · BTC · ruptura del extremo de ayer a favor del mom20 | investigacion/btc/seguimiento.json | 12-2026 |

## Criterios para operar algo en real (todos a la vez)

1. **Casos:** al menos 30 operaciones cerradas en vivo (sin contar las del backtest).
2. **Resultado:** R medio neto con el costo de Exness > 0 y R total positivo.
3. **Coherencia con el backtest:** el R medio en vivo no está por debajo del peor tramo del backtest
   (muestra o validación) en más de 0,3 R. Si el vivo es mucho peor que el backtest, la regla no se opera.
4. **Aciertos:** por encima del punto de equilibrio de su R:B (1 / (1 + R:B)).
5. **Consistencia:** la mayoría de los meses en vivo con R positivo, y la peor racha de pérdidas tolerable
   con 1 % de riesgo (peor racha × 1 % < 10 % de la cuenta).
6. **Ejecución real:** probada antes en la cuenta demo de Exness al menos un mes, para medir spread,
   deslizamiento y swap reales (sobre todo en las rupturas con orden stop y en las noticias).

7. **Cartera:** además de cada regla sola, se evalúa la cartera de las que pasen (estudio del 27-12:
   cartera_reglas.py). El riesgo por operación se fija para que la peor caída histórica de la cartera
   quede por debajo de ≈ 10-12 % de la cuenta (con 1 % cada una sería demasiado).

8. **H029 y H035 son una sola apuesta (acordado el 30-12):** las dos ganan solo cuando el oro tiene tendencia
   ordenada (estudios de robustez del 28 y 29-12: positivas en 2024-26 con casi cualquier parámetro, negativas en
   2021-24). Por eso se evalúan y se operan como un bloque:
   - **Riesgo compartido:** el riesgo de las dos juntas no supera el de una sola regla (si una está abierta, la otra
     entra con la mitad, o la suma de las dos ≤ el riesgo fijado para el bloque).
   - **Parada por trimestre:** si el bloque pierde −8 R en un trimestre calendario, se apaga hasta el trimestre
     siguiente (se sigue midiendo sin dinero para saber cuándo vuelve a funcionar).
   - Los 30 casos del criterio 1 se cuentan para el bloque, pero cada regla debe tener R medio > 0 por separado.
9. **B042 en ETH (acordado el 30-12):** se sigue sin dinero solo para tener más casos en vivo de la idea de B042
   (pasó la prueba de otros mercados el 30-12). No diversifica (correlación con BTC 0,31, mismos días en el 55 %),
   así que si B042 se habilita, BTC y ETH comparten el riesgo de una sola regla. Antes hay que medir el costo real
   de ETH en la demo de Exness.

Lo que no cumpla todo sigue en estudio o se descarta. Nada se habilita por pocas operaciones ganadoras.

## Si algo pasa

- Riesgo inicial: 0,5 % por operación los primeros dos meses (la mitad del 1 % acordado), y 1 % después
  si el resultado real se parece al de la demo.
- Máximo de pérdida: −4 R en una semana o −8 R en un mes → se para y se revisa.
- Diario de operaciones de Atalaya para cada entrada real (motivo, regla, captura).

## Antes de junio (mejoras previstas)

- Balance mensual (el 1 de cada mes): A/B por activo y lado, seguimientos en vivo y comparación con el backtest.
- Prueba en la cuenta demo de Exness desde abril de 2027 con lo que vaya mejor en vivo.
- Mostrar en resultados.html los seguimientos en vivo (H029, H035, B042) junto a las A/B.
