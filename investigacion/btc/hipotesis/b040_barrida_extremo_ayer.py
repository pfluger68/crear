"""B040 · Barrida del máximo/mínimo de ayer con vuelta en la misma vela de 1 h (falsa ruptura de 1 día), R:B alto.

Idea (martes 22-12, semana de Navidad): B027 (seguir la ruptura del extremo de ayer) es lo único con algo de ventaja;
B038 probó la falsa ruptura del extremo de 20 días (sin ventaja). Aquí, la versión intradía de 1 día, pensada para
pocas entradas con stop corto y objetivo lejano: una vela de 1 h que supera el máximo (mínimo) de ayer y CIERRA de
nuevo dentro del rango de ayer → entrar en contra de la barrida al cierre de esa vela.
  - Stop: el extremo de la vela de la barrida ("estructura"), con un mínimo de 0,5 ATR de 1 h (24 velas); o el
    mismo con mínimo de 1 ATR de 1 h ("atr", lo que pide B026: stops < 1 ATR quedan dentro del ruido).
  - Salidas: 3R o 5R, máx. 48 h (simulador de B027, stop primero si la vela toca los dos).
  - Filtro: todas, o solo barridas CONTRA el momentum de 20 días (barrida del mínimo con mom20 > 0 → compra;
    del máximo con mom20 < 0 → venta), es decir, la barrida como retroceso dentro de la tendencia.
  - Una operación por día UTC (la primera barrida que cierra dentro).
Variantes: 2 stops × 2 salidas × 2 filtros = 8. Elección con la MUESTRA (R neto Exness, desempate % meses +);
validación una vez. Azar (B038: velas de otro día del mismo tramo, misma geometría, 200 repeticiones) e invertida
(seguir la barrida, mismo stop en pb y salida).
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

STOPS = ['estructura', 'atr']
SALIDAS = ['3R', '5R']
FILTROS = ['todas', 'contra_mom']
stats, tramos, simular = b27.stats, b27.tramos, b27.simular


def contexto(d1):
    d = d1.copy()
    ctx = pd.DataFrame({'h': d['h'], 'l': d['l'], 'mom20': d['c'] / d['c'].shift(20) - 1})
    return ctx.shift(1).dropna()  # datos de AYER para el día del índice


def operaciones(h1, ctx, stop, salida, filtro, invertida=False):
    H, L, O, C = (h1[k].to_numpy() for k in 'hloc')
    idx = h1.index
    pc = np.r_[np.nan, C[:-1]]
    tr = np.nanmax(np.c_[H - L, np.abs(H - pc), np.abs(L - pc)], axis=1)
    atr = pd.Series(tr).rolling(24).mean().shift(1).to_numpy()  # ATR hasta la vela anterior
    ops = []
    for dia, row in ctx.iterrows():
        a = idx.searchsorted(dia); b = idx.searchsorted(dia + pd.Timedelta(days=1))
        if b - a < 20 or a < 30:
            continue
        for i in range(a, b):
            lado = 0
            if H[i] > row['h'] and C[i] < row['h']:
                lado, ext = -1, H[i]
            elif L[i] < row['l'] and C[i] > row['l']:
                lado, ext = 1, L[i]
            if lado == 0:
                # si la vela rompe y cierra fuera, el día ya no cuenta como barrida más tarde (se busca la primera)
                if C[i] > row['h'] or C[i] < row['l']:
                    break
                continue
            if filtro == 'contra_mom' and np.sign(row['mom20']) != lado:
                break
            minimo = (0.5 if stop == 'estructura' else 1.0) * atr[i]
            riesgo = max(abs(C[i] - ext), minimo)
            if not np.isfinite(riesgo) or riesgo <= 0:
                break
            l = -lado if invertida else lado
            pnl, horas = simular(H, L, C, i + 1, l, C[i], riesgo, salida)
            ops.append({'fecha': idx[i], 'lado': l, 'ent': C[i], 'riesgo': riesgo, 'pnl': pnl, 'horas': horas,
                        'stop_pb': riesgo / C[i] * 1e4})
            break
    return pd.DataFrame(ops)


def main():
    h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
    h1 = h1[h1.index >= pd.Timestamp('2019-01-01', tz='UTC')]
    ctx = contexto(d1); ctx = ctx[ctx.index >= pd.Timestamp('2019-01-02', tz='UTC')]
    variantes = {}
    for st in STOPS:
        for s in SALIDAS:
            for f in FILTROS:
                df = operaciones(h1, ctx, st, s, f)
                m, v = tramos(df)
                variantes[f'{st}·{s}·{f}'] = {'df': df, 'muestra': stats(m), 'validacion_oculta': stats(v)}
    print('MUESTRA (elegir aquí):')
    for k, x in variantes.items():
        s = x['muestra']
        print(f"  {k:26s} n={s['n']} sem={s['por_semana']} ac={s['aciertos_pct']}% RB={s['RB_medio']} R_exn={s['R_neto_exness']} t={s['t_R_exness']} meses+={s['meses_pos_pct']}% stop_pb={x['df']['stop_pb'].median():.0f}")
    elegida = max(variantes, key=lambda k: (variantes[k]['muestra']['R_neto_exness'], variantes[k]['muestra']['meses_pos_pct']))
    st, s, f = elegida.split('·')
    df = variantes[elegida]['df']
    m, v = tramos(df)
    inv = operaciones(h1, ctx, st, s, f, invertida=True); im, iv = tramos(inv)
    res = {
        'hipotesis': 'B040', 'elegida': elegida, 'variantes_probadas': len(variantes),
        'muestra': stats(m), 'validacion': stats(v),
        'stop_pb_mediana': {'muestra': round(float(m['stop_pb'].median()), 0), 'validacion': round(float(v['stop_pb'].median()), 0)},
        'invertida': {'muestra': stats(im), 'validacion': stats(iv)},
        'azar': b38.azar(h1, df, s),
        'otras_variantes_muestra': {k: {kk: x['muestra'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in variantes.items()},
        'otras_variantes_validacion': {k: {kk: x['validacion_oculta'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in variantes.items()},
        'ultimas_senales': df.tail(5).assign(fecha=lambda x: x['fecha'].astype(str)).round(1).to_dict('records'),
    }
    sm, sv = res['muestra'], res['validacion']
    pasa = all(x['R_neto_exness'] > 0 and x['aciertos_pct'] > (x['equilibrio_pct'] or 100) and x['meses_pos_pct'] > 50 for x in (sm, sv))
    res['pasa_filtro_basico'] = bool(pasa)
    pasa = pasa and all(res[k]['R_neto_exness'] > res['azar'][k]['p95'] for k in ('muestra', 'validacion'))
    res['pasa_filtro'] = bool(pasa)
    motor.registrar('B040', 'Barrida del máximo/mínimo de ayer con vuelta en la misma vela de 1 h (falsa ruptura de 1 día)',
                    'Vela de 1 h que supera el extremo de ayer y cierra dentro → en contra al cierre; stop en el extremo de la barrida (mín. 0,5 o 1 ATR 1 h); 3R/5R, 48 h; todas o solo contra el mom20.',
                    {k: res[k] for k in ('elegida', 'variantes_probadas', 'muestra', 'validacion', 'invertida', 'azar', 'otras_variantes_muestra', 'otras_variantes_validacion')},
                    codigo='btc/hipotesis/b040_barrida_extremo_ayer.py', estado='seguimiento' if pasa else 'rechazada',
                    nota='Pasa el filtro' if pasa else 'No pasa el filtro')
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b040_resultado.json'), 'w') as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
    print('ELEGIDA', elegida, 'pasa' if pasa else 'NO pasa', '(básico:', res['pasa_filtro_basico'], ')')
    for k in ('muestra', 'validacion'):
        x = res[k]
        print(k, {kk: x[kk] for kk in ('n', 'por_semana', 'aciertos_pct', 'equilibrio_pct', 'RB_medio', 'R_bruto', 'R_neto_10pb', 'R_neto_exness', 't_R_exness', 'media_bruta_pb', 'neta_10pb', 'neta_exness_pb', 'peor_racha', 'semanas_pos_pct', 'meses_pos_pct', 'pasa_noche_pct', 'R_por_anio')})
        print('  invertida', {kk: res['invertida'][k][kk] for kk in ('n', 'aciertos_pct', 'R_neto_exness', 'meses_pos_pct')}, 'azar', res['azar'][k])
    print('validacion otras', res['otras_variantes_validacion'])
    print('stop', res['stop_pb_mediana'], 'ultimas', res['ultimas_senales'][-3:])
    return res


if __name__ == '__main__':
    main()
