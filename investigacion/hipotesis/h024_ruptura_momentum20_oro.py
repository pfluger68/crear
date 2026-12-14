"""H024 · Réplica en el oro de B027 (BTC): ruptura del máximo/mínimo de ayer A FAVOR del momentum de 20 días,
salidas 2R / 3R / 5R / stop móvil (ideas T1 + T2/T3 de ideas_traders.md).

Reglas fijadas de antemano = las de B027, sin ajustar nada al oro, salvo lo que impone el mercado (CFD cerrado el fin de semana):
  - Contexto diario solo con días hábiles (lunes a viernes) de PAXG; el "ayer" del lunes es el viernes.
    Momentum = retorno de 20 días hábiles; ATR14 diario; SMA200 de días hábiles. Todo hasta el cierre de AYER.
  - F_T3: mom20 > 0 → solo largos (orden stop en el máximo de ayer); < 0 → solo cortos (mínimo de ayer).
    F_T23: además, del lado correcto de la SMA200.
  - Entrada activa de 00 a 24 UTC del día hábil; relleno en max(apertura, nivel) en velas de 1 h. Una por día.
  - Stop: 0,5 × ATR14 diario. Salidas 2R / 3R / 5R / móvil (a 1R pasa a la entrada y sigue a 1 stop); máx. 48 h,
    y cierre forzado el viernes a las 20 UTC (antes del cierre del CFD; sin fin de semana). Stop primero si ambos en la vela.
Variantes: 2 filtros × 4 salidas = 8. Se elige con la muestra (2021 → 2024-06; R neto Exness, desempate meses +);
la validación (2024-07 → hoy) se mira una vez. Costos: 3 pb (prudente) y Exness (0,5 pb).
Azar sin mirar el futuro: misma geometría en una vela de 1 h al azar de otro día hábil del mismo tramo. Invertida: contra el momentum.
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np, pandas as pd
import motor
motor.usar("oro")

COSTO = motor.ACTIVOS['oro']['costo_pb']
BROKER = motor.ACTIVOS['oro']['costo_broker']
MAX_H = 48
SALIDAS = ['2R', '3R', '5R', 'movil']
FILTROS = ['T3', 'T23']
RNG = np.random.default_rng(24)
VIERNES = None  # índice de la vela del viernes 19 UTC (sale a su cierre, 20 UTC) de la semana de cada vela


def preparar_viernes(h1):
    global VIERNES
    idx = h1.index
    sem_fin = (idx.normalize() + pd.to_timedelta(4 - idx.dayofweek, unit='D') + pd.Timedelta(hours=19))
    pos = idx.searchsorted(sem_fin, side='right') - 1
    VIERNES = np.where(idx.dayofweek <= 4, pos, -1)


def contexto(d1):
    d = d1[d1.index.dayofweek < 5].copy()
    pc = d['c'].shift(1)
    tr = pd.concat([d['h'] - d['l'], (d['h'] - pc).abs(), (d['l'] - pc).abs()], axis=1).max(axis=1)
    d['atr'] = tr.rolling(14).mean()
    d['sma200'] = d['c'].rolling(200).mean()
    d['mom20'] = d['c'] / d['c'].shift(20) - 1
    # todo con el cierre de AYER para operar HOY
    return d[['h', 'l', 'c', 'atr', 'sma200', 'mom20']].shift(1).dropna()


def simular(H, L, C, i0, lado, entrada, riesgo, salida):
    """Recorre velas de 1 h desde i0 (la vela de entrada incluida). Devuelve (pnl en precio, horas, cruza_noche)."""
    stop = entrada - lado * riesgo
    obj = None if salida == 'movil' else entrada + lado * riesgo * float(salida[0])
    mejor = entrada
    n = len(C)
    fin = min(i0 + MAX_H, n - 1)
    lim = VIERNES[i0]
    if lim >= 0:
        fin = min(fin, lim)
    for j in range(i0, fin + 1):
        hi, lo = H[j], L[j]
        # stop primero (conservador)
        if (lado == 1 and lo <= stop) or (lado == -1 and hi >= stop):
            return lado * (stop - entrada), j - i0 + 1
        if obj is not None and ((lado == 1 and hi >= obj) or (lado == -1 and lo <= obj)):
            return lado * (obj - entrada), j - i0 + 1
        if salida == 'movil':
            mejor = max(mejor, hi) if lado == 1 else min(mejor, lo)
            if lado * (mejor - entrada) >= riesgo:
                nuevo = mejor - lado * riesgo
                stop = max(stop, nuevo) if lado == 1 else min(stop, nuevo)
    return lado * (C[fin] - entrada), fin - i0 + 1


def operaciones(h1, ctx, filtro, salida, invertida=False):
    H, L, O, C = (h1[k].to_numpy() for k in 'hloc')
    idx = h1.index
    dias = idx.normalize()
    ops = []
    for dia, row in ctx.iterrows():
        tend = 1 if row['mom20'] > 0 else -1
        if filtro == 'T23' and ((tend == 1 and row['c'] < row['sma200']) or (tend == -1 and row['c'] > row['sma200'])):
            continue
        lado = -tend if invertida else tend
        nivel = row['h'] if lado == 1 else row['l']
        a = idx.searchsorted(dia); b = idx.searchsorted(dia + pd.Timedelta(days=1))
        if b - a < 20:
            continue
        ent = None
        for i in range(a, b):
            if VIERNES[i] <= i:
                break
            if lado == 1 and H[i] >= nivel:
                ent = max(O[i], nivel); break
            if lado == -1 and L[i] <= nivel:
                ent = min(O[i], nivel); break
        if ent is None:
            continue
        riesgo = 0.5 * row['atr']
        pnl, horas = simular(H, L, C, i, lado, ent, riesgo, salida)
        ops.append({'fecha': idx[i], 'lado': lado, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': horas,
                    'stop_pb': riesgo / ent * 1e4})
    return pd.DataFrame(ops)


def azar(h1, ops, salida, reps=20):
    """Misma geometría en velas al azar de otros días del mismo tramo (sin mirar el futuro: no depende del nivel)."""
    H, L, O, C = (h1[k].to_numpy() for k in 'hloc')
    idx = h1.index
    corte = idx.searchsorted(pd.Timestamp(motor.CORTE, tz='UTC'))
    res = {'muestra': [], 'validacion': []}
    for _, op in ops.iterrows():
        val = op['fecha'] >= pd.Timestamp(motor.CORTE, tz='UTC')
        lo_i, hi_i = (corte, len(C) - MAX_H - 1) if val else (0, corte - MAX_H - 1)
        for _ in range(reps):
            i = int(RNG.integers(lo_i, hi_i))
            if idx[i].normalize() == op['fecha'].normalize() or idx[i].dayofweek > 4 or VIERNES[i] <= i:
                continue
            ent = O[i]; riesgo = op['stop_pb'] / 1e4 * ent
            pnl, _ = simular(H, L, C, i, op['lado'], ent, riesgo, salida)
            res['validacion' if val else 'muestra'].append((pnl / ent * 1e4 - BROKER, (pnl - BROKER / 1e4 * ent) / riesgo))
    return {k: {'pb_exness': round(float(np.mean([x[0] for x in v])), 1), 'R_exness': round(float(np.mean([x[1] for x in v])), 3),
                'n': len(v)} for k, v in res.items() if v}


def peor_racha(r):
    m = c = 0
    for x in r:
        c = c + 1 if x < 0 else 0
        m = max(m, c)
    return m


def stats(df):
    if len(df) == 0:
        return {'n': 0}
    pb = df['pnl'] / df['ent'] * 1e4
    R = df['pnl'] / df['riesgo']
    Rn = (df['pnl'] - BROKER / 1e4 * df['ent']) / df['riesgo']
    Rn3 = (df['pnl'] - COSTO / 1e4 * df['ent']) / df['riesgo']
    gan = R[R > 0]; per = R[R <= 0]
    rb = float(gan.mean() / -per.mean()) if len(gan) and len(per) and per.mean() < 0 else float('nan')
    sem = Rn.groupby(df['fecha'].dt.to_period('W')).sum()
    mes = Rn.groupby(df['fecha'].dt.to_period('M')).sum()
    anio = Rn.groupby(df['fecha'].dt.year).mean().round(3).to_dict()
    semanas = (df['fecha'].max() - df['fecha'].min()).days / 7
    t = float(Rn.mean() / (Rn.std(ddof=1) / np.sqrt(len(Rn)))) if len(Rn) > 1 else 0
    return {
        'n': int(len(df)), 'por_semana': round(len(df) / max(semanas, 1), 2),
        'aciertos_pct': round(float((R > 0).mean() * 100), 1),
        'RB_medio': round(rb, 2), 'equilibrio_pct': round(100 / (1 + rb), 1) if rb == rb else None,
        'R_bruto': round(float(R.mean()), 3), 'R_neto_3pb': round(float(Rn3.mean()), 3),
        'R_neto_exness': round(float(Rn.mean()), 3), 't_R_exness': round(t, 2),
        'media_bruta_pb': round(float(pb.mean()), 1), 'neta_3pb': round(float(pb.mean() - COSTO), 1),
        'neta_exness_pb': round(float(pb.mean() - BROKER), 1),
        'peor_racha': peor_racha(R.tolist()),
        'semanas_pos_pct': round(float((sem > 0).mean() * 100), 1), 'meses_pos_pct': round(float((mes > 0).mean() * 100), 1),
        'horas_media': round(float(df['horas'].mean()), 1), 'pasa_noche_pct': round(float((df['horas'] > 12).mean() * 100), 1),
        'R_por_anio': {int(k): v for k, v in anio.items()},
    }


def tramos(df):
    corte = pd.Timestamp(motor.CORTE, tz='UTC')
    return df[df['fecha'] < corte], df[df['fecha'] >= corte]


def main():
    h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
    preparar_viernes(h1)
    ctx = contexto(d1)
    ctx = ctx[ctx.index >= pd.Timestamp('2021-01-01', tz='UTC')]
    variantes = {}
    for f in FILTROS:
        for s in SALIDAS:
            df = operaciones(h1, ctx, f, s)
            m, v = tramos(df)
            variantes[f'{f}·{s}'] = {'df': df, 'muestra': stats(m), 'validacion_oculta': stats(v)}
    print('MUESTRA (elegir aquí):')
    for k, x in variantes.items():
        s = x['muestra']
        print(f"  {k:10s} n={s['n']} ac={s['aciertos_pct']}% RB={s['RB_medio']} R_exn={s['R_neto_exness']} t={s['t_R_exness']} meses+={s['meses_pos_pct']}%")
    # criterio de elección: R neto Exness en la muestra, con desempate por % de meses positivos
    elegida = max(variantes, key=lambda k: (variantes[k]['muestra']['R_neto_exness'], variantes[k]['muestra']['meses_pos_pct']))
    f, s = elegida.split('·')
    df = variantes[elegida]['df']
    m, v = tramos(df)
    inv = operaciones(h1, ctx, f, s, invertida=True)
    im, iv = tramos(inv)
    sin_filtro_ctx = ctx  # base: sin filtro de tendencia (sigue mom20 pero sin exigir nada) = T3; se informa T23 vs T3
    res = {
        'elegida': elegida, 'variantes_probadas': len(variantes),
        'muestra': stats(m), 'validacion': stats(v),
        'invertida': {'muestra': stats(im), 'validacion': stats(iv)},
        'azar': azar(h1, df, s),
        'otras_variantes_muestra': {k: {kk: x['muestra'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in variantes.items()},
        'otras_variantes_validacion': {k: {kk: x['validacion_oculta'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in variantes.items()},
    }
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h024_resultado.json')
    json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1, default=str)
    print('ELEGIDA', elegida)
    for k in ('muestra', 'validacion'):
        print(k.upper(), json.dumps({kk: vv for kk, vv in res[k].items() if kk != 'R_por_anio'}, ensure_ascii=False))
        print('   por año', res[k]['R_por_anio'])
    for k in ('muestra', 'validacion'):
        x = res['invertida'][k]; print('INVERTIDA', k, x['n'], x['aciertos_pct'], x['R_neto_exness'], x['meses_pos_pct'])
    print('AZAR', res['azar'])
    return res


if __name__ == '__main__':
    main()
