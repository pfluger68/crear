"""B042 · Ruptura del extremo de 20 días (sistema 1 de las tortugas) operada intradía, 1-2 días, R:B alto.

Idea (jueves 24-12): B038 probó DESVANECER la perforación del extremo de 20 días (rechazada) y su invertida
(seguir la ruptura tras volver adentro) salió +0,47 / +0,15R, inestable. Nunca se probó la ruptura directa,
la entrada clásica de Dennis/Faith: orden stop en el máximo (mínimo) de los 20 días previos. Es poco frecuente
(≈ 1 por semana o menos), coherente con "pocas operaciones de R:B alto".
  - Día D: nivel alto = máximo de los 20 días anteriores (hasta ayer), nivel bajo = mínimo; sin mirar el futuro.
  - Entrada: orden stop en el primer nivel que toque una vela de 1 h del día D (si salta, a la apertura).
    Si en la misma vela se tocan los dos, se descarta el día. Una operación por día.
  - Filtro: 'todas' o 'mom20' (solo a favor del momentum de 20 días de ayer; en una ruptura de 20 días casi
    siempre coincide, así que mide poco) → se usa en su lugar 'sma200' (a favor de la media de 200 días).
  - Stop: 0,5 ATR diario (el de B027) o 1 ATR diario. Salidas 3R / 5R / stop móvil, máx. 48 h (simulador de B027:
    stop primero si stop y objetivo en la misma vela).
Variantes: 2 filtros × 2 stops × 3 salidas = 12. Elección con la MUESTRA (R neto Exness, desempate % meses +);
validación una vez. Azar (B038: vela al azar de otro día, misma geometría, 200 reps) e invertida (vender la ruptura).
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

FILTROS = ['todas', 'sma200']
STOPS = {'0.5atr': 0.5, '1atr': 1.0}
SALIDAS = ['3R', '5R', 'movil']
stats, tramos, simular = b27.stats, b27.tramos, b27.simular


def contexto(d1):
    d = d1.copy()
    pc = d['c'].shift(1)
    tr = pd.concat([d['h'] - d['l'], (d['h'] - pc).abs(), (d['l'] - pc).abs()], axis=1).max(axis=1)
    d['atr'] = tr.rolling(14).mean()
    d['sma200'] = d['c'].rolling(200).mean()
    d['hi20'] = d['h'].rolling(20).max()
    d['lo20'] = d['l'].rolling(20).min()
    return d[['c', 'atr', 'sma200', 'hi20', 'lo20']].shift(1).dropna()  # todo con datos hasta AYER


def operaciones(h1, ctx, filtro, k_stop, salida, invertida=False):
    H, L, O, C = (h1[k].to_numpy() for k in 'hloc')
    idx = h1.index
    ops = []
    for dia, row in ctx.iterrows():
        a = idx.searchsorted(dia); b = idx.searchsorted(dia + pd.Timedelta(days=1))
        if b - a < 20 or b + 50 > len(C):
            continue
        hi, lo = row['hi20'], row['lo20']
        i = ent = tend = None
        for j in range(a, b):
            toca_a, toca_b = H[j] >= hi, L[j] <= lo
            if toca_a and toca_b:
                break
            if toca_a:
                i, tend, ent = j, 1, max(O[j], hi); break
            if toca_b:
                i, tend, ent = j, -1, min(O[j], lo); break
        if i is None:
            continue
        if filtro == 'sma200' and ((tend == 1 and row['c'] < row['sma200']) or (tend == -1 and row['c'] > row['sma200'])):
            continue
        riesgo = k_stop * row['atr']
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
    for f in FILTROS:
        for st, k in STOPS.items():
            for s in SALIDAS:
                df = operaciones(h1, ctx, f, k, s)
                m, v = tramos(df)
                variantes[f'{f}·{st}·{s}'] = {'df': df, 'muestra': stats(m), 'validacion_oculta': stats(v)}
    print('MUESTRA (elegir aquí):')
    for key, x in variantes.items():
        s = x['muestra']
        print(f"  {key:20s} n={s['n']} sem={s['por_semana']} ac={s['aciertos_pct']}% RB={s['RB_medio']} R_exn={s['R_neto_exness']} t={s['t_R_exness']} meses+={s['meses_pos_pct']}% stop_pb={x['df']['stop_pb'].median():.0f}")
    elegida = max(variantes, key=lambda q: (variantes[q]['muestra']['R_neto_exness'], variantes[q]['muestra']['meses_pos_pct']))
    f, st, s = elegida.split('·')
    df = variantes[elegida]['df']
    m, v = tramos(df)
    inv = operaciones(h1, ctx, f, STOPS[st], s, invertida=True); im, iv = tramos(inv)
    res = {
        'hipotesis': 'B042', 'elegida': elegida, 'variantes_probadas': len(variantes),
        'muestra': stats(m), 'validacion': stats(v),
        'stop_pb_mediana': {'muestra': round(float(m['stop_pb'].median()), 0), 'validacion': round(float(v['stop_pb'].median()), 0)},
        'invertida': {'muestra': stats(im), 'validacion': stats(iv)},
        'azar': b38.azar(h1, df, s),
        'otras_variantes_muestra': {q: {kk: x['muestra'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for q, x in variantes.items()},
        'otras_variantes_validacion': {q: {kk: x['validacion_oculta'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for q, x in variantes.items()},
        'ultimas_senales': df.tail(5).assign(fecha=lambda x: x['fecha'].astype(str)).round(1).to_dict('records'),
        'niveles_hoy': {kk: round(float(vv), 1) for kk, vv in ctx.iloc[-1].items()}, 'dia_niveles': str(ctx.index[-1].date()),
    }
    sm, sv = res['muestra'], res['validacion']
    pasa = all(x['R_neto_exness'] > 0 and x['aciertos_pct'] > (x['equilibrio_pct'] or 100) and x['meses_pos_pct'] > 50 for x in (sm, sv))
    res['pasa_filtro_basico'] = bool(pasa)
    pasa = pasa and all(res[q]['R_neto_exness'] > res['azar'][q]['p95'] for q in ('muestra', 'validacion'))
    res['pasa_filtro'] = bool(pasa)
    motor.registrar('B042', 'Ruptura del extremo de 20 días (tortugas) intradía, orden stop, 1-2 días',
                    'Día D: orden stop en el máximo/mínimo de los 20 días previos (primer toque en 1 h); filtro todas o a favor de la SMA200; stop 0,5 o 1 ATR diario; 3R/5R/móvil, 48 h.',
                    {q: res[q] for q in ('elegida', 'variantes_probadas', 'muestra', 'validacion', 'invertida', 'azar', 'otras_variantes_muestra', 'otras_variantes_validacion')},
                    codigo='btc/hipotesis/b042_ruptura_20d_tortugas.py', estado='seguimiento' if pasa else 'rechazada',
                    nota='Pasa el filtro' if pasa else 'No pasa el filtro')
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b042_resultado.json'), 'w') as fh:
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
