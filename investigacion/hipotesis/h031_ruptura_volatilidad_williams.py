"""H031: ruptura de volatilidad de Larry Williams (T5) con R:B alto, intradía (oro).

Idea (2026-12-21): T5 de ideas_traders.md, nunca probada en el oro. Pocas entradas al día (como mucho una), con
orden stop fuera de la apertura y objetivo de 3R o stop móvil.
- Apertura de referencia: 00 UTC o 07 UTC (Londres), solo lunes a viernes. PAXG 1 h.
- Rango de ayer R = máx - mín del día UTC anterior (día hábil).
- Niveles: apertura + k·R (compra stop) y apertura - k·R (venta stop), k = 0,5 o 0,8. Opera el primero que se
  toque antes de las 20 UTC; el otro se cancela. Si la vela abre más allá del nivel, entra a la apertura de esa vela.
- Stop: en la apertura del día (riesgo = k·R) o a mitad de camino (riesgo = k·R/2). Riesgo mínimo 10 pb.
- Salida: objetivo 3R o stop móvil (a 1R el stop pasa a la entrada y luego sigue a 1R del mejor cierre de 1 h);
  máximo 24 h desde la entrada. En la vela de entrada solo cuenta el stop si el cierre lo cruza (la primera versión
  contaba cualquier mínimo de esa vela, aunque fuera anterior a la entrada: sesgo corregido antes de validar);
  stop y objetivo en la misma vela: cuenta el stop.
Rejilla: 2 aperturas x 2 k x 2 stops x 2 salidas = 16 variantes. Se elige UNA mirando solo la muestra
(2021-01 -> 2024-06) por R medio neto Exness con n >= 30 y mismo signo en las dos mitades; la validación se mira
una vez (--validar).
Azar: misma dirección, misma distancia de stop y misma geometría, entrando a la apertura de la misma hora de otro
día hábil al azar del mismo tramo (200 repeticiones), sin mirar el futuro. Invertida: lado contrario, misma
distancia de stop y objetivo (entrando al mismo precio).
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
import motor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h026_swing_tendencia5_estructura import stats, tramo, semanas, h1, o, h, l, c, idx, pos, CB

HORAS = 24
d1 = motor.cargar('1d')
d1 = d1[d1.index.dayofweek < 5]
d1.index = d1.index.normalize()


def simular_desde(e, ent, lado, riesgo, salida, primera_completa=False):
    """Entra en la vela e al precio ent. Si primera_completa es False, la vela e solo revisa el stop."""
    stop = ent * (1 - lado * riesgo)
    k = 3 if salida == '3R' else None
    obj = ent * (1 + lado * k * riesgo) if k else None
    mejor = ent
    fin = min(e + HORAS - 1, len(o) - 1)
    for j in range(e, fin + 1):
        if j == e and not primera_completa:
            # no se sabe si el máximo/mínimo vino antes o después de entrar: en esta vela solo cuenta el stop si el
            # cierre lo cruza (pasó después de entrar) y nunca el objetivo
            if (lado == 1 and c[j] <= stop) or (lado == -1 and c[j] >= stop):
                return lado * (stop / ent - 1) / riesgo
            if salida == 'movil':
                mejor = max(mejor, c[j]) if lado == 1 else min(mejor, c[j])
            continue
        if (lado == 1 and l[j] <= stop) or (lado == -1 and h[j] >= stop):
            return lado * (stop / ent - 1) / riesgo
        if obj is not None and ((lado == 1 and h[j] >= obj) or (lado == -1 and l[j] <= obj)):
            return float(k)
        if salida == 'movil':
            mejor = max(mejor, c[j]) if lado == 1 else min(mejor, c[j])
            if lado * (mejor / ent - 1) / riesgo >= 1:
                nuevo = mejor * (1 - lado * riesgo)
                stop = max(stop, nuevo, ent) if lado == 1 else min(stop, nuevo, ent)
    return lado * (c[fin] / ent - 1) / riesgo


# Eventos: por día hábil, la apertura y el disparo de cada variante (apertura, k)
dias = list(d1.index)
eventos = []
for i in range(1, len(dias)):
    d, prev = dias[i], dias[i - 1]
    if (d - prev).days > 4:
        continue
    Rg = d1.h.iloc[i - 1] - d1.l.iloc[i - 1]
    for ha in (0, 7):
        ea = pos.get(d + pd.Timedelta(hours=ha))
        e20 = pos.get(d + pd.Timedelta(hours=20))
        if ea is None or e20 is None:
            continue
        ap = o[ea]
        for kk in (0.5, 0.8):
            up, dn = ap + kk * Rg, ap - kk * Rg
            for j in range(ea, e20):
                tu, td = h[j] >= up, l[j] <= dn
                if tu and td:
                    break  # vela ambigua: no se opera
                if tu or td:
                    lado = 1 if tu else -1
                    nivel = up if tu else dn
                    ent = max(o[j], nivel) if lado == 1 else min(o[j], nivel)
                    eventos.append(dict(t=idx[j], dia=d, ha=ha, k=kk, e=j, lado=lado, ent=ent, ap=ap,
                                        hora=idx[j].hour))
                    break
EV = pd.DataFrame(eventos)


def operaciones(sub, ha, kk, st, salida, invertir=False):
    out = []
    for r in sub[(sub.ha == ha) & (sub.k == kk)].itertuples():
        dist = abs(r.ent - r.ap) / r.ent * (1 if st == 'apertura' else 0.5)
        if dist < 0.001 or r.e + HORAS >= len(o):
            continue
        lado = -r.lado if invertir else r.lado
        out.append(dict(t=r.t, R=simular_desde(r.e, r.ent, lado, dist, salida), riesgo_pb=dist * 1e4,
                        e=r.e, lado=lado, riesgo=dist, hora=r.hora))
    return pd.DataFrame(out)


def azar(op, sub, salida, rep=200, semilla=7):
    """Otro día hábil al azar del tramo, a la misma hora de entrada, entrando a la apertura de esa vela."""
    rng = np.random.default_rng(semilla)
    dias_t = sorted(set(sub.dia))
    medias = []
    for _ in range(rep):
        Rs = []
        for r in op.itertuples():
            d = dias_t[rng.integers(len(dias_t))]
            e = pos.get(d + pd.Timedelta(hours=int(r.hora)))
            if e is None or e + HORAS >= len(o):
                continue
            Rs.append(simular_desde(e, o[e], r.lado, r.riesgo, salida, primera_completa=True) - CB / r.riesgo_pb)
        medias.append(np.mean(Rs))
    medias = np.array(medias)
    return {'R_medio_neto_azar': round(float(medias.mean()), 3), 'p95_azar': round(float(np.percentile(medias, 95)), 3)}


variantes = {f'{ha:02d}h|k{kk}|stop_{st}|{s}': (ha, kk, st, s) for ha in (0, 7) for kk in (0.5, 0.8)
             for st in ('apertura', 'mitad') for s in ('3R', 'movil')}

if __name__ == '__main__':
    validar = '--validar' in sys.argv
    mu = tramo(EV, False)
    mitad = mu.t.iloc[len(mu) // 2]
    tabla = {}
    for nombre, (ha, kk, st, s) in variantes.items():
        op = operaciones(mu, ha, kk, st, s)
        sm = stats(op, semanas(mu))
        if sm['n']:
            Rn = op.R - CB / op.riesgo_pb
            sm['mitades'] = [round(float(Rn[op.t < mitad].mean()), 3), round(float(Rn[op.t >= mitad].mean()), 3)]
        tabla[nombre] = sm
        print(f"{nombre:28s} n={sm['n']:4d} /sem={sm.get('por_semana', 0):.2f} ac={sm.get('aciertos_pct')} "
              f"R:B={sm.get('rb_medio')} Rneto={sm.get('R_medio_neto_exness', 0):+.3f} t={sm.get('t_neto_exness', 0):+.2f} "
              f"stop={sm.get('stop_medio_pb')} meses+={sm.get('meses_positivos_pct')} mitades={sm.get('mitades')}")
    ok = [k for k in tabla if tabla[k]['n'] >= 30 and np.sign(tabla[k]['mitades'][0]) == np.sign(tabla[k]['mitades'][1])]
    elegida = max(ok or [k for k in tabla if tabla[k]['n'] >= 30], key=lambda k: tabla[k]['R_medio_neto_exness'])
    print('Elegida en la muestra:', elegida)
    if validar:
        ha, kk, st, s = variantes[elegida]
        res = {'variantes_probadas': len(variantes), 'elegida': elegida, 'muestra_todas': tabla}
        for nom, df in (('muestra', mu), ('validacion', tramo(EV, True))):
            op = operaciones(df, ha, kk, st, s)
            res[nom] = stats(op, semanas(df))
            res[nom].update(azar(op, df, s))
            res[nom]['invertida'] = stats(operaciones(df, ha, kk, st, s, invertir=True), semanas(df))
            yr = pd.Series(op.R.values - CB / op.riesgo_pb.values, index=pd.DatetimeIndex(op.t).year)
            res[nom]['R_neto_por_anio'] = {int(k): round(float(v), 3) for k, v in yr.groupby(level=0).mean().items()}
            print(nom, json.dumps(res[nom], ensure_ascii=False))
        json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h031_resultado.json'), 'w'),
                  ensure_ascii=False, indent=1)
