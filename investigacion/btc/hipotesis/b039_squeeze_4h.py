"""B039 · Squeeze de Bollinger en 4 h: ruptura de la banda tras compresión, con objetivo amplio (1-2 días).

Idea (lunes 21-12): B013 (compresión diaria, 5-10 días) sigue pendiente pero su horizonte es largo para el objetivo
intradía. Versión de 4 h: tras un periodo de volatilidad comprimida (ancho de Bollinger 20·2 de 4 h en su p10 de
90 días), la primera ruptura de la banda suele iniciar un movimiento direccional; el stop natural es la media (SMA20
de 4 h), con lo que un objetivo de 3-5R queda dentro de un movimiento normal de 1-2 días. Pocas señales por semana.
  - Velas de 4 h (UTC, desde las de 1 h). Ancho = 4·desvío/media. Squeeze = ancho de la última vela de 4 h CERRADA
    ≤ percentil 10 de los 540 anchos previos (incluida ella).
  - Señal: una vela de 1 h cierra por encima (debajo) de la banda superior (inferior) de la última vela de 4 h
    cerrada estando en squeeze → entrar a favor al cierre. Stop: la media de 4 h, mínimo 1 ATR de 1 h (24 velas).
  - Una operación por día UTC (la primera). Salidas 3R, 5R o stop móvil; máx. 48 h (simulador de B027).
Variantes: filtro {todas, a favor del momentum de 20 días} × 3 salidas = 6. Elección con la MUESTRA (R neto Exness,
desempate % meses +); validación una vez. Azar e invertida como B038.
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

FILTROS = ['todas', 'mom']
SALIDAS = ['3R', '5R', 'movil']
stats, tramos, simular = b27.stats, b27.tramos, b27.simular


def preparar(h1, d1):
    h4 = h1.resample('4h', label='left', closed='left').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    m = h4['c'].rolling(20).mean(); sd = h4['c'].rolling(20).std()
    bw = 4 * sd / m
    p10 = bw.rolling(540).quantile(0.10)
    s4 = pd.DataFrame({'mid': m, 'up': m + 2 * sd, 'dn': m - 2 * sd, 'sq': (bw <= p10).astype(float)}).shift(1)  # última cerrada
    s1 = s4.reindex(h1.index, method='ffill')
    mom = (d1['c'] / d1['c'].shift(20) - 1).shift(1)
    s1['mom20'] = mom.reindex(h1.index.normalize()).to_numpy()
    return s1


def operaciones(h1, s1, filtro, salida, invertida=False):
    H, L, O, C = (h1[k].to_numpy() for k in 'hloc')
    idx = h1.index
    pc = np.r_[np.nan, C[:-1]]
    tr = np.nanmax(np.c_[H - L, np.abs(H - pc), np.abs(L - pc)], axis=1)
    atr = pd.Series(tr).rolling(24).mean().to_numpy()
    mid, up, dn, sq, mom = (s1[k].to_numpy() for k in ('mid', 'up', 'dn', 'sq', 'mom20'))
    ops = []; ultimo = None
    for i in range(30, len(C) - 50):
        if sq[i] != 1.0:
            continue
        lado = 1 if C[i] > up[i] else (-1 if C[i] < dn[i] else 0)
        if lado == 0:
            continue
        dia = idx[i].normalize()
        if dia == ultimo:
            continue
        if filtro == 'mom' and not (np.isfinite(mom[i]) and np.sign(mom[i]) == lado):
            continue
        riesgo = max(abs(C[i] - mid[i]), atr[i])
        if not np.isfinite(riesgo) or riesgo <= 0:
            continue
        ultimo = dia
        l = -lado if invertida else lado
        pnl, horas = simular(H, L, C, i + 1, l, C[i], riesgo, salida)
        ops.append({'fecha': idx[i], 'lado': l, 'ent': C[i], 'riesgo': riesgo, 'pnl': pnl, 'horas': horas,
                    'stop_pb': riesgo / C[i] * 1e4})
    return pd.DataFrame(ops)


def main():
    h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
    h1 = h1[h1.index >= pd.Timestamp('2018-09-01', tz='UTC')]
    s1 = preparar(h1, d1)
    h1 = h1[h1.index >= pd.Timestamp('2019-01-01', tz='UTC')]; s1 = s1.loc[h1.index]
    variantes = {}
    for f in FILTROS:
        for s in SALIDAS:
            df = operaciones(h1, s1, f, s)
            m, v = tramos(df)
            variantes[f'{f}·{s}'] = {'df': df, 'muestra': stats(m), 'validacion_oculta': stats(v)}
    print('MUESTRA (elegir aquí):')
    for k, x in variantes.items():
        s = x['muestra']
        print(f"  {k:12s} n={s['n']} sem={s['por_semana']} ac={s['aciertos_pct']}% RB={s['RB_medio']} R_exn={s['R_neto_exness']} t={s['t_R_exness']} meses+={s['meses_pos_pct']}% stop_pb={x['df']['stop_pb'].median():.0f}")
    elegida = max(variantes, key=lambda k: (variantes[k]['muestra']['R_neto_exness'], variantes[k]['muestra']['meses_pos_pct']))
    f, s = elegida.split('·')
    df = variantes[elegida]['df']
    m, v = tramos(df)
    inv = operaciones(h1, s1, f, s, invertida=True); im, iv = tramos(inv)
    res = {
        'hipotesis': 'B039', 'elegida': elegida, 'variantes_probadas': len(variantes),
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
    motor.registrar('B039', 'Squeeze de Bollinger en 4 h: ruptura de la banda tras compresión (1-2 días)',
                    'Ancho de Bollinger 20·2 de 4 h ≤ p10 de 90 días; vela de 1 h que cierra fuera de la banda → a favor; stop en la media de 4 h (mín. 1 ATR 1 h); 3R/5R/móvil, 48 h; filtro todas o a favor de mom20.',
                    {k: res[k] for k in ('elegida', 'variantes_probadas', 'muestra', 'validacion', 'invertida', 'azar', 'otras_variantes_muestra', 'otras_variantes_validacion')},
                    codigo='btc/hipotesis/b039_squeeze_4h.py', estado='seguimiento' if pasa else 'rechazada',
                    nota='Pasa el filtro' if pasa else 'No pasa el filtro')
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b039_resultado.json'), 'w') as fh:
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
