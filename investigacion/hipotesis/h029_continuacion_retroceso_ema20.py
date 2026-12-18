"""H029 (oro) / B034 (BTC) · Continuación en retroceso a la EMA 20 de 1 h en días de tendencia (T6 de Raschke).

Idea (2026-12-18, ideas_traders.md T6): en días de tendencia, no perseguir la ruptura sino entrar a favor cuando el
precio retrocede a la EMA 20 de 1 h y aparece rechazo. Reglas fijadas ANTES de mirar resultados:
  - Tendencia del día (con datos hasta el cierre de AYER):
      EMA : sesgo del plan diario (cierre > EMA20 > EMA50 diarias → alcista; cierre < EMA20 < EMA50 → bajista;
            si no, no se opera).
      MOM : signo del retorno de 20 días.
  - Retroceso + rechazo en velas de 1 h (vela i cerrada): a favor de compra, mínimo[i] <= EMA20_1h[i],
    cierre[i] > EMA20_1h[i] y vela alcista (cierre > apertura); antes hubo impulso: el máximo de las 12 velas
    previas superó la EMA20 + 1 ATR de 1 h (14). Espejo para ventas. La vela de 1 h es la confirmación
    (los datos de 15 m solo existen desde 2023; se usa 1 h para tener 2019/2021 → hoy).
  - Entrada: apertura de la vela i+1. Stop: extremo del retroceso (mínimo de las velas i-3..i) − 0,1 ATR 1 h.
    Se descarta si el riesgo es < 0,25 o > 3 ATR de 1 h. Oro: solo de lunes a viernes. Una operación por día
    (la primera señal) y nunca dos abiertas a la vez.
  - Salidas: 1,5R, 2R, 3R o stop móvil (al ganar 1R el stop pasa a la entrada y luego sigue a 1R del extremo
    favorable); máximo 24 h o 48 h, luego a mercado. Stop primero si stop y objetivo caen en la misma vela.
Variantes: 2 tendencias × 4 salidas × 2 horizontes = 16. Se elige SOLO con la muestra (R neto Exness, n >= 30,
desempate por % de meses +). La validación (desde motor.CORTE) se mira una vez.
Controles: azar sin mirar el futuro (misma dirección, stop en pb y salida en una vela al azar de OTRO día del mismo
tramo; 200 repeticiones → p95 de la media); señal invertida (misma entrada y riesgo, lado contrario).
Uso: python3 investigacion/hipotesis/h029_continuacion_retroceso_ema20.py [oro|btc]
"""
import os, sys, json
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import numpy as np, pandas as pd
import motor

RNG = np.random.default_rng(29)


def peor_racha(r):
    m = c = 0
    for x in r:
        c = c + 1 if x <= 0 else 0
        m = max(m, c)
    return m


def stats(df, costo, broker):
    """df con columnas fecha, ent, riesgo, pnl (precio), horas. R y pb por operación."""
    if len(df) < 2:
        return {'n': int(len(df))}
    pb = df['pnl'] / df['ent'] * 1e4
    R = df['pnl'] / df['riesgo']
    Rn = (df['pnl'] - broker / 1e4 * df['ent']) / df['riesgo']
    Rc = (df['pnl'] - costo / 1e4 * df['ent']) / df['riesgo']
    gan, per = R[R > 0], R[R <= 0]
    rb = float(gan.mean() / -per.mean()) if len(gan) and len(per) and per.mean() < 0 else float('nan')
    f = pd.DatetimeIndex(df['fecha']).tz_convert(None)
    sem = pd.Series(Rn.values, index=f).groupby(f.to_period('W')).sum()
    mes = pd.Series(Rn.values, index=f).groupby(f.to_period('M')).sum()
    semanas = max((f.max() - f.min()).days / 7, 1)
    t = float(Rn.mean() / (Rn.std(ddof=1) / np.sqrt(len(Rn))))
    return {'n': int(len(df)), 'por_semana': round(len(df) / semanas, 2),
            'aciertos_pct': round(float((R > 0).mean() * 100), 1), 'RB_medio': round(rb, 2),
            'equilibrio_pct': round(100 / (1 + rb), 1) if rb == rb else None,
            'R_bruto': round(float(R.mean()), 3), f'R_neto_{costo:g}pb': round(float(Rc.mean()), 3),
            'R_neto_exness': round(float(Rn.mean()), 3), 't_R_exness': round(t, 2),
            'media_bruta_pb': round(float(pb.mean()), 1), f'neta_{costo:g}pb': round(float(pb.mean() - costo), 1),
            'neta_exness_pb': round(float(pb.mean() - broker), 1), 'peor_racha': peor_racha(R.tolist()),
            'semanas_pos_pct': round(float((sem > 0).mean() * 100), 1),
            'meses_pos_pct': round(float((mes > 0).mean() * 100), 1),
            'horas_media': round(float(df['horas'].mean()), 1),
            'R_por_anio': {int(k): round(float(v), 3) for k, v in pd.Series(Rn.values, index=f).groupby(f.year).mean().items()}}


def simular(H, L, C, i0, lado, ent, riesgo, salida, max_h):
    stop = ent - lado * riesgo
    obj = None if salida == 'movil' else ent + lado * riesgo * float(salida[:-1])
    mejor = ent
    fin = min(i0 + max_h - 1, len(C) - 1)
    for j in range(i0, fin + 1):
        if (lado == 1 and L[j] <= stop) or (lado == -1 and H[j] >= stop):
            return lado * (stop - ent), j - i0 + 1
        if obj is not None and ((lado == 1 and H[j] >= obj) or (lado == -1 and L[j] <= obj)):
            return lado * (obj - ent), j - i0 + 1
        if salida == 'movil':
            mejor = max(mejor, H[j]) if lado == 1 else min(mejor, L[j])
            if lado * (mejor - ent) >= riesgo:
                nuevo = mejor - lado * riesgo
                stop = max(stop, nuevo) if lado == 1 else min(stop, nuevo)
    return lado * (C[fin] - ent), fin - i0 + 1


def preparar(activo):
    motor.usar(activo)
    h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
    d = d1.copy()
    e20 = d.c.ewm(span=20, adjust=False).mean(); e50 = d.c.ewm(span=50, adjust=False).mean()
    d['ema'] = np.where((d.c > e20) & (e20 > e50), 1, np.where((d.c < e20) & (e20 < e50), -1, 0))
    d['mom'] = np.sign(d.c / d.c.shift(20) - 1).fillna(0)
    ctx = d[['ema', 'mom']].shift(1).dropna()            # tendencia de AYER para operar HOY
    ctx.index = ctx.index.normalize()
    x = h1.copy()
    x['ema20'] = x.c.ewm(span=20, adjust=False).mean()
    pc = x.c.shift(1)
    tr = pd.concat([x.h - x.l, (x.h - pc).abs(), (x.l - pc).abs()], axis=1).max(axis=1)
    x['atr'] = tr.rolling(14).mean()
    x['hmax12'] = x.h.shift(1).rolling(12).max(); x['lmin12'] = x.l.shift(1).rolling(12).min()
    x['lmin4'] = x.l.rolling(4).min(); x['hmax4'] = x.h.rolling(4).max()
    dia = x.index.normalize()
    for k in ('ema', 'mom'):
        x['t_' + k] = ctx[k].reindex(dia).values
    return x


def senales(x, filtro, activo):
    """Devuelve lista de (i_señal, lado, stop) — la entrada es la apertura de i+1."""
    t = x['t_' + filtro].to_numpy()
    o, h, l, c, e, a = (x[k].to_numpy() for k in ('o', 'h', 'l', 'c', 'ema20', 'atr'))
    hm, lm, l4, h4 = (x[k].to_numpy() for k in ('hmax12', 'lmin12', 'lmin4', 'hmax4'))
    larga = (t == 1) & (l <= e) & (c > e) & (c > o) & (hm >= e + a)
    corta = (t == -1) & (h >= e) & (c < e) & (c < o) & (lm <= e - a)
    wd = x.index.weekday.to_numpy()
    out = []
    for i in np.where(larga | corta)[0]:
        if activo == 'oro' and wd[i] >= 5:
            continue
        lado = 1 if larga[i] else -1
        stop = l4[i] - 0.1 * a[i] if lado == 1 else h4[i] + 0.1 * a[i]
        out.append((int(i), lado, float(stop)))
    return out


def operaciones(x, filtro, salida, max_h, activo, invertida=False):
    H, L, O, C = (x[k].to_numpy() for k in 'hloc')
    a = x['atr'].to_numpy(); idx = x.index
    ops, libre, dias = [], 0, set()
    for i, lado, stop in senales(x, filtro, activo):
        j = i + 1
        if j >= len(C) or j < libre:
            continue
        dia = idx[i].normalize()
        if dia in dias:
            continue
        ent = O[j]; riesgo = (ent - stop) * lado
        if not (0.25 * a[i] <= riesgo <= 3 * a[i]):
            continue
        sl = -lado if invertida else lado
        pnl, horas = simular(H, L, C, j, sl, ent, riesgo, salida, max_h)
        dias.add(dia); libre = j + horas
        ops.append({'fecha': idx[j], 'i': j, 'lado': sl, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': horas,
                    'stop_pb': riesgo / ent * 1e4})
    return pd.DataFrame(ops)


def azar(x, ops, salida, max_h, broker, reps=200):
    """p95 y media del R neto Exness medio al abrir la misma geometría en velas al azar de otros días del tramo."""
    H, L, O, C = (x[k].to_numpy() for k in 'hloc')
    idx = x.index; corte = idx.searchsorted(pd.Timestamp(motor.CORTE, tz='UTC'))
    medias = []
    lado = ops['lado'].to_numpy(); spb = ops['stop_pb'].to_numpy(); fi = ops['i'].to_numpy()
    for _ in range(reps):
        r = []
        for k in range(len(ops)):
            lo_i, hi_i = (corte, len(C) - max_h - 1) if fi[k] >= corte else (30, corte - max_h - 1)
            i = int(RNG.integers(lo_i, hi_i))
            while idx[i].normalize() == idx[fi[k]].normalize():
                i = int(RNG.integers(lo_i, hi_i))
            ent = O[i]; riesgo = spb[k] / 1e4 * ent
            pnl, _ = simular(H, L, C, i, int(lado[k]), ent, riesgo, salida, max_h)
            r.append((pnl - broker / 1e4 * ent) / riesgo)
        medias.append(np.mean(r))
    return {'media_R_exness': round(float(np.mean(medias)), 3), 'p95_R_exness': round(float(np.percentile(medias, 95)), 3), 'reps': reps}


def tramos(df):
    c = pd.Timestamp(motor.CORTE, tz='UTC')
    return df[df.fecha < c], df[df.fecha >= c]


def main(activo='oro', id_='H029'):
    x = preparar(activo)
    costo, broker = motor.ACTIVOS[activo]['costo_pb'], motor.ACTIVOS[activo]['costo_broker']
    variantes = {}
    for f in ('ema', 'mom'):
        for s in ('1.5R', '2R', '3R', 'movil'):
            for mh in (24, 48):
                df = operaciones(x, f, s, mh, activo)
                m, v = tramos(df)
                variantes[f'{f}·{s}·{mh}h'] = {'df': df, 'muestra': stats(m, costo, broker), 'val': stats(v, costo, broker)}
    print(f'{activo.upper()} · MUESTRA (elegir aquí):')
    for k, z in variantes.items():
        s = z['muestra']
        print(f"  {k:16s} n={s['n']} ac={s.get('aciertos_pct')}% RB={s.get('RB_medio')} Rexn={s.get('R_neto_exness')} t={s.get('t_R_exness')} meses+={s.get('meses_pos_pct')}%")
    cand = {k: z for k, z in variantes.items() if z['muestra']['n'] >= 30}
    eleg = max(cand, key=lambda k: (cand[k]['muestra']['R_neto_exness'], cand[k]['muestra']['meses_pos_pct']))
    f, s, mh = eleg.split('·'); mh = int(mh[:-1])
    df = variantes[eleg]['df']; m, v = tramos(df)
    inv = operaciones(x, f, s, mh, activo, invertida=True); im, iv = tramos(inv)
    res = {'id': id_, 'activo': activo, 'variantes_probadas': len(variantes), 'elegida': eleg,
           'muestra': stats(m, costo, broker), 'validacion': stats(v, costo, broker),
           'azar': {'muestra': azar(x, m.reset_index(drop=True), s, mh, broker), 'validacion': azar(x, v.reset_index(drop=True), s, mh, broker)},
           'invertida': {'muestra': stats(im, costo, broker), 'validacion': stats(iv, costo, broker)},
           'otras_muestra': {k: {kk: z['muestra'].get(kk) for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, z in variantes.items()},
           'otras_validacion': {k: {kk: z['val'].get(kk) for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, z in variantes.items()}}
    print('ELEGIDA', eleg)
    for k in ('muestra', 'validacion'):
        print(k.upper(), json.dumps({kk: vv for kk, vv in res[k].items() if kk != 'R_por_anio'}, ensure_ascii=False))
        print('   por año', res[k]['R_por_anio'], '| azar', res['azar'][k],
              '| invertida', {kk: res['invertida'][k].get(kk) for kk in ('n', 'aciertos_pct', 'R_neto_exness')})
    carpeta = os.path.dirname(os.path.abspath(__file__)) if activo == 'oro' else os.path.join(BASE, 'btc', 'hipotesis')
    json.dump(res, open(os.path.join(carpeta, f'{id_.lower()}_resultado.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    return res


if __name__ == '__main__':
    a = sys.argv[1] if len(sys.argv) > 1 else 'oro'
    main(a, 'H029' if a == 'oro' else 'B034')
