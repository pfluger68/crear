"""BTC · B025: días de decisión de la Fed (FOMC). ¿Hay deriva antes del comunicado o una reacción que siga
(o se revierta) durante 12-24 h? Movimiento esperado grande frente al costo (≈ 200-300 pb en 24 h).
Idea nueva para BTC (en el oro solo se anotó como pendiente "días de datos de EE. UU.").

Diseño fijado antes de mirar resultados (velas de 1 h UTC de Binance):
- Fechas: reuniones PROGRAMADAS del FOMC 2019-2026 (calendario público de la Fed; sin las de emergencia de
  marzo de 2020). Comunicado a las 14:00 hora de Nueva York -> T = esa hora en UTC (18 o 19 UTC según el
  horario de verano). La conferencia de prensa empieza a las 14:30, dentro de las velas T y T+1.
- Variantes (contadas, 4):
  'previa24'   largo de la apertura de T-24 a la apertura de T (deriva previa al anuncio, conocida en acciones).
  'seguir24'   dirección = signo de la reacción (apertura de T -> cierre de T+1); entrada en la apertura de
               T+2, salida 24 h después (pasa la noche: 1 swap).
  'seguir12'   igual, salida 12 h después (también pasa la noche).
  'desv24'     en contra de la reacción, 24 h (la invertida de 'seguir24').
  La variante se elige SOLO con la muestra (2019 -> 06-2024); la validación se mira una vez.
  Se informa además la invertida de la elegida.
- Azar sin mirar el futuro: la misma regla aplicada a la misma hora UTC de un día al azar SIN FOMC del mismo
  tramo (a más de 3 días de cualquier reunión). 500 repeticiones.
Costos: 10 pb (motor) y costo_broker de Exness (≈ 2 pb).
Aviso: pocas reuniones (≈ 43 en la muestra, ≈ 20 en la validación): por debajo del mínimo de 30 en la
validación; aunque saliera bien, solo podría ir a seguimiento.
Uso: python3 b025_fomc.py [--validacion]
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
O, C = h.o.values, h.c.values
pos = {t: k for k, t in enumerate(h.index)}
corte = pd.Timestamp(motor.CORTE, tz='UTC')

FOMC = """2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11
2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16
2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14
2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13
2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18 2024-11-07 2024-12-18
2025-01-29 2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 2025-10-29 2025-12-10
2026-01-28 2026-03-18 2026-04-29 2026-06-17 2026-07-29 2026-09-16 2026-10-28 2026-12-09""".split()
VARS = ['previa24', 'seguir24', 'seguir12', 'desv24']


def hora_T(dia):
    return pd.Timestamp(f'{dia} 14:00', tz='America/New_York').tz_convert('UTC')


def operar(var, T, inv=False):
    k = pos.get(T)
    if k is None or k - 24 < 0 or k + 26 >= len(C):
        return None
    if var == 'previa24':
        lado, ent, sal = 1, O[k - 24], O[k]
    else:
        reac = math.log(C[k + 1] / O[k])
        lado = 1 if reac > 0 else -1
        if var == 'desv24':
            lado = -lado
        n = 24 if var in ('seguir24', 'desv24') else 12
        ent, sal = O[k + 2], C[k + 1 + n]
    if inv:
        lado = -lado
    return lado * math.log(sal / ent)


def st(x, costo):
    x = np.asarray(x) * 1e4 - costo
    n = len(x)
    if n < 3:
        return {'n': n}
    t = x.mean() / (x.std(ddof=1) / math.sqrt(n))
    return {'n': n, 'media_pb': round(float(x.mean()), 1), 't': round(float(t), 2),
            'p': round(float(motor._p_valor(t)), 3), 'aciertos_pct': round(float((x > 0).mean() * 100), 1)}


eventos = [hora_T(d) for d in FOMC]
filas = []
for T in eventos:
    r = {'T': T, 'tramo': 'muestra' if T < corte else 'validacion'}
    for v in VARS:
        r[v] = operar(v, T)
    k = pos.get(T)
    r['reaccion_pb'] = None if k is None else math.log(C[k + 1] / O[k]) * 1e4
    filas.append(r)
S = pd.DataFrame(filas).dropna(subset=VARS)

# días candidatos para el azar: sin FOMC a ±3 días
fechas_fomc = [T.normalize() for T in eventos]
todos = sorted({t.normalize() for t in h.index})
lejos = [d for d in todos if min(abs((d - f).days) for f in fechas_fomc) > 3]


def azar(sub, var, inv=False, reps=500):
    rng = np.random.default_rng(25)
    medias = []
    for _ in range(reps):
        rr = []
        for T in sub['T']:
            tr = T < corte
            cand = [d for d in lejos if (d < corte) == tr]
            for _i in range(20):
                d = cand[rng.integers(len(cand))]
                x = operar(var, d + pd.Timedelta(hours=T.hour), inv)
                if x is not None:
                    rr.append(x); break
        medias.append(np.mean(rr) * 1e4)
    return {'media_bruta_pb': round(float(np.mean(medias)), 1), 'p95_pb': round(float(np.percentile(medias, 95)), 1),
            'p5_pb': round(float(np.percentile(medias, 5)), 1)}


res = {'variantes': len(VARS), 'casos_por_tramo': S.groupby('tramo').size().to_dict(),
       'reaccion_abs_media_pb': {t: round(float(g.reaccion_pb.abs().mean()), 1) for t, g in S.groupby('tramo')}}
tramos = ['muestra', 'validacion'] if VALID else ['muestra']
for tr in tramos:
    sub = S[S.tramo == tr]
    res[tr] = {v: {'bruto': st(sub[v], 0), 'neto10': st(sub[v], C10), 'exness': st(sub[v], CEX)} for v in VARS}
    res[tr]['abs_24h_pb'] = round(float(sub.seguir24.abs().mean() * 1e4), 1)

elegida = max(VARS, key=lambda v: res['muestra'][v]['neto10']['media_pb'])
res['elegida_con_muestra'] = elegida
for tr in tramos:
    sub = S[S.tramo == tr]
    inv = [-x for x in sub[elegida]]
    res[tr]['invertida_' + elegida] = {'bruto': st(inv, 0), 'neto10': st(inv, C10), 'exness': st(inv, CEX)}
    res[tr]['azar_' + elegida] = azar(sub, elegida)
    res[tr]['por_anio_bruto_' + elegida] = {int(y): round(float(g[elegida].mean() * 1e4), 1)
                                            for y, g in sub.groupby(sub['T'].dt.year)}
print(json.dumps(res, ensure_ascii=False, indent=1))
if VALID:
    S2 = S.copy(); S2['T'] = S2['T'].astype(str)
    res['casos_validacion'] = S2[S2.tramo == 'validacion'][['T', 'reaccion_pb'] + VARS].round(5).to_dict('records')
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b025_resultado.json'), 'w'),
              ensure_ascii=False, indent=1)
