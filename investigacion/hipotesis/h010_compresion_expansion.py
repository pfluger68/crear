"""H010: compresión antes de la expansión.

Diseño (fijado antes de mirar la validación; PAXG 1 h desde 2021):
- Caja: máximo y mínimo de las últimas 6 velas de 1 h. Ancho relativo = (máx - mín) / cierre.
- Compresión: el ancho está en el percentil 10 o menos de sus 60 días anteriores (1440 h, solo pasado).
  Se excluyen sábado y domingo (el oro físico cierra y la compresión es mecánica).
- Señal A (principal, la idea original): al detectar la compresión, operar en la dirección de la
  tendencia de 4 h (cierre frente a la EMA de 80 h ≈ EMA20 de 4 h). Horizonte 12 h.
- Señal B: esperar la primera vela que cierra fuera de la caja en las 12 h siguientes y seguirla.
  Horizonte 6 h.
- Ambas se prueban también invertidas. Una señal por compresión (la primera de cada racha).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
import motor
from motor import cargar, evaluar, registrar, resumen

h1 = cargar('1h')
N, W = 6, 1440
caja_h = h1.h.rolling(N).max(); caja_l = h1.l.rolling(N).min()
ancho = (caja_h - caja_l) / h1.c
p10 = ancho.shift(1).rolling(W, min_periods=W // 2).quantile(0.10)
laboral = h1.index.dayofweek < 5
comp = (ancho <= p10) & laboral
inicio = comp & ~comp.shift(1, fill_value=False)       # primera vela de cada racha de compresión

ema80 = h1.c.ewm(span=80, adjust=False).mean()
sA = pd.Series(0, index=h1.index)
sA[inicio] = np.sign(h1.c - ema80)[inicio]
sA = sA.fillna(0).astype(int)

# Señal B: ruptura de la caja congelada en el inicio de la compresión
sB = pd.Series(0, index=h1.index)
c, idx_ini = h1.c.values, np.flatnonzero(inicio.values)
ch, cl = caja_h.values, caja_l.values
for i in idx_ini:
    for j in range(i + 1, min(i + 13, len(c))):
        if c[j] > ch[i]:
            sB.iloc[j] = 1; break
        if c[j] < cl[i]:
            sB.iloc[j] = -1; break

print('compresiones:', int(inicio.sum()))
res = {}
for nom, s, hz in (('A_tendencia4h_12h', sA, 12), ('B_ruptura_caja_6h', sB, 6)):
    for sgn, lado in ((1, ''), (-1, '_invertida')):
        r = evaluar(sgn * s, h1, horizonte=hz)
        res[nom + lado] = r
        print((nom + lado).ljust(32), resumen(r))

principal = res['A_tendencia4h_12h']
estado = motor.veredicto(principal)
print('Veredicto principal:', estado, '| B:', motor.veredicto(res['B_ruptura_caja_6h']))
registrar('H010', 'Compresión antes de la expansión',
          'Tras 6 h con un rango en el percentil 10 de sus 60 días, ¿la siguiente expansión sigue la tendencia de 4 h (A) o la dirección de la ruptura de la caja (B)?',
          {'principal': principal, 'variantes': {k: {'muestra': v['muestra'], 'validacion': v['validacion']} for k, v in res.items()}},
          codigo='hipotesis/h010_compresion_expansion.py', estado=estado)
