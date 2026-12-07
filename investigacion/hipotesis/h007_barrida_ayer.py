"""H007 · Barrida de liquidez del máximo/mínimo de ayer, como señal de 1 día (2026-12-07).

Evento (PAXG 1 h, días hábiles): la primera vela de 1 h del día D, dentro de una ventana horaria, cuyo máximo supera
el máximo del día anterior (00-24 UTC) y que CIERRA de nuevo por debajo de él (barrida con rechazo en la misma vela).
Simétrico para el mínimo. Si en el mismo día ocurren las dos, se toma solo la primera.

Variantes (12, elegidas mirando solo la muestra 2021-01 → 2024-06):
  dirección: 'revertir' (operar contra la barrida: vender tras barrer el máximo) o 'seguir' (a favor).
  ventana: Londres (07-11 UTC) o Nueva York (12-19 UTC).
  salida: 8 velas, 24 velas, o stop/objetivo (stop en el extremo de la vela de la barrida, objetivo 2 R, máximo 24 h).
Entrada en la apertura de la vela siguiente. Sin solapar operaciones.
Azar: misma hora de entrada, días distintos del mismo tramo, misma dirección y la misma distancia de stop en pb.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import numpy as np, pandas as pd
import motor

h1 = motor.cargar('1h')
idx, o, hi, lo, c = h1.index, h1.o.values, h1.h.values, h1.l.values, h1.c.values
n = len(h1)
corte = pd.Timestamp(motor.CORTE, tz='UTC')
C3, CX = motor.ACTIVOS['oro']['costo_pb'], motor.ACTIVOS['oro']['costo_broker']

dia = idx.normalize()
dd = h1.groupby(dia).agg(H=('h', 'max'), L=('l', 'min'), N=('c', 'size'))
dd = dd[dd.N >= 20]
prevH = pd.Series(dd.H.shift(1).values, index=dd.index)
prevL = pd.Series(dd.L.shift(1).values, index=dd.index)
# el "día anterior" de un lunes es el viernes (se saltan sábado y domingo, que PAXG cotiza con poca liquidez)
habil = dd.index[dd.index.dayofweek < 5]
prevH = pd.Series(dd.H.loc[habil].shift(1).values, index=habil)
prevL = pd.Series(dd.L.loc[habil].shift(1).values, index=habil)

VENTANAS = {'londres': (7, 11), 'nyc': (12, 19)}


def eventos(ventana):
    a, b = VENTANAS[ventana]
    ev, lado, stop = [], [], []   # lado = dirección de la barrida (+1 barrió el máximo, -1 el mínimo)
    visto = set()
    for i in range(n - 26):
        t = idx[i]
        d = dia[i]
        if t.dayofweek >= 5 or not (a <= t.hour <= b) or d in visto or d not in prevH.index:
            continue
        pH, pL = prevH[d], prevL[d]
        if np.isnan(pH):
            continue
        if hi[i] > pH and c[i] < pH:
            visto.add(d); ev.append(i); lado.append(1); stop.append(hi[i])
        elif lo[i] < pL and c[i] > pL:
            visto.add(d); ev.append(i); lado.append(-1); stop.append(lo[i])
    return np.array(ev), np.array(lado), np.array(stop)


def operar(i, s, salida, stop_dist):
    """Opera en dirección s desde la apertura de i+1. Devuelve (retorno log bruto, índice de salida)."""
    e = o[i + 1]
    if salida in (8, 24):
        k = i + salida
        return s * np.log(c[k] / e), k
    st = e * (1 - s * stop_dist)
    tg = e * (1 + s * 2 * stop_dist)
    for k in range(i + 1, i + 25):
        if (s > 0 and lo[k] <= st) or (s < 0 and hi[k] >= st):
            return s * np.log(st / e), k
        if (s > 0 and hi[k] >= tg) or (s < 0 and lo[k] <= tg):
            return s * np.log(tg / e), k
    return s * np.log(c[i + 24] / e), i + 24


def simular(ventana, direccion, salida):
    ev, lado, stp = eventos(ventana)
    out, fin = [], -1
    for i, l, sv in zip(ev, lado, stp):
        if i + 1 <= fin:
            continue
        s = -l if direccion == 'revertir' else l
        e = o[i + 1]
        dist = abs(sv - e) / e if direccion == 'revertir' else abs(e - (lo[i] if l > 0 else hi[i])) / e
        dist = max(dist, 0.0008)  # mínimo 8 pb de stop
        r, k = operar(i, s, salida, dist)
        fin = k
        out.append((i, s, r, dist))
    return out


def stats(r, costo):
    r = np.asarray(r) - costo / 1e4
    if len(r) < 2:
        return {'n': int(len(r))}
    t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))
    return {'n': int(len(r)), 'media_pb': round(r.mean() * 1e4, 2), 't': round(float(t), 2),
            'p': round(float(motor._p_valor(t)), 4), 'aciertos_pct': round(float((r > 0).mean() * 100), 1)}


def bloque(ops):
    r = np.array([x[2] for x in ops])
    return {'n': len(r), 'bruta_pb': round(float(r.mean() * 1e4), 2) if len(r) else None,
            'neta3': stats(r, C3), 'neta_exness': stats(r, CX)}


laboral = np.flatnonzero((idx.dayofweek < 5) & (np.arange(n) < n - 26))
en_v_all = idx >= corte


def azar(ops, salida, reps=300):
    """Mismas horas, direcciones y stops, en velas de otros días del mismo tramo."""
    rng = np.random.default_rng(11)
    medias = []
    pools = {}
    for (i, s, r, dist) in ops:
        key = (idx[i].hour, bool(en_v_all[i]))
        if key not in pools:
            pools[key] = laboral[(idx[laboral].hour == key[0]) & (en_v_all[laboral] == key[1])]
    for _ in range(reps):
        rr = []
        for (i, s, r, dist) in ops:
            p = pools[(idx[i].hour, bool(en_v_all[i]))]
            q = rng.choice(p)
            while dia[q] == dia[i]:
                q = rng.choice(p)
            rr.append(operar(q, s, salida, dist)[0])
        medias.append(np.mean(rr))
    real = np.mean([x[2] for x in ops])
    m = np.array(medias)
    return {'azar_media_bruta_pb': round(float(m.mean() * 1e4), 2), 'azar_p95_pb': round(float(np.percentile(m, 95) * 1e4), 2),
            'pct_azar_peor': round(float((m < real).mean() * 100), 1)}


def partir(ops):
    m = [x for x in ops if idx[x[0]] < corte]
    v = [x for x in ops if idx[x[0]] >= corte]
    return m, v


if __name__ == '__main__':
    tabla = []
    for ventana in VENTANAS:
        for direccion in ('revertir', 'seguir'):
            for salida in (8, 24, 'stop2R'):
                ops = simular(ventana, direccion, salida)
                m, _ = partir(ops)
                b = bloque(m)
                tabla.append((ventana, direccion, salida, b))
                print(f'{ventana:8s} {direccion:8s} {str(salida):6s} muestra n={b["n"]:4d} bruta {b["bruta_pb"]:7.2f} '
                      f'neta3 t {b["neta3"].get("t")}')
    # elección: mayor t neto con 3 pb en la muestra
    mejor = max(tabla, key=lambda x: x[3]['neta3'].get('t', -99))
    ventana, direccion, salida, _ = mejor
    print('ELEGIDA', ventana, direccion, salida)
    ops = simular(ventana, direccion, salida)
    m, v = partir(ops)
    # muestra partida en dos
    mitad = pd.Timestamp('2022-10-01', tz='UTC')
    m1 = [x for x in m if idx[x[0]] < mitad]; m2 = [x for x in m if idx[x[0]] >= mitad]
    inv = [(i, -s, -r, d) for (i, s, r, d) in ops]
    im, iv = partir(inv)
    por_anio = {}
    for x in ops:
        y = str(idx[x[0]].year)
        por_anio.setdefault(y, []).append(x[2])
    det = {
        'muestra': bloque(m), 'validacion': bloque(v),
        'muestra_mitades': {'2021-01→2022-09': bloque(m1), '2022-10→2024-06': bloque(m2)},
        'invertida': {'muestra': bloque(im), 'validacion': bloque(iv)},
        'azar': {'muestra': azar(m, salida), 'validacion': azar(v, salida)},
        'por_anio': {y: {'n': len(r), 'bruta_pb': round(float(np.mean(r) * 1e4), 1)} for y, r in sorted(por_anio.items())},
    }
    import json
    print(json.dumps(det, ensure_ascii=False, indent=1))
    res = {'costo_pb': C3, 'muestra': stats([x[2] for x in m], C3), 'validacion': stats([x[2] for x in v], C3),
           'total': stats([x[2] for x in ops], C3), 'variantes_probadas': len(tabla),
           'elegida': {'ventana': ventana, 'direccion': direccion, 'salida': salida}, 'detalle': det,
           'tabla_muestra': [{'ventana': a, 'direccion': b_, 'salida': s_, 'n': d['n'], 'bruta_pb': d['bruta_pb'],
                              't_neta3': d['neta3'].get('t')} for a, b_, s_, d in tabla]}
    json.dump(res, open(os.environ.get('H007_OUT', '/dev/null'), 'w'), ensure_ascii=False, indent=1)
