"""H023 · ¿El stop corto (< 1 ATR de 1 h) explica que las A del plan del oro rindan peor?

Seguimiento en vivo (30-11 a 10-12): las A del oro suman −1,54 R con rechazo y −5,82 R con orden pendiente;
casi todas con stops de 0,3–0,8 ATR de 1 h. BTC probó lo mismo el 11-12 (B026): ampliar el stop no mejora
de forma estable. Aquí se repite en el oro, centrado en la NOTA (A, A+B) y no solo en "a favor del sesgo".

Para cada día hábil desde 2023 se rehace el plan (backtest_plan.py, PAXG, 07 UTC), entrada con rechazo en
15 m, salida en TP1 o stop, máx. 48 h. Se compara:
  - stop original del plan,
  - stop ampliado a ≥ 1 ATR de 1 h (TP1 igual),
  - stop ampliado a ≥ 1,5 ATR de 1 h (TP1 igual),
  × {A, A+B, A+B con stop original < 1 ATR}: 9 variantes.
Variante elegida mirando solo la muestra (2023-01 → 2024-06); la validación se mira una vez.
Azar: misma geometría en 30 velas al azar del mismo tramo (otros días). Invertida: ≈ −bruta − costo
(mismo momento, stop y objetivo intercambiados; aproximación, como en B026).
Uso: python3 investigacion/hipotesis/h023_stop_corto_plan.py [muestra|validacion]
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np, pandas as pd
import motor
import backtest_plan as bp
from plan_diario import construir, CONFIG
from calificar import calificar

COSTO = motor.ACTIVOS['oro']['costo_pb']
BROKER = motor.ACTIVOS['oro']['costo_broker']
STOPS = {'orig': 0.0, 'atr1': 1.0, 'atr15': 1.5}
FILTROS = ('A', 'AB', 'AB_corto')


def main():
    cfg = CONFIG['oro']
    d1, h1, m15 = (motor.cargar(iv, 'PAXGUSDT') for iv in ('1d', '1h', '15m'))  # como backtest_plan: Hyperliquid tiene poca historia
    k = m15.index.searchsorted(pd.Timestamp(motor.CORTE, tz='UTC'))
    bp.TRAMO_IDX = ((0, k - bp.MAX_BARRAS), (k, len(m15) - bp.MAX_BARRAS))
    h4 = h1.resample('4h').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last', 'v': 'sum'}).dropna()
    dias = pd.bdate_range(m15.index[0].normalize() + pd.Timedelta(days=30), m15.index[-1].normalize() - pd.Timedelta(days=2), tz='UTC')
    filas = []
    for dia in dias:
        ahora = dia + pd.Timedelta(hours=bp.HORA['oro'])
        i_ini = m15.index.searchsorted(ahora); i_fin = m15.index.searchsorted(ahora + pd.Timedelta(hours=24))
        if i_fin - i_ini < 80:
            continue
        try:
            plan = construir(d1[d1.index < dia], h4[h4.index <= ahora - pd.Timedelta(hours=4)],
                             h1[h1.index <= ahora - pd.Timedelta(hours=1)], m15.iloc[:i_ini], cfg, ahora)
        except (IndexError, ValueError):
            continue
        calificar(plan, 'oro')
        atr1 = plan['atr_1h']
        for op in plan['operaciones']:
            nota = op['calificacion']['nota']
            if nota == 'C':
                continue
            zona = next((z for z in plan['zonas'] if z['tipo'] == op['lado'] and z['desde'] <= op['entrada'] <= z['hasta']), None)
            if not zona:
                continue
            fila = {'fecha': dia, 'lado': op['lado'], 'nota': nota, 'a_favor': op['a_favor'],
                    'stop_atr': abs(op['entrada'] - op['sl']) / atr1}
            for nombre, m in STOPS.items():
                o2 = dict(op)
                dist = max(abs(op['entrada'] - op['sl']), m * atr1)
                o2['sl'] = op['entrada'] + dist if op['lado'] == 'venta' else op['entrada'] - dist
                r = bp.simular(o2, zona, m15, i_ini, i_fin, 0)
                if 'confirmada' in r:
                    fila[nombre] = r['confirmada'][0]; fila[nombre + '_r'] = r['confirmada'][1]
                    fila[nombre + '_azar'] = r['azar']
            filas.append(fila)
    df = pd.DataFrame(filas)
    df['tramo'] = np.where(df.fecha < pd.Timestamp(motor.CORTE, tz='UTC'), 'muestra', 'validacion')
    return df


def t(v):
    return float(v.mean() / (v.std(ddof=1) / np.sqrt(len(v)))) if len(v) > 1 and v.std() > 0 else 0.0


def resumen(x, az):
    ok = x.notna()
    x, az = x[ok], az[ok]
    if len(x) < 2:
        return {'n': int(len(x))}
    return {'n': int(len(x)), 'bruta': round(float(x.mean()), 1),
            'neta3': round(float(x.mean() - COSTO), 1), 't3': round(t(x - COSTO), 2),
            'neta_exness': round(float(x.mean() - BROKER), 1), 't_exness': round(t(x - BROKER), 2),
            'azar_bruta': round(float(az.mean()), 1), 'dif_azar': round(float((x - az).mean()), 1), 't_dif_azar': round(t(x - az), 2),
            'invertida_neta3': round(float(-x.mean() - COSTO), 1), 'acierto': round(float((x > 0).mean()), 2)}


if __name__ == '__main__':
    MOSTRAR = sys.argv[1] if len(sys.argv) > 1 else 'muestra'
    df = main()
    res = {'costo_pb': COSTO, 'costo_broker': BROKER, 'n_variantes': 9, 'variantes': {}}
    for tramo in ('muestra', 'validacion'):
        d = df[df.tramo == tramo]
        mascaras = {'A': d.nota == 'A', 'AB': d.index == d.index, 'AB_corto': d.stop_atr < 1}
        for nombre in STOPS:
            for filtro in FILTROS:
                sub = d[mascaras[filtro]]
                res['variantes'].setdefault(f'{nombre}·{filtro}', {})[tramo] = resumen(sub[nombre], sub[nombre + '_azar'])
        res.setdefault('descriptivo', {})[tramo] = {
            'stop_atr_mediana': round(float(d.stop_atr.median()), 2), 'frac_corto': round(float((d.stop_atr < 1).mean()), 2),
            'A_bruta_orig': round(float(d.loc[d.nota == 'A', 'orig'].mean()), 1),
            'B_bruta_orig': round(float(d.loc[d.nota == 'B', 'orig'].mean()), 1),
            'corto_bruta_orig': round(float(d.loc[d.stop_atr < 1, 'orig'].mean()), 1),
            'largo_bruta_orig': round(float(d.loc[d.stop_atr >= 1, 'orig'].mean()), 1),
            'n_corto': int((d.stop_atr < 1).sum()), 'n_largo': int((d.stop_atr >= 1).sum())}
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h023_resultado.json')
    if MOSTRAR == 'validacion':
        json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
    for k, v in res['variantes'].items():
        print(k, v.get(MOSTRAR))
    print('descriptivo', res['descriptivo'][MOSTRAR])
