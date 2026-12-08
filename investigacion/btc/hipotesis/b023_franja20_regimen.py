"""BTC · B023: la franja 20-23 UTC (B009) con un filtro de régimen o de impulso del día.
Pregunta: B009 (largo de 20 a 23 UTC) da ≈ +10 / +5 pb brutos, sin cubrir 10 pb. Con el costo de Exness
(≈ 2 pb) queda cerca. ¿Un filtro conocido a las 20 UTC elige los días en que la franja rinde más?
Idea nueva: une B009 con el "impulso intradía" (el retorno del día hasta la franja predice la franja) y con
la tendencia diaria. Sale el mismo día (23 UTC): no paga swap.

Diseño fijado antes de mirar resultados (velas de 1 h UTC de Binance):
- Operación base: largo en la apertura de la vela de 20 UTC, salida al cierre de la vela de 22 UTC (3 h).
- Variantes (contadas, 4), todas conocidas a las 20 UTC:
  'impulso': retorno 00→20 UTC del día > 0.
  'reversion': retorno 00→20 UTC del día < 0.
  'tendencia': cierre de 20 UTC > EMA de 20 días (cierres diarios hasta ayer).
  'vol_baja': rango 00→20 UTC del día < su mediana de los 60 días previos (días tranquilos).
  En cada variante: largo cuando se cumple el filtro; además se mide la invertida (corto los mismos días).
  La variante se elige SOLO con la muestra (2019 -> 06-2024); la validación se mira una vez.
- Azar sin mirar el futuro: el mismo número de días, elegidos al azar entre OTROS días del mismo tramo
  (sin filtro), largo 20-23 UTC. Si el filtro no supera a ese azar, no aporta nada sobre B009 solo.
  También se informa el azar de bloques de 3 h a cualquier hora de otros días.
Costos: 10 pb (motor) y costo_broker de Exness (≈ 2 pb).
Uso: python3 b023_franja20_regimen.py [--validacion]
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
VARS = ['impulso', 'reversion', 'tendencia', 'vol_baja']

filas = []
cierres = h.c.resample('1D').last()
ema20 = cierres.ewm(span=20, adjust=False).mean().shift(1)  # hasta ayer
for d, g in h.groupby(h.index.normalize()):
    if len(g) < 24:
        continue
    hh = g.index.hour
    a0, a20 = g.o[hh == 0].iloc[0], g.o[hh == 20].iloc[0]
    c22 = g.c[hh == 22].iloc[0]
    pre = g[hh < 20]
    filas.append(dict(fecha=d, r=math.log(c22 / a20), ret_dia=math.log(a20 / a0),
                      rango=(pre.h.max() - pre.l.min()) / a0, sobre_ema=a20 > ema20.get(d, np.nan),
                      tramo='muestra' if d < corte else 'validacion'))
S = pd.DataFrame(filas).set_index('fecha')
S['rango_med'] = S.rango.rolling(60).median().shift(1)
S = S.iloc[60:]
filtro = {'impulso': S.ret_dia > 0, 'reversion': S.ret_dia < 0, 'tendencia': S.sobre_ema == True,
          'vol_baja': S.rango < S.rango_med}

# bloques de 3 h a cualquier hora (para el segundo azar)
lr = np.log(h.c / h.o)
b3 = lr.rolling(3).sum().shift(-2)


def st(x, costo, lado=1):
    x = lado * np.asarray(x) - costo / 1e4
    m, s = x.mean(), x.std(ddof=1); t = m / (s / math.sqrt(len(x)))
    return {'n': len(x), 'media_pb': round(m * 1e4, 1), 't': round(t, 2),
            'p': round(math.erfc(abs(t) / math.sqrt(2)), 4), 'aciertos_pct': round(float((x > 0).mean()) * 100, 1)}


rng = np.random.default_rng(23)
def azar(tr, sel, rep=500):
    base = S[S.tramo == tr]
    otros = base.r.values  # días al azar del mismo tramo (sin filtro; excluir los elegidos sesgaría el azar)
    n = int(sel.loc[base.index].sum())
    m = [rng.choice(otros, n).mean() * 1e4 for _ in range(rep)]
    idx = b3.index[(b3.index < corte) == (tr == 'muestra')]
    vals = b3.loc[idx].dropna().values
    m2 = [vals[rng.integers(len(vals), size=n)].mean() * 1e4 for _ in range(rep)]
    return {'otros_dias_20utc_media_pb': round(float(np.mean(m)), 1), 'p95_pb': round(float(np.percentile(m, 95)), 1),
            'cualquier_hora_media_pb': round(float(np.nanmean(m2)), 1), 'cualquier_hora_p95_pb': round(float(np.nanpercentile(m2, 95)), 1)}


res = {'variantes': len(VARS) * 2, 'dias_por_tramo': S.groupby('tramo').size().to_dict()}
tramos = ['muestra', 'validacion'] if VALID else ['muestra']
for tr in tramos:
    b = S[S.tramo == tr]
    res[tr] = {'sin_filtro_B009': st(b.r, 0)}
    for v in VARS:
        x = b.r[filtro[v].loc[b.index]]
        res[tr][v] = {'bruto': st(x, 0), 'neto10': st(x, C10), 'exness': st(x, CEX),
                      'invertida_neta10': st(x, C10, -1), 'invertida_exness': st(x, CEX, -1)}
elegida = max(VARS, key=lambda v: res['muestra'][v]['exness']['t'])
res['elegida_con_muestra'] = elegida
for tr in tramos:
    b = S[S.tramo == tr]
    res[tr]['azar_' + elegida] = azar(tr, filtro[elegida])
    x = b.r[filtro[elegida].loc[b.index]]
    res[tr]['por_anio_bruto_' + elegida] = {int(y): round(float(g.mean() * 1e4), 1) for y, g in x.groupby(x.index.year)}
print(json.dumps(res, ensure_ascii=False, indent=1))
if VALID:
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b023_resultado.json'), 'w'),
              ensure_ascii=False, indent=1)
