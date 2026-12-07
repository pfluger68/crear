"""BTC · B022: ruptura del día siguiente a un día de rango estrecho (NR7), con stop y salidas que dejan correr.
Pregunta: tras el día UTC con el rango (máx-mín) más estrecho de los últimos 7, ¿la ruptura de su máximo o
mínimo al día siguiente marca la dirección durante horas o 1-2 días? Idea nueva (no es B012: aquí la
compresión es de 1 día y la ruptura es del propio día estrecho, con stop en el extremo opuesto).
El rango NR7 es pequeño frente al ATR, así que el stop es corto y el movimiento esperado si sigue es grande.

Diseño fijado antes de mirar resultados (velas de 1 h y diarias UTC de Binance):
- Día D es NR7 si su rango es el menor de D-6..D. Se conoce al cierre de D.
- Día D+1 (00-23 UTC): la primera vela de 1 h que toca el máximo de D -> largo en ese máximo (o en la
  apertura si abre por encima); la que toca el mínimo -> corto. Si una vela toca los dos, se descarta.
- Stop: el extremo opuesto del día D (si en una vela se tocan stop y objetivo, se supone el stop).
- Variantes (contadas, 4): 'dia' (salida a las 24 UTC de D+1); 'corre24' (salida 24 h después de
  entrar; pasa la noche -> 1 swap); 'obj3R' (objetivo 3R, máx. 48 h); 'inversa' (la invertida de 'dia':
  en contra de la ruptura, stop a 1 rango del extremo).
  La variante se elige SOLO con la muestra (2019 -> 06-2024); la validación se mira una vez.
- Azar sin mirar el futuro: misma dirección, misma hora de entrada (apertura), mismo stop en % y misma
  regla de salida, en un día al azar a más de 3 días, del mismo tramo. 200 repeticiones.
Costos: 10 pb (motor) y costo_broker de Exness (≈2 pb).
Uso: python3 b022_nr7_ruptura.py [--validacion]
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
O, Hh, L, C = h.o.values, h.h.values, h.l.values, h.c.values
pos = {t: k for k, t in enumerate(h.index)}
corte = pd.Timestamp(motor.CORTE, tz='UTC')
HR = pd.Timedelta(hours=1)
VARS = ['dia', 'corre24', 'obj3R', 'inversa']

d1 = h.resample('1D').agg({'h': 'max', 'l': 'min', 'c': 'count'})
d1 = d1[d1.c >= 23]
rng_d = d1.h - d1.l
nr7 = rng_d == rng_d.rolling(7).min()


def simular(k0, lado, entrada, stop, fin_k, obj=None):
    for k in range(k0, min(fin_k, len(C))):
        if lado > 0:
            if L[k] <= stop:
                return math.log(stop / entrada)
            if obj is not None and Hh[k] >= obj:
                return math.log(obj / entrada)
        else:
            if Hh[k] >= stop:
                return -math.log(stop / entrada)
            if obj is not None and L[k] <= obj:
                return -math.log(obj / entrada)
    k = min(fin_k, len(C)) - 1
    return lado * math.log(C[k] / entrada)


def operar(var, k, lado, entrada, dist, dia):
    fin = pos.get(dia + pd.Timedelta(days=1))
    if fin is None:
        return None
    if var == 'inversa':
        lado = -lado
    stop = entrada - lado * dist
    obj = None
    if var == 'corre24':
        fin = k + 24
    if var == 'obj3R':
        fin, obj = k + 48, entrada + lado * 3 * dist
    if fin >= len(C):
        return None
    return simular(k, lado, entrada, stop, fin, obj)


dias = sorted({t.normalize() for t in h.index})
señales = []
for D in nr7[nr7].index:
    d = D + pd.Timedelta(days=1)
    ks = [pos.get(d + i * HR) for i in range(24)]
    if None in ks:
        continue
    rmax, rmin = d1.h[D], d1.l[D]
    for k in ks:
        arriba, abajo = Hh[k] >= rmax, L[k] <= rmin
        if arriba and abajo:
            break
        if arriba or abajo:
            lado = 1 if arriba else -1
            ent = max(O[k], rmax) if arriba else min(O[k], rmin)
            señales.append(dict(fecha=d, k=k, hora=h.index[k].hour, lado=lado, entrada=ent,
                                dist=rmax - rmin, tramo='muestra' if d < corte else 'validacion'))
            break
S = pd.DataFrame(señales)
for v in VARS:
    S[v] = [operar(v, r.k, r.lado, r.entrada, r.dist, r.fecha) for r in S.itertuples()]


def st(x, costo):
    x = np.asarray([v for v in x if v is not None and not np.isnan(v)]) - costo / 1e4
    m, s = x.mean(), x.std(ddof=1); t = m / (s / math.sqrt(len(x)))
    return {'n': len(x), 'media_pb': round(m * 1e4, 1), 't': round(t, 2),
            'p': round(math.erfc(abs(t) / math.sqrt(2)), 4), 'aciertos_pct': round(float((x > 0).mean()) * 100, 1)}


rng = np.random.default_rng(22)
def azar(sub, var, rep=200):
    tr = sub.tramo.iloc[0]
    cand = [d for d in dias if (d < corte) == (tr == 'muestra')][5:-3]
    medias = []
    for _ in range(rep):
        rr = []
        for r in sub.itertuples():
            for _i in range(20):
                d = cand[rng.integers(len(cand))]
                if abs((d - r.fecha).days) <= 3:
                    continue
                k = pos.get(d + r.hora * HR)
                if k is None:
                    continue
                ent = O[k]
                x = operar(var, k, r.lado, ent, ent * r.dist / r.entrada, d)
                if x is not None:
                    rr.append(x); break
        medias.append(np.mean(rr) * 1e4)
    return {'media_pb': round(float(np.mean(medias)), 1), 'p95_pb': round(float(np.percentile(medias, 95)), 1)}


res = {'variantes': len(VARS), 'casos_por_tramo': S.groupby('tramo').size().to_dict(),
       'rango_medio_pct': {t: round(float((g.dist / g.entrada).mean() * 100), 2) for t, g in S.groupby('tramo')}}
tramos = ['muestra', 'validacion'] if VALID else ['muestra']
for tr in tramos:
    sub = S[S.tramo == tr]
    res[tr] = {}
    for v in VARS:
        res[tr][v] = {'bruto': st(sub[v], 0), 'neto10': st(sub[v], C10), 'exness': st(sub[v], CEX)}
    res[tr]['por_lado_dia_bruto'] = {('largo' if s > 0 else 'corto'): st(g['dia'], 0)['media_pb'] for s, g in sub.groupby('lado')}
    res[tr]['por_anio_dia_bruto'] = {int(y): st(g['dia'], 0)['media_pb'] for y, g in sub.groupby(sub.fecha.dt.year)}

elegida = max(VARS, key=lambda v: res['muestra'][v]['neto10']['media_pb'])
res['elegida_con_muestra'] = elegida
for tr in tramos:
    res[tr]['azar_' + elegida] = azar(S[S.tramo == tr], elegida)
print(json.dumps(res, ensure_ascii=False, indent=1))
if VALID:
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b022_resultado.json'), 'w'),
              ensure_ascii=False, indent=1)
