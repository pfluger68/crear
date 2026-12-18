"""H028: filtro de régimen de volatilidad (ATR de 5 días / ATR de 60 días) que decide cuándo NO operar el plan del oro.

Idea (2026-12-18): el plan diario (zonas + rechazo en 15 m + TP1, `backtest_plan.py`) da ≈ 0 antes de costos
(30-11) y ajustar zonas y stops no ayudó (H023). En vez de re-optimizarlo, ¿hay días en que conviene no operarlo?
Los stops del plan son cortos (≈ 0,75 ATR de 1 h): con volatilidad en expansión (ATR5 >> ATR60) el ruido los saca
más; con volatilidad comprimida los objetivos (R:B 2-4) quizá no se alcanzan.
- Plan rehecho cada día hábil desde 2023 con `backtest_plan.correr('oro')` (sin cambiar nada), entrada con rechazo.
- Ratio = ATR medio de 5 días / ATR medio de 60 días (rango verdadero diario de PAXG, solo días anteriores).
- Variantes fijadas de antemano: universo {A+B, todas} x filtro {sin filtro, no operar si ratio > 1,25,
  no operar si ratio < 0,80, operar solo si ratio <= 1, operar solo si ratio >= 1} = 10 (8 con filtro).
- Se elige UNA en la muestra (2023-01 -> 2024-06) por R medio neto Exness con n >= 30; validación una vez.
Controles: (1) azar del backtest (misma geometría en velas al azar de otros días del tramo, sin mirar el futuro);
(2) filtro al azar: quitar la misma proporción de operaciones al azar (500 veces) -> ¿el filtro mejora más que eso?
(3) filtro invertido: operar solo los días que el filtro excluye.
"""
import sys, os, json
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import numpy as np, pandas as pd
import motor

motor.usar('oro')
CB, C3 = motor.ACTIVOS['oro']['costo_broker'], 3.0
motor.ACTIVOS['oro']['costo_pb'] = 0.0  # resultados brutos; los costos se restan abajo
import backtest_plan

cache = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'h028_ops.pkl')
if os.path.exists(cache):
    df = pd.read_pickle(cache)
else:
    df = backtest_plan.correr('oro')
    df.to_pickle(cache)
df = df.dropna(subset=['confirmada_pb']).copy()
df = df[df.confirmada_pb != 0]
df['R'] = df.confirmada_r
df['riesgo_pb'] = df.confirmada_pb / df.confirmada_r
df['azar_R'] = df.azar_pb / df.riesgo_pb

d1 = motor.cargar('1d', 'PAXGUSDT')
tr = pd.concat([d1.h - d1.l, (d1.h - d1.c.shift()).abs(), (d1.l - d1.c.shift()).abs()], axis=1).max(axis=1) / d1.c
ratio = (tr.rolling(5).mean() / tr.rolling(60).mean()).shift(1)  # solo días anteriores
ratio.index = ratio.index.normalize()
df['ratio'] = ratio.reindex(pd.DatetimeIndex(df.fecha).normalize()).values
df = df.dropna(subset=['ratio'])
df['tramo'] = np.where(df.fecha < pd.Timestamp(motor.CORTE, tz='UTC'), 'muestra', 'validacion')

FILTROS = {'sin filtro': lambda r: np.ones(len(r), bool), 'no si ratio>1.25': lambda r: r <= 1.25,
           'no si ratio<0.80': lambda r: r >= 0.80, 'solo ratio<=1': lambda r: r <= 1.0, 'solo ratio>=1': lambda r: r >= 1.0}
UNIV = {'A+B': lambda d: d.nota != 'C', 'todas': lambda d: np.ones(len(d), bool)}


def peor_racha(R):
    m = c = 0
    for x in R:
        c = c + 1 if x <= 0 else 0
        m = max(m, c)
    return m


def stats(op, semanas):
    if len(op) < 2:
        return {'n': len(op)}
    R = op.R.values; rp = op.riesgo_pb.values
    Rn = R - CB / rp
    gan, per = R[R > 0], R[R <= 0]
    rb = gan.mean() / -per.mean() if len(gan) and len(per) else np.nan
    t = pd.DatetimeIndex(op.fecha).tz_convert(None)
    sem = pd.Series(Rn, index=t).groupby(t.to_period('W')).sum()
    mes = pd.Series(Rn, index=t).groupby(t.to_period('M')).sum()
    return {'n': int(len(op)), 'por_semana': round(len(op) / semanas, 2), 'aciertos_pct': round(100 * np.mean(R > 0), 1),
            'rb_medio': round(float(rb), 2), 'equilibrio_pct': round(100 / (1 + rb), 1),
            'R_bruto': round(float(R.mean()), 3), 'R_neto_3pb': round(float((R - C3 / rp).mean()), 3),
            'R_neto_exness': round(float(Rn.mean()), 3), 't_exness': round(float(Rn.mean() / (Rn.std(ddof=1) / np.sqrt(len(Rn)))), 2),
            'media_bruta_pb': round(float((R * rp).mean()), 2), 'neta_3pb': round(float((R * rp).mean() - C3), 2),
            'neta_exness_pb': round(float((R * rp).mean() - CB), 2), 'peor_racha': peor_racha(R),
            'semanas_pos_pct': round(100 * np.mean(sem > 0), 1), 'meses_pos_pct': round(100 * np.mean(mes > 0), 1),
            'azar_R_bruto': round(float(op.azar_R.mean()), 3)}


def filtro_azar(base, n_quedan, semilla=11, rep=500):
    rng = np.random.default_rng(semilla)
    Rn = (base.R - CB / base.riesgo_pb).values
    m = np.array([Rn[rng.choice(len(Rn), n_quedan, replace=False)].mean() for _ in range(rep)])
    return round(float(np.percentile(m, 95)), 3)


def correr(tramo):
    d = df[df.tramo == tramo]
    semanas = (d.fecha.max() - d.fecha.min()).days / 7
    out = {}
    for un, fu in UNIV.items():
        base = d[fu(d)]
        for fn, ff in FILTROS.items():
            sel = base[ff(base.ratio.values)]
            s = stats(sel, semanas)
            if fn != 'sin filtro' and len(sel) >= 2:
                s['filtro_azar_p95'] = filtro_azar(base, len(sel))
                s['invertido'] = stats(base[~ff(base.ratio.values)], semanas)
            out[f'{un} | {fn}'] = s
    return out


if __name__ == '__main__':
    mu = correr('muestra')
    for k, v in mu.items():
        print('M', k, {x: v.get(x) for x in ('n', 'aciertos_pct', 'rb_medio', 'R_neto_exness', 't_exness', 'meses_pos_pct', 'filtro_azar_p95')})
    cand = {k: v for k, v in mu.items() if 'sin filtro' not in k and v.get('n', 0) >= 30}
    elegida = max(cand, key=lambda k: cand[k]['R_neto_exness'])
    print('ELEGIDA en muestra:', elegida)
    va = correr('validacion')
    res = {'variantes': 10, 'elegida': elegida, 'muestra': mu[elegida], 'validacion': va[elegida],
           'referencia_sin_filtro': {'muestra': mu[elegida.split(' | ')[0] + ' | sin filtro'],
                                     'validacion': va[elegida.split(' | ')[0] + ' | sin filtro']},
           'todas_validacion': {k: {x: v.get(x) for x in ('n', 'R_neto_exness', 'meses_pos_pct')} for k, v in va.items()}}
    print(json.dumps({k: res[k] for k in ('muestra', 'validacion', 'referencia_sin_filtro')}, ensure_ascii=False, indent=0))
    print(json.dumps(res['todas_validacion'], ensure_ascii=False))
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h028_resultado.json'), 'w'), ensure_ascii=False, indent=1, default=str)
