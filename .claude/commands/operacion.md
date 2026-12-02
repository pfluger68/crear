---
description: Informar una operación que el Presidente ejecutó en su broker (precio real de entrada o salida)
argument-hint: <qué hiciste, ej. "compré 10 SPY a 41.500 ARS, MEP 1.180, comisión 0,5%">
---
El Presidente informa una operación ejecutada: $ARGUMENTS

1. Si falta algún dato (activo, compra o venta, cantidad, precio, moneda, fecha y hora, comisión), pregúntalo antes de registrar.
2. `operador`: busca el memo correspondiente en `empresa/memos/`, registra la ejecución en `empresa/operaciones.md`
   y calcula la diferencia contra el precio de referencia y si se respetó el precio máximo.
3. `secretario`: actualiza `empresa/cartera.md` con el **precio real** de entrada o salida, la liquidez restante y la bitácora.
4. `fiscal`: registra el costo de compra (o el resultado de la venta) en `empresa/fiscal.md`.
5. Si la ejecución quedó por encima del precio máximo, o la posición supera algún límite de la política,
   `riesgo` lo revisa y se anota en la agenda.
6. Actualiza la oficina (ver "Oficina visual" en `CLAUDE.md`).
7. Como `ceo`, confirma al Presidente en pocas líneas: qué se registró, la diferencia de ejecución
   y, si corresponde, una lección breve (por ejemplo, por qué conviene usar órdenes límite).
