"""H020 · Rango asiático (00-07 UTC) con salida al cierre de Nueva York (2026-12-08).

Idea: en el régimen de continuación (desde 2024-07) la ruptura del rango asiático, o el sesgo de la propia sesión
asiática, podría seguir hasta el cierre de Nueva York (20 UTC), con un movimiento esperado mayor que el costo.
H003 ya probó la ruptura del rango asiático en Londres con salida corta; aquí la salida deja correr hasta las 20 UTC.

PAXG 1 h, días hábiles (lunes a viernes). Rango asiático = máximo/mínimo de las velas 00:00-06:00 UTC (cierran a las 07).
Variantes (12, elegidas mirando solo la muestra 2021-01 → 2024-06):
  señal 'ruptura': primera vela de 1 h entre 07 y 11 UTC que CIERRA fuera del rango; entrada en la apertura siguiente.
  señal 'deriva': dirección del movimiento 00→07 UTC si |movimiento| ≥ p50 de los 60 días previos; entrada a las 07.
  dirección: seguir o revertir.
  salida: 16 UTC, 20 UTC, o 20 UTC con stop en el lado opuesto del rango (solo ruptura) / en el extremo asiático (deriva).
Azar: misma hora de entrada y de salida, misma dirección, en otros días del mismo tramo.
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import numpy as np, pandas as pd
import motor

h1 = motor.cargar('1h')
idx, o, hi, lo, c = h1.index, h1.o.values, h1.h.values, h1.l.values, h1.c.values
n = len(h1)
corte = pd.Timestamp(motor.CORTE, tz='UTC')
C3, CX = motor.ACTIVOS['oro']['costo_pb'], motor.ACTIVOS['oro']['costo_broker']
pos = pd.Series(np.arange(n), index=idx)
dias = sorted(set(idx.normalize()[idx.dayofweek < 5]))


def en(d, hora):
    t = d + pd.Timedelta(hours=hora)
    return int(pos[t]) if t in pos.index else None


# datos por día: rango asiático, deriva y posiciones de las velas clave
info = []
for d in dias:
    ks = [en(d, h) for h in range(0, 7)]
    if any(k is None for k in ks):
        continue
    i16, i19, i20 = en(d, 15), en(d, 19), en(d, 20)
    if i16 is None or i19 is None or i20 is None:
        continue
    H, L = hi[ks].max(), lo[ks].min()
    info.append({'d': d, 'k0': ks[0], 'k7': ks[-1] + 1, 'H': H, 'L': L,
                 'deriva': np.log(c[ks[-1]] / o[ks[0]]), 'i16': i16, 'i19': i19})
df = pd.DataFrame(info).set_index('d')
df['umbral'] = df.deriva.abs().shift(1).rolling(60, min_periods=40).quantile(0.5)


def senales(tipo):
    """Devuelve lista de (dia, i_entrada, lado, stop_precio)."""
    out = []
    for d, r in df.iterrows():
        if tipo == 'ruptura':
            for h in range(7, 12):
                k = en(d, h)
                if k is None:
                    continue
                if c[k] > r.H:
                    out.append((d, k + 1, 1, r.L)); break
                if c[k] < r.L:
                    out.append((d, k + 1, -1, r.H)); break
        else:
            if np.isnan(r.umbral) or abs(r.deriva) < r.umbral or r.deriva == 0:
                continue
            s = 1 if r.deriva > 0 else -1
            out.append((d, int(r.k7), s, r.L if s > 0 else r.H))
    return out


def operar(e, s, k_fin, stop=None):
    """Entrada en la apertura de e, salida al cierre de k_fin; stop opcional (precio)."""
    if e > k_fin:
        return None
    p = o[e]
    if stop is not None:
        for k in range(e, k_fin + 1):
            if (s > 0 and lo[k] <= stop) or (s < 0 and hi[k] >= stop):
                return s * np.log(stop / p)
    return s * np.log(c[k_fin] / p)


def simular(tipo, direccion, salida):
    ops = []
    for d, e, lado, stop in senales(tipo):
        r = df.loc[d]
        s = lado if direccion == 'seguir' else -lado
        k_fin = int(r.i16) if salida == '16' else int(r.i19)
        st = None
        if salida == '20stop':
            st = stop if direccion == 'seguir' else (r.H if s < 0 else r.L) + (s * 0)  # revertir: stop al otro lado
            if direccion == 'revertir':
                # al revertir una ruptura alcista se vende; el stop va por encima del máximo de la vela de entrada
                st = (max(hi[e - 1], r.H) if s < 0 else min(lo[e - 1], r.L))
                st = st * (1 + 0.0005 * (-s))
        x = operar(e, s, k_fin, st)
        if x is not None:
            ops.append((d, e, s, x, k_fin))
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
    """Misma hora de entrada y de salida y misma dirección, en otros días hábiles del mismo tramo (sin stop)."""
    rng = np.random.default_rng(13)
    dl = list(df.index)
    tramo = {d: d >= corte for d in dl}
    medias = []
    for _ in range(reps):
        rr = []
        for d, e, s, x, kf in ops:
            pool = [q for q in (dl[j] for j in rng.integers(0, len(dl), 8)) if q != d and tramo[q] == tramo[d]]
            q = pool[0] if pool else dl[0]
            he, hf = idx[e].hour, idx[kf].hour
            ee, ff = en(q, he), en(q, hf)
            if ee is None or ff is None or ee > ff:
                continue
            rr.append(s * np.log(c[ff] / o[ee]))
        medias.append(np.mean(rr))
    real = np.mean([x[3] for x in ops])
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
    variantes = []
    for tipo in ('ruptura', 'deriva'):
        for direccion in ('seguir', 'revertir'):
            for salida in ('16', '20', '20stop'):
                ops = simular(tipo, direccion, salida)
                m, _ = partir(ops)
                b = bloque(m)
                mitad = pd.Timestamp('2022-10-01', tz='UTC')
                m1 = [x[3] for x in m if x[0] < mitad]; m2 = [x[3] for x in m if x[0] >= mitad]
                variantes.append({'tipo': tipo, 'dir': direccion, 'salida': salida, 'muestra': b,
                                  'mitades_bruta_pb': [round(np.mean(m1) * 1e4, 1), round(np.mean(m2) * 1e4, 1)]})
                print(f'{tipo:8s} {direccion:8s} {salida:7s} n={b["n"]:4d} bruta {b["bruta_pb"]:6.2f} '
                      f't3 {b["neta3"].get("t")} mitades {variantes[-1]["mitades_bruta_pb"]}')
    mejor = max(variantes, key=lambda v: v['muestra']['neta3'].get('t', -99))
    print('ELEGIDA en muestra:', mejor['tipo'], mejor['dir'], mejor['salida'])
    if len(sys.argv) > 1 and sys.argv[1] == 'validar':
        ops = simular(mejor['tipo'], mejor['dir'], mejor['salida'])
        m, v = partir(ops)
        inv = simular(mejor['tipo'], 'revertir' if mejor['dir'] == 'seguir' else 'seguir', mejor['salida'])
        im, iv = partir(inv)
        res = {'elegida': {k: mejor[k] for k in ('tipo', 'dir', 'salida')},
               'muestra': bloque(m), 'validacion': bloque(v),
               'azar_muestra': azar(m), 'azar_validacion': azar(v),
               'invertida': {'muestra': bloque(im), 'validacion': bloque(iv)},
               'por_anio_bruta_pb': por_anio(ops), 'variantes': variantes}
        print(json.dumps({k: res[k] for k in res if k != 'variantes'}, ensure_ascii=False, indent=1, default=str))
        json.dump(res, open(os.path.join(os.path.dirname(__file__), 'h020_resultado.json'), 'w'), ensure_ascii=False,
                  indent=1, default=str)
