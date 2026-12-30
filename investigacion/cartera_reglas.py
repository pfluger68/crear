"""Cartera de reglas (pedido del usuario el 27-12-2026): ¿operadas juntas dan meses más parejos que cada una sola?

Ninguna regla candidata tiene mayoría de meses positivos por sí sola. Si sus meses malos no coinciden, la suma
puede ser más consistente. Este estudio NO elige reglas ni parámetros: usa las variantes ya fijadas.

Conjunto fijado ANTES de mirar los resultados:
  - Principal: las tres reglas en seguimiento en vivo → H029 (oro), H035 (oro), B042 (BTC).
  - Secundario (para comparar): las mismas + B027 (BTC, T3·5R).
Cada operación arriesga 1 R (1 % de la cuenta); las reglas son independientes (pueden estar abiertas a la vez).
Resultados en R netos del costo de Exness. Muestra 2021 → CORTE (2024-07-01), validación después.

Uso: python3 investigacion/cartera_reglas.py  (necesita datos de oro y BTC: datos.py oro / datos.py btc)
Escribe investigacion/cartera_resultado.json e imprime el resumen.
"""
import os, sys, json
BASE = os.path.dirname(os.path.abspath(__file__))
for p in (BASE, os.path.join(BASE, 'hipotesis'), os.path.join(BASE, 'btc', 'hipotesis')):
    sys.path.insert(0, p)
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
import motor

INICIO = pd.Timestamp('2021-01-01', tz='UTC')
CORTE = pd.Timestamp(motor.CORTE, tz='UTC')


def _r(df, activo):
    broker = motor.ACTIVOS[activo]['costo_broker']
    out = pd.DataFrame({'fecha': pd.to_datetime(df['fecha'], utc=True),
                        'horas': df['horas'].astype(float),
                        'R': (df['pnl'] - broker / 1e4 * df['ent']) / df['riesgo']})
    return out[out.fecha >= INICIO].reset_index(drop=True)


def reglas():
    R = {}
    motor.usar('oro')
    import h029_continuacion_retroceso_ema20 as h29
    import h035_ruptura_extremo20_tendencia as h35
    R['H029'] = _r(h29.operaciones(h29.preparar('oro'), 'ema', '3R', 24, 'oro'), 'oro')
    R['H035'] = _r(h35.operaciones(h35.preparar(), 'ema', 'atr', 48), 'oro')
    motor.usar('btc')
    import b042_ruptura_20d_tortugas as b42
    import b027_tendencia_rmultiplo as b27
    h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
    R['B042'] = _r(b42.operaciones(h1, b42.contexto(d1), 'sma200', 0.5, '5R'), 'btc')
    R['B027'] = _r(b27.operaciones(h1, b27.contexto(d1), 'T3', '5R'), 'btc')
    return R


def peor_caida(serie):
    eq = serie.cumsum()
    return float((eq - eq.cummax()).min())


def resumen(ops, desde, hasta, meses_idx, semanas_idx):
    o = ops[(ops.fecha >= desde) & (ops.fecha < hasta)].sort_values('fecha')
    if not len(o):
        return {'n': 0}
    m = o.groupby(o.fecha.dt.tz_localize(None).dt.to_period('M'))['R'].sum().reindex(meses_idx, fill_value=0.0)
    s = o.groupby(o.fecha.dt.tz_localize(None).dt.to_period('W'))['R'].sum().reindex(semanas_idx, fill_value=0.0)
    anios = (hasta - desde).days / 365.25
    return {
        'n': int(len(o)), 'por_mes': round(len(o) / len(meses_idx), 1),
        'R_total': round(float(o.R.sum()), 1), 'R_por_anio': round(float(o.R.sum()) / anios, 1),
        'R_medio': round(float(o.R.mean()), 3),
        'meses_pos_pct': round(float((m > 0).mean() * 100), 0),
        'meses_neg_pct': round(float((m < 0).mean() * 100), 0),
        'semanas_pos_pct': round(float((s > 0).mean() * 100), 0),
        'peor_mes_R': round(float(m.min()), 1), 'mejor_mes_R': round(float(m.max()), 1),
        'peor_caida_R': round(peor_caida(o.R), 1),
        'trimestres_pos_pct': round(float((m.groupby(m.index.asfreq('Q')).sum() > 0).mean() * 100), 0),
        '_meses': m,
    }


def max_simultaneas(ops):
    ev = []
    for _, r in ops.iterrows():
        ev += [(r.fecha, 1), (r.fecha + pd.Timedelta(hours=r.horas), -1)]
    ev.sort(key=lambda x: (x[0], x[1]))
    c = mx = 0
    for _, d in ev:
        c += d; mx = max(mx, c)
    return mx


def main():
    R = reglas()
    fin = max(df.fecha.max() for df in R.values()) + pd.Timedelta(hours=1)
    tramos = {'muestra': (INICIO, CORTE), 'validacion': (CORTE, fin)}
    carteras = {'principal (H029+H035+B042)': ['H029', 'H035', 'B042'],
                'con B027': ['H029', 'H035', 'B042', 'B027'],
                'rupturas 20 días (H035+B042)': ['H035', 'B042']}
    res = {'conjunto_fijado_antes': carteras, 'reglas': {}, 'carteras': {}, 'correlacion_mensual': {}}
    for t, (a, b) in tramos.items():
        meses = pd.period_range(a.tz_localize(None), (b - pd.Timedelta(days=1)).tz_localize(None), freq='M')
        semanas = pd.period_range(a.tz_localize(None), (b - pd.Timedelta(days=1)).tz_localize(None), freq='W')
        mm = {}
        for k, df in R.items():
            s = resumen(df, a, b, meses, semanas); mm[k] = s.pop('_meses', None)
            res['reglas'].setdefault(k, {})[t] = s
        res['correlacion_mensual'][t] = pd.DataFrame(mm).corr().round(2).to_dict()
        for nombre, ks in carteras.items():
            ops = pd.concat([R[k] for k in ks], ignore_index=True)
            s = resumen(ops, a, b, meses, semanas); s.pop('_meses', None)
            s['max_abiertas_a_la_vez'] = max_simultaneas(ops[(ops.fecha >= a) & (ops.fecha < b)])
            res['carteras'].setdefault(nombre, {})[t] = s
    json.dump(res, open(os.path.join(BASE, 'cartera_resultado.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    cols = ('n', 'por_mes', 'R_total', 'R_por_anio', 'R_medio', 'meses_pos_pct', 'trimestres_pos_pct', 'semanas_pos_pct', 'peor_mes_R', 'peor_caida_R')
    for t in tramos:
        print(f'\n== {t.upper()} ==')
        for k in R:
            print(f"  {k:30s}", {c: res['reglas'][k][t].get(c) for c in cols})
        for k in carteras:
            print(f"  {k:30s}", {c: res['carteras'][k][t].get(c) for c in cols + ('max_abiertas_a_la_vez',)})
        print('  correlación mensual:', json.dumps(res['correlacion_mensual'][t]))


if __name__ == '__main__':
    main()
