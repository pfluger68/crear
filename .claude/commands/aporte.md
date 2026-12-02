---
description: Informar el aporte del mes y decidir qué conviene hacer con él
argument-hint: <monto y moneda, ej. "500 USD" o "800000 ARS">
---
El Presidente informa el aporte de este mes: $ARGUMENTS

Seguir la sección 9 de `empresa/politica-de-inversion.md`:

1. `secretario`: convertir el monto a USD MEP (cotización con fuente y fecha) y actualizar
   `empresa/cartera.md` con precios actuales. Indicar cuánta liquidez hay acumulada y para qué estaba reservada.
2. `riesgo`: ver qué bloques están por debajo o por encima de su objetivo, y si hay alertas activas.
   Si hay alerta de -15% o más, el aporte no va a activos de riesgo alto.
3. `analista`: comparar las opciones concretas para este monto:
   - invertir en los bloques que faltan (qué instrumento, comisiones y mínimos del broker),
   - acumular: rendimiento en USD de MEP, FCI money market USD, caución, plazo fijo en dólares y letras cortas;
     **plazo fijo en pesos solo comparando su tasa contra la devaluación esperada**,
   - revisar si hay ideas aprobadas en `empresa/memos/` esperando fondos.
4. `auditor`: una objeción breve a la propuesta (por ejemplo, ¿estamos acumulando por miedo o por motivo real?).
   `operador`: si se invierte, las órdenes concretas (orden límite, precio máximo, vigencia).
5. Como `ceo`, presentar al Presidente en formato corto:
   - **Propuesta:** invertir / acumular / dividir, con montos exactos y en qué.
   - **Por qué** (3 líneas máximo).
   - **Alternativa** que se descartó y por qué.
   - **Lección del mes:** un concepto explicado simple.
6. Con la aprobación del Presidente, el `secretario` registra el aporte y su destino en la cartera
   y en la bitácora, y si se acumula, anota la fecha de revisión en `empresa/agenda.md`.

Al final, actualiza la oficina (ver "Oficina visual" en `CLAUDE.md`).

Tiempo esperado: la respuesta llega en esta misma conversación, normalmente en 10 a 20 minutos.

Si el monto es cero, igual hacer el control de la cartera y revisar si la liquidez acumulada debe usarse.
