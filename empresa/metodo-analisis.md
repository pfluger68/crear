# Método de análisis de la empresa

Las cinco lentes con las que la empresa analiza cualquier **acción** (con `/nueva-idea`). Se inspiran en marcos
de análisis profesional que trajo el Presidente, adaptados a nuestras reglas: todo dato con fuente y fecha,
todo medido en USD MEP y siempre comparado contra la alternativa simple (el ETF).

Para **ETFs, bonos y cripto** se usan solo las lentes que aplican (4 y 5 siempre, y la 3 adaptada).

---

## Lente 1 · Calidad del negocio — Analista
*¿Es un buen negocio, dirigido por buena gente, que va a seguir siéndolo en 10 años?*

- **Modelo de negocio:** cómo gana plata, explicado en 3 líneas que el Presidente entienda.
- **Foso competitivo:** qué impide que un competidor le saque clientes (marca, red, costos, patentes, regulación, costo de cambio).
  ¿Se está ensanchando o achicando? Evidencia: márgenes y retorno sobre el capital a lo largo de 5–10 años.
- **Ganancias predecibles:** estabilidad de ventas, márgenes y flujo de caja libre en ciclos buenos y malos (incluido 2020).
- **Asignación de capital:** qué hace la gerencia con la plata que sobra (recompras, dividendos, adquisiciones, deuda)
  y si eso creó o destruyó valor por acción.
- **Gerencia:** trayectoria, si cumple lo que promete, cuántas acciones propias tiene, remuneración razonable o no.
- **Solidez financiera:** deuda neta / EBITDA, vencimientos, cobertura de intereses.

## Lente 2 · Valuación con supuestos — Analista
*¿El precio de hoy es razonable? Siempre un rango, nunca un único "precio objetivo".*

- Valuación frente a su propia historia y frente a 2–4 comparables (PER, EV/EBITDA, rendimiento del flujo de caja libre).
- **Valuación inversa:** qué crecimiento de ganancias durante 10 años hace falta para justificar el precio actual.
  ¿Es razonable comparado con su historia?
- Tres valores (pesimista, base y optimista), cada uno con sus supuestos escritos (crecimiento, márgenes, múltiplo final).
- **Rango de compra:** el precio debajo del cual el escenario base deja margen de seguridad. Ese número alimenta el precio máximo de la orden.
- Para CEDEARs: el precio en USD del subyacente, la relación de conversión y la brecha cable/MEP del día.

## Lente 3 · Escáner de riesgos — Auditor (primero) y Vigía (después)
*Primero lo que puede salir mal.*

- Lista de riesgos: financieros, operativos, competitivos, regulatorios, sectoriales, macro y, en Argentina, cambiarios y de custodia.
- **Matriz probabilidad × impacto:** cada riesgo con probabilidad (baja / media / alta) e impacto en el precio (bajo / medio / alto).
  Se ordenan de mayor a menor.
- **Cómo se vigila cada uno:** qué dato, en qué fuente y cada cuánto. Esa lista pasa al Vigía y queda en el memo.

## Lente 4 · Escenarios — Estratega
*El mejor caso sólido, el peor caso razonable y qué cambiaría la conclusión.*

- Escenario alcista y bajista a 3–5 años, con probabilidad y resultado en USD.
- **Los 3 supuestos clave** que, si cambian, dan vuelta la conclusión. Se cargan en `empresa/predicciones.md` con fecha.

## Lente 5 · Encaje en la cartera — Riesgo
*¿Tiene sentido para nuestros objetivos?*

- **Qué papel cumple:** crecimiento, defensa, renta o diversificación. ¿Hace algo que el núcleo de ETFs no hace ya?
- **Comparación obligatoria** contra comprar más del ETF del núcleo: ¿por qué esto y no el índice?
- Qué riesgo nuevo agrega a la cartera (concentración, sector, país, correlación con lo que ya tenemos).
- Tamaño según la política y la prueba de estrés con la posición incluida.

---

## Resultado: la ficha que va en el memo

| Lente | Veredicto | Confianza |
|---|---|---|
| Calidad del negocio | Excelente / buena / dudosa | baja / media / alta |
| Valuación | Barata / razonable / cara + rango de compra | |
| Riesgos | Los 3 principales y cómo se vigilan | |
| Escenarios | Probabilidades y supuestos clave | |
| Encaje | Papel en la cartera y por qué no el ETF | |

**Regla:** una acción solo se propone si pasa las lentes 1 y 5. Si el negocio es dudoso o no supera al ETF,
la respuesta es "no" o "a la lista de espera", aunque esté barata.
