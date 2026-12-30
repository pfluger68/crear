"""B043 · Ruptura de la barra interior de 4 h (inside bar), orden stop, 1-2 días, R:B alto.

Idea (viernes 25-12): lo único con algo de ventaja en BTC es seguir rupturas (B027, B042), pero con pocos meses
positivos. La barra interior (rango dentro del de la vela madre) es una compresión local con un nivel de entrada
y un stop naturales (el otro lado de la madre o de la interior), más frecuente que la ruptura de 20 días.
Nunca se probó (B022 fue NR7 diario; B039 el squeeze de Bollinger de 4 h).
  - Velas de 4 h alineadas a UTC (00, 04, ..., 20) construidas con las de 1 h. Interior: máximo < máximo de la
    madre y mínimo > mínimo de la madre. Sin mirar el futuro: se opera a partir del cierre de la interior.
  - Entrada: orden stop en el máximo (mínimo) de la madre durante las 8 h siguientes (dos velas de 4 h);
    primer toque en 1 h (si salta, a la apertura); si una vela de 1 h toca los dos lados, nada. Una por día UTC.
  - Filtro: 'todas' o 'sma200' (a favor de la SMA de 200 días de ayer, el filtro elegido en B042).
  - Stop: 'madre' (otro lado de la madre) o 'interior' (otro lado de la interior); mínimo 1 ATR de 1 h (B026).
  - Salidas 3R / 5R / stop móvil, máx. 48 h (simulador de B027: stop primero si stop y objetivo en la misma vela).
Variantes: 2 × 2 × 3 = 12. Elección con la MUESTRA (R neto Exness, desempate % meses +); validación una vez.
Azar (vela al azar de otro día, misma geometría, 200 reps) e invertida (vender la ruptura).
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
STOPS = ['madre', 'interior']
SALIDAS = ['3R', '5R', 'movil']
stats, tramos, simular = b27.stats, b27.tramos, b27.simular


def preparar(h1, d1):
    h4 = h1.resample('4h', origin='epoch', label='left', closed='left').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    interior = (h4['h'] < h4['h'].shift(1)) & (h4['l'] > h4['l'].shift(1))
    ev = pd.DataFrame({'mh': h4['h'].shift(1), 'ml': h4['l'].shift(1), 'ih': h4['h'], 'il': h4['l']})[interior]
    ev.index = ev.index + pd.Timedelta(hours=4)  # momento en que la interior ya cerró
    sma = d1['c'].rolling(200).mean().shift(1)    # SMA200 hasta ayer
    cierre_ayer = d1['c'].shift(1)
    pc = h1['c'].shift(1)
    tr = pd.concat([h1['h'] - h1['l'], (h1['h'] - pc).abs(), (h1['l'] - pc).abs()], axis=1).max(axis=1)
    atr1h = tr.rolling(24).mean().shift(1)
    return ev, sma, cierre_ayer, atr1h


def operaciones(h1, prep, filtro, tipo_stop, salida, invertida=False):
    ev, sma, cayer, atr1h = prep
    H, L, O, C = (h1[k].to_numpy() for k in 'hloc')
    A = atr1h.to_numpy()
    idx = h1.index
    ops, usados = [], set()
    for t, row in ev.iterrows():
        a = idx.searchsorted(t)
        if a + 60 > len(C) or a == 0:
            continue
        i = tend = ent = None
        for j in range(a, min(a + 8, len(C))):
            ta, tb = H[j] >= row['mh'], L[j] <= row['ml']
            if ta and tb:
                break
            if ta:
                i, tend, ent = j, 1, max(O[j], row['mh']); break
            if tb:
                i, tend, ent = j, -1, min(O[j], row['ml']); break
        if i is None:
            continue
        dia = idx[i].normalize()
        if dia in usados:
            continue
        d = dia.tz_localize(None) if dia.tzinfo is None else dia
        s, c = sma.get(d, np.nan), cayer.get(d, np.nan)
        if filtro == 'sma200':
            if not (s == s) or (tend == 1 and c < s) or (tend == -1 and c > s):
                continue
        lado_stop = (row['ml'] if tend == 1 else row['mh']) if tipo_stop == 'madre' else (row['il'] if tend == 1 else row['ih'])
        riesgo = max(abs(ent - lado_stop), A[i] if A[i] == A[i] else 0)
        if riesgo <= 0:
            continue
        usados.add(dia)
        lado = -tend if invertida else tend
        pnl, horas = simular(H, L, C, i, lado, ent, riesgo, salida)
        ops.append({'fecha': idx[i], 'lado': lado, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': horas,
                    'stop_pb': riesgo / ent * 1e4})
    return pd.DataFrame(ops)


def main():
    h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
    h1 = h1[h1.index >= pd.Timestamp('2018-12-01', tz='UTC')]
    prep = preparar(h1, d1)
    ini = pd.Timestamp('2019-01-01', tz='UTC')
    prep = (prep[0][prep[0].index >= ini],) + prep[1:]
    variantes = {}
    for f in FILTROS:
        for st in STOPS:
            for s in SALIDAS:
                df = operaciones(h1, prep, f, st, s)
                m, v = tramos(df)
                variantes[f'{f}·{st}·{s}'] = {'df': df, 'muestra': stats(m), 'validacion_oculta': stats(v)}
    print('MUESTRA (elegir aquí):')
    for key, x in variantes.items():
        s = x['muestra']
        print(f"  {key:22s} n={s['n']} sem={s['por_semana']} ac={s['aciertos_pct']}% RB={s['RB_medio']} R_exn={s['R_neto_exness']} t={s['t_R_exness']} meses+={s['meses_pos_pct']}% stop_pb={x['df']['stop_pb'].median():.0f}")
    elegida = max(variantes, key=lambda q: (variantes[q]['muestra']['R_neto_exness'], variantes[q]['muestra']['meses_pos_pct']))
    f, st, s = elegida.split('·')
    df = variantes[elegida]['df']
    m, v = tramos(df)
    inv = operaciones(h1, prep, f, st, s, invertida=True); im, iv = tramos(inv)
    res = {
        'hipotesis': 'B043', 'elegida': elegida, 'variantes_probadas': len(variantes),
        'muestra': stats(m), 'validacion': stats(v),
        'stop_pb_mediana': {'muestra': round(float(m['stop_pb'].median()), 0), 'validacion': round(float(v['stop_pb'].median()), 0)},
        'invertida': {'muestra': stats(im), 'validacion': stats(iv)},
        'azar': b38.azar(h1, df, s),
        'otras_variantes_muestra': {q: {kk: x['muestra'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for q, x in variantes.items()},
        'otras_variantes_validacion': {q: {kk: x['validacion_oculta'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for q, x in variantes.items()},
        'ultimas_senales': df.tail(5).assign(fecha=lambda x: x['fecha'].astype(str)).round(1).to_dict('records'),
    }
    sm, sv = res['muestra'], res['validacion']
    pasa = all(x['R_neto_exness'] > 0 and x['aciertos_pct'] > (x['equilibrio_pct'] or 100) and x['meses_pos_pct'] > 50 for x in (sm, sv))
    res['pasa_filtro_basico'] = bool(pasa)
    pasa = pasa and all(res[q]['R_neto_exness'] > res['azar'][q]['p95'] for q in ('muestra', 'validacion'))
    res['pasa_filtro'] = bool(pasa)
    motor.registrar('B043', 'Ruptura de la barra interior de 4 h, orden stop, 1-2 días',
                    'Vela de 4 h interior (dentro de la madre); orden stop en el extremo de la madre durante 8 h; filtro todas o a favor de la SMA200; stop en el otro lado de la madre o de la interior (mín. 1 ATR de 1 h); 3R/5R/móvil, 48 h; una por día.',
                    {q: res[q] for q in ('elegida', 'variantes_probadas', 'muestra', 'validacion', 'invertida', 'azar', 'otras_variantes_muestra', 'otras_variantes_validacion')},
                    codigo='btc/hipotesis/b043_barra_interior_4h.py', estado='seguimiento' if pasa else 'rechazada',
                    nota='Pasa el filtro' if pasa else 'No pasa el filtro')
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b043_resultado.json'), 'w') as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
    print('ELEGIDA', elegida, 'pasa' if pasa else 'NO pasa', '(básico:', res['pasa_filtro_basico'], ')')
    for q in ('muestra', 'validacion'):
        x = res[q]
        print(q, {kk: x[kk] for kk in ('n', 'por_semana', 'aciertos_pct', 'equilibrio_pct', 'RB_medio', 'R_bruto', 'R_neto_10pb', 'R_neto_exness', 't_R_exness', 'media_bruta_pb', 'neta_10pb', 'neta_exness_pb', 'peor_racha', 'semanas_pos_pct', 'meses_pos_pct', 'pasa_noche_pct', 'R_por_anio')})
        print('  invertida', {kk: res['invertida'][q][kk] for kk in ('n', 'aciertos_pct', 'R_neto_exness', 'meses_pos_pct')}, 'azar', res['azar'][q])
    print('validacion otras', res['otras_variantes_validacion'])
    print('stop', res['stop_pb_mediana'])
    return res


if __name__ == '__main__':
    main()
