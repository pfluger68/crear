"""B028 · Ruptura de volatilidad de Larry Williams (T5 de ideas_traders.md), intradía, por año.

Regla (fijada antes de mirar los datos):
  - Apertura del día O = apertura de la vela de 00 UTC. Rango de ayer R = máximo − mínimo del día UTC anterior.
  - Orden stop de compra en O + k·R y de venta en O − k·R; vale la primera que se toque (una operación por día).
    Si una misma vela de 1 h toca los dos niveles, se cuenta como pérdida de −1R (conservador).
  - Stop en la apertura O (riesgo = k·R). Si la vela de entrada también toca el stop, cuenta el stop (conservador).
  - Salidas: 'cierre' = a mercado al cierre del día UTC (la salida de Williams; sin noche en Binance, pero en Exness
    el swap se cobra a las ≈ 21-22 UTC: una operación abierta a esa hora paga 1 swap) u '3R' = objetivo 3R o cierre.
  - k ∈ {0,3; 0,5; 0,7} × salida ∈ {cierre, 3R} = 6 variantes. Se elige solo con la muestra (2019 → 2024-06):
    R medio neto Exness, desempate por % de meses positivos. La validación (2024-07 → hoy) se mira una vez.
Azar sin mirar el futuro: misma dirección, misma hora del día, mismo stop y objetivo en % y misma salida al cierre,
en un día al azar distinto del mismo tramo. Invertida: vender al romper O + k·R (y comprar al romper O − k·R),
con el mismo riesgo k·R y la misma salida.
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import motor
motor.usar('btc')
from b027_tendencia_rmultiplo import stats, tramos  # mismas métricas que B027

BROKER = motor.ACTIVOS['btc']['costo_broker']
KS = [0.3, 0.5, 0.7]
SALIDAS = ['cierre', '3R']
RNG = np.random.default_rng(28)


def recorrer(H, L, C, i0, fin, lado, ent, riesgo, salida):
    stop = ent - lado * riesgo
    obj = ent + lado * 3 * riesgo if salida == '3R' else None
    for j in range(i0, fin + 1):
        if (lado == 1 and L[j] <= stop) or (lado == -1 and H[j] >= stop):
            return lado * (stop - ent), j - i0 + 1
        if obj is not None and ((lado == 1 and H[j] >= obj) or (lado == -1 and L[j] <= obj)):
            return lado * (obj - ent), j - i0 + 1
    return lado * (C[fin] - ent), fin - i0 + 1


def operaciones(h1, d1, k, salida, invertida=False):
    H, L, O, C = (h1[c].to_numpy() for c in 'hloc')
    idx = h1.index
    rango = (d1['h'] - d1['l']).shift(1)
    ops = []
    for dia, R in rango.dropna().items():
        a = idx.searchsorted(dia); b = idx.searchsorted(dia + pd.Timedelta(days=1))
        if b - a < 20 or idx[a] != dia:
            continue
        o = O[a]; arriba = o + k * R; abajo = o - k * R; riesgo = k * R
        for i in range(a, b):
            ha, ab = H[i] >= arriba, L[i] <= abajo
            if ha and ab:
                ops.append({'fecha': idx[i], 'lado': 0, 'ent': o, 'riesgo': riesgo, 'pnl': -riesgo, 'horas': 1,
                            'stop_pb': riesgo / o * 1e4, 'hora': idx[i].hour}); break
            if ha or ab:
                rompe = 1 if ha else -1
                lado = -rompe if invertida else rompe
                ent = max(O[i], arriba) if ha else min(O[i], abajo)
                pnl, horas = recorrer(H, L, C, i, b - 1, lado, ent, riesgo, salida)
                ops.append({'fecha': idx[i], 'lado': lado, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': horas,
                            'stop_pb': riesgo / ent * 1e4, 'hora': idx[i].hour}); break
    return pd.DataFrame(ops)


def azar(h1, ops, salida, reps=20):
    H, L, C, O = (h1[c].to_numpy() for c in 'hlco')
    idx = h1.index
    dias = pd.DatetimeIndex(sorted(set(idx.normalize())))
    corte = pd.Timestamp(motor.CORTE, tz='UTC')
    res = {'muestra': [], 'validacion': []}
    for _, op in ops[ops['lado'] != 0].iterrows():
        val = op['fecha'] >= corte
        pool = dias[dias >= corte] if val else dias[dias < corte]
        pool = pool[:-1]
        for _ in range(reps):
            d = pool[int(RNG.integers(0, len(pool)))]
            if d == op['fecha'].normalize():
                continue
            i = idx.searchsorted(d + pd.Timedelta(hours=int(op['hora']))); fin = idx.searchsorted(d + pd.Timedelta(days=1)) - 1
            if i > fin:
                continue
            ent = O[i]; riesgo = op['stop_pb'] / 1e4 * ent
            pnl, _ = recorrer(H, L, C, i, fin, int(op['lado']), ent, riesgo, salida)
            res['validacion' if val else 'muestra'].append((pnl - BROKER / 1e4 * ent) / riesgo)
    return {k: {'R_exness': round(float(np.mean(v)), 3), 'p95_media': round(float(np.percentile(
        [np.mean(RNG.choice(v, size=len(v) // reps)) for _ in range(500)], 95)), 3), 'n': len(v)} for k, v in res.items() if v}


def main():
    h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
    variantes = {}
    for k in KS:
        for s in SALIDAS:
            df = operaciones(h1, d1, k, s)
            m, v = tramos(df)
            variantes[f'k{k}·{s}'] = {'df': df, 'muestra': stats(m), 'validacion_oculta': stats(v)}
    print('MUESTRA (elegir aquí):')
    for n_, x in variantes.items():
        s = x['muestra']
        print(f"  {n_:10s} n={s['n']} ac={s['aciertos_pct']}% RB={s['RB_medio']} R_exn={s['R_neto_exness']} t={s['t_R_exness']} meses+={s['meses_pos_pct']}%")
    elegida = max(variantes, key=lambda q: (variantes[q]['muestra']['R_neto_exness'], variantes[q]['muestra']['meses_pos_pct']))
    k, s = elegida.split('·'); k = float(k[1:])
    df = variantes[elegida]['df']; m, v = tramos(df)
    inv = operaciones(h1, d1, k, s, invertida=True); im, iv = tramos(inv)
    res = {'elegida': elegida, 'variantes_probadas': len(variantes),
           'muestra': stats(m), 'validacion': stats(v),
           'invertida': {'muestra': stats(im), 'validacion': stats(iv)},
           'azar': azar(h1, df, s),
           'ambiguas_pct': round(float((df['lado'] == 0).mean() * 100), 1),
           'otras_variantes_muestra': {q: {kk: x['muestra'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for q, x in variantes.items()},
           'otras_variantes_validacion': {q: {kk: x['validacion_oculta'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct', 'R_por_anio')} for q, x in variantes.items()}}
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b028_resultado.json')
    json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1, default=str)
    print('ELEGIDA', elegida, 'ambiguas', res['ambiguas_pct'], '%')
    for t in ('muestra', 'validacion'):
        print(t.upper(), json.dumps({kk: vv for kk, vv in res[t].items() if kk != 'R_por_anio'}, ensure_ascii=False))
        print('   por año', res[t]['R_por_anio'])
        x = res['invertida'][t]; print('   INVERTIDA', x['n'], x['aciertos_pct'], x['R_neto_exness'], x['meses_pos_pct'])
    print('AZAR', res['azar'])
    return res


if __name__ == '__main__':
    main()
