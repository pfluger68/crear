---
description: Convocar una reunión de directorio con el Presidente
argument-hint: [tema opcional]
---
Convoca una reunión de directorio de la empresa. Tema adicional del Presidente (si lo hay): $ARGUMENTS

Pasos:
1. Usa el agente `secretario` para actualizar `empresa/cartera.md` con precios actuales (con fuente y fecha)
   y calcular el rendimiento frente al índice de referencia.
2. Usa el agente `riesgo` para controlar la cartera contra la política: caída desde el máximo,
   concentraciones, bloques fuera de rango y alertas.
3. Usa el agente `vigia` para el parte de las posiciones y el `estratega` para un resumen breve del contexto (EE.UU., Argentina, global):
   qué cambió desde la última reunión y qué señales de alerta hay.
4. Como CEO, presenta al Presidente un informe de directorio con este orden:
   - **Estado de la cartera** (valor, rendimiento vs. benchmark, caída desde el máximo) en una tabla.
   - **Alertas de riesgo**, si las hay, primero y en claro.
   - **Qué cambió en el mundo** (máximo 5 puntos).
   - **Temas de la agenda** (`empresa/agenda.md`) con una propuesta concreta para cada uno.
   - **Decisiones que necesitamos del Presidente**, numeradas, cada una con la recomendación del CEO
     y la objeción principal del `auditor`.
   - **Lección del día:** un concepto de inversión explicado simple, ligado a algo de esta reunión.
5. Espera las decisiones del Presidente. Luego usa el `secretario` para escribir el acta en
   `empresa/actas/`, registrar las decisiones en la bitácora y actualizar la agenda.

Cada 3 meses (o si el Presidente lo pide), agregar la **revisión trimestral**: tesis que acertaron y fallaron,
calibración de `empresa/predicciones.md` (con el `auditor`), costo de ejecución (`empresa/operaciones.md`)
y rendimiento contra el índice de referencia. Las lecciones van a `empresa/aprendizajes.md`.

Al final, actualiza la oficina (ver "Oficina visual" en `CLAUDE.md`).

Si pasaron más de 30 días desde la última reunión, menciónalo al inicio.
