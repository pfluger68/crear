# Dictamen de Riesgo: Política v1, propuesta del Analista y Política v2

> **Autor:** Gestor de Riesgo · **Fecha:** 2026-12-02 · **Para:** CEO y Presidente (primera reunión de directorio)
> **Insumos:** `politica-de-inversion.md` (v1), `cartera.md`, `investigacion/2026-12-02-escenarios-macro.md` (Estratega),
> `investigacion/2026-12-02-analisis-por-bloque.md` (Analista), `investigacion/2026-12-02-condiciones-iol.md` (Operador),
> `investigacion/2026-12-02-panorama-impositivo.md` (Fiscal).
> **Esto NO modifica la política.** La v2 es una propuesta: la aprueba o rechaza el Presidente en reunión y se registra en la bitácora.
> No se hicieron búsquedas nuevas: todos los datos vienen de los informes citados. Los números propios están marcados
> como **SUPUESTO** (elegido por Riesgo) o **CÁLCULO** (cuenta mostrada).

---

## 0. Control de la cartera hoy

| Control | Resultado |
|---|---|
| Valor de la cartera | US$ 0 (todavía no hubo aportes; `cartera.md`) |
| Caída desde el máximo | 0% → **sin alertas** (-10/-15/-20/-25 no aplican) |
| Bloques fuera de rango | No aplica (cartera vacía) |
| Reunión urgente en agenda | **No corresponde** |

El riesgo real hoy no está en la cartera sino en **las reglas con las que se va a armar**. De eso trata este dictamen.

---

## 1. Dictamen sobre la Política v1

**Respuesta directa: NO cumple la prioridad del Presidente.**

### Por qué

1. **El estrés da casi -50% antes de aplicar ninguna regla.** El Estratega calculó, con la asignación objetivo (45/15/25/5/10):
   ~-44% en una crisis tipo 2008 y ~-49% en una crisis global + argentina. Con supuestos un poco más duros (ver sección 2.4:
   renta fija argentina -50% en vez de -45%, y un -5% para la liquidez custodiada en Argentina), la crisis combinada da
   **≈ -50,6%**, y en el "peor de los peores" **≈ -55,8%**. Es decir: **la v1 está diseñada para poder llegar al número prohibido.**
2. **La renta fija no amortigua.** Todo el bloque de 25% es, en la práctica, riesgo argentino (no hay CEDEAR de Tesoro de EE.UU.
   verificado, Analista 2.5). En una crisis local cae junto con las acciones en lugar de compensarlas.
3. **Los rangos permiten algo todavía peor que el objetivo.** Dentro de la v1 se puede tener legalmente 55% núcleo + 25% acciones
   + 10% cripto = **90% en activos de riesgo alto**, y hasta **35% de riesgo Argentina** en el año electoral 2027.
4. **Las reglas de caída (-10/-15/-20/-25) son necesarias pero no suficientes.** El Presidente ejecuta horas o días después
   (política, sección 10). En 2020 el S&P 500 cayó ~34% en ~1 mes (Estratega, fuente AP/Reuters) y el Merval cayó ~48% en
   dólares **en un día** en agosto de 2019 (Estratega, fuente Bloomberg). Un freno que se aplica tarde no frena:
   la cartera tiene que **aguantar sola** la caída, con margen.
5. **Lo que está bien de la v1 y se conserva:** medir en USD MEP, la tabla de caídas, prohibición de apalancamiento,
   orden límite, aportes graduales, "ninguna compra es urgente".

**Consecuencia práctica (uso del veto):** mientras el Presidente no decida, **Riesgo veta cualquier compra que lleve a la
cartera fuera de los límites de la v2 propuesta abajo**, aunque esté dentro de la v1. Este veto solo lo levanta el Presidente
y queda escrito en la bitácora.

---

## 2. Propuesta de POLÍTICA v2 (transición hasta el 31-dic-2027)

### 2.1 Criterio de diseño (la regla madre)

**Concepto: "estrés de diseño".** Es la caída que tendría la cartera **sin hacer nada**, si ocurre la peor crisis histórica
razonable. La v2 exige:

| Prueba | Límite propuesto | Margen hasta -50% |
|---|---|---|
| Crisis combinada (global + argentina) | **no peor que -35%** | 15 puntos |
| "Peor de los peores" (todas las caídas un escalón más duras) | **no peor que -40%** | 10 puntos |

Por qué esos números: un margen de 10–15 puntos cubre que las reglas de caída se ejecuten tarde, que los supuestos estén
equivocados y que la brecha CCL/MEP juegue en contra. **Después de perder 35% hay que ganar 54% para volver**
(1 / 0,65 − 1); después de perder 50%, 100%. La diferencia es enorme.

### 2.2 Asignación v2

| Bloque | Mín. | **Objetivo** | Máx. | Qué entra | Cambio vs. v1 |
|---|---|---|---|---|---|
| Núcleo global diversificado | 30% | **40%** | 45% | SPY (máx. 25%), IEMG o EEM (máx. 10%), EFA o IEUR (máx. 10%), ACWI. **QQQ fuera del núcleo** | Obj. 45→40, máx. 55→45 |
| Acciones individuales | 0% | **5%** | 10% | Solo con memo aprobado. Una acción: **máx. 4%** (v1: 6%) | Obj. 15→5, máx. 25→10 |
| Renta fija USD **Tesoro EE.UU.** (fuera de Argentina) | 0%* | **25%** | 40% | SGOV / BIL (letras 0–3 meses); SHY (1–3 años) hasta la mitad del bloque | **Bloque nuevo** |
| Renta fija USD **Argentina** | 0% | **12%** | 15% | GD cortos ley NY (GD30), ONs de energía de buena calidad, Bopreal (cuando haya TIR), **IOL Dólar Ahorro Plus** | Antes era todo el bloque de 25% |
| Cripto | 0% | **2%** | 3% | **Solo BTC vía CEDEAR IBIT** durante la transición | Obj. 5→2, máx. 10→3 |
| Liquidez USD | 5% | **16%** | 45%** | MEP en IOL, plazo fijo USD 30 días, caución colocadora USD | Obj. 10→16 |
| **Riesgo Argentina total** | — | — | **15%** | RF Argentina + acciones argentinas + empresas con negocio principal en Argentina (VIST, YPF, bancos, etc.) + IOLDOLD | Máx. 35→15 |

\* Mientras no exista la Cuenta EE.UU. (o un CEDEAR de Tesoro), el 25% objetivo de este bloque **espera en Liquidez USD**
(sustituto, ver 2.5). Cuando la cuenta esté operativa, el mínimo del bloque pasa a **15%**.
\*\* El máximo de 45% de liquidez incluye el sustituto del Tesoro. Durante los primeros 6 meses (armado) puede superarse sin justificación.

**Bloque defensivo** (Tesoro + liquidez) = 41% objetivo. Activos de riesgo alto (núcleo + acciones + cripto) = 47%.
Para comparar: el índice de referencia (60/40) tiene 60% en acciones.

**Límites de concentración v2:**
- Un ETF diversificado: máx. 25% (igual). Emergentes en total: máx. 10%.
- Una acción: máx. 4%. Un sector: máx. 20% (v1: 25%).
- Un bono u ON argentino: **máx. 5%** (v1: 8%). Soberanos argentinos en total: **máx. 8%**.
- **Soberanos de ley local (AL) prohibidos** en la transición (el mercado paga +2 pp justamente por el riesgo que más nos daña; Analista 3.1).
- Cripto: máx. 3%. Si por suba pasa de 3%, se vende hasta 2% en la revisión trimestral siguiente.

### 2.3 Límite de riesgo Argentina hasta las elecciones de 2027

- **Tope total: 15%** desde la aprobación hasta el **31-dic-2027** (después de la elección de octubre y de un eventual balotaje).
  La recomendación del Estratega era 15–20%; elijo el extremo bajo porque su escenario pesimista argentino tiene 35% de
  probabilidad y en ese escenario los soberanos caen -40% a -55% (Estratega, sección 4).
- **Congelamiento preelectoral:** desde **90 días antes de la elección presidencial** (fecha exacta NO VERIFICADA; el Investigador
  la confirma) **no se compran activos argentinos nuevos**. Se pueden cobrar cupones y dejar vencer.
- **No entrar en renta fija argentina antes de confirmar el pago del 11-ene-2027** (~US$ 4.300 millones, Analista 3.1 vía
  Banco Provincia; predicción del Estratega: 90% de que se paga). Si se paga normalmente, se habilita desde febrero.
- **Disparadores de revisión inmediata** (Estratega, sección 6): riesgo país > 1.000 sostenido una semana, ruptura del techo
  de la banda, vuelta del cepo para personas o restricciones al MEP/CCL, el FMI no aprueba la revisión. Cualquiera de ellos:
  congelar compras argentinas y llevar a reunión.
- Revisión del tope: primera reunión después del resultado electoral.

### 2.4 Estrés de la v2 (con supuestos)

**Supuestos por bloque** (caídas desde el máximo; positivas = suben):

| Bloque | Tipo 2008 | Tipo 2020 | Crisis argentina sola (2018–19) | Combinada | Estanflación tipo 2022 | Peor de los peores |
|---|---|---|---|---|---|---|
| Núcleo global | -55% (Estratega; S&P -56,8% Fed Atlanta, EM -53/-54%) | -34% (Estratega) | -5% (Estratega, SUPUESTO) | -55% | **-28%** (SUPUESTO de Riesgo; S&P 2022 ~-25% de memoria, **NO VERIFICADO** en esta sesión) | **-60%** (SUPUESTO) |
| Acciones individuales | -55% | -34% | arg. 3% a -55% + CEDEARs 2% a -5% | -60% (Estratega) | -28% | -65% |
| Tesoro EE.UU. corto | **+2%** (SUPUESTO del Analista) | +1% (SUPUESTO) | 0% | +2% | **-1%** (SUPUESTO: SGOV ~0, SHY cae algo con tasas en suba) | 0% |
| RF Argentina | -30% (Estratega) | -20% (Estratega) | **-45%** (Estratega: soberanos -40 a -55%) | **-50%** (Riesgo; Estratega usó -45%) | -25% (SUPUESTO) | -55% |
| Cripto (BTC) | -77% (2022, Fortune) | -50% | 0% | -77% | -77% (2022, Fortune/Glassnode) | **-85%** (SUPUESTO; 2018 ~-84% NO VERIFICADO) |
| Liquidez USD (en Argentina) | 0% | 0% | **-2%** (SUPUESTO: costos/restricciones) | **-5%** (SUPUESTO: restricciones, riesgo bancario) | 0% | **-10%** (SUPUESTO: corralito parcial tipo 2001) |

**CÁLCULO, v2 con Tesoro de EE.UU. real** (40 / 5 / 25 Tesoro / 12 RF Arg / 2 / 16 liquidez):

| Escenario | Cuenta | **Caída total** |
|---|---|---|
| Tipo 2008 | 40×-55 + 5×-55 + 25×+2 + 12×-30 + 2×-77 + 0 = -22,0 -2,75 +0,5 -3,6 -1,54 | **≈ -29,4%** |
| Tipo 2020 | -13,6 -1,7 +0,25 -2,4 -1,0 + 0 | **≈ -18,5%** |
| Crisis argentina sola | -2,0 -1,75 + 0 -5,4 + 0 -0,32 | **≈ -9,5%** |
| **Combinada (global + Argentina)** | -22,0 -3,0 +0,5 -6,0 -1,54 -0,8 | **≈ -32,8%** |
| Estanflación tipo 2022 | -11,2 -1,4 -0,25 -3,0 -1,54 + 0 | **≈ -17,4%** |
| **Peor de los peores** | -24,0 -3,25 + 0 -6,6 -1,7 -1,6 | **≈ -37,2%** |

**CÁLCULO, v2 con el SUSTITUTO** (el 25% de Tesoro esperando como liquidez USD en Argentina → liquidez 41%):

| Escenario | **Caída total** |
|---|---|
| Tipo 2008 | -22,0 -2,75 -3,6 -1,54 + 0 = **≈ -29,9%** |
| Crisis argentina sola | -2,0 -1,75 -5,4 + 41×-2% (-0,82) = **≈ -10,0%** |
| **Combinada** | -22,0 -3,0 -6,0 -1,54 + 41×-5% (-2,05) = **≈ -34,6%** |
| **Peor de los peores** | -24,0 -3,25 -6,6 -1,7 + 41×-10% (-4,1) = **≈ -39,7%** |

Las dos versiones **pasan la regla madre** (combinada ≤ -35%, peor de los peores ≤ -40%). Con el sustituto pasa **justo**:
por eso armar el Tesoro fuera de Argentina sigue siendo prioridad, no un detalle.

**Comparación con las otras asignaciones (mismos supuestos de Riesgo):**

| Asignación | Tipo 2008 | Combinada | Peor de los peores | ¿Pasa la regla madre? |
|---|---|---|---|---|
| v1 (45/15/25 RF arg/5/10) | ≈ -44% (Estratega) | **≈ -50,6%** | **≈ -55,8%** | **No** |
| Propuesta del Analista (45/5/15 Tesoro/15 RF arg/3/17) | ≈ -34% (Analista) | **≈ -38,1%** | **≈ -42,8%** | **No** (por 3 puntos) |
| **v2 de Riesgo** | ≈ -29,4% | ≈ -32,8% | ≈ -37,2% | **Sí** |
| Índice de referencia 60/40 (2008) | -23,7% (Morningstar) | — | — | — |

Cuentas de comparación: v1 combinada = 45×-55 + 15×-60 + 25×-50 + 5×-77 + 10×-5 = -24,75 -9,0 -12,5 -3,85 -0,5.
v1 peor de los peores = 45×-60 + 15×-65 + 25×-55 + 5×-85 + 10×-10 = -27 -9,75 -13,75 -4,25 -1.
Analista combinada = 45×-55 + 5×-60 + 15×+2 + 15×-50 + 3×-77 + 17×-5 = -24,75 -3 +0,3 -7,5 -2,31 -0,85.
Analista peor de los peores = -27 -3,25 + 0 -8,25 -2,55 -1,7.

**Límites honestos de este cálculo:**
- Las caídas no ocurren todas el mismo día ni en el mismo grado; sumar los peores de cada bloque es deliberadamente pesimista.
- Los CEDEARs en una crisis argentina pueden **ganar** por la apertura de la brecha CCL/MEP (Analista, sección 1); usé -5%, no lo conté a favor.
- **El precio de la v2:** con menos acciones, en el escenario optimista va a rendir menos que la v1 y probablemente menos que el
  índice 60/40. Es el costo del seguro contra el -50%. El Presidente tiene que saberlo y aceptarlo explícitamente.

### 2.5 Cómo incorporar el Tesoro de EE.UU. sin CEDEAR

**Hecho de partida:** no hay CEDEAR de SHY/BIL/SGOV/IEF verificado; probablemente no existe (Analista 2.5). El Presidente lo
cierra buscando esos símbolos en IOL.

**Vía elegida: Cuenta Estados Unidos de IOL**, comprando **SGOV o BIL** (y SHY hasta la mitad del bloque).
- Rendimiento de referencia: letra a 3 meses 4,33%; SGOV neto de TER ≈ **4,24%** (Analista 2.5, Allinvestview 17-nov-2026).
- Costo: posible mínimo de **US$ 25 + IVA ≈ US$ 30 por operación** (Operador; PARCIAL, NO VERIFICADO). Costo de pasar los USD MEP
  a esa cuenta: **NO VERIFICADO**.

**Regla de monto mínimo (CÁLCULO):** el costo de ida y vuelta no puede superar **1/4 del rendimiento de un año**.
- Monto mínimo = costo ida y vuelta ÷ (0,25 × 4,24%) = costo ÷ 0,0106.
- Con mínimo de US$ 30 por operación (US$ 60 ida y vuelta) y sin costo de transferencia: **≈ US$ 5.700**. Redondeo operativo: **US$ 6.000 por compra**.
- Si la transferencia tiene costo C, sumar: mínimo = (60 + C) ÷ 0,0106.
- Si la comisión es solo porcentual (sin mínimo fijo), mínimo operativo **US$ 1.000**.
- Se compra para mantener (no entrar y salir), una o dos veces por año.

**Mientras tanto, sustituto: liquidez USD**, en este orden:
1. Lo que se usa en menos de un mes: **USD MEP en IOL** (o caución colocadora USD, neta de su comisión de hasta 0,4% anual).
2. Lo que se acumula para el Tesoro: **plazo fijo en USD a 30 días** en un banco argentino (~1,8% TNA, Bancor 27-oct-2026 según
   el Analista). Según el Fiscal, exento en Ganancias (desde 2026) y en Bienes Personales, mientras que los USD sueltos en IOL
   estarían gravados en BP. **Lo valida el contador.**
3. **No** usar IOL Dólar Ahorro Plus como sustituto (ver regla 3.2).

**Condiciones para abrir la Cuenta EE.UU.:** (a) el Presidente confirma tarifario de EE.UU. y costo de transferencia;
(b) el contador opina sobre el tratamiento fiscal de las distribuciones de SGOV/BIL; (c) el sustituto acumulado llega al monto
mínimo calculado. **Fecha de revisión de esta decisión: reunión de marzo 2027** (la política exige que toda espera tenga fecha, máx. 3 meses).

---

## 3. Reglas nuevas que propone Riesgo

| # | Regla | Por qué |
|---|---|---|
| 3.1 | **Brecha CCL/MEP en cada compra de CEDEAR.** Se anota en `cartera.md` (columna nueva) la brecha del día: CCL ÷ MEP − 1. Si la brecha supera **8%**, ese mes no se compran CEDEARs (se acumula), salvo memo. | Hoy está en 5,35%–6,4% (Analista, 16 y 19-nov). Comprar con brecha alta es pagar de más; si después se cierra, se pierde aunque el ETF no se mueva. |
| 3.2 | **IOL Dólar Ahorro Plus = Renta fija USD Argentina**, cuenta 100% en el riesgo Argentina. **Nunca es liquidez.** | Duración 5,1 años y soberanos/ONs argentinas en cartera (Analista 6.3, IOL jul-2026 vía buscador). Con +500 pb de riesgo país cae ~25%. |
| 3.3 | **Prueba de estrés obligatoria en cada memo.** Todo memo muestra la crisis combinada y el "peor de los peores" de la cartera **después** de la compra. Si supera -35% / -40%: **veto automático**. | Convierte la prioridad del Presidente en un número que se controla en cada decisión. |
| 3.4 | **Límite duro con fórmula.** Al tocar -25%, se reduce riesgo hasta que se cumpla: (1 − caída actual) × (1 − estrés combinado de la cartera) ≥ 0,60. Ej.: con -25%, el estrés combinado debe quedar en -20% o menos (0,75 × 0,80 = 0,60). | La v1 dice "hasta que la caída potencial vuelva a ser tolerable" sin definir "tolerable". Ahora es: ni en la peor crisis se pasa de -40% acumulado. |
| 3.5 | **Orden de venta escrito de antemano** para -20% y -25%: 1) cripto, 2) acciones individuales, 3) RF Argentina de mayor duración, 4) RF Argentina corta, 5) emergentes, 6) SPY. El Tesoro y la liquidez no se venden. | El Presidente ejecuta con demora; en una crisis no hay tiempo de discutir qué vender. |
| 3.6 | **Exposición de custodia argentina** (todo lo que está en IOL o en bancos argentinos, incluida la liquidez USD) se informa por separado en cada control. Meta: cuando exista la Cuenta EE.UU., al menos la mitad del bloque defensivo fuera de Argentina. | La liquidez en Argentina no es riesgo cero en una crisis local (corralito 2001). |
| 3.7 | **Cripto solo vía IBIT** en la transición. IOL Cripto (Ripio) **bloqueado** hasta verificar registro PSAV ante la CNV, retiro a billetera propia y costo implícito. ETH no se compra hasta la revisión de dic-2027. | Custodia fuera de Caja de Valores, posible choque con "plataformas no reguladas", peor tratamiento fiscal (Analista 5.3, Fiscal). ETH cayó -64% vs. -49% de BTC. |
| 3.8 | **Cripto se entra en cuotas:** máx. 1 compra por mes, cada una ≤ 0,5% de la cartera proyectada, y nunca en la semana del vencimiento de opciones del 25-dic (Vigía, citado por el Analista). Sin promediar a la baja (ya en v1). | En 2022 quien compró a -50% vio otro -55% (Analista 5.2). |
| 3.9 | **QQQ y ETFs sectoriales no son núcleo**: cuentan dentro de Acciones individuales y su límite. | QQQ es una apuesta a la IA, el riesgo que señala el Estratega. |
| 3.10 | **Estanflación tipo 2022 se suma a los escenarios estándar** de estrés. | Es el escenario base del Estratega ("estanflación leve"): acciones y bonos pueden caer juntos. |
| 3.11 | **Fecha, cantidad y costo en pesos y USD por lote** en cada compra (ya lo pide el Fiscal). | Riesgo legislativo: el 15% sobre CEDEARs se retiró en nov-2026, pero existió. |
| 3.12 | **Rebalanceo primero con aportes**; venta solo si un bloque supera su máximo o el riesgo Argentina pasa de 15%. | Evita costos (≈ 1,4% ida y vuelta) e impuestos innecesarios. |

---

## 4. Plan de los primeros aportes (diciembre 2026 a mayo 2027)

### 4.1 Costos y mínimos por operación (todo pendiente de confirmar por el Presidente)

| Supuesto | Fuente | Consecuencia |
|---|---|---|
| Perfil Gold: ≈ 0,70% por lado en CEDEARs/acciones (0,50% + 0,08% derechos, + IVA) | Operador, PARCIAL | Costo de entrada fijo en %, a cualquier monto |
| Sin comisión mínima fija en BYMA | Operador, NO VERIFICADO | **Mínimo por orden: US$ 200** (redondeo + spread ≤ 0,3% extra; unidad del papel < 5% del monto) |
| Si hubiera mínimo fijo de ~US$ 30 | Operador, NO VERIFICADO (parece de la cuenta EE.UU.) | Mínimo por orden sube a **US$ 3.000** → casi todo se acumula y se compra cada 2–3 meses |
| Bonos/ONs: 0,50% o 0,01% (contradicción en la tarifa) | Operador, NO VERIFICADO | Mismo mínimo de US$ 200 hasta aclararlo; mirar la lámina mínima del bono |
| Cuenta EE.UU. | sección 2.5 | Mínimo ≈ US$ 6.000 por compra si hay mínimo de US$ 30 |

**Número de órdenes por aporte** (para no fragmentar):

| Aporte del mes (USD MEP) | Qué hacer |
|---|---|
| < US$ 200 | Todo a liquidez USD. Se invierte cuando se junte (fecha de revisión máx. 3 meses) |
| US$ 200 – 600 | **Una** orden (el bloque más lejos de su objetivo) + resto a liquidez |
| US$ 600 – 1.500 | Hasta **dos** órdenes |
| > US$ 1.500 | Hasta **tres** órdenes |

### 4.2 Qué bloque primero y por qué

**Orden: 1) liquidez USD/sustituto del Tesoro y núcleo (SPY) en paralelo → 2) diversificar el núcleo → 3) renta fija argentina
(después del pago de enero) → 4) cripto (cuotas chicas) → 5) Tesoro EE.UU. cuando se junte el mínimo → 6) acciones individuales, solo con memo.**

- **Núcleo primero:** es el bloque más grande (40%) y el que protege contra una crisis argentina (los CEDEARs siguen al CCL).
  Comprarlo de a poco todos los meses reduce el riesgo de entrar todo en un mal momento (S&P "justo, tirando a caro", Analista).
- **Liquidez/sustituto en paralelo:** es la mitad del bloque defensivo y es donde se junta el monto para la Cuenta EE.UU.
- **Renta fija argentina después:** hay un vencimiento grande el 11-ene-2027 y el riesgo país está en 850–940 (Estratega).
  Esperar uno o dos meses cuesta poco (algún cupón) y despeja un evento binario.
- **Cripto al final y chico:** es lo más volátil; su objetivo es solo 2% y primero hay que verificar liquidez de IBIT.
- **Acciones individuales último:** no hay ninguna tesis escrita (Analista, sección 4).

### 4.3 Calendario propuesto (porcentaje de cada aporte, sujeto a los mínimos de 4.1)

| Mes | Núcleo | Liquidez USD / sustituto Tesoro | RF Argentina | Cripto (IBIT) | Condición previa |
|---|---|---|---|---|---|
| **Dic-2026** | 50% (SPY) | 50% | 0% | 0% | Presidente confirma perfil de tarifa, mínimo por operación y que no tiene bloqueo cruzado de 90 días por dólar oficial. Fed decide el 8–9 dic: no apurarse, orden límite. Preguntar al contador sobre la foto del 31-dic para Bienes Personales |
| **Ene-2027** | 50% (SPY; o IEMG/EFA si se verificó liquidez) | 50% | 0% | 0% | Verificar pago del 11-ene. Investigador: liquidez de IEMG/EFA/IBIT en BYMA |
| **Feb-2027** | 40% | 35% | 25% (GD30 o ON de energía) | 0% | Pago de enero hecho con normalidad; TIR verificada; riesgo país < 1.000 |
| **Mar-2027** | 40% | 30% | 20% | 10% (1ª cuota ≤ 0,5% de la cartera) | IBIT verificado. **Revisión de la Cuenta EE.UU.** (sección 2.5) |
| **Abr-2027** | 40% | 30% | 20% | 10% | — |
| **May-2027** | 40% | 30% → pasa a Tesoro si se llegó al mínimo | 20% | 10% | Fin de la etapa de prueba en papel (jun-2027): comparar contra el índice |

- Si un bloque ya llegó a su objetivo, su porcentaje va al bloque más rezagado (política v1, sección 9).
- La renta fija argentina **se detiene** al llegar a 12% de la cartera o 90 días antes de la elección, lo que pase primero.
- Al final del mes 6, con estos porcentajes, la cartera quedaría **por debajo** de los objetivos de riesgo (mucha liquidez):
  es intencional. El estrés real en los primeros meses es menor que el de diseño.

---

## 5. Dictámenes finales

| Propuesta | Dictamen | Motivo / condiciones |
|---|---|---|
| **Política v1 (asignación objetivo y rangos)** | **VETADO como base para comprar** | Estrés combinado ≈ -50,6% y peor de los peores ≈ -55,8%: diseñada para poder llegar al número que el Presidente prohibió. Ninguna compra puede superar los límites de la v2 hasta que el Presidente decida. Solo el Presidente levanta este veto, por escrito en la bitácora. |
| **Propuesta del Analista: asignación de transición** (45/5/15/15/3/17, riesgo Arg ≤ 20%) | **APROBADO CON CONDICIONES** | Va en la dirección correcta (Tesoro de EE.UU., menos acciones individuales, IOLDOLD fuera de liquidez), pero **no pasa la regla madre** (combinada ≈ -38,1%, peor de los peores ≈ -42,8%). Condiciones: núcleo 45→**40**, cripto 3→**2** (máx. 3), RF argentina 15→**12** (máx. 15), Tesoro 15→**25**, riesgo Argentina ≤ **15%**. Con esos cambios es la v2. |
| **Variante del Analista "no cambiar los rangos de la v1, solo el objetivo"** (8.4 punto 4) | **VETADO** | Los rangos de la v1 siguen permitiendo 90% en riesgo alto, 10% cripto y 35% Argentina. Un objetivo sin rangos que lo acompañen no protege. Hay que cambiar los rangos en reunión. |
| **Política v2 de Riesgo** | **APROBADO CON CONDICIONES** | Condiciones antes de operar en dinero real: (1) el Presidente confirma tarifario IOL (perfil, mínimo por operación, tarifa de bonos) y si existe CEDEAR de Tesoro; (2) se verifican tarifario y costo de transferencia de la Cuenta EE.UU.; (3) se verifica liquidez de IBIT, IEMG y EFA en BYMA; (4) el contador valida el tratamiento fiscal de plazo fijo USD, USD en IOL y SGOV/BIL; (5) el Presidente acepta por escrito que la v2 probablemente rinda menos que la v1 y que el 60/40 en un mercado alcista; (6) revisión obligatoria en la primera reunión después de las elecciones de 2027 y, como máximo, el 31-dic-2027. |

---

## 6. Pendientes que Riesgo necesita (para el CEO / Investigador)

1. Si existe CEDEAR de SHY/BIL/SGOV/IEF. Tarifario y costo de transferencia de la Cuenta EE.UU. de IOL.
2. Comisión mínima por operación en BYMA y tarifa real de bonos/ONs (Presidente, en su cuenta).
3. Fecha exacta de las elecciones 2027 y si habrá PASO (para fijar el congelamiento preelectoral).
4. Historia de la brecha CCL/MEP 2019–2026 (para calibrar el umbral de 8% de la regla 3.1).
5. Caída real en 2022 de S&P 500, MSCI EM, SGOV/SHY, y de ONs argentinas en 2019–2020 (para reemplazar SUPUESTOS del estrés).
6. Caída de IOL Dólar Ahorro Plus entre julio y noviembre de 2026.
