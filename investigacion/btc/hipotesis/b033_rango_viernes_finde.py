"""B033 · Ruptura del rango del viernes durante el fin de semana, con objetivo amplio (+ T7 sobre B027).

Idea: el viernes (UTC) cierra la semana de los mercados tradicionales; el sábado y el domingo BTC opera solo,
con un tercio menos de volatilidad (B001). ¿La primera ruptura del rango del viernes durante el fin de semana
marca la dirección hasta el lunes?
  - Rango: máximo y mínimo del viernes 00-24 UTC (velas de 1 h).
  - Entrada: orden stop en los dos extremos (OCO: vale la primera que se active), activa del sábado 00 UTC al
    domingo 24 UTC. Relleno en max(apertura, nivel) / min(apertura, nivel). Una operación por fin de semana.
  - Stop: 'mitad' = mitad del rango del viernes; '03atr' = 0,3 × ATR14 diario del jueves (datos ya cerrados).
  - Salidas: 3R, 5R o stop móvil (a 1R pasa a la entrada y sigue a 1 stop inicial); máx. 48 h desde la entrada
    (puede llegar al lunes). Si en la misma vela se tocan stop y objetivo, cuenta el stop.
Variantes: 2 stops × 3 salidas = 6. Se elige con la MUESTRA (R neto Exness, desempate % meses +);
la validación se mira una vez. Azar: misma dirección y stop en pb abiertos en una hora al azar de un sábado o
domingo de OTRO fin de semana del mismo tramo. Invertida: vender la ruptura alcista / comprar la bajista
(mismo stop en pb y misma salida).

T7 (gestión, no señal): sobre B027 (T3·5R, sin cambiar sus parámetros), operar a media posición después de
2 pérdidas seguidas hasta la siguiente ganancia. Se compara R total, peor caída (R) y % de meses positivos.
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import motor
motor.usar('btc')
import b027_tendencia_rmultiplo as b27

MAX_H = 48
RNG = np.random.default_rng(33)
STOPS = ['mitad', '03atr']
SALIDAS = ['3R', '5R', 'movil']
stats, tramos, simular = b27.stats, b27.tramos, b27.simular


def atr_diario(d1):
    pc = d1['c'].shift(1)
    tr = pd.concat([d1['h'] - d1['l'], (d1['h'] - pc).abs(), (d1['l'] - pc).abs()], axis=1).max(axis=1)
    return tr.rolling(14).mean()


def operaciones(h1, atr, stop_tipo, salida, invertida=False):
    H, L, O, C = (h1[k].to_numpy() for k in 'hloc')
    idx = h1.index
    viernes = [d for d in pd.date_range(idx[0].normalize(), idx[-1].normalize(), freq='D') if d.weekday() == 4]
    ops = []
    for vi in viernes:
        a = idx.searchsorted(vi); b = idx.searchsorted(vi + pd.Timedelta(days=1)); c = idx.searchsorted(vi + pd.Timedelta(days=3))
        if b - a < 20 or c - b < 40:
            continue
        hi, lo = H[a:b].max(), L[a:b].min()
        jue = vi - pd.Timedelta(days=1)
        if jue not in atr.index or not np.isfinite(atr[jue]):
            continue
        rup = None
        for i in range(b, c):
            up, dn = H[i] >= hi, L[i] <= lo
            if up and dn:  # ambos en la misma vela: ambiguo, se descarta
                break
            if up:
                rup, ent = 1, max(O[i], hi); break
            if dn:
                rup, ent = -1, min(O[i], lo); break
        if rup is None:
            continue
        riesgo = (hi - lo) / 2 if stop_tipo == 'mitad' else 0.3 * atr[jue]
        lado = -rup if invertida else rup
        pnl, horas = simular(H, L, C, i, lado, ent, riesgo, salida)
        ops.append({'fecha': idx[i], 'lado': lado, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': horas,
                    'stop_pb': riesgo / ent * 1e4})
    return pd.DataFrame(ops)


def azar(h1, ops, salida, reps=30):
    H, L, O, C = (h1[k].to_numpy() for k in 'hloc')
    idx = h1.index
    finde = np.where((idx.weekday >= 5) & (np.arange(len(idx)) < len(idx) - MAX_H - 1))[0]
    corte = pd.Timestamp(motor.CORTE, tz='UTC')
    res = {'muestra': [], 'validacion': []}
    for _, op in ops.iterrows():
        val = op['fecha'] >= corte
        pool = finde[(idx[finde] >= corte) == val]
        sem = op['fecha'].to_period('W')
        for _ in range(reps):
            i = int(pool[RNG.integers(len(pool))])
            if idx[i].to_period('W') == sem:
                continue
            ent = O[i]; riesgo = op['stop_pb'] / 1e4 * ent
            pnl, _ = simular(H, L, C, i, op['lado'], ent, riesgo, salida)
            res['validacion' if val else 'muestra'].append((pnl - b27.BROKER / 1e4 * ent) / riesgo)
    out = {}
    for k, v in res.items():
        # p95 de la media del azar con el mismo n de operaciones
        n = sum((ops['fecha'] >= corte) == (k == 'validacion'))
        medias = [np.mean(RNG.choice(v, n)) for _ in range(500)]
        out[k] = {'R_exness': round(float(np.mean(v)), 3), 'p95_media': round(float(np.percentile(medias, 95)), 3), 'n': len(v)}
    return out


def t7(df):
    """Media posición si las 2 últimas operaciones YA CERRADAS al entrar fueron pérdidas (B027 se solapa: una
    versión que mira el resultado de la anterior aunque siga abierta mira el futuro). R neto Exness; base vs T7."""
    Rn = ((df['pnl'] - b27.BROKER / 1e4 * df['ent']) / df['riesgo']).to_numpy()
    ent = df['fecha'].to_numpy(); sal = (df['fecha'] + pd.to_timedelta(df['horas'], unit='h')).to_numpy()
    tam = np.ones(len(Rn))
    for k in range(len(Rn)):
        cerr = sorted((j for j in range(k) if sal[j] <= ent[k]), key=lambda j: sal[j])[-2:]
        tam[k] = 0.5 if len(cerr) == 2 and all(Rn[j] < 0 for j in cerr) else 1.0
    out = {}
    for nombre, r in (('base', Rn), ('T7', Rn * tam)):
        eq = np.cumsum(r); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
        mes = pd.Series(r).groupby(df['fecha'].dt.tz_localize(None).dt.to_period('M').to_numpy()).sum()
        out[nombre] = {'R_total': round(float(r.sum()), 1), 'R_medio': round(float(r.mean()), 3), 'peor_caida_R': round(dd, 1),
                       'R_total/caida': round(float(r.sum()) / dd, 2) if dd else None,
                       'meses_pos_pct': round(float((mes > 0).mean() * 100), 1)}
    out['pct_a_media'] = round(float((tam < 1).mean() * 100), 1)
    return out


def main():
    h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
    h1 = h1[h1.index >= pd.Timestamp('2019-01-01', tz='UTC')]
    atr = atr_diario(d1)
    variantes = {}
    for st in STOPS:
        for s in SALIDAS:
            df = operaciones(h1, atr, st, s)
            m, v = tramos(df)
            variantes[f'{st}·{s}'] = {'df': df, 'muestra': stats(m), 'validacion_oculta': stats(v)}
    print('MUESTRA (elegir aquí):')
    for k, x in variantes.items():
        s = x['muestra']
        print(f"  {k:12s} n={s['n']} ac={s['aciertos_pct']}% RB={s['RB_medio']} R_exn={s['R_neto_exness']} t={s['t_R_exness']} meses+={s['meses_pos_pct']}% stop_pb={variantes[k]['df']['stop_pb'].median():.0f}")
    elegida = max(variantes, key=lambda k: (variantes[k]['muestra']['R_neto_exness'], variantes[k]['muestra']['meses_pos_pct']))
    st, s = elegida.split('·')
    df = variantes[elegida]['df']
    m, v = tramos(df)
    inv = operaciones(h1, atr, st, s, invertida=True); im, iv = tramos(inv)
    # T7 sobre B027 T3·5R
    ctx = b27.contexto(d1); ctx = ctx[ctx.index >= pd.Timestamp('2019-01-01', tz='UTC')]
    d27 = b27.operaciones(h1, ctx, 'T3', '5R'); m27, v27 = tramos(d27)
    res = {
        'elegida': elegida, 'variantes_probadas': len(variantes) + 1,
        'muestra': stats(m), 'validacion': stats(v),
        'stop_pb_mediana': {'muestra': round(float(m['stop_pb'].median()), 0), 'validacion': round(float(v['stop_pb'].median()), 0)},
        'largos_cortos_R_exness': {k: {('largos' if l == 1 else 'cortos'): round(float(((x['pnl'] - b27.BROKER / 1e4 * x['ent']) / x['riesgo'])[x['lado'] == l].mean()), 3) for l in (1, -1)} for k, x in (('muestra', m), ('validacion', v))},
        'invertida': {'muestra': stats(im), 'validacion': stats(iv)},
        'azar': azar(h1, df, s),
        'otras_variantes_muestra': {k: {kk: x['muestra'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in variantes.items()},
        'otras_variantes_validacion': {k: {kk: x['validacion_oculta'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in variantes.items()},
        'T7_sobre_B027': {'muestra': t7(m27), 'validacion': t7(v27)},
    }
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b033_resultado.json')
    json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1, default=str)
    print('ELEGIDA', elegida)
    for k in ('muestra', 'validacion'):
        print(k.upper(), json.dumps({kk: vv for kk, vv in res[k].items() if kk != 'R_por_anio'}, ensure_ascii=False))
        print('   por año', res[k]['R_por_anio'])
    print('LARGOS/CORTOS', res['largos_cortos_R_exness'])
    for k in ('muestra', 'validacion'):
        x = res['invertida'][k]; print('INVERTIDA', k, x['n'], x['aciertos_pct'], x['R_neto_exness'], x['meses_pos_pct'])
    print('AZAR', res['azar'])
    print('OTRAS VALIDACION', res['otras_variantes_validacion'])
    print('T7', json.dumps(res['T7_sobre_B027'], ensure_ascii=False))
    return res


if __name__ == '__main__':
    res = main()
    a, b = res['muestra'], res['validacion']
    pasa = all(x['R_neto_exness'] > 0 and x['aciertos_pct'] > x['equilibrio_pct'] and x['meses_pos_pct'] > 50 for x in (a, b))
    pasa = pasa and b['R_neto_exness'] > res['azar']['validacion']['p95_media']
    motor.registrar('B033', 'Ruptura del rango del viernes durante el fin de semana (+ T7 sobre B027)',
                    'Orden stop OCO en el máximo/mínimo del viernes UTC, activa sábado-domingo; stop mitad del rango o 0,3 ATR; 3R/5R/móvil, 48 h.',
                    {k: res[k] for k in ('elegida', 'variantes_probadas', 'muestra', 'validacion', 'invertida', 'azar', 'T7_sobre_B027')},
                    codigo='btc/hipotesis/b033_rango_viernes_finde.py', estado='seguimiento' if pasa else 'rechazada',
                    nota='Pasa el filtro' if pasa else 'No pasa el filtro')
    print('ESTADO', 'seguimiento' if pasa else 'rechazada')
