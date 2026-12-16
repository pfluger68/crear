"""H026: swing de 1-2 días a favor de la tendencia de 5 días con stop en el extremo de estructura (oro).

Idea (2026-12-16): H021 (seguir la tendencia de 5 días desde las 12 UTC) es la única dirección del oro que no
cambió de signo entre tramos, pero se medía con salida a hora fija. Aquí se le da geometría de R:B alto y plazo
de 1-2 días, como pedían las pistas del 15-12 (los objetivos >= 3R no se tocan dentro del día; stop en un
extremo de estructura lejano y salida de 1-2 días):
- Dirección: signo de log(cierre 11 UTC de hoy / cierre 11 UTC de 5 días hábiles antes) (PAXG 1 h).
- Entrada: apertura de la vela de las 12 UTC (lunes a viernes).
- Stop: extremo de estructura = mínimo (compras) o máximo (ventas) desde las 00 UTC de N días antes hasta
  las 11 UTC de hoy (N = 1 o 3). Si el stop queda a menos de 10 pb, no se opera.
- Filtro de pocas operaciones ("retroceso"): todas, o solo si el stop está a <= 0,5 ATR diario de 14 días
  (el precio volvió cerca de la estructura: riesgo chico frente al movimiento típico).
- Salida: objetivo 3R o 5R, o stop móvil (a 1R de ganancia el stop va a la entrada y después sigue a 1R del
  mejor cierre de 1 h); si nada se toca, cierre a las 24 h o 48 h. Stop y objetivo en la misma vela: cuenta el stop.
Rejilla: 2 N x 2 filtros x 3 salidas x 2 horizontes = 24 variantes. Se elige UNA mirando solo la muestra
(2021-01 -> 2024-06) por R medio neto Exness con n >= 30; la validación se mira una vez (--validar).
Azar: misma dirección y misma distancia de stop, entrando a las 12 UTC de otro día hábil al azar del mismo
tramo (200 repeticiones). Invertida: lado contrario, misma distancia de stop y objetivo.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
import motor

motor.usar('oro')
C3, CB = motor.ACTIVOS['oro']['costo_pb'], motor.ACTIVOS['oro']['costo_broker']
CORTE = pd.Timestamp(motor.CORTE, tz='UTC')
h1 = motor.cargar('1h')
d1 = motor.cargar('1d')
o, h, l, c = (h1[k].values for k in 'ohlc')
idx = h1.index
pos = {t: i for i, t in enumerate(idx)}
atr = ((d1.h - d1.l) / d1.c).rolling(14).mean().shift(1)  # ATR de rango en fracción, sin el día actual
atr.index = atr.index.normalize()

dias = [d for d in pd.bdate_range(motor.ACTIVOS['oro']['inicio'], idx[-1].normalize().tz_localize(None), tz='UTC')]
eventos = []
for k, d in enumerate(dias):
    if k < 5:
        continue
    e = pos.get(d + pd.Timedelta(hours=12)); a11 = pos.get(d + pd.Timedelta(hours=11))
    p11 = pos.get(dias[k - 5] + pd.Timedelta(hours=11))
    if e is None or a11 is None or p11 is None or e + 48 >= len(idx):
        continue
    m5 = np.log(c[a11] / c[p11])
    if m5 == 0:
        continue
    ev = dict(t=idx[e], e=e, lado=int(np.sign(m5)), atr=atr.get(d, np.nan))
    for N in (1, 3):
        i0 = pos.get(dias[k - N]) if N <= k else None
        if i0 is None:
            i0 = int(np.searchsorted(idx.values, (dias[k - N]).to_datetime64()))
        ev[f'lo{N}'] = l[i0:e].min(); ev[f'hi{N}'] = h[i0:e].max()
    eventos.append(ev)
EV = pd.DataFrame(eventos)


def simular(e, fin, lado, riesgo, salida):
    ent = o[e]
    stop = ent * (1 - lado * riesgo)
    k = {'3R': 3, '5R': 5}.get(salida)
    obj = ent * (1 + lado * k * riesgo) if k else None
    mejor = ent
    for j in range(e, min(fin, len(o) - 1) + 1):
        if (lado == 1 and l[j] <= stop) or (lado == -1 and h[j] >= stop):
            return lado * (stop / ent - 1) / riesgo
        if obj is not None and ((lado == 1 and h[j] >= obj) or (lado == -1 and l[j] <= obj)):
            return float(k)
        if salida == 'movil':
            mejor = max(mejor, c[j]) if lado == 1 else min(mejor, c[j])
            if lado * (mejor / ent - 1) / riesgo >= 1:
                nuevo = mejor * (1 - lado * riesgo)
                stop = max(stop, nuevo, ent) if lado == 1 else min(stop, nuevo, ent)
    return lado * (c[min(fin, len(o) - 1)] / ent - 1) / riesgo


def operaciones(sub, N, filtro, salida, horas, invertir=False):
    out = []
    for r in sub.itertuples():
        ent = o[r.e]
        riesgo = (ent - getattr(r, f'lo{N}')) / ent if r.lado == 1 else (getattr(r, f'hi{N}') - ent) / ent
        if riesgo < 0.001:
            continue
        if filtro == 'retroceso' and not (riesgo <= 0.5 * r.atr):
            continue
        lado = -r.lado if invertir else r.lado
        out.append(dict(t=r.t, R=simular(r.e, r.e + horas - 1, lado, riesgo, salida), riesgo_pb=riesgo * 1e4,
                        e=r.e, fin=r.e + horas - 1, lado=lado, riesgo=riesgo))
    return pd.DataFrame(out)


def peor_racha(x):
    peor = act = 0
    for v in x:
        act = act + 1 if v <= 0 else 0
        peor = max(peor, act)
    return peor


def stats(op, semanas):
    if len(op) == 0:
        return {'n': 0}
    R = op.R.values
    rb_pb = R * op.riesgo_pb.values
    Rn = R - CB / op.riesgo_pb.values
    gan, per = R[R > 0], R[R <= 0]
    rb = float(gan.mean() / -per.mean()) if len(gan) and len(per) and per.mean() < 0 else None
    t = pd.DatetimeIndex(op.t).tz_convert(None)
    sem = pd.Series(Rn, index=t).groupby(t.to_period('W')).sum()
    mes = pd.Series(Rn, index=t).groupby(t.to_period('M')).sum()
    return {
        'n': int(len(op)), 'por_semana': round(len(op) / semanas, 2),
        'aciertos_pct': round(100 * float(np.mean(R > 0)), 1),
        'rb_medio': round(rb, 2) if rb else None,
        'equilibrio_pct': round(100 / (1 + rb), 1) if rb else None,
        'R_medio_bruto': round(float(R.mean()), 3), 'R_medio_neto_exness': round(float(Rn.mean()), 3),
        'R_medio_neto_3pb': round(float((R - C3 / op.riesgo_pb.values).mean()), 3),
        't_neto_exness': round(float(Rn.mean() / (Rn.std(ddof=1) / np.sqrt(len(Rn)))), 2),
        'media_bruta_pb': round(float(rb_pb.mean()), 2), 'neta_3pb': round(float(rb_pb.mean() - C3), 2),
        'neta_exness_pb': round(float(rb_pb.mean() - CB), 2),
        'stop_medio_pb': round(float(op.riesgo_pb.mean()), 1),
        'peor_racha_perdidas': peor_racha(R),
        'semanas_positivas_pct': round(100 * float(np.mean(sem > 0)), 1),
        'meses_positivos_pct': round(100 * float(np.mean(mes > 0)), 1),
        'salidas_en_objetivo_pct': round(100 * float(np.mean(R >= 2.999)), 1),
        'R_total_neto': round(float(Rn.sum()), 1),
    }


def azar(op, eventos_tramo, salida, rep=200, semilla=7):
    rng = np.random.default_rng(semilla)
    medias = []
    es, fins = eventos_tramo.e.values, eventos_tramo.fin.values
    for _ in range(rep):
        Rs = []
        for r in op.itertuples():
            k = rng.integers(len(es))
            Rs.append(simular(es[k], fins[k], r.lado, r.riesgo, salida) - CB / r.riesgo_pb)
        medias.append(np.mean(Rs))
    medias = np.array(medias)
    return {'R_medio_neto_azar': round(float(medias.mean()), 3), 'p95_azar': round(float(np.percentile(medias, 95)), 3)}



def azar(op, tramo_ev, salida, horas, rep=200, semilla=7):
    rng = np.random.default_rng(semilla)
    es = tramo_ev.e.values
    medias = []
    for _ in range(rep):
        Rs = [simular(es[k], es[k] + horas - 1, r.lado, r.riesgo, salida) - CB / r.riesgo_pb
              for r, k in zip(op.itertuples(), rng.integers(len(es), size=len(op)))]
        medias.append(np.mean(Rs))
    medias = np.array(medias)
    return {'R_medio_neto_azar': round(float(medias.mean()), 3), 'p95_azar': round(float(np.percentile(medias, 95)), 3)}


def tramo(df, validar):
    return df[df.t >= CORTE] if validar else df[df.t < CORTE]


def semanas(df):
    return max(1.0, (df.t.max() - df.t.min()).days / 7)


variantes = {f'N{N}|{f}|{s}|{hh}h': (N, f, s, hh) for N in (1, 3) for f in ('todas', 'retroceso')
             for s in ('3R', '5R', 'movil') for hh in (24, 48)}

if __name__ == '__main__':
    validar = '--validar' in sys.argv
    mu = tramo(EV, False)
    tabla = {}
    for nombre, (N, f, s, hh) in variantes.items():
        st = stats(operaciones(mu, N, f, s, hh), semanas(mu)); tabla[nombre] = st
        print(f"{nombre:24s} n={st['n']:4d} /sem={st['por_semana']:.2f} ac={st['aciertos_pct']:5.1f} R:B={st['rb_medio']} "
              f"Rneto={st['R_medio_neto_exness']:+.3f} t={st['t_neto_exness']:+.2f} stop={st['stop_medio_pb']} meses+={st['meses_positivos_pct']}")
    elegida = max((k for k in tabla if tabla[k]['n'] >= 30), key=lambda k: tabla[k]['R_medio_neto_exness'])
    print('Elegida en la muestra:', elegida)
    if validar:
        N, f, s, hh = variantes[elegida]
        res = {'variantes_probadas': len(variantes), 'elegida': elegida, 'muestra_todas': tabla}
        for nom, df in (('muestra', mu), ('validacion', tramo(EV, True))):
            op = operaciones(df, N, f, s, hh)
            res[nom] = stats(op, semanas(df))
            res[nom].update(azar(op, df, s, hh))
            res[nom]['invertida'] = stats(operaciones(df, N, f, s, hh, invertir=True), semanas(df))
            if nom == 'validacion':
                yr = pd.Series(op.R.values - CB / op.riesgo_pb.values, index=pd.DatetimeIndex(op.t).year)
                res[nom]['R_neto_por_anio'] = {int(k): round(float(v), 3) for k, v in yr.groupby(level=0).mean().items()}
            print(nom, json.dumps(res[nom], ensure_ascii=False))
        json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h026_resultado.json'), 'w'),
                  ensure_ascii=False, indent=1)
