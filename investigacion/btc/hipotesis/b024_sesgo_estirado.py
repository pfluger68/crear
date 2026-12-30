"""BTC · B024: ¿el sesgo diario por medias funciona peor cuando el precio está muy estirado lejos de la EMA 20?
Pregunta (09-12): las ventas A del plan, a favor del sesgo bajista de medias, salieron por stop tres veces
en el rebote tras la caída de ≈ 30 % (precio ≈ 4 ATR diarios bajo la EMA 20). ¿Seguir el sesgo de medias
rinde peor (o al revés) cuando el precio está lejos de la EMA 20? Idea nueva: filtro de régimen del sesgo.

Diseño fijado antes de mirar resultados (velas de 1 h UTC de Binance; diarias = cierre de 23 UTC):
- Sesgo como en plan_diario.py, con el cierre de AYER: bajista si c < EMA20 < EMA50; alcista si c > EMA20 > EMA50.
  Días neutrales: sin operación.
- Estiramiento: |c - EMA20| / ATR14 diario (todo hasta ayer). 'estirado' si >= 2; 'normal' si < 2.
- Operación: a favor del sesgo, entrada en la apertura de la vela de 00 UTC (o de 13 UTC), salida al cierre de 23 UTC.
- Variantes contadas (6): {todos, estirado, normal} x {00→24, 13→24}. Además se mide la invertida de cada una.
  Se elige SOLO con la muestra (2019 -> 06-2024) por t neta con Exness; la validación se mira una vez.
- Azar sin mirar el futuro: mismas direcciones de la señal, pero el retorno de la misma franja de OTROS días
  al azar del mismo tramo (500 repeticiones).
Costos: 10 pb (motor) y costo_broker de Exness (≈ 2 pb). Cruza el corte de 21-22 UTC: 1 swap de Exness.
Uso: python3 b024_sesgo_estirado.py [--validacion]
"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import motor
from motor import usar, cargar
A = usar('btc')
C10, CEX = A['costo_pb'], A['costo_broker']
VALID = '--validacion' in sys.argv
h = cargar('1h')
corte = pd.Timestamp(motor.CORTE, tz='UTC')

d = h.resample('1D').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
e20 = d.c.ewm(span=20, adjust=False).mean()
e50 = d.c.ewm(span=50, adjust=False).mean()
tr = pd.concat([d.h - d.l, (d.h - d.c.shift()).abs(), (d.l - d.c.shift()).abs()], axis=1).max(axis=1)
atr = tr.rolling(14).mean()
sesgo = np.where((d.c < e20) & (e20 < e50), -1, np.where((d.c > e20) & (e20 > e50), 1, 0))
info = pd.DataFrame({'sesgo': sesgo, 'dist': (d.c - e20) / atr}, index=d.index).shift(1)  # conocido a las 00 UTC

filas = []
for dia, g in h.groupby(h.index.normalize()):
    if len(g) < 24 or dia not in info.index or pd.isna(info.loc[dia, 'dist']) or dia < pd.Timestamp('2019-03-01', tz='UTC'):
        continue
    hh = g.index.hour
    a0, a13, c23 = g.o[hh == 0].iloc[0], g.o[hh == 13].iloc[0], g.c[hh == 23].iloc[0]
    filas.append(dict(fecha=dia, r00=math.log(c23 / a0), r13=math.log(c23 / a13), sesgo=info.loc[dia, 'sesgo'],
                      dist=abs(info.loc[dia, 'dist']), tramo='muestra' if dia < corte else 'validacion'))
S = pd.DataFrame(filas).set_index('fecha')
S = S[S.sesgo != 0]
filtro = {'todos': S.dist >= 0, 'estirado': S.dist >= 2, 'normal': S.dist < 2}
VARS = [(f, fr) for f in filtro for fr in ('r00', 'r13')]


def st(x, costo, lado=1):
    x = lado * np.asarray(x) - costo / 1e4
    m, s = x.mean(), x.std(ddof=1); t = m / (s / math.sqrt(len(x)))
    return {'n': len(x), 'media_pb': round(m * 1e4, 1), 't': round(t, 2),
            'p': round(math.erfc(abs(t) / math.sqrt(2)), 4), 'aciertos_pct': round(float((x > 0).mean()) * 100, 1)}


rng = np.random.default_rng(24)
def azar(b, sel, fr, rep=500):
    dirs = b.sesgo[sel].values
    otros = b[fr].values
    m = [(dirs * rng.choice(otros, len(dirs))).mean() * 1e4 for _ in range(rep)]
    return {'media_pb': round(float(np.mean(m)), 1), 'p95_pb': round(float(np.percentile(m, 95)), 1)}


res = {'variantes': len(VARS), 'dias_con_sesgo': S.groupby('tramo').size().to_dict()}
tramos = ['muestra', 'validacion'] if VALID else ['muestra']
for t_ in tramos:
    b = S[S.tramo == t_]
    res[t_] = {}
    for f, fr in VARS:
        sel = filtro[f].loc[b.index]
        x = (b.sesgo * b[fr])[sel]
        res[t_][f + '_' + fr] = {'bruto': st(x, 0), 'neto10': st(x, C10), 'exness': st(x, CEX),
                                 'invertida_exness': st(x, CEX, -1),
                                 'bajista_bruto': st(x[b.sesgo[sel] < 0], 0), 'alcista_bruto': st(x[b.sesgo[sel] > 0], 0)}
el = max(VARS, key=lambda v: res['muestra'][v[0] + '_' + v[1]]['exness']['t'])
res['elegida_con_muestra'] = el[0] + '_' + el[1]
for t_ in tramos:
    b = S[S.tramo == t_]
    sel = filtro[el[0]].loc[b.index]
    res[t_]['azar_elegida'] = azar(b, sel, el[1])
    x = (b.sesgo * b[el[1]])[sel]
    res[t_]['por_anio_bruto_elegida'] = {int(y): round(float(g.mean() * 1e4), 1) for y, g in x.groupby(x.index.year)}
print(json.dumps(res, ensure_ascii=False, indent=1))
if VALID:
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b024_resultado.json'), 'w'),
              ensure_ascii=False, indent=1)
