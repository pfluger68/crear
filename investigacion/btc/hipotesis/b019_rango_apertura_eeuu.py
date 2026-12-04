"""BTC · B019: ruptura del rango de apertura de EE. UU. con stop y salida que deja correr.
Pregunta: el rango de 13:00-15:00 UTC (apertura de Wall Street, la hora más volátil, B001) ¿marca la
dirección del resto del día cuando se rompe? A diferencia de B005/B007 (cierre a cierre de 13-15 UTC,
sin stop), aquí se entra con orden stop en el extremo del rango y se protege en el extremo opuesto.

Diseño fijado antes de mirar resultados (velas de 1 h de Binance):
- Rango R = máximo/mínimo de las velas de 13 y 14 UTC.
- De 15 a 22 UTC, la primera vela que toca R.max -> largo en R.max (o en la apertura si abre por
  encima); la que toca R.min -> corto. Si una vela toca los dos extremos, se descarta el día.
- Stop: el extremo opuesto del rango (si una vela toca stop y objetivo, se supone el stop).
- Variantes (contadas, 4): 'dia' (salida a las 24 UTC); 'corre24' (salida 24 h después de entrar,
  deja correr; pasa la noche -> 1 swap); 'obj2R' (objetivo 2R, si no, salida a las 24 UTC);
  'inversa' (la invertida de 'dia': ir en contra de la ruptura, stop a 1 rango del extremo).
  La variante se elige SOLO con la muestra (2019 -> 06-2024); la validación se mira una vez.
- Azar sin mirar el futuro: misma dirección, misma hora de entrada (a la apertura), mismo stop en %
  y misma regla de salida, en un día al azar de OTRA semana del mismo tramo. 200 repeticiones.
Costos: 10 pb (motor) y costo_broker de Exness (≈2 pb).
Uso: python3 b019_rango_apertura_eeuu.py [--validacion]
"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import motor
from motor import usar, cargar, registrar
A = usar('btc'); COD = 'btc/hipotesis/b019_rango_apertura_eeuu.py'
C10, CEX = A['costo_pb'], A['costo_broker']
VALID = '--validacion' in sys.argv
h = cargar('1h')
O, Hh, L, C = h.o.values, h.h.values, h.l.values, h.c.values
pos = {t: k for k, t in enumerate(h.index)}
corte = pd.Timestamp(motor.CORTE, tz='UTC')
HR = pd.Timedelta(hours=1)
VARS = ['dia', 'corre24', 'obj2R', 'inversa']


def simular(k0, lado, entrada, stop, fin_k, obj=None):
    """Desde la vela k0 (incluida) hasta fin_k (excluida). Devuelve retorno log en dirección del lado."""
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


def operar(var, k, lado, entrada, stop_dist, dia):
    """k: vela de entrada. stop_dist en precio (>0). La propia vela de entrada se revisa desde su apertura
    (supuesto desfavorable: si toca el stop, cuenta)."""
    fin = pos.get(dia + pd.Timedelta(days=1))
    if fin is None:
        return None
    if var == 'inversa':
        lado = -lado
    stop = entrada - lado * stop_dist
    if var == 'corre24':
        fin = k + 24
        if fin >= len(C):
            return None
    obj = entrada + lado * 2 * stop_dist if var == 'obj2R' else None
    return simular(k, lado, entrada, stop, fin, obj)


dias = sorted({t.normalize() for t in h.index})
señales = []
for d in dias:
    ks = [pos.get(d + i * HR) for i in range(13, 23)]
    if None in ks:
        continue
    rmax, rmin = max(Hh[ks[0]], Hh[ks[1]]), min(L[ks[0]], L[ks[1]])
    for k in ks[2:]:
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


rng = np.random.default_rng(19)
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
    # largo vs corto en la principal (descriptivo)
    res[tr]['por_lado_dia_bruto'] = {('largo' if s > 0 else 'corto'): st(g['dia'], 0)['media_pb'] for s, g in sub.groupby('lado')}

# Elegida con la muestra: mejor media neta de la muestra (se escribe en el registro)
elegida = max(VARS, key=lambda v: res['muestra'][v]['neto10']['media_pb'])
res['elegida_con_muestra'] = elegida
for tr in tramos:
    res[tr]['azar_' + elegida] = azar(S[S.tramo == tr], elegida)
    if elegida != 'inversa':
        pass
print(json.dumps(res, ensure_ascii=False, indent=1))
if VALID:
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b019_resultado.json'), 'w'),
              ensure_ascii=False, indent=1)
