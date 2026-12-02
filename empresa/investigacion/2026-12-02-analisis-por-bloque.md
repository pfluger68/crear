# Análisis por bloque: qué conviene tener en cada parte de la cartera

> **Autor:** Analista · **Fecha:** 2026-12-02 · **Para:** CEO (y, en el punto 7, Riesgo)
> **Insumos:** `2026-12-02-panorama-mercado.md` (Investigador), `2026-12-02-escenarios-macro.md` (Estratega),
> `2026-12-02-condiciones-iol.md` (Operador), `2026-12-02-panorama-impositivo.md` (Fiscal), `vigilancia/2026-12-02.md` (Vigía),
> más búsquedas web propias de hoy.
> **Esto es análisis, no una orden.** No se propone ninguna compra concreta. Todo pasa después por Estratega, Auditor y Riesgo.

---

## 0. Advertencias de método (leer primero)

1. **Los datos de mercado llegan hasta el 19/11/2026.** No hay precios de hoy (02/12). Lo único posterior que encontré es
   un informe diario de Banco Provincia del lunes 30/11/2026 que, según el resumen del buscador, informa un **rebote
   semanal de los bonos**: GD41 +6,6%, GD38 +6,5%, GD30 +4,7%, AL30 +4,4%, GD35 +4,2%
   ([Banco Provincia, informe financiero](https://www.bancoprovincia.com.ar/CDN/Get/informe_financiero), verif. parcial por buscador).
   Es decir, las TIR de fin de noviembre probablemente son **algo menores** que las del 19/11. No tengo el número.
2. **No pude abrir ninguna página.** Probé infobae.com y cronista.com y la red de la sesión no los resuelve. Todo lo nuevo
   sale de **resúmenes del buscador** ("verif. parcial"). Para verificar hay que habilitar en la configuración de red al menos
   `byma.com.ar`, `invertironline.com`, `rava.com`, `home.treasury.gov` e `ishares.com`.
3. Convenciones:
   - **HECHO** = dato con fuente y fecha (aunque sea verificación parcial).
   - **SUPUESTO** = número que elijo yo para poder calcular. Se puede discutir.
   - **CÁLCULO** = cuenta propia con hechos y supuestos. Muestro los pasos.
   - **NO VERIFICADO** = no lo pude confirmar.
4. **Costo de operar que uso en todo el informe (SUPUESTO del Operador, sin confirmar):** perfil Gold de IOL,
   ≈ **0,70% por lado** en CEDEARs y acciones (0,50% de comisión + 0,08% de derechos de mercado, ambos con IVA)
   ([condiciones IOL](2026-12-02-condiciones-iol.md)). Comprar y vender ≈ **1,4%**.

### Conceptos nuevos de este informe
- **Rendimiento de las ganancias (earnings yield):** es el PER dado vuelta (1 / PER). Con un PER de 17,7, las empresas ganan
  1/17,7 = 5,65% de lo que cuestan. Sirve para compararlo con la tasa de un bono.
- **Prima de riesgo de las acciones:** cuánto más "rinden" las acciones (su earnings yield) que un bono sin riesgo. Si es chica,
  te pagan poco por asumir el riesgo de las acciones.
- **TER (gasto anual del ETF):** lo que el fondo te descuenta por año, sin que lo veas como comisión.
- **Duración (duration):** cuánto cae el precio de un bono si su tasa sube 1 punto. Duración 5 = cae ~5%.
- **Punto de equilibrio de default:** la probabilidad de crisis que hace que un bono riesgoso rinda lo mismo, en promedio,
  que un bono del Tesoro de EE.UU. Si creés que la probabilidad real es menor, el bono está barato; si es mayor, caro.

---

## 1. Un hallazgo transversal: la brecha MEP–CCL y los CEDEARs

Esto afecta a **todos** los CEDEARs (núcleo, acciones y cripto vía IBIT/ETHA), así que va primero.

**HECHO:** el precio en pesos de un CEDEAR sigue al dólar **CCL**, no al MEP ([condiciones IOL](2026-12-02-condiciones-iol.md), sección 5).
**HECHO:** el 19/11/2026 el MEP cerró en $1.629,84 y el CCL en $1.717,06; el 16/11, MEP $1.577 y CCL $1.678
([iProfesional](https://www.iprofesional.com/economia/469549-dolar-hoy-como-cotizan-el-oficia-el-blue-el-mep-y-el-contado-con-liqui), [IOL](https://www.invertironline.com/posts/rdm-noticiasdemercado-16-11-2026), verif. parcial).

**CÁLCULO:**
- 19/11: 1.717,06 / 1.629,84 = **1,0535** → el CCL está **5,35%** arriba del MEP.
- 16/11: 1.678 / 1.577 = **1,064** → **6,4%**.

**Qué significa:** quien mide en MEP (nosotros) paga un CEDEAR **~5–6% más caro** que el activo en EE.UU.
Fórmula del rendimiento medido en MEP:

> Rendimiento en MEP = (1 + rendimiento del activo en USD) × (brecha CCL/MEP al vender ÷ brecha CCL/MEP al comprar) − 1

- Si la brecha se **cierra** (de 5,35% a 0%): perdés ~5% aunque el ETF no se mueva (1/1,0535 − 1 = −5,1%).
- Si la brecha se **abre** (en una crisis argentina, por ejemplo a 15%): ganás ~9% extra (1,15/1,0535 − 1 = +9,2%).
  Esto es parte de por qué los CEDEARs **protegen** en una crisis local.
- **Conclusión:** no es un costo seguro, es un **riesgo de tipo de cambio** de ±5% que hay que registrar. Pide dos cosas:
  (a) **anotar la brecha CCL/MEP del día de cada compra** en la cartera y (b) que el Investigador busque cómo se movió
  esa brecha en 2019–2025 (**NO VERIFICADO**). Con una brecha anormalmente alta, conviene **no apurar** las compras grandes
  de CEDEARs; con aportes mensuales el efecto se promedia.

---

## 2. Núcleo global (objetivo de la política: 45%)

### 2.1 Qué CEDEARs de ETFs hay en BYMA

| ETF | Qué replica | ¿CEDEAR en BYMA? | Ratio | TER anual (en EE.UU.) | Fuente |
|---|---|---|---|---|---|
| **SPY** | S&P 500 (500 grandes de EE.UU.) | Sí | 20:1 | **0,0945%** (~0,09%) | [Rankia](https://www.rankia.com.ar/blog/cedear/6604359-mejores-cedear-etfs-para-invertir-argentina) (ratio), [base TER](https://thetorchfi.pages.dev/tools/etf/) |
| **QQQ** | Nasdaq-100 (100 no financieras, peso fuerte de tecnología) | Sí | 20:1 | **NO VERIFICADO** (no apareció en los resultados) | [Rankia](https://www.rankia.com.ar/blog/cedear/6604359-mejores-cedear-etfs-para-invertir-argentina) |
| **ACWI** | Todo el mundo, desarrollados + emergentes | Sí: la CNV lo autorizó junto con USO, EFA, IEMG y GDX (fecha de la autorización **NO VERIFICADA**) | NO VERIFICADO | **0,32%** | [Rankia vía buscador](https://www.rankia.com.ar/titulares/actualidad/etfs), [iShares](https://www.ishares.com/us/products/239600/ishares-msci-acwi-etf?qt=ACWI), [Seeking Alpha](https://seekingalpha.com/symbol/ACWI/expenses) |
| **VT** | Todo el mundo (Vanguard) | **No encontrado** | — | — | búsqueda del 02/12 |
| **EEM** | Emergentes (iShares, el clásico) | Sí | 5:1 | **0,72%** (ETFdb) | [Rankia](https://www.rankia.com.ar/blog/cedear/6604359-mejores-cedear-etfs-para-invertir-argentina), [ETFdb](https://www.etfdb.com/etf/eem) |
| **IEMG** | Emergentes (iShares Core, más amplio y barato) | Sí (misma autorización que ACWI) | NO VERIFICADO | **0,09%** | [Rankia vía buscador](https://www.rankia.com.ar/titulares/actualidad/etfs), [base TER](https://thetorchfi.pages.dev/tools/etf/) |
| **EFA** | Desarrollados fuera de EE.UU. (Europa, Japón…) | Sí (misma autorización) | NO VERIFICADO | NO VERIFICADO | ídem |
| **IEUR** | Europa | Sí (enero 2025) | NO VERIFICADO | NO VERIFICADO | [Bloomberg Línea](https://www.bloomberglinea.com/latinoamerica/argentina/estos-son-los-13-nuevos-cedear-de-etf-que-empezaron-a-cotizar-en-argentina/) |
| **IWM** | Russell 2000 (empresas chicas de EE.UU.) | Sí | 10:1 | **0,19%** | [Rankia](https://www.rankia.com.ar/blog/cedear/6604359-mejores-cedear-etfs-para-invertir-argentina), [base TER](https://thetorchfi.pages.dev/tools/etf/) |
| Otros sectoriales | XLE, XLF, XLC, XLRE, IVE, IBB, GDX, USO, SLV… | Sí (varios) | — | — | [BYMA](https://www.byma.com.ar/newsroom/se-incorporan-13-nuevos-cedears-de-etf-al-mercado-argentino), [Bloomberg Línea](https://www.bloomberglinea.com/latinoamerica/argentina/estos-son-los-13-nuevos-cedear-de-etf-que-empezaron-a-cotizar-en-argentina/) |

Total de CEDEARs de ETF: 27 en enero de 2025 según BYMA; "más de 40" según Rankia (fecha NO VERIFICADA).
**Que cada uno esté operable hoy en IOL y con cuánta liquidez: NO VERIFICADO.** Los ratios los publica Rankia con la advertencia
de confirmarlos en BYMA.

**Liquidez en BYMA (volumen diario, diferencia entre punta compradora y vendedora):** **NO VERIFICADO** para todos.
SUPUESTO razonable: SPY y QQQ son los CEDEARs de ETF más operados; ACWI, IEMG y EFA, al ser más nuevos, probablemente
tengan menos volumen y puntas más abiertas. **Por eso: siempre orden límite** (ya lo exige la política) y que el Presidente
mire las puntas en pantalla antes de cada compra.

### 2.2 Costo total a 10 años (CÁLCULO)

Supuestos: una compra y una venta en 10 años (0,70% + 0,70% = 1,4%), TER × 10 años (aproximación simple, sin compuesto).
No incluye el costo fiscal de los dividendos (ver 2.4) ni el spread.

| ETF | Comisiones IOL (ida y vuelta) | TER × 10 | **Total aprox. 10 años** |
|---|---|---|---|
| SPY | 1,40% | 0,0945 × 10 = 0,95% | **≈ 2,3%** |
| IEMG | 1,40% | 0,09 × 10 = 0,90% | **≈ 2,3%** |
| IWM | 1,40% | 0,19 × 10 = 1,90% | **≈ 3,3%** |
| ACWI | 1,40% | 0,32 × 10 = 3,20% | **≈ 4,6%** |
| EEM | 1,40% | 0,72 × 10 = 7,20% | **≈ 8,6%** |

**Lectura:** para emergentes, **IEMG cuesta casi 4 veces menos que EEM** y además es más amplio. Si IEMG tiene liquidez
aceptable en BYMA, es preferible. ACWI es el "todo en uno" más cómodo pero cobra ~3,4 veces más que SPY.

### 2.3 Valuación y concentración

| Índice | Dato de valuación (HECHO) | Earnings yield (CÁLCULO) | vs. Tesoro 10 años 5,09% (18/11) | Concentración |
|---|---|---|---|---|
| **S&P 500 (SPY)** | PER forward 17,7 al 05/11/2026; prom. 5 años 19,8; prom. 10 años 19,1; prom. 20 años 16,5. PER trailing 25,4. CAPE ~40 ([FactSet](https://insight.factset.com/lowest-forward-12-month-p/e-ratio-for-the-sp-500-in-more-than-3-years), [Motley Fool/Yahoo](https://finance.yahoo.com/news/stock-market-going-crash-2026-171300452.html)) | Forward: 1/17,7 = **5,65%**. Trailing: 1/25,4 = **3,94%**. CAPE: 1/40 = **2,5%** | Prima con forward: 5,65 − 5,09 = **+0,56 pp** (muy chica). Con trailing o CAPE: **negativa** | Alta en tecnología/IA (las caídas de noviembre vinieron de Nvidia e IA). Peso exacto de las 10 mayores: **NO VERIFICADO** |
| **Nasdaq-100 (QQQ)** | PER: **NO VERIFICADO**. Cayó >5,8% en octubre por dudas sobre el gasto en IA ([Korea Times](https://koreatimes.co.kr/world/20261031/nasdaq-faces-2-trillion-wipeout-in-october-as-ai-spending-fears-deepen)) | — | — | **Muy alta:** 100 empresas, mayoría tecnología. Es una apuesta a la IA, no un núcleo diversificado |
| **Emergentes (IEMG/EEM)** | PER forward **9,81**, PER trailing 15,95 (sept-2026, [Siblis Research](https://siblisresearch.com/data/emerging-markets-valuations/)); otra fuente sin fecha da 11,6–13,5 | Forward: 1/9,81 = **10,2%** | Prima: 10,2 − 5,09 = **+5,1 pp** | Media: China, Taiwán, India, Corea pesan mucho (pesos exactos **NO VERIFICADOS**) |
| **Russell 2000 (IWM)** | PER actual: **NO VERIFICADO** (lo último es de nov-2025: "bastante elevado", [AXA IM](https://www.axa-im.com/investment-institute/market-views/annual-outlook/market-outlook-global-equities-great-divide)) | — | — | Baja por empresa, pero las chicas suelen tener más deuda a tasa variable (SUPUESTO general): **sufren más con tasas altas** |
| **Mundo (ACWI)** | Sin dato propio; es una mezcla (EE.UU. es la mayor parte, peso **NO VERIFICADO**) | — | — | Media |

**Cómo leer la tabla del S&P 500 (lo importante):** con el PER forward, el S&P parece **barato contra sus últimos 5 y 10 años**.
Pero hoy un bono del Tesoro a 10 años **sin riesgo** paga 5,09%, y las acciones "rinden" 5,65%: te pagan apenas 0,56 puntos
extra por aguantar caídas de 30%–55%. Y ese 5,65% depende de que se cumplan ganancias esperadas que subieron 33,6% en un año
(FactSet). Por eso no lo llamo barato.

### 2.4 Impuestos que afectan la elección (del informe del Fiscal; lo valida el contador)
- Compraventa de CEDEARs: **exenta** hoy. Bienes Personales: **gravados**. Dividendos: **gravados** (y EE.UU. retiene, en general, 30%).
- **Implicancia:** cuanto menos dividendo reparta el ETF, mejor. QQQ y IWM reparten menos que SPY; EEM/IEMG reparten más
  (rendimientos por dividendo: **NO VERIFICADOS**). Ejemplo de orden de magnitud con un SUPUESTO de 1,2% de dividendo en SPY:
  1,2% × 30% de retención = **~0,36% por año** de pérdida, casi 4 veces el TER. Pedir al Investigador los rendimientos por dividendo.
- No encontré CEDEARs de ETFs "de acumulación" (que no reparten); **NO VERIFICADO** que existan.

### 2.5 Tesoro de EE.UU. de corto plazo: ¿se puede vía CEDEAR?

**Respuesta corta: no lo pude confirmar, y probablemente no existe.** Busqué SHY, BIL, SGOV, IEF y TLT como CEDEAR en BYMA
con cuatro búsquedas distintas: **ninguna fuente los menciona** entre los CEDEARs de ETF (las listas de BYMA y la prensa nombran
acciones, sectoriales, regionales, oro, plata, petróleo, bitcoin y ether, pero no bonos). Estado: **NO VERIFICADO; probable que no haya**.
Que el Presidente busque "SHY", "BIL", "SGOV" e "IEF" en IOL lo cierra en un minuto.

**Alternativas, de mejor a peor:**

| Vía | Qué es | Rendimiento de referencia (HECHO) | Costo | Riesgo |
|---|---|---|---|---|
| **A. Cuenta Estados Unidos de IOL** comprando SGOV / BIL (letras de 0–3 meses) o SHY (1–3 años) | IOL ofrece abrir una cuenta de inversión en EE.UU. desde la cuenta argentina, "sin costo de apertura ni mantenimiento" ([IOL](https://www.invertironline.com/servicios/cuenta-de-inversion-estados-unidos)); menciona ETFs como VOO ([IOL](https://www.invertironline.com/productos/etfs-estados-unidos)) | Letra a 3 meses **4,33%** y bono a 2 años **4,80%** (17/11/2026, [Allinvestview](https://www.allinvestview.com/yield-curve/)). TER: SGOV 0,09%, BIL 0,14%, SHY 0,15% ([Dividend Vision](https://www.dividendvision.com/compare/bil-vs-sgov-vs-shy-vs-usfr)) | Comisión por operación **NO VERIFICADA**. Un fragmento de la página "tarifas Estados Unidos" de IOL menciona **mínimo US$ 25 + IVA ≈ US$ 30** ([condiciones IOL](2026-12-02-condiciones-iol.md)) | **El activo está fuera de Argentina**: es el único bloque que no cae con una crisis local. Cómo se pasan los dólares MEP a esa cuenta y si hay costo de conversión: **NO VERIFICADO** |
| B. Mantener USD MEP en la cuenta de IOL | Efectivo | 0% | 0 | Custodia en Argentina (riesgo de restricciones en una crisis) |
| C. Plazo fijo en USD en un banco argentino | Depósito | ver sección 6 | 0 | Riesgo bancario argentino |

**CÁLCULO: ¿desde qué monto conviene la vía A si el mínimo es US$ 30?**
- Neto de TER, SGOV rinde ≈ 4,33% − 0,09% = **4,24% anual**.
- Con una compra y una venta de US$ 30 cada una (US$ 60 en total), para que el costo no supere **3 meses de rendimiento**:
  monto × 4,24% × 3/12 ≥ 60 → monto ≥ 60 / 0,0106 = **≈ US$ 5.700**.
- Con un año de tenencia: monto × 4,24% ≥ 60 × 4 (pido que el costo sea como mucho 1/4 del rendimiento) → **≈ US$ 5.700** también.
- **Conclusión:** si el mínimo de US$ 30 es real, la vía A **solo sirve juntando montos grandes** (≥ US$ 5.000 por compra,
  una o dos veces por año) y para mantener, no para entrar y salir. Si no hay mínimo y la comisión es porcentual, sirve con cualquier monto.
- **SGOV/BIL vs. SHY:** SHY tiene algo más de rendimiento (bono a 2 años 4,80% vs. letra 4,33%) pero su precio se mueve si cambian
  las tasas (duración ~2, **NO VERIFICADO**). Con la Fed posiblemente subiendo el 9/12, **SGOV/BIL** es lo más parecido a "liquidez
  que rinde" y **SHY** a "renta fija corta". Ambos sirven de refugio en una recesión global (2008, 2020).

**Esto es lo más importante del bloque para la prioridad del Presidente** (no caer 50%): sin un Tesoro de EE.UU. real, toda la
renta fija de la cartera es argentina y cae junto con las acciones (lo mostró el Estratega).

### 2.6 Veredicto del núcleo

| Componente | ¿Barato, justo o caro? | Confianza | Por qué |
|---|---|---|---|
| S&P 500 (SPY) | **Justo, tirando a caro** frente a los bonos | Media | Barato contra sus últimos 5–10 años (PER 17,7 vs. 19–20), caro contra 20 años (16,5) y contra el Tesoro (prima de 0,56 pp; CAPE ~40). Depende de ganancias de IA que pueden recortarse |
| Nasdaq-100 (QQQ) | **Caro / concentrado** | Baja | Sin PER verificado; concentración en IA es justo el riesgo que señala el Estratega. No como núcleo |
| Emergentes (IEMG > EEM) | **Barato** | Media | PER forward ~9,8 (sept-2026) vs. ~17,7 de EE.UU. Pero el dato tiene 2–3 meses y emergentes sufren con dólar fuerte y tasas altas (DXY en máximo de un año) |
| Pequeñas EE.UU. (IWM) | **Sin juicio** | Baja | Falta el PER; sensibles a tasas altas |
| Mundo (ACWI) | **Justo** | Baja | Es una mezcla; el TER de 0,32% es su punto débil frente a armarlo con SPY + IEMG + EFA |
| Tesoro EE.UU. corto (SGOV/SHY, vía cuenta EE.UU.) | **Justo / atractivo como seguro** | Media | 4,2%–4,8% sin riesgo de crédito; es la "alternativa simple" contra la que se compara todo |

**Estructura que propongo estudiar para el núcleo (para Riesgo y CEO):** SPY como base (hasta el 25% por ETF de la política),
**IEMG** (o EEM si IEMG no tiene liquidez) y **EFA o IEUR** para no depender solo de EE.UU.; **no QQQ** como núcleo;
ACWI solo si se prefiere simplicidad sobre costo. Pesos internos: los propone Riesgo.

---

## 3. Renta fija en USD (objetivo de la política: 25%)

### 3.1 Bonos soberanos

**HECHOS (TIR al ~30/10–04/11/2026, con riesgo país 787 pb, [Forbes AR](https://www.forbesargentina.com/money/con-riesgo-pais-cerca-1000-puntos-medio-tormenta-global-bonos-soberanos-rinden-mas-11-dolares-n101909), verif. parcial):**
GD30 10,94% · AL30 13,03% · GD35 12,39%. GD38, GD41, GD46: **NO VERIFICADO**.

**Datos que se contradicen:** un artículo de Cohen dice que la TIR del GD30 pasó de 13,1% a 19,5% en noviembre "en dólar cable"
([Cohen](https://perspectivas.cohen.com.ar/articulos/renta-fija-soberanos-menos-para-perder-y-mas-para-ganar), resumen del buscador).
Eso implicaría un riesgo país de ~1.500 pb, incompatible con los 896 pb del 19/11. **Lo descarto hasta verificarlo** (puede ser otro año
o un error del resumen).

**CÁLCULO: TIR estimada al 19/11 (SUPUESTO: toda la curva subió lo mismo que el riesgo país).**
Riesgo país: 787 → 896 = **+109 pb**. Entonces GD30 ≈ 10,94 + 1,09 ≈ **12,0%**; GD35 ≈ **13,5%**; AL30 ≈ **14,1%**.
Después vino el rebote de la última semana de noviembre (Banco Provincia), así que hoy estarían algo más abajo. **Todas NO VERIFICADAS.**

**Duración (CÁLCULO aproximado propio; las fuentes no traen una tabla fechada):**
- **GD30:** le quedan ~64 de capital cada 100 originales, y devuelve 8 cada semestre hasta julio de 2030 (Vigía). Los 8 pagos caen a
  0,1 / 0,6 / 1,1 / … / 3,6 años. Vida promedio = (0,1 + 0,6 + … + 3,6) / 8 = 14,8 / 8 = **1,85 años**. Descontando al 12%,
  duración modificada ≈ **1,6–1,7**.
- **GD35:** ~5,3 · **GD38:** ~4,5 (tabla sin fecha de un agregador, no sé si es la columna de duración: **NO VERIFICADO**).
  GD41 y GD46: ~5,5–6,5 (SUPUESTO por estructura).

**¿Qué pasa si sube el riesgo país? (CÁLCULO: caída ≈ duración × suba de tasa, sin convexidad)**

| Bono | Duración (aprox.) | +200 pb | +500 pb (vuelta a 1.400 pb) | Crisis tipo 2019 (Estratega) |
|---|---|---|---|---|
| GD30 | 1,7 | −3,4% | −8,5% | En un default la duración no importa: manda el valor de recupero. Estratega: −40% a −55% |
| GD38 | 4,5 | −9,0% | −22,5% | ídem |
| GD35 | 5,3 | −10,6% | −26,5% | ídem |

**Ley Nueva York (GD) vs. ley local (AL).** HECHO: AL30 13,03% vs. GD30 10,94% → el mercado pide **+2,09 pp** por la ley local.
Por qué: un bono de ley argentina lo puede modificar el propio Estado con más facilidad (en 2019 se reperfilaron por decreto títulos
de ley local; detalle **NO VERIFICADO** en esta sesión). **Para nosotros: preferir ley Nueva York (GD)**; los 2 pp extra del AL pagan
justo el riesgo que más nos daña (el de la crisis local).

**Calendario:** pagan 9 de enero y 9 de julio. El próximo pago (lunes 11/01/2027, porque el 9 cae sábado) es de ~US$ 4.300 millones
entre Bonares y Globales ([Banco Provincia vía elonce](https://www.elonce.com/uid-892950), verif. parcial). Si se compra antes del corte,
el precio baja en lo que se cobra (Vigía).

**CÁLCULO clave: ¿cuánta probabilidad de crisis está "cobrando" el GD30?**
Comparo un año con el bono del Tesoro de EE.UU. a 3 meses (4,33%), con un SUPUESTO de pérdida de **−50%** si hay crisis en ese año:
- Rendimiento esperado del GD30 = (1 − p) × 12% + p × (−50%).
- Lo igualo al Tesoro: (1 − p) × 12 − 50p = 4,33 → 12 − 62p = 4,33 → **p = 12,4% por año**.
- El Estratega pone **35% de escenario pesimista en 3 años** → por año: 1 − 0,65^(1/3) = 1 − 0,866 = **13,4%**.
- **Conclusión:** a ~12% de TIR, el GD30 está **pagando más o menos justo** el riesgo que estima el Estratega. No hay ganga.
  Y el riesgo es binario: o rinde ~12% o pierde ~50%.
- **Un punto a favor del GD30 sobre los largos:** el Estratega ubica una reestructuración en **2028–2029**. El GD30 devuelve 8 + 8 + 8
  = 24 de sus 64 de capital (**37,5%**) antes de enero de 2028. Los bonos largos (GD35, GD41) devuelven casi nada antes de esa ventana.

### 3.2 Obligaciones negociables (ONs) de buena calidad

| ON | Emisor / sector | Vencimiento | TIR | Fecha | Fuente |
|---|---|---|---|---|---|
| TTCDO | Tecpetrol (petróleo y gas) | nov-2030 | 7,70% | 26/10/2026 | [iProfesional (Allaria)](https://www.iprofesional.com/finanzas/464243-5-obligaciones-negociables-en-dolares-que-elige-el-broker-allaria.amp) |
| YMC1O | YPF (petróleo y gas) | jun-2029 | 7,09% | 17/09/2026 | ídem (vía buscador) |
| VSCYO | Vista Energy (ley argentina) | ene-2028 | 5,84% | 26/10/2026 | ídem |
| TTCEO | Tecpetrol | NO VERIFICADO | 5,76% | 26/10/2026 | ídem |

Todas son **anteriores a la peor parte de noviembre**: hoy deberían rendir algo más (**NO VERIFICADO**).

**CÁLCULO:** spread de TTCDO contra el Tesoro a 2 años: 7,70 − 4,80 = **+2,9 pp**. Contra el GD30 (~12%): la ON rinde **~4 pp menos**.
El mercado considera a estas empresas **mejores deudoras que el Estado**: exportan, cobran en dólares y tienen menos deuda relativa.

**Pero caen con Argentina:** en una crisis el Estado puede limitar el acceso al dólar para pagar deudas (en 2020 el BCRA obligó a
empresas a refinanciar parte de sus vencimientos; detalle **NO VERIFICADO** en esta sesión). Caen menos que el soberano, pero caen
(magnitud **NO VERIFICADA**, Estratega).

**Impuestos (Fiscal):** intereses y compraventa **exentos** en Ganancias si la ON cumple el art. 36; **gravadas en Bienes Personales**
(los soberanos están exentos). A igual tasa, el soberano rinde un poco más neto, pero el riesgo no es igual.

### 3.3 Bopreal (bonos del BCRA)
- **No encontré ninguna TIR, precio ni duración** de Bopreal de 2026. Estado: **NO VERIFICADO**.
- Lo que sí hay: vencen ~US$ 2.300 millones de Bopreal en 2027 (Estratega, [Cronista](https://www.cronista.com/finanzas-mercados/la-muralla-de-pagos-en-dolares-en-2027-todavia-condiciona-el-riesgo-pais)).
- Por memoria general (no verificado en esta sesión): la Serie 1 vence en 2027 y la Serie 4 en 2028; las Series 2 y 3 ya
  habrían vencido. **No usar sin verificar.**
- **Sin TIR no se puede juzgar.** Queda pendiente para el Investigador.

### 3.4 El problema de fondo del bloque
Soberanos, ONs y Bopreal son **todos riesgo Argentina**. En la crisis combinada del Estratega este bloque cae ~45% (supuesto
del Estratega) al mismo tiempo que las acciones. Para que la renta fija cumpla su función (amortiguar), una parte tiene que ser
**Tesoro de EE.UU.** (sección 2.5).

### 3.5 Veredicto de la renta fija

| Componente | ¿Barato, justo o caro? | Confianza | Por qué |
|---|---|---|---|
| Soberanos ley NY, cortos (GD30) | **Justo** | Baja–media | La TIR (~12% estimada) paga una probabilidad de crisis (~12%/año) parecida a la del Estratega (~13%/año). Devuelve 37,5% del capital antes de 2028 |
| Soberanos ley NY, largos (GD35, GD38, GD41) | **Justo, con más riesgo** | Baja | Más TIR, pero duración 4,5–6 y casi todo el capital se cobra después de las elecciones y de la ventana de riesgo 2028–2029 |
| Soberanos ley local (AL) | **Caro para nosotros** | Media | +2 pp de tasa por un riesgo (cambio de condiciones por ley local) que es el que más nos duele |
| ONs de energía de buena calidad | **Justo** | Baja–media | Spread de ~3 pp sobre el Tesoro por riesgo argentino de transferencia; datos de septiembre–octubre |
| Bopreal | **Sin juicio** | Baja | No hay TIR |
| IOL Dólar Ahorro Plus | **Ver sección 6**: es renta fija argentina de duración larga, no liquidez | — | — |

---

## 4. Acciones individuales (objetivo de la política: 15%)

**No se recomienda comprar todavía.** No hay ninguna tesis escrita (lo exige la sección 5 de la política) y el bloque, según el Estratega,
es el que más cae en el escenario pesimista. Lo que sigue es una **lista de estudio** para pasar de a una por `/nueva-idea`.
Ningún número de esta lista está verificado; la disponibilidad como CEDEAR en IOL hay que confirmarla en cada caso.

| # | Candidata | Por qué estudiarla (2 líneas) | En qué parte del ciclo está (lectura del Analista, a verificar) |
|---|---|---|---|
| 1 | **Berkshire Hathaway (BRK.B)** | Conglomerado de seguros, energía y ferrocarriles; históricamente con mucha caja y poca deuda. Cae menos que el índice en crisis (a verificar con datos). | Empresa madura; defensiva. Sirve justamente en el escenario pesimista del Estratega |
| 2 | **Visa (V)** | "Peaje" sobre los pagos con tarjeta: márgenes muy altos, poca necesidad de inversión. Con inflación alta en EE.UU. cobra sobre montos más grandes. | Crecimiento estable; ligado al consumo. Riesgo: recesión y regulación de comisiones |
| 3 | **Procter & Gamble (PG)** o **Johnson & Johnson (JNJ)** | Consumo básico / salud: productos que se compran igual en una recesión. Dividendos estables (ojo: gravados). | Defensivas; suelen ir peor en euforia y mejor en caídas. Hay que ver si los costos de petróleo les comen márgenes |
| 4 | **Exxon Mobil (XOM)** | Cobertura parcial contra el riesgo de Ormuz y petróleo alto, que es el escenario que hoy daña al resto de la cartera. | Ciclo del petróleo en zona alta (Brent ~US$ 92–107 en sep–nov). Riesgo: comprar en el pico si hay tregua |
| 5 | **Microsoft (MSFT)** | Calidad excepcional (nube, software de empresas), pero es parte del gasto en IA que el Estratega señala como riesgo. Estudiar si su valuación ya bajó. | Ciclo tardío de inversión en IA; candidata a "comprar si cae", no ahora |
| 6 | **Taiwan Semiconductor (TSM)** | Fabrica los chips de casi toda la industria de IA; posición dominante. | Ciclo alto de semiconductores + riesgo geopolítico (Taiwán). Alta volatilidad |
| 7 | **Vista Energy (VIST)** | Petrolera de Vaca Muerta, exportadora, factura en dólares; su ON rinde menos que el soberano, señal de buen crédito. | Crecimiento de producción, pero **suma al riesgo Argentina** y cae con el Merval en crisis locales |
| 8 | **Mercado Libre (MELI)** | Comercio electrónico y fintech líder en América Latina; crecimiento fuerte con márgenes en suba (a verificar). | Crecimiento; muy sensible a Brasil y Argentina (Brasil votó a Lula el 25/10 y cayó el mercado). Riesgo regional |

**Orden sugerido de estudio:** 1, 2, 3 (defensivas, coherentes con el escenario base de estanflación leve), luego 4 (cobertura de
petróleo), y 5–8 solo si el bloque queda con espacio.

---

## 5. Cripto (objetivo de la política: 5%)

### 5.1 Dónde estamos (HECHOS)
- **BTC:** US$ 63.771 (19/11/2026); mínimo de US$ 62.112 el 15/11. Máximo: ~US$ 126.000 (oct-2025; otra fuente 128.198).
  Caída: 63.771 / 126.000 − 1 = **−49,4%** ([panorama de mercado](2026-12-02-panorama-mercado.md)).
- **ETH:** US$ 1.789 (fecha exacta NO VERIFICADA); −63,8% desde US$ 4.946 (ago-2025); −40% en el año.
- Índice de miedo y codicia: **10** ("miedo extremo"); salidas de ETF de ~US$ 3.090 M en el 4º trimestre al 17/11.
- **No encontré el precio al 01/12/2026** (los resultados del buscador eran de diciembre de 2025).

### 5.2 ¿Cuánto más puede caer? (CÁLCULO con caídas históricas)

| Si se repite… | Piso desde el máximo | Precio de BTC | Caída adicional desde US$ 63.771 |
|---|---|---|---|
| 2022 (−77%, [Fortune](https://fortune.com/2022/11/11/crypto-bubble-bitcoin-fifth-biggest-all-time-bofa-ftx)) | 126.000 × 0,23 | **≈ US$ 29.000** | 29.000 / 63.771 − 1 = **−55%** |
| 2018 (~−84%, **NO VERIFICADO** en esta sesión) | 126.000 × 0,16 | ≈ US$ 20.200 | **−68%** |
| Ya tocó fondo (−50%) | — | ~US$ 63.000 | 0% |

**Volatilidad histórica anual:** la de BTC suele estar muy por encima de la del S&P 500 (cifra **NO VERIFICADA** en esta sesión;
falta que el Investigador la calcule con una serie de precios). ETH cae más que BTC en los mercados bajistas (hoy −64% vs. −49%).

**Lectura:** que haya caído 50% **no lo hace barato** por sí mismo: en 2022 quien compró a −50% vio después otro −55%.
Cripto no tiene ganancias ni flujos para valuar; solo se puede razonar con historia y tamaño de posición.

### 5.3 IOL Cripto (Ripio) vs. CEDEARs IBIT y ETHA

| Criterio | IOL Cripto (Ripio) | CEDEAR IBIT (BTC) / ETHA (ETH) |
|---|---|---|
| Custodia | **Ripio**, fuera de la cuenta comitente y de Caja de Valores. Registro de Ripio como PSAV ante la CNV: **NO VERIFICADO** | **Caja de Valores** (regulada), como cualquier CEDEAR; el ETF guarda las monedas en EE.UU. (custodio **NO VERIFICADO** en esta sesión) |
| Retiro a billetera propia | **NO VERIFICADO** (en 2024 "estaban trabajando" en eso) | No se puede: no es cripto propia |
| Costo de entrada | Spread/comisión **NO VERIFICADOS**; referencias de terceros 1%–2,5% | ≈ 0,70% de comisión IOL + spread + **brecha CCL/MEP (~5%, ver sección 1)** |
| Costo anual | 0 (si no hay cargos de custodia) | TER del ETF: **NO VERIFICADO** en esta sesión (para IBIT/ETHA el Investigador debe traer el dato de BlackRock) |
| Ganancias (impuesto al vender con ganancia) | **Gravada, probablemente 15%** (Fiscal) | **Exenta** hoy (compraventa de CEDEARs) |
| Bienes Personales | Gravada | Gravado |
| Cotización | En pesos; costo implícito vs. precio internacional × MEP: **no medido** | En pesos, siguiendo al CCL |
| Disponible hoy en IOL | Sí (lo verificó el Presidente el 02/12) | Probable (cotiza en 2026 según Investing.com); **NO VERIFICADO** que tenga liquidez |

**CÁLCULO: diferencia por impuestos en un caso favorable.** Se invierten US$ 1.000 y BTC se duplica en 5 años (SUPUESTO).
- IOL Cripto: ganancia US$ 1.000 × 15% = **US$ 150 de impuesto** → te quedan US$ 1.850.
- IBIT: ganancia exenta. Costos: 1,4% de comisiones + TER (SUPUESTO 0,25%/año × 5 = 1,25%) ≈ 2,65% ≈ US$ 40–50.
  Te quedan ≈ US$ 1.950.
- **Diferencia ≈ US$ 100 a favor de IBIT** por cada US$ 1.000, sin contar el spread de IOL Cripto (que agrandaría la diferencia).
- **Contra:** la brecha CCL/MEP de ~5% puede jugar a favor o en contra de IBIT (sección 1); y el impuesto puede cambiar
  (el proyecto de 15% a CEDEARs se retiró en noviembre de 2026, pero existió).

**Conclusión del Analista (coincide con el Operador):** **IBIT/ETHA por CEDEAR es la vía preferida** mientras no se verifique el registro
de Ripio, el retiro a billetera y el costo implícito de IOL Cripto. Además, IOL Cripto podría chocar con la política
("plataformas no reguladas") hasta que se confirme el registro.

### 5.4 Veredicto de cripto

| | ¿Barato, justo o caro? | Confianza | Por qué |
|---|---|---|---|
| BTC | **Más barato que hace un año, pero no "barato"** | Baja | −49% desde el máximo; en 2022 tocó −77%. Sin flujos para valuar. Tasas altas y salidas de ETF siguen en contra |
| ETH | **Igual, con más riesgo** | Baja | −64% y cae más que BTC en los mercados bajistas |

**Para Riesgo:** si se entra, **de a poco** (aportes mensuales), empezando bien por debajo del 5% objetivo, con preferencia por BTC
sobre ETH, y evitando la semana del vencimiento de opciones del 25/12 (Vigía).

---

## 6. Liquidez en USD (objetivo de la política: 10%)

### 6.1 Devaluación esperada (la vara para cualquier opción en pesos)

**HECHOS:** el REM (encuesta del BCRA a consultoras) espera un dólar mayorista promedio de $1.558,5 en noviembre de 2026 y
~$1.985 en octubre de 2027 ([Perfil](https://perfil.com/economia/rem-del-bcra-el-precio-que-le-ponen-a-la-inflacion-y-al-dolar-45-actores-del-mercado-a9fcc7k2dRuP), verif. parcial).

**CÁLCULO:**
- 11 meses: 1.985 / 1.558,5 = **1,274** → +27,4%.
- Por mes: 1,274^(1/11) = **1,0222** → **2,22% mensual**.
- Por año: 1,274^(12/11) = **1,302** → **30,2% anual**.

SUPUESTO: el MEP se mueve como el mayorista (la brecha MEP/mayorista se mantiene en ~3,5%). Si la brecha se abre, la devaluación
del MEP es mayor. **Dato de mercado mejor (precios del dólar futuro): NO VERIFICADO.**

### 6.2 Opciones en pesos contra la devaluación (lo exige la política)

| Opción | Tasa (HECHO) | Por mes (CÁLCULO: TNA / 12) | vs. devaluación 2,22%/mes | Resultado esperado en USD MEP |
|---|---|---|---|---|
| Plazo fijo 30 días, mejor tasa (BICA, CMF, Reba) | 24% TNA (19/11, [DolarHoy](https://dolarhoy.com/herramientas-de-inversion/plazo-fijo-la-brecha-entre-bancos-llega-a-8-puntos-y-las-fintech-ya-compiten-de-cerca-2026111910520)) | 2,00% | −0,22 pp | 1,0200 / 1,0222 − 1 = **−0,2% por mes** |
| Plazo fijo, Banco Nación | 19,25% TNA | 1,60% | −0,62 pp | **−0,6% por mes** |
| Caución en pesos a 1 día | ~18–20% TNA (oct–nov, Operador) menos hasta 1,8% anual de comisión → ~17–18% | ~1,45% | −0,77 pp | **−0,8% por mes** |

**Tasa de equilibrio:** para empatar con la devaluación esperada hace falta una TNA de 2,22% × 12 = **26,6%** a 30 días.
**Ningún plazo fijo la paga hoy.** Además, un salto puntual del dólar se come meses de interés: el MEP subió de $1.577 a
$1.629,84 entre el 16/11 y el 19/11 (**+3,35% en 3 días**), más que todo un mes de plazo fijo.
**Conclusión: según la regla de la política, hoy no corresponde usar pesos para acumular.**

### 6.3 Opciones en dólares

| Opción | Rendimiento (HECHO) | Costo | Impuestos (Fiscal, a validar) | Riesgo | ¿Cuenta como liquidez? |
|---|---|---|---|---|---|
| **Dólar MEP en la cuenta de IOL** | 0% | Comprar MEP: costo **NO VERIFICADO** | BP: gravado (estimación) | Custodia en Argentina | Sí |
| **Plazo fijo en USD, 30 días** | ~1,8% TNA (Bancor, 27/10/2026, [DolarHoy](https://dolarhoy.com/nota/plazo-fijo-en-dolares-cuanto-pagan-los-principales-bancos-del-pais-2026102311500)) | 0 | Exento en Ganancias (desde 2026) y en BP | Banco argentino (en 2001 hubo corralito) | Sí, con plazo |
| **Plazo fijo en USD, 180–364 días** | ~4% TNA (dato de **mayo 2026**, [iProfesional](https://www.iprofesional.com/finanzas/443309-depositos-en-dolares-son-record-que-tasa-ofrecen-bancos-por-un-plazo-fijo-verde)); actual **NO VERIFICADO** | 0 | Exento | Banco argentino; dinero inmovilizado | Solo si no se va a usar en ese plazo |
| **Caución colocadora en USD** | 0,5%–1,5% anual (dic-2025, [Ámbito](https://www.ambito.com/finanzas/caucion-dolares-conviene-invertir-hoy-el-plazo-fijo-la-bolsa-moneda-dura-n6222417)); actual **NO VERIFICADO** | Hasta 0,4% anual | BP gravado; Ganancias **probablemente gravada** | Garantía en el mercado (bajo) | Sí |
| **Tesoro EE.UU. vía cuenta EE.UU. de IOL (SGOV/BIL)** | ~4,24% neto (letra 4,33% − TER 0,09%) | Mínimo por operación posible de ~US$ 30 | NO VERIFICADO (distribución de ETF del exterior) | **El único fuera de Argentina** | Sí, si se junta monto (sección 2.5) |
| **IOL Dólar Ahorro Plus (IOLDOLD)** | Esperado 5,1% en USD (jul-2026) | Honorarios dentro de la cuotaparte (NO VERIFICADO) | Ganancias exento; BP según composición | **Duración 5,1 años** (IOL, jul-2026, vía buscador); tiene soberanos y ONs argentinas | **NO** |

**Hallazgo importante sobre IOL Dólar Ahorro Plus:** según el propio comentario de IOL de julio de 2026, el fondo tenía
**duración de 5,1 años** ([IOL, vía buscador](https://www.invertironline.com/productos/iol-dolar-ahorro-plus)). Con esa duración, cada
punto que suben las tasas argentinas le resta ~5%. Entre julio y noviembre el riesgo país pasó de ~400 a ~900 pb: es muy
probable que el fondo **haya perdido valor** (cuánto: **NO VERIFICADO**). **Recomendación: clasificarlo en "Renta fija USD –
riesgo Argentina", nunca en Liquidez.** (Resuelve la duda que dejó el Operador.)

### 6.4 Veredicto de la liquidez

| | Veredicto | Confianza | Por qué |
|---|---|---|---|
| Pesos (plazo fijo, caución) | **Caro** (pierde en USD esperado) | Media | Tasas 18%–24% TNA vs. 26,6% de equilibrio; y el dólar está volátil |
| USD en Argentina (MEP, plazo fijo USD) | **Justo** | Media | Rinde poco (0%–1,8% a 30 días) pero es líquido; el plazo fijo USD tiene ventaja fiscal |
| Tesoro EE.UU. corto (vía cuenta EE.UU.) | **Atractivo** | Media | 4,2% neto y sin riesgo argentino; frenado por el posible mínimo de comisión |

**Esquema práctico propuesto:** aportes del mes → **MEP** en IOL. Lo que se va a usar en semanas queda en MEP o caución USD.
Lo que se acumula para más de un mes → plazo fijo USD a 30 días. Cuando se junten ≥ US$ 5.000 que no se usen por un año →
evaluar Tesoro de EE.UU. vía cuenta EE.UU. (si se confirman costos).

---

## 7. Resumen de veredictos

| Bloque | ¿Barato, justo o caro? | Confianza | Motivo en una línea |
|---|---|---|---|
| Núcleo: S&P 500 | Justo, tirando a caro | Media | PER 17,7 razonable vs. 10 años, pero solo 0,56 pp sobre el Tesoro y CAPE ~40 |
| Núcleo: Nasdaq-100 | Caro / concentrado | Baja | Apuesta a la IA, sin PER verificado |
| Núcleo: Emergentes | Barato | Media | PER ~9,8; dato de sept-2026; sufre con dólar fuerte |
| Núcleo: Tesoro EE.UU. corto | Justo / atractivo como seguro | Media | 4,2%–4,8% sin riesgo de crédito; probable que no haya CEDEAR |
| Renta fija: soberanos GD cortos | Justo | Baja–media | Paga ~12%/año de probabilidad de crisis, igual a la del Estratega |
| Renta fija: soberanos ley local | Caro para nosotros | Media | +2 pp por el riesgo que más daña |
| Renta fija: ONs de energía | Justo | Baja–media | ~3 pp sobre el Tesoro; datos de oct-2026 |
| Renta fija: Bopreal | Sin juicio | Baja | Sin TIR |
| Acciones individuales | No se compra todavía | — | Sin tesis; lista de 8 para estudiar |
| Cripto | No barato aunque cayó 50% | Baja | En 2022 hubo otro −55% después de −50% |
| Liquidez en pesos | Caro | Media | Pierde ~0,2%–0,8% por mes contra la devaluación esperada |
| Liquidez en USD | Justo | Media | Rinde poco; el Tesoro de EE.UU. es la mejor opción si el costo lo permite |

---

## 8. Propuesta para Riesgo: qué cambiaría de la asignación objetivo

**Esto es una propuesta, no una decisión.** Riesgo tiene la palabra (y el veto); el Presidente decide.

### 8.1 El problema (del Estratega)
Con la asignación objetivo (45 / 15 / 25 / 5 / 10), la cartera podría caer **~44%** en una crisis tipo 2008 y **~49%** en una crisis global
más una argentina. El índice de referencia 60/40 cayó 23,7% en 2008. La causa: 65% en acciones + 5% en cripto, y una renta fija
**argentina** que cae junto con las acciones.

### 8.2 Propuesta: asignación de transición hasta después de las elecciones de octubre de 2027

| Bloque | Objetivo actual | **Propuesta** | Por qué |
|---|---|---|---|
| Núcleo global | 45% | **45%** (sin QQQ como núcleo; con emergentes y desarrollados fuera de EE.UU.) | Es la defensa contra la crisis local; no hace falta bajarlo, sí diversificarlo |
| Acciones individuales | 15% | **5%** (máximo, y solo con tesis aprobadas) | No hay tesis todavía; es el bloque que más cae |
| Renta fija USD | 25% | **30%**, partida en: **15% Tesoro EE.UU. corto** + **15% Argentina** (GD cortos ley NY + ONs de energía) | La mitad deja de caer con la crisis local |
| Cripto | 5% | **3%** (entrada gradual, BTC antes que ETH, vía IBIT/ETHA) | Cayó 50% pero puede caer otro 55% |
| Liquidez USD | 10% | **17%** | Colchón para comprar en caídas; IOLDOLD **no** cuenta aquí |
| **Riesgo Argentina total** | hasta 35% | **≤ 20%** (renta fija argentina 15% + parte argentina de acciones) | Coincide con el tope interno de 15%–20% del Estratega |

### 8.3 CÁLCULO del estrés con la propuesta (mismas caídas que usó el Estratega)

**Crisis combinada (global + Argentina):**

| Bloque | Peso | Caída (supuesto del Estratega salvo donde se indica) | Aporte |
|---|---|---|---|
| Núcleo | 45% | −55% | −24,75 |
| Acciones individuales | 5% | −60% | −3,00 |
| Renta fija argentina | 15% | −45% | −6,75 |
| Tesoro EE.UU. corto | 15% | **+2%** (SUPUESTO mío: en 2008 y 2020 los bonos cortos del Tesoro subieron algo) | +0,30 |
| Cripto | 3% | −77% | −2,31 |
| Liquidez USD | 17% | 0% | 0 |
| **Total** | 100% | | **≈ −36,5%** (vs. −49% del objetivo actual) |

**Crisis tipo 2008 (solo global):** 45 × −55% + 5 × −55% + 15 × −30% + 15 × +2% + 3 × −77% + 0 =
−24,75 − 2,75 − 4,50 + 0,30 − 2,31 = **≈ −34%** (vs. −44%).

**Variante más prudente** (núcleo 40%, Tesoro EE.UU. 20%, el resto igual): crisis combinada ≈ 40 × −55% − 3,00 − 6,75 + 20 × 2% − 2,31
= −22,0 − 3,0 − 6,75 + 0,4 − 2,31 = **≈ −33,7%**.

### 8.4 Lo que la propuesta NO resuelve (honestidad)
1. **Sigue lejos del límite duro de −25%.** La propuesta aleja la cartera del −50%, pero en una crisis grande igual dependemos de las
   reglas de caída de la política (alerta −10%, defensivo −20%, límite −25%). Llegar a ~−25% de estrés exigiría bajar el núcleo a
   ~30%, lo que probablemente haga perder contra el índice de referencia en el escenario base.
2. **Depende de que exista una vía práctica al Tesoro de EE.UU.** Si no hay CEDEAR y la cuenta EE.UU. de IOL tiene mínimo de US$ 30,
   el 15% de Tesoro solo se arma con compras grandes y espaciadas. Mientras tanto, ese 15% esperaría en liquidez USD.
3. **La liquidez en Argentina no es 0% de riesgo en una crisis local** (restricciones, corralito). El supuesto de 0% es optimista.
4. **Cambiar la asignación objetivo requiere reunión de directorio** y queda en la bitácora (política, encabezado). Una alternativa más
   simple: **no cambiar los rangos de la política** (todo lo propuesto entra dentro de los mínimos y máximos actuales) y fijar
   estos números como "objetivo de transición" con fecha de revisión (noviembre de 2027).

---

## 9. Pendientes para el Investigador (por prioridad)

1. ¿Existe CEDEAR de SHY, BIL, SGOV o IEF? Si no: tarifario y circuito de la **Cuenta Estados Unidos** de IOL (mínimo por operación, cómo se pasan los USD MEP).
2. TIR, precio y duración al día de GD30, GD35, GD38, GD41, AL30 y de las ONs de la tabla 3.2. TIR de Bopreal (series vigentes).
3. Liquidez (volumen y puntas) en BYMA de SPY, IEMG, EEM, EFA, ACWI, IBIT y ETHA; ratios vigentes.
4. Historia de la brecha CCL/MEP 2019–2026 (sección 1).
5. TER de QQQ, IBIT y ETHA; rendimiento por dividendo de SPY, IEMG, EFA.
6. Rendimiento y caída de noviembre de IOL Dólar Ahorro Plus (ficha técnica o CAFCI).
7. Precios de cierre de noviembre: BTC, ETH, S&P 500, MEP, CCL, riesgo país. Volatilidad anual histórica de BTC y ETH.
8. Dólar futuro (A3 Mercados) para reemplazar la devaluación del REM por la del mercado.

---

## Fuentes nuevas de este informe (consultadas el 2026-12-02 vía buscador; ninguna página se pudo abrir)
- Rankia, mejores CEDEAR de ETFs y ratios: https://www.rankia.com.ar/blog/cedear/6604359-mejores-cedear-etfs-para-invertir-argentina
- Rankia, autorización de USO, EFA, IEMG, ACWI, GDX: https://www.rankia.com.ar/titulares/actualidad/etfs
- BYMA, 13 nuevos CEDEARs de ETF (14/01/2025): https://www.byma.com.ar/newsroom/se-incorporan-13-nuevos-cedears-de-etf-al-mercado-argentino
- Bloomberg Línea, 13 nuevos CEDEAR de ETF: https://www.bloomberglinea.com/latinoamerica/argentina/estos-son-los-13-nuevos-cedear-de-etf-que-empezaron-a-cotizar-en-argentina/
- TER: https://thetorchfi.pages.dev/tools/etf/ · https://www.ishares.com/us/products/239600/ishares-msci-acwi-etf?qt=ACWI · https://seekingalpha.com/symbol/ACWI/expenses · https://www.etfdb.com/etf/eem
- Dividend Vision, SGOV/BIL/SHY: https://www.dividendvision.com/compare/bil-vs-sgov-vs-shy-vs-usfr
- Allinvestview, curva del Tesoro 17/11/2026: https://www.allinvestview.com/yield-curve/
- IOL, cuenta de inversión EE.UU.: https://www.invertironline.com/servicios/cuenta-de-inversion-estados-unidos · ETFs EE.UU.: https://www.invertironline.com/productos/etfs-estados-unidos
- IOL Dólar Ahorro Plus: https://www.invertironline.com/productos/iol-dolar-ahorro-plus
- Siblis Research, valuación emergentes: https://siblisresearch.com/data/emerging-markets-valuations/
- AXA IM, perspectivas: https://www.axa-im.com/investment-institute/market-views/annual-outlook/market-outlook-global-equities-great-divide
- Banco Provincia, informe financiero (30/11/2026 según el buscador): https://www.bancoprovincia.com.ar/CDN/Get/informe_financiero
- Elonce (informe Banco Provincia, pago de enero): https://www.elonce.com/uid-892950
- Cohen Perspectivas: https://perspectivas.cohen.com.ar/articulos/renta-fija-soberanos-menos-para-perder-y-mas-para-ganar
- iProfesional, ONs que elige Allaria: https://www.iprofesional.com/finanzas/464243-5-obligaciones-negociables-en-dolares-que-elige-el-broker-allaria.amp
- DolarHoy, plazo fijo en dólares (oct-2026): https://dolarhoy.com/nota/plazo-fijo-en-dolares-cuanto-pagan-los-principales-bancos-del-pais-2026102311500
- iProfesional, plazo fijo en dólares (mayo 2026): https://www.iprofesional.com/finanzas/443309-depositos-en-dolares-son-record-que-tasa-ofrecen-bancos-por-un-plazo-fijo-verde
- Ámbito, caución en dólares (dic-2025): https://www.ambito.com/finanzas/caucion-dolares-conviene-invertir-hoy-el-plazo-fijo-la-bolsa-moneda-dura-n6222417
- Fuentes de los informes de hoy (Investigador, Estratega, Operador, Fiscal, Vigía): ver cada archivo.

**Dominios a habilitar para verificar:** byma.com.ar, invertironline.com, rava.com, home.treasury.gov, ishares.com, infobae.com, cronista.com.
