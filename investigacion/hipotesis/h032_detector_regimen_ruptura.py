"""H032: detector de régimen para encender o invertir la ruptura de volatilidad (oro, intradía, 3R).

Idea (2026-12-22): H024, H029 y H031 (continuación) ganan desde 2025 y pierden en 2021-24 con la misma fuerza.
La pregunta no es otra regla de continuación sino si un detector que solo mira el pasado habría apagado (o
invertido) la continuación en 2021-24 y encendido desde 2025. Se aplica a la geometría FIJA de H031 elegida en su
muestra (00 UTC · k 0,8 · stop en la apertura · 3R · máx. 24 h); no se re-optimiza H031.

Detectores (todos con datos anteriores a la apertura de las 00 UTC del día):
- rendN: R medio de "seguir la ruptura" en las últimas N rupturas ya cerradas (entrada + 24 h < apertura de hoy),
  N = 20, 40 u 80. Régimen de continuación si > 0.
- ac1h: autocorrelación de orden 1 de los retornos de 1 h de los últimos 20 días. Continuación si > 0.
- acdia: autocorrelación de orden 1 de los retornos diarios de los últimos 60 días hábiles. Continuación si > 0.
Modos: 'filtro' (solo se opera la ruptura en régimen de continuación; si no, nada) y 'adaptativo' (en régimen de
reversión se opera en contra: lado contrario, misma distancia de stop y objetivo, mismo precio de entrada).
5 detectores x 2 modos = 10 variantes. Se elige UNA mirando solo la muestra (2021-01 -> 2024-06) por R medio neto
Exness con n >= 30 y mismo signo en las dos mitades; la validación se mira una vez (--validar).
Azar: mismas direcciones y geometría en la misma hora de otro día hábil al azar (h031.azar). Invertida: lado
contrario en los mismos días que opera la elegida.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import motor
import h031_ruptura_volatilidad_williams as w
from h026_swing_tendencia5_estructura import stats, tramo, semanas, CB, h1, idx, c

HA, KK = 0, 0.8
ev = w.EV[(w.EV.ha == HA) & (w.EV.k == KK)].copy().reset_index(drop=True)
ev['riesgo'] = (ev.ent - ev.ap).abs() / ev.ent
ev = ev[(ev.riesgo >= 0.001) & (ev.e + w.HORAS < len(c))].reset_index(drop=True)
ev['Rseg'] = [w.simular_desde(r.e, r.ent, r.lado, r.riesgo, '3R') for r in ev.itertuples()]
ev['Rinv'] = [w.simular_desde(r.e, r.ent, -r.lado, r.riesgo, '3R') for r in ev.itertuples()]
ev['cierre'] = ev.t + pd.Timedelta(hours=w.HORAS)
ev['apertura'] = ev.dia + pd.Timedelta(hours=HA)
if ev.apertura.dt.tz is None and ev.t.dt.tz is not None:
    ev['apertura'] = ev.apertura.dt.tz_localize(ev.t.dt.tz)

# detector por rendimiento propio (sin mirar el futuro: solo rupturas cerradas antes de la apertura)
Rn_seg = (ev.Rseg - CB / (ev.riesgo * 1e4)).values
cierres = ev.cierre.values
for N in (20, 40, 80):
    vals = []
    for i, r in enumerate(ev.itertuples()):
        prev = np.where(ev.cierre.iloc[:i] < r.apertura)[0]
        vals.append(Rn_seg[prev[-N:]].mean() if len(prev) >= N else np.nan)
    ev[f'rend{N}'] = vals

# autocorrelaciones
ret1h = pd.Series(np.log(c), index=idx).diff()
d1 = w.d1
retd = np.log(d1.c).diff()


def ac(x):
    x = x.dropna()
    return x.autocorr(1) if len(x) > 10 else np.nan


ac1h, acd = [], []
for r in ev.itertuples():
    a = r.apertura
    ac1h.append(ac(ret1h[(ret1h.index < a) & (ret1h.index >= a - pd.Timedelta(days=20))]))
    dd = r.dia
    acd.append(ac(retd[retd.index < dd].iloc[-60:]))
ev['ac1h'] = ac1h
ev['acdia'] = acd

DET = ['rend20', 'rend40', 'rend80', 'ac1h', 'acdia']


def operaciones(sub, det, modo, invertir=False):
    out = []
    for r in sub.itertuples():
        v = getattr(r, det)
        if np.isnan(v):
            continue
        cont = v > 0
        if modo == 'filtro' and not cont:
            continue
        lado = r.lado if cont else -r.lado
        if invertir:
            lado = -lado
        R = r.Rseg if lado == r.lado else r.Rinv
        out.append(dict(t=r.t, R=R, riesgo_pb=r.riesgo * 1e4, e=r.e, lado=lado, riesgo=r.riesgo, hora=r.hora,
                        dia=r.dia))
    return pd.DataFrame(out)


variantes = {f'{d}|{m}': (d, m) for d in DET for m in ('filtro', 'adaptativo')}

if __name__ == '__main__':
    validar = '--validar' in sys.argv
    mu = tramo(ev, False)
    mitad = mu.t.iloc[len(mu) // 2]
    tabla = {}
    base = stats(pd.DataFrame(dict(t=mu.t, R=mu.Rseg, riesgo_pb=mu.riesgo * 1e4)), semanas(mu))
    print('base H031 muestra', base['n'], base['R_medio_neto_exness'])
    for nombre, (d, m) in variantes.items():
        op = operaciones(mu, d, m)
        sm = stats(op, semanas(mu))
        if sm['n']:
            Rn = op.R - CB / op.riesgo_pb
            sm['mitades'] = [round(float(Rn[op.t < mitad].mean()), 3), round(float(Rn[op.t >= mitad].mean()), 3)]
        tabla[nombre] = sm
        print(f"{nombre:20s} n={sm['n']:4d} /sem={sm.get('por_semana', 0):.2f} ac={sm.get('aciertos_pct')} "
              f"R:B={sm.get('rb_medio')} Rneto={sm.get('R_medio_neto_exness', 0):+.3f} t={sm.get('t_neto_exness', 0):+.2f} "
              f"meses+={sm.get('meses_positivos_pct')} mitades={sm.get('mitades')}")
    ok = [k for k in tabla if tabla[k]['n'] >= 30 and np.sign(tabla[k]['mitades'][0]) == np.sign(tabla[k]['mitades'][1])]
    elegida = max(ok or [k for k in tabla if tabla[k]['n'] >= 30], key=lambda k: tabla[k]['R_medio_neto_exness'])
    print('Elegida en la muestra:', elegida)
    if validar:
        d, m = variantes[elegida]
        res = {'variantes_probadas': len(variantes), 'elegida': elegida, 'muestra_todas': tabla}
        for nom, df in (('muestra', mu), ('validacion', tramo(ev, True))):
            op = operaciones(df, d, m)
            res[nom] = stats(op, semanas(df))
            res[nom].update(w.azar(op, df, '3R'))
            res[nom]['invertida'] = stats(operaciones(df, d, m, invertir=True), semanas(df))
            yr = pd.Series(op.R.values - CB / op.riesgo_pb.values, index=pd.DatetimeIndex(op.t).year)
            res[nom]['R_neto_por_anio'] = {int(k): round(float(v), 3) for k, v in yr.groupby(level=0).mean().items()}
            res[nom]['pct_dias_continuacion'] = round(100 * float(np.mean(df[d].dropna() > 0)), 1)
            print(nom, json.dumps(res[nom], ensure_ascii=False))
        json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h032_resultado.json'), 'w'),
                  ensure_ascii=False, indent=1)
