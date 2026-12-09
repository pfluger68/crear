"""H021 · Tendencia de varios días como filtro de dirección para la sesión de Nueva York (2026-12-09).

Idea: las reglas intradía de continuación/reversión cambian de signo con el régimen (H003, H004, H010, H012, H016,
H017, H020). En lugar de mirar el movimiento de unas horas, aquí la dirección la da la tendencia de varios días
(5, 20 o 60 días hábiles), medida a las 12 UTC; se entra a las 12 UTC (apertura de NY, la franja más volátil, H001)
y se sale al cierre de NY (20 UTC) o a las 12 UTC del día siguiente (24 h). Es "momentum de serie temporal" aplicado
a un plazo de horas: el movimiento esperado de 8-24 h (≈ 50-90 pb) es grande frente al costo.

PAXG 1 h, días hábiles. Variantes (24, elegidas mirando solo la muestra 2021-01 → 2024-06):
  L ∈ {5, 20, 60} días · salida ∈ {20 UTC, 24 h} · filtro ∈ {todos, |z| ≥ 1} · dirección ∈ {seguir, revertir}
  z = retorno de L días / (desviación diaria de los 60 días previos · √L).
Azar: misma hora de entrada y salida y misma dirección, en otros días hábiles del mismo tramo.
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import numpy as np, pandas as pd
import motor

h1 = motor.cargar('1h')
idx, o, c = h1.index, h1.o.values, h1.c.values
n = len(h1)
corte = pd.Timestamp(motor.CORTE, tz='UTC')
C3, CX = motor.ACTIVOS['oro']['costo_pb'], motor.ACTIVOS['oro']['costo_broker']
pos = pd.Series(np.arange(n), index=idx)
dias = sorted(set(idx.normalize()[idx.dayofweek < 5]))


def en(d, hora):
    t = d + pd.Timedelta(hours=hora)
    return int(pos[t]) if t in pos.index else None


filas = []
for d in dias:
    k12, k19, k11 = en(d, 12), en(d, 19), en(d, 11)
    sig = d + pd.Timedelta(days=1)
    k24 = en(sig, 11)
    if None in (k12, k19, k11, k24):
        continue
    filas.append({'d': d, 'k12': k12, 'k19': k19, 'k24': k24, 'p12': c[k11]})
df = pd.DataFrame(filas).set_index('d')
lr = np.log(df.p12).diff()
vol = lr.shift(1).rolling(60, min_periods=40).std()   # solo pasado
for L in (5, 20, 60):
    df[f'r{L}'] = np.log(df.p12 / df.p12.shift(L))
    df[f'z{L}'] = df[f'r{L}'] / (vol * np.sqrt(L))


def simular(L, salida, filtro, direccion):
    ops = []
    for d, r in df.iterrows():
        z = r[f'z{L}']
        if np.isnan(z) or z == 0 or (filtro == 'z1' and abs(z) < 1):
            continue
        s = int(np.sign(z)) * (1 if direccion == 'seguir' else -1)
        e, kf = int(r.k12), int(r.k19 if salida == '20' else r.k24)
        ops.append((d, e, s, s * np.log(c[kf] / o[e]), kf))
    return ops


def stats(r, costo):
    r = np.asarray(r) - costo / 1e4
    if len(r) < 2:
        return {'n': int(len(r))}
    t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))
    return {'n': int(len(r)), 'media_pb': round(r.mean() * 1e4, 2), 't': round(float(t), 2),
            'p': round(float(motor._p_valor(t)), 4), 'aciertos_pct': round(float((r > 0).mean() * 100), 1)}


def bloque(ops):
    r = np.array([x[3] for x in ops])
    return {'n': len(r), 'bruta_pb': round(float(r.mean() * 1e4), 2) if len(r) else None,
            'neta3': stats(r, C3), 'neta_exness': stats(r, CX)}


def azar(ops, reps=300):
    rng = np.random.default_rng(21)
    dl = list(df.index)
    tramo = {d: d >= corte for d in dl}
    real = np.mean([x[3] for x in ops])
    medias = []
    for _ in range(reps):
        rr = []
        for d, e, s, x, kf in ops:
            pool = [q for q in (dl[j] for j in rng.integers(0, len(dl), 8)) if q != d and tramo[q] == tramo[d]]
            q = pool[0] if pool else dl[0]
            rq = df.loc[q]
            ee = int(rq.k12)
            ff = int(rq.k19) if idx[kf].hour == 19 else int(rq.k24)
            rr.append(s * np.log(c[ff] / o[ee]))
        medias.append(np.mean(rr))
    m = np.array(medias)
    return {'azar_media_bruta_pb': round(float(m.mean() * 1e4), 2), 'pct_azar_peor': round(float((m < real).mean() * 100), 1)}


def partir(ops):
    return [x for x in ops if x[0] < corte], [x for x in ops if x[0] >= corte]


def por_anio(ops):
    a = {}
    for x in ops:
        a.setdefault(x[0].year, []).append(x[3])
    return {y: (len(v), round(float(np.mean(v) * 1e4), 1)) for y, v in sorted(a.items())}


if __name__ == '__main__':
    variantes = [(L, s, f, dr) for L in (5, 20, 60) for s in ('20', '24h') for f in ('todos', 'z1') for dr in ('seguir', 'revertir')]
    tabla = {}
    for v in variantes:
        mu, _ = partir(simular(*v))
        b = bloque(mu)
        mitad = len(mu) // 2
        b['mitades_bruta_pb'] = [round(float(np.mean([x[3] for x in mu[:mitad]]) * 1e4), 1),
                                 round(float(np.mean([x[3] for x in mu[mitad:]]) * 1e4), 1)]
        tabla['|'.join(map(str, v))] = b
        print('MUESTRA', v, b['n'], b['bruta_pb'], b['neta_exness'].get('t'), b['mitades_bruta_pb'])
    # elección SOLO con la muestra: mayor t neto con Exness, exigiendo el mismo signo en las dos mitades
    cand = {k: b for k, b in tabla.items() if b['mitades_bruta_pb'][0] > 0 and b['mitades_bruta_pb'][1] > 0}
    cand = cand or tabla
    elegida = max(cand, key=lambda k: cand[k]['neta_exness']['t'])
    L, s, f, dr = elegida.split('|'); L = int(L)
    print('ELEGIDA', elegida)
    ops = simular(L, s, f, dr)
    mu, va = partir(ops)
    inv = simular(L, s, f, 'revertir' if dr == 'seguir' else 'seguir')
    imu, iva = partir(inv)
    res = {'elegida': elegida, 'variantes': len(variantes),
           'muestra': {**bloque(mu), **azar(mu)}, 'validacion': {**bloque(va), **azar(va)},
           'invertida': {'muestra': bloque(imu), 'validacion': bloque(iva)},
           'por_anio': por_anio(ops), 'tabla_muestra': tabla}
    print(json.dumps({k: v for k, v in res.items() if k != 'tabla_muestra'}, indent=1, default=str))
    json.dump(res, open(os.path.join(os.path.dirname(__file__), 'h021_resultado.json'), 'w'), indent=1, default=str)
