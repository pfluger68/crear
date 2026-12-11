"""B026 · Operaciones del plan A FAVOR del sesgo: ¿pierden por el stop corto o por el precio estirado lejos de la EMA20?

Nota del seguimiento en vivo (11-12): las ventas A a favor del sesgo bajista vienen perdiendo contra el rebote.
Para cada día desde 2023 se rehace el plan (backtest_plan.py, 00 UTC) y se toman solo las operaciones a favor
del sesgo, con entrada confirmada en 15 m, salida en TP1 o stop, máx. 48 h. Se compara:
  - stop original del plan (lo que hay en plan_diario),
  - stop ampliado a ≥ 1 ATR de 1 h (TP1 igual),
  - stop ampliado a ≥ 1,5 ATR de 1 h (TP1 igual),
  cada uno en {todos, estirado (|precio − EMA20| ≥ 2 ATR diarios), normal}. 9 variantes.
Se elige la variante mirando solo la muestra (2023-01 → 2024-06) y la validación se mira una vez.
Azar: la misma geometría en velas al azar del mismo tramo (de otros días). Invertida: aproximada como
−bruta (mismo momento, stop y objetivo intercambiados) menos costos.
Elegida con la muestra (11-12): atr15·estirado.
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import numpy as np, pandas as pd
import motor
motor.usar('btc')
import backtest_plan as bp
from plan_diario import construir, CONFIG
from calificar import calificar

COSTO = motor.ACTIVOS['btc']['costo_pb']
BROKER = motor.ACTIVOS['btc'].get('costo_broker', 2)
STOPS = {'orig': 0.0, 'atr1': 1.0, 'atr15': 1.5}


def main():
    cfg = CONFIG['btc']
    d1, h1, m15 = (motor.cargar(iv, cfg['fuente']) for iv in ('1d', '1h', '15m'))
    k = m15.index.searchsorted(pd.Timestamp(motor.CORTE, tz='UTC'))
    bp.TRAMO_IDX = ((0, k - bp.MAX_BARRAS), (k, len(m15) - bp.MAX_BARRAS))
    h4 = h1.resample('4h').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last', 'v': 'sum'}).dropna()
    dias = pd.date_range(m15.index[0].normalize() + pd.Timedelta(days=30), m15.index[-1].normalize() - pd.Timedelta(days=2), tz='UTC')
    filas = []
    for dia in dias:
        ahora = dia
        i_ini = m15.index.searchsorted(ahora); i_fin = m15.index.searchsorted(ahora + pd.Timedelta(hours=24))
        if i_fin - i_ini < 80:
            continue
        try:
            plan = construir(d1[d1.index < dia], h4[h4.index <= ahora - pd.Timedelta(hours=4)],
                             h1[h1.index <= ahora - pd.Timedelta(hours=1)], m15.iloc[:i_ini], cfg, ahora)
        except (IndexError, ValueError):
            continue
        calificar(plan, 'btc')
        ctx = plan['contexto']; atr1, atrd = plan['atr_1h'], plan['atr_diario']
        estir = abs(plan['precio'] - ctx['ema20_d']) / atrd
        for op in plan['operaciones']:
            if not op['a_favor']:
                continue
            zona = next((z for z in plan['zonas'] if z['tipo'] == op['lado'] and z['desde'] <= op['entrada'] <= z['hasta']), None)
            if not zona:
                continue
            fila = {'fecha': dia, 'lado': op['lado'], 'nota': op['calificacion']['nota'], 'estir': estir,
                    'stop_atr': abs(op['entrada'] - op['sl']) / atr1}
            for nombre, m in STOPS.items():
                o2 = dict(op)
                dist = max(abs(op['entrada'] - op['sl']), m * atr1)
                o2['sl'] = op['entrada'] + dist if op['lado'] == 'venta' else op['entrada'] - dist
                r = bp.simular(o2, zona, m15, i_ini, i_fin, 0)
                if 'confirmada' in r:
                    fila[nombre] = r['confirmada'][0]; fila[nombre + '_azar'] = r['azar']
                    fila[nombre + '_r'] = r['confirmada'][1]
            filas.append(fila)
    df = pd.DataFrame(filas)
    df['tramo'] = np.where(df.fecha < pd.Timestamp(motor.CORTE, tz='UTC'), 'muestra', 'validacion')
    return df


def resumen(x):
    x = x.dropna()
    if len(x) < 2:
        return {'n': int(len(x))}
    t = lambda v: float(v.mean() / (v.std(ddof=1) / np.sqrt(len(v)))) if v.std() > 0 else 0
    return {'n': int(len(x)), 'bruta': round(float(x.mean()), 1), 'neta10': round(float(x.mean() - COSTO), 1),
            't10': round(t(x - COSTO), 2), 'neta_broker': round(float(x.mean() - BROKER), 1), 't_broker': round(t(x - BROKER), 2),
            'acierto': round(float((x > 0).mean()), 2)}


if __name__ == '__main__':
    df = main()
    res = {'costo_pb': COSTO, 'costo_broker': BROKER, 'n_variantes': 9, 'variantes': {}}
    for tramo in ('muestra', 'validacion'):
        d = df[df.tramo == tramo]
        for nombre in STOPS:
            for filtro, m in (('todos', d.index == d.index), ('estirado', d.estir >= 2), ('normal', d.estir < 2)):
                sub = d[m]
                rr = resumen(sub[nombre]) if nombre in sub else {'n': 0}
                rr['azar'] = round(float(sub[nombre + '_azar'].mean()), 1) if nombre + '_azar' in sub and sub[nombre + '_azar'].notna().any() else None
                rr['ventas'] = round(float(sub.loc[sub.lado == 'venta', nombre].mean()), 1) if (sub.lado == 'venta').any() else None
                rr['compras'] = round(float(sub.loc[sub.lado == 'compra', nombre].mean()), 1) if (sub.lado == 'compra').any() else None
                res['variantes'].setdefault(f'{nombre}·{filtro}', {})[tramo] = rr
    res['stop_atr_mediana'] = round(float(df.stop_atr.median()), 2)
    res['stop_corto_frac'] = round(float((df.stop_atr < 1).mean()), 2)
    df.to_csv('/tmp/b026.csv', index=False)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b026_resultado.json')
    json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
    MOSTRAR = sys.argv[1] if len(sys.argv) > 1 else 'muestra'
    for k, v in res['variantes'].items():
        print(k, v.get(MOSTRAR))
    print('stop mediana ATR', res['stop_atr_mediana'], 'frac<1', res['stop_corto_frac'])
