"""H025: primera media hora de Nueva York con objetivo amplio (T4 + T1 + T2 de ideas_traders.md), oro.

Idea (2026-12-15): Gao, Han, Li y Zhou (2018): el retorno de la primera media hora anticipa el resto del día.
En vez de salir en la última media hora (B030 en BTC: igual al azar), se usa geometría de R:B alto:
- Primera media hora = 09:30–10:00 hora de Nueva York (con horario de verano: 13:30 o 14:30 UTC).
- r30 = log(cierre 10:00 / apertura 09:30). Entrada a la apertura de la vela de las 10:00 ET a favor de r30.
- Stop: el otro extremo del rango de la primera media hora (mínimo para compras, máximo para ventas).
- Salida: objetivo k·R (3R o 5R) o stop móvil (al ganar 1R el stop va a la entrada; después sigue a 1R
  del mejor cierre de 15 m); si nada se toca, cierre a las 16:00 ET. Si stop y objetivo caen en la misma vela,
  cuenta el stop (conservador).
- Filtros: tamaño (todas, o |r30| >= p75 de los 60 días previos, para pocas operaciones por semana) y
  T2 (solo a favor del lado de la media de 200 días del cierre diario de ayer).
Rejilla: 2 tamaños x 3 salidas x 2 filtros MA200 = 12 variantes. Se elige UNA mirando solo la muestra
(2023-01 → 2024-06, PAXG 15 m empieza en 2023) por R medio neto Exness con n >= 30; la validación se mira una vez.
Azar: misma dirección y misma distancia de stop (en %), entrando a las 10:00 ET de otro día hábil al azar del
mismo tramo (200 repeticiones). Señal invertida: lado contrario, misma distancia de stop y objetivo.
Costo en R: costo_pb / distancia del stop en pb.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
import motor

motor.usar('oro')
C3, CB = motor.ACTIVOS['oro']['costo_pb'], motor.ACTIVOS['oro']['costo_broker']
CORTE = pd.Timestamp(motor.CORTE, tz='UTC')
m15 = motor.cargar('15m')
d1 = motor.cargar('1d')
o, h, l, c = (m15[k].values for k in 'ohlc')
idx = m15.index
ny = idx.tz_convert('America/New_York')
pos = {t: i for i, t in enumerate(idx)}
ma200 = d1.c.rolling(200).mean()
lado_ma = np.sign(d1.c - ma200).shift(1)  # lado de ayer, sin mirar el futuro
lado_ma.index = lado_ma.index.normalize()

# eventos: vela 09:30 ET de lunes a viernes
eventos = []
for i in np.where((ny.hour == 9) & (ny.minute == 30) & (ny.dayofweek < 5))[0]:
    if i + 2 >= len(idx) or idx[i + 2] - idx[i] != pd.Timedelta(minutes=30):
        continue
    fin = idx[i] + pd.Timedelta(hours=6, minutes=30)  # 16:00 ET
    j_fin = pos.get(fin - pd.Timedelta(minutes=15))
    if j_fin is None:
        continue
    r30 = np.log(c[i + 1] / o[i])
    if r30 == 0:
        continue
    eventos.append(dict(i=i, e=i + 2, fin=j_fin, r30=r30, hi=max(h[i], h[i + 1]), lo=min(l[i], l[i + 1]),
                        t=idx[i], ma=lado_ma.get(idx[i].normalize(), np.nan)))
ev = pd.DataFrame(eventos)
ev['p75'] = ev.r30.abs().shift(1).rolling(60, min_periods=40).quantile(0.75)


def simular(e, fin, lado, riesgo, salida):
    """riesgo: distancia del stop en fracción del precio. Devuelve R bruto."""
    ent = o[e]
    stop = ent * (1 - lado * riesgo)
    k = {'3R': 3, '5R': 5}.get(salida)
    obj = ent * (1 + lado * k * riesgo) if k else None
    mejor = ent
    for j in range(e, fin + 1):
        if (lado == 1 and l[j] <= stop) or (lado == -1 and h[j] >= stop):
            return lado * (stop / ent - 1) / riesgo
        if obj is not None and ((lado == 1 and h[j] >= obj) or (lado == -1 and l[j] <= obj)):
            return float(k)
        if salida == 'movil':
            mejor = max(mejor, c[j]) if lado == 1 else min(mejor, c[j])
            ganado = lado * (mejor / ent - 1) / riesgo
            if ganado >= 1:
                nuevo = mejor * (1 - lado * riesgo)
                stop = max(stop, nuevo, ent) if lado == 1 else min(stop, nuevo, ent)
    return lado * (c[fin] / ent - 1) / riesgo


def operaciones(sub, salida, invertir=False):
    out = []
    for r in sub.itertuples():
        lado = int(np.sign(r.r30)) * (-1 if invertir else 1)
        ent = o[r.e]
        riesgo = (ent - r.lo) / ent if np.sign(r.r30) == 1 else (r.hi - ent) / ent
        if riesgo <= 0.0003:  # stop < 3 pb: sin sentido operable
            continue
        R = simular(r.e, r.fin, lado, riesgo, salida)
        out.append(dict(t=r.t, R=R, riesgo_pb=riesgo * 1e4, e=r.e, fin=r.fin, lado=lado, riesgo=riesgo))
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


def tramo(df, validar):
    return df[df.t >= CORTE] if validar else df[df.t < CORTE]


def semanas(df):
    return max(1.0, (df.t.max() - df.t.min()).days / 7)


variantes = {}
for tam in ('todas', 'p75'):
    for filtro in ('sin', 'ma200'):
        for salida in ('3R', '5R', 'movil'):
            variantes[f'{tam}|{filtro}|{salida}'] = (tam, filtro, salida)


def filtrar(df, tam, filtro):
    x = df.dropna(subset=['p75']) if tam == 'p75' else df
    if tam == 'p75':
        x = x[x.r30.abs() >= x.p75]
    if filtro == 'ma200':
        x = x[np.sign(x.r30) == x.ma]
    return x


if __name__ == '__main__':
    validar = '--validar' in sys.argv
    mu = tramo(ev, False)
    tabla = {}
    for nombre, (tam, filtro, salida) in variantes.items():
        op = operaciones(filtrar(mu, tam, filtro), salida)
        tabla[nombre] = stats(op, semanas(mu))
        s = tabla[nombre]
        print(f"{nombre:22s} n={s['n']:4d} /sem={s['por_semana']:.2f} acierto={s['aciertos_pct']:5.1f} R:B={s['rb_medio']} "
              f"Rneto={s['R_medio_neto_exness']:+.3f} t={s['t_neto_exness']:+.2f} meses+={s['meses_positivos_pct']}")
    elegida = max((k for k in tabla if tabla[k]['n'] >= 30), key=lambda k: tabla[k]['R_medio_neto_exness'])
    print('Elegida en la muestra:', elegida)
    if validar:
        tam, filtro, salida = variantes[elegida]
        res = {'variantes_probadas': len(variantes), 'elegida': elegida, 'muestra_todas': tabla}
        for nom, df in (('muestra', mu), ('validacion', tramo(ev, True))):
            op = operaciones(filtrar(df, tam, filtro), salida)
            inv = operaciones(filtrar(df, tam, filtro), salida, invertir=True)
            res[nom] = stats(op, semanas(df))
            res[nom].update(azar(op, df, salida))
            res[nom]['invertida'] = stats(inv, semanas(df))
            print(nom, json.dumps(res[nom], ensure_ascii=False))
        json.dump(res, open(os.path.join(os.path.dirname(__file__), 'h025_resultado.json'), 'w'), ensure_ascii=False, indent=1)
