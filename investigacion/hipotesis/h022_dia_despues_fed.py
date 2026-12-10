"""H022 · El día después de la Fed, y los "shocks" de la tarde de Nueva York (2026-12-10).

Idea: la decisión de la Fed (14:00 hora de Nueva York → 18 UTC en verano, 19 UTC en invierno) mueve mucho el oro
a última hora, cuando Europa ya cerró. ¿El día siguiente continúa la reacción (la digiere Asia/Londres/NY) o la
revierte? El movimiento esperado de un día entero (≈ 100 pb) es grande frente al costo de Exness (0,5 pb).
Como con la Fed sola hay pocos casos (≈ 28 en la muestra), se prueba también la versión general: cualquier día
hábil con un movimiento extremo de 17 a 21 UTC (|m| ≥ p90 de los 60 días previos), que incluye la Fed, actas,
discursos y noticias de última hora.

PAXG 1 h. Reacción: apertura de la vela de 17 UTC (o la de la decisión, si es más tarde) → cierre de la vela de
20 UTC (21:00 UTC). Operación al día hábil siguiente: entrada en la apertura de 00 UTC o de 12 UTC, salida al cierre
de la vela de 19 UTC (20:00 UTC). Seguir o revertir. 8 variantes (2 grupos × 2 entradas × 2 direcciones,
4 pares espejo), elegidas mirando solo la muestra 2021-01 → 2024-06.
Azar: mismas horas y misma dirección en otros días hábiles del mismo tramo (no el mismo día).
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import numpy as np, pandas as pd
import motor

FOMC = """2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14
2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13
2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18 2024-11-07 2024-12-18
2025-01-29 2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 2025-10-29 2025-12-10
2026-01-28 2026-03-18 2026-04-29 2026-06-17 2026-07-29 2026-09-16 2026-10-28 2026-12-09""".split()

h1 = motor.cargar('1h')
idx, o, c, hi, lo = h1.index, h1.o.values, h1.c.values, h1.h.values, h1.l.values
pos = pd.Series(np.arange(len(h1)), index=idx)
corte = pd.Timestamp(motor.CORTE, tz='UTC')
C3, CX = motor.ACTIVOS['oro']['costo_pb'], motor.ACTIVOS['oro']['costo_broker']
dias = sorted(set(idx.normalize()[idx.dayofweek < 5]))
sig_dia = {d: dias[i + 1] for i, d in enumerate(dias[:-1])}


def en(d, hora):
    t = d + pd.Timedelta(hours=hora)
    return int(pos[t]) if t in pos.index else None


def hora_fed(d):
    return pd.Timestamp(d.strftime('%Y-%m-%d') + ' 14:00', tz='America/New_York').tz_convert('UTC').hour


# reacción de 17 → 21 UTC de cada día hábil, y umbral p90 de los 60 días previos (solo pasado)
filas = []
for d in dias:
    a, b = en(d, 17), en(d, 20)
    if a is None or b is None or d not in sig_dia:
        continue
    filas.append({'d': d, 'm': np.log(c[b] / o[a])})
R = pd.DataFrame(filas).set_index('d')
R['p90'] = R.m.abs().shift(1).rolling(60, min_periods=40).quantile(0.9)
fomc = {pd.Timestamp(x, tz='UTC') for x in FOMC}


def chequeo_volatilidad():
    """La vela de la decisión debe ser mucho más grande que la misma hora de otros días."""
    ratios = []
    for d in sorted(fomc):
        k = en(d, hora_fed(d))
        if k is None:
            continue
        otros = [en(x, hora_fed(d)) for x in dias if abs((x - d).days) <= 45 and x not in fomc]
        otros = [x for x in otros if x is not None]
        ratios.append((hi[k] - lo[k]) / np.median([hi[x] - lo[x] for x in otros]))
    return round(float(np.median(ratios)), 2), len(ratios)


def operacion(d, s, entrada):
    n = sig_dia[d]
    e, f = en(n, entrada), en(n, 19)
    if e is None or f is None:
        return None
    return (n, e, s, s * np.log(c[f] / o[e]), f)


def simular(grupo, entrada, direccion):
    ops = []
    for d, r in R.iterrows():
        if grupo == 'fed':
            if d not in fomc:
                continue
            k = en(d, hora_fed(d)); b = en(d, 20)
            m = np.log(c[b] / o[min(k, en(d, 17))]) if k is not None else r.m
        else:
            if np.isnan(r.p90) or abs(r.m) < r.p90:
                continue
            m = r.m
        if m == 0:
            continue
        s = int(np.sign(m)) * (1 if direccion == 'seguir' else -1)
        op = operacion(d, s, entrada)
        if op:
            ops.append(op)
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


def azar(ops, entrada, veces=2000):
    """Misma hora de entrada/salida y misma dirección, en otros días hábiles del mismo tramo (nunca el día real)."""
    if not ops:
        return {}
    rng = np.random.default_rng(11)
    tramo_val = ops[0][0] >= corte
    reales = {x[0] for x in ops}
    cand = [d for d in dias if (d >= corte) == tramo_val and d not in reales and d.year >= 2021]
    rets = {}
    for d in cand:
        e, f = en(d, entrada), en(d, 19)
        if e is not None and f is not None:
            rets[d] = np.log(c[f] / o[e])
    cand = list(rets)
    lados = np.array([x[2] for x in ops])
    real = np.mean([x[3] for x in ops])
    medias = [np.mean(lados * np.array([rets[cand[i]] for i in rng.integers(0, len(cand), len(ops))]))
              for _ in range(veces)]
    return {'azar_media_pb': round(float(np.mean(medias) * 1e4), 2),
            'real_supera_azar_pct': round(float(np.mean(np.array(medias) < real) * 100), 1)}


def partir(ops):
    return [x for x in ops if x[0] < corte], [x for x in ops if x[0] >= corte]


def por_anio(ops):
    a = {}
    for x in ops:
        a.setdefault(x[0].year, []).append(x[3])
    return {y: (len(v), round(float(np.mean(v) * 1e4), 1)) for y, v in sorted(a.items())}


if __name__ == '__main__':
    print('volatilidad de la vela de la Fed (mediana de veces el rango normal, n):', chequeo_volatilidad())
    variantes = [(g, e, dr) for g in ('fed', 'shock') for e in (0, 12) for dr in ('seguir', 'revertir')]
    tabla = {}
    for v in variantes:
        mu, _ = partir(simular(*v))
        b = bloque(mu)
        mitad = len(mu) // 2
        b['mitades_bruta_pb'] = [round(float(np.mean([x[3] for x in mu[:mitad]]) * 1e4), 1),
                                 round(float(np.mean([x[3] for x in mu[mitad:]]) * 1e4), 1)]
        tabla['|'.join(map(str, v))] = b
        print('MUESTRA', v, b['n'], b['bruta_pb'], b['neta_exness'].get('t'), b['mitades_bruta_pb'])
    # elección SOLO con la muestra: mayor t neto con Exness, con el mismo signo positivo en las dos mitades
    cand = {k: b for k, b in tabla.items() if b['mitades_bruta_pb'][0] > 0 and b['mitades_bruta_pb'][1] > 0} or tabla
    elegida = max(cand, key=lambda k: cand[k]['neta_exness']['t'])
    g, e, dr = elegida.split('|'); e = int(e)
    print('ELEGIDA', elegida)
    ops = simular(g, e, dr)
    mu, va = partir(ops)
    imu, iva = partir(simular(g, e, 'revertir' if dr == 'seguir' else 'seguir'))
    res = {'elegida': elegida, 'variantes': len(variantes), 'volatilidad_fed': chequeo_volatilidad(),
           'muestra': {**bloque(mu), **azar(mu, e)}, 'validacion': {**bloque(va), **azar(va, e)},
           'invertida': {'muestra': bloque(imu), 'validacion': bloque(iva)},
           'por_anio': por_anio(ops), 'tabla_muestra': tabla}
    # la Fed de ayer (09-12): reacción y señal de hoy según cada grupo
    d = pd.Timestamp('2026-12-09', tz='UTC')
    k, b = en(d, hora_fed(d)), en(d, 20)
    if k is not None and b is not None:
        res['fed_2026_12_09'] = {'hora_decision_utc': hora_fed(d), 'reaccion_pb': round(float(np.log(c[b] / o[min(k, en(d, 17))]) * 1e4), 1),
                                 'shock_p90_pb': round(float(R.p90.get(d, np.nan) * 1e4), 1) if d in R.index else None}
    print(json.dumps({k: v for k, v in res.items() if k != 'tabla_muestra'}, indent=1, default=str))
    json.dump(res, open(os.path.join(os.path.dirname(__file__), 'h022_resultado.json'), 'w'), indent=1, default=str)
