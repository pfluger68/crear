"""H027: el día después de un rango extremo, a favor del cierre, con stop en la mitad de ese día (oro).

Idea (2026-12-17): H004 midió la reversión tras días de rango extremo con salida a hora fija y encontró cambio de
signo por régimen (revertían antes de 2024-07, continúan después). Aquí se le da geometría de R:B alto: pocas
entradas (solo tras días extremos) con el stop en un nivel de estructura del propio día extremo (su mitad) y
objetivo de 3R/5R o stop móvil.
- Día extremo: día hábil (lunes a jueves, para que el día siguiente también lo sea) con rango (máx - mín) / cierre
  >= U veces el ATR de rango de 14 días hábiles previos (U = 1,5 o 2,0). PAXG 1 h, días UTC.
- Dirección: a favor del cierre del día extremo (cierre por encima de la mitad del rango -> compra; por debajo ->
  venta). Si el precio de entrada ya cruzó la mitad, no se opera.
- Entrada: apertura del día siguiente (00 UTC) o de Londres (07 UTC).
- Stop: la mitad del rango del día extremo. Riesgo mínimo 10 pb.
- Salida: objetivo 3R o 5R, o stop móvil (a 1R el stop va a la entrada y luego sigue a 1R del mejor cierre de 1 h);
  si nada se toca, cierre a las 24 o 48 h. Stop y objetivo en la misma vela: cuenta el stop.
Rejilla: 2 umbrales x 2 entradas x 3 salidas x 2 horizontes = 24 variantes. Se elige UNA mirando solo la muestra
(2021-01 -> 2024-06) por R medio neto Exness con n >= 30 y mismo signo en las dos mitades de la muestra; la
validación se mira una vez (--validar).
Azar: misma dirección y misma distancia de stop, entrando a la misma hora de otro día hábil al azar del mismo tramo
(200 repeticiones), sin mirar el futuro. Invertida: lado contrario, misma distancia de stop y objetivo.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
import motor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h026_swing_tendencia5_estructura import simular, stats, azar, tramo, semanas, h1, o, idx, pos, CB

CORTE = pd.Timestamp(motor.CORTE, tz='UTC')
d1 = motor.cargar('1d')
d1 = d1[d1.index.dayofweek < 5]
rango = (d1.h - d1.l) / d1.c
atr = rango.rolling(14).mean().shift(1)

eventos = []
dias = list(d1.index)
for k, d in enumerate(dias[:-1]):
    if d.dayofweek > 3 or np.isnan(atr.iloc[k]):
        continue
    sig = d + pd.Timedelta(days=1)
    mid = (d1.h.iloc[k] + d1.l.iloc[k]) / 2
    lado = 1 if d1.c.iloc[k] > mid else -1
    ev = dict(t=sig, ratio=rango.iloc[k] / atr.iloc[k], lado=lado, mid=mid)
    for hh in (0, 7):
        ev[f'e{hh}'] = pos.get(sig + pd.Timedelta(hours=hh))
    eventos.append(ev)
EV = pd.DataFrame(eventos)
EV['t'] = pd.to_datetime(EV.t, utc=True)


def operaciones(sub, U, hent, salida, horas, invertir=False):
    out = []
    for r in sub.itertuples():
        e = getattr(r, f'e{hent}')
        if r.ratio < U or e is None or np.isnan(e) or e + horas >= len(o):
            continue
        e = int(e); ent = o[e]
        riesgo = r.lado * (ent - r.mid) / ent
        if riesgo < 0.001:
            continue
        lado = -r.lado if invertir else r.lado
        out.append(dict(t=idx[e], R=simular(e, e + horas - 1, lado, riesgo, salida), riesgo_pb=riesgo * 1e4,
                        e=e, lado=lado, riesgo=riesgo))
    return pd.DataFrame(out)


def eventos_azar(df, hent):
    """Velas de entrada de todos los días hábiles del tramo (a la misma hora), para el azar."""
    dias_t = pd.bdate_range(df.t.min().tz_localize(None), df.t.max().tz_localize(None), tz='UTC')
    es = [pos.get(d + pd.Timedelta(hours=hent)) for d in dias_t]
    return pd.DataFrame({'e': [e for e in es if e is not None and e + 48 < len(o)]})


variantes = {f'U{U}|{he:02d}h|{s}|{hh}h': (U, he, s, hh) for U in (1.5, 2.0) for he in (0, 7)
             for s in ('3R', '5R', 'movil') for hh in (24, 48)}

if __name__ == '__main__':
    validar = '--validar' in sys.argv
    mu = tramo(EV, False)
    mitad = mu.t.iloc[len(mu) // 2]
    tabla = {}
    for nombre, (U, he, s, hh) in variantes.items():
        op = operaciones(mu, U, he, s, hh)
        st = stats(op, semanas(mu))
        if st['n']:
            Rn = op.R - CB / op.riesgo_pb
            st['mitades'] = [round(float(Rn[op.t < mitad].mean()), 3), round(float(Rn[op.t >= mitad].mean()), 3)]
        tabla[nombre] = st
        print(f"{nombre:20s} n={st['n']:4d} /sem={st.get('por_semana', 0):.2f} ac={st.get('aciertos_pct')} R:B={st.get('rb_medio')} "
              f"Rneto={st.get('R_medio_neto_exness', 0):+.3f} t={st.get('t_neto_exness', 0):+.2f} stop={st.get('stop_medio_pb')} "
              f"meses+={st.get('meses_positivos_pct')} mitades={st.get('mitades')}")
    ok = [k for k in tabla if tabla[k]['n'] >= 30 and np.sign(tabla[k]['mitades'][0]) == np.sign(tabla[k]['mitades'][1])]
    elegida = max(ok or [k for k in tabla if tabla[k]['n'] >= 30], key=lambda k: tabla[k]['R_medio_neto_exness'])
    print('Elegida en la muestra:', elegida)
    if validar:
        U, he, s, hh = variantes[elegida]
        res = {'variantes_probadas': len(variantes), 'elegida': elegida, 'muestra_todas': tabla}
        for nom, df in (('muestra', mu), ('validacion', tramo(EV, True))):
            op = operaciones(df, U, he, s, hh)
            res[nom] = stats(op, semanas(df))
            res[nom].update(azar(op, eventos_azar(df, he), s, hh))
            res[nom]['invertida'] = stats(operaciones(df, U, he, s, hh, invertir=True), semanas(df))
            if nom == 'validacion':
                yr = pd.Series(op.R.values - CB / op.riesgo_pb.values, index=pd.DatetimeIndex(op.t).year)
                res[nom]['R_neto_por_anio'] = {int(k): round(float(v), 3) for k, v in yr.groupby(level=0).mean().items()}
            print(nom, json.dumps(res[nom], ensure_ascii=False))
        json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h027_resultado.json'), 'w'),
                  ensure_ascii=False, indent=1)
