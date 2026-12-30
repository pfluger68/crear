"""B045 (era B013, pendiente) · Compresión de Bollinger DIARIA y ruptura de la banda, intradía, 1-2 días, R:B alto.

Idea (domingo 27-12): B039 probó el squeeze en 4 h (rechazado: la compresión anticipa movimiento, no dirección).
B013 (pendiente desde noviembre) era la versión diaria. Se prueba con la geometría de B027/B042: orden stop en la
banda de Bollinger de AYER, stop 0,5 ATR diario, objetivo lejano. Pocas señales (solo días de compresión).
  - Contexto (todo con datos hasta AYER): BB(20, 2) de cierres diarios; ancho = (sup − inf) / media;
    percentil del ancho de ayer frente a los 120 días previos. Compresión si percentil ≤ umbral (10 % o 25 %).
  - Día D con compresión: orden stop en la banda superior e inferior de ayer; primer toque en 1 h
    (si salta, a la apertura; si toca las dos en la misma vela, nada). Una por día.
  - Filtro: 'todas' o 'sma200' (solo a favor de la SMA 200 diaria de ayer).
  - Stop 0,5 ATR14 diario; salidas 3R / 5R / stop móvil (simulador de B027), máx. 48 h.
Variantes: 2 umbrales × 2 filtros × 3 salidas = 12. Elección con la MUESTRA (R neto Exness, desempate % meses +);
validación una vez. Azar (B038: vela al azar de otro día, misma geometría) e invertida.
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
import motor
motor.usar('btc')
import b027_tendencia_rmultiplo as b27
import b038_sopa_tortuga as b38

UMBRALES = {'p10': 0.10, 'p25': 0.25}
FILTROS = ['todas', 'sma200']
SALIDAS = ['3R', '5R', 'movil']
K_STOP = 0.5
stats, tramos, simular = b27.stats, b27.tramos, b27.simular


def contexto(d1):
    d = d1.copy()
    pc = d['c'].shift(1)
    tr = pd.concat([d['h'] - d['l'], (d['h'] - pc).abs(), (d['l'] - pc).abs()], axis=1).max(axis=1)
    d['atr'] = tr.rolling(14).mean()
    d['sma200'] = d['c'].rolling(200).mean()
    m = d['c'].rolling(20).mean(); s = d['c'].rolling(20).std()
    d['sup'] = m + 2 * s; d['inf'] = m - 2 * s
    d['ancho'] = (d['sup'] - d['inf']) / m
    d['pct'] = d['ancho'].rolling(121).apply(lambda x: (x[:-1] < x[-1]).mean(), raw=True)
    return d[['c', 'atr', 'sma200', 'sup', 'inf', 'ancho', 'pct']].shift(1).dropna()  # hasta AYER


def operaciones(h1, ctx, umbral, filtro, salida, invertida=False):
    H, L, O, C = (h1[k].to_numpy() for k in 'hloc')
    idx = h1.index
    ops = []
    for dia, row in ctx[ctx['pct'] <= umbral].iterrows():
        a = idx.searchsorted(dia); b = idx.searchsorted(dia + pd.Timedelta(days=1))
        if b - a < 20 or b + 50 > len(C):
            continue
        hi, lo = row['sup'], row['inf']
        i = ent = tend = None
        for j in range(a, b):
            ta, tb = H[j] >= hi, L[j] <= lo
            if ta and tb:
                break
            if ta:
                i, tend, ent = j, 1, max(O[j], hi); break
            if tb:
                i, tend, ent = j, -1, min(O[j], lo); break
        if i is None:
            continue
        if filtro == 'sma200' and ((tend == 1 and row['c'] < row['sma200']) or (tend == -1 and row['c'] > row['sma200'])):
            continue
        riesgo = K_STOP * row['atr']
        lado = -tend if invertida else tend
        pnl, horas = simular(H, L, C, i, lado, ent, riesgo, salida)
        ops.append({'fecha': idx[i], 'lado': lado, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': horas,
                    'stop_pb': riesgo / ent * 1e4})
    return pd.DataFrame(ops)


def main():
    h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
    h1 = h1[h1.index >= pd.Timestamp('2018-12-01', tz='UTC')]
    ctx = contexto(d1)
    ctx = ctx[ctx.index >= pd.Timestamp('2019-01-01', tz='UTC')]
    variantes = {}
    for u, thr in UMBRALES.items():
        for f in FILTROS:
            for s in SALIDAS:
                df = operaciones(h1, ctx, thr, f, s)
                m, v = tramos(df)
                variantes[f'{u}·{f}·{s}'] = {'df': df, 'muestra': stats(m), 'validacion_oculta': stats(v)}
    print('MUESTRA (elegir aquí):')
    for key, x in variantes.items():
        s = x['muestra']
        print(f"  {key:20s} n={s['n']} sem={s['por_semana']} ac={s['aciertos_pct']}% RB={s['RB_medio']} R_exn={s['R_neto_exness']} t={s['t_R_exness']} meses+={s['meses_pos_pct']}%")
    elegida = max(variantes, key=lambda q: (variantes[q]['muestra']['R_neto_exness'], variantes[q]['muestra']['meses_pos_pct']))
    u, f, s = elegida.split('·')
    df = variantes[elegida]['df']
    m, v = tramos(df)
    inv = operaciones(h1, ctx, UMBRALES[u], f, s, invertida=True); im, iv = tramos(inv)
    res = {
        'hipotesis': 'B045', 'elegida': elegida, 'variantes_probadas': len(variantes),
        'muestra': stats(m), 'validacion': stats(v),
        'stop_pb_mediana': {'muestra': round(float(m['stop_pb'].median()), 0), 'validacion': round(float(v['stop_pb'].median()), 0)},
        'invertida': {'muestra': stats(im), 'validacion': stats(iv)},
        'azar': b38.azar(h1, df, s),
        'otras_variantes_muestra': {q: {kk: x['muestra'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for q, x in variantes.items()},
        'otras_variantes_validacion': {q: {kk: x['validacion_oculta'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for q, x in variantes.items()},
        'niveles_hoy': {kk: round(float(vv), 3) for kk, vv in ctx.iloc[-1].items()}, 'dia_niveles': str(ctx.index[-1].date()),
    }
    sm, sv = res['muestra'], res['validacion']
    pasa = all(x['R_neto_exness'] > 0 and x['aciertos_pct'] > (x['equilibrio_pct'] or 100) and x['meses_pos_pct'] > 50 for x in (sm, sv))
    res['pasa_filtro_basico'] = bool(pasa)
    pasa = pasa and all(res[q]['R_neto_exness'] > res['azar'][q]['p95'] for q in ('muestra', 'validacion'))
    res['pasa_filtro'] = bool(pasa)
    motor.registrar('B045', 'Compresión de Bollinger diaria y ruptura de la banda (era B013), orden stop, 1-2 días',
                    'Día D con el ancho BB(20,2) de ayer en percentil ≤ 10/25 % de 120 días: orden stop en las bandas de ayer (primer toque en 1 h); filtro todas o SMA200; stop 0,5 ATR diario; 3R/5R/móvil, 48 h.',
                    {q: res[q] for q in ('elegida', 'variantes_probadas', 'muestra', 'validacion', 'invertida', 'azar', 'otras_variantes_muestra', 'otras_variantes_validacion')},
                    codigo='btc/hipotesis/b045_squeeze_bollinger_diario.py', estado='seguimiento' if pasa else 'rechazada',
                    nota='Pasa el filtro' if pasa else 'No pasa el filtro')
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b045_resultado.json'), 'w') as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
    print('ELEGIDA', elegida, 'pasa' if pasa else 'NO pasa', '(básico:', res['pasa_filtro_basico'], ')')
    for q in ('muestra', 'validacion'):
        x = res[q]
        print(q, {kk: x[kk] for kk in ('n', 'por_semana', 'aciertos_pct', 'equilibrio_pct', 'RB_medio', 'R_bruto', 'R_neto_10pb', 'R_neto_exness', 't_R_exness', 'media_bruta_pb', 'neta_10pb', 'neta_exness_pb', 'peor_racha', 'semanas_pos_pct', 'meses_pos_pct', 'pasa_noche_pct', 'R_por_anio')})
        print('  invertida', {kk: res['invertida'][q][kk] for kk in ('n', 'aciertos_pct', 'R_neto_exness', 'meses_pos_pct')}, 'azar', res['azar'][q])
    print('validacion otras', res['otras_variantes_validacion'])
    print('stop', res['stop_pb_mediana'], 'niveles', res['dia_niveles'], res['niveles_hoy'])
    return res


if __name__ == '__main__':
    main()
