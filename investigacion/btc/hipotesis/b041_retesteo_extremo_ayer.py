"""B041 · Retesteo del extremo de ayer tras su ruptura a favor del momentum de 20 días (1-2 días, R:B alto).

Idea (miércoles 23-12): B027 (orden stop en el extremo de ayer a favor del mom20) es lo único con algo de ventaja,
pero compra en plena ruptura. Variante de entrada distinta: esperar a que una vela de 1 h CIERRE más allá del extremo
de ayer (ruptura confirmada) y entrar con orden límite en el nivel roto cuando el precio vuelve a él (el viejo
máximo como soporte). El stop queda del otro lado del nivel, más cerca de la estructura, y el objetivo 3-5R.
  - Día D: tend = signo del mom20 de ayer. Nivel = máximo de ayer (tend +) o mínimo de ayer (tend −).
  - Ruptura: primera vela de 1 h del día D que cierra más allá del nivel.
  - Entrada: orden límite en el nivel, activa desde la vela siguiente a la ruptura durante 24 h. Si no vuelve, nada.
  - Stop: nivel ∓ 1 ATR de 1 h (24 velas) o ∓ 0,5 ATR diario (el de B027). Salidas 3R / 5R / stop móvil, máx. 48 h
    (simulador de B027: si stop y objetivo en la misma vela, cuenta el stop; la vela de entrada ya cuenta para el stop).
Variantes: 2 stops × 3 salidas = 6. Elección con la MUESTRA (R neto Exness, desempate % meses +); validación una vez.
Azar (B038: vela al azar de otro día, misma geometría) e invertida (misma entrada en el nivel, en contra: la ruptura
fallida).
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

STOPS = ['atr1h', 'atrd']
SALIDAS = ['3R', '5R', 'movil']
stats, tramos, simular = b27.stats, b27.tramos, b27.simular


def operaciones(h1, ctx, stop, salida, invertida=False):
    H, L, O, C = (h1[k].to_numpy() for k in 'hloc')
    idx = h1.index
    pc = np.r_[np.nan, C[:-1]]
    tr = np.nanmax(np.c_[H - L, np.abs(H - pc), np.abs(L - pc)], axis=1)
    atr1 = pd.Series(tr).rolling(24).mean().to_numpy()
    ops = []
    for dia, row in ctx.iterrows():
        tend = 1 if row['mom20'] > 0 else -1
        nivel = row['h'] if tend == 1 else row['l']
        a = idx.searchsorted(dia); b = idx.searchsorted(dia + pd.Timedelta(days=1))
        if b - a < 20 or b + 80 > len(C):
            continue
        rup = None
        for i in range(a, b):
            if (tend == 1 and C[i] > nivel) or (tend == -1 and C[i] < nivel):
                rup = i; break
        if rup is None:
            continue
        ent_i = None
        for j in range(rup + 1, rup + 25):
            if (tend == 1 and L[j] <= nivel) or (tend == -1 and H[j] >= nivel):
                ent_i = j; break
        if ent_i is None:
            continue
        ent = nivel
        if (tend == 1 and O[ent_i] < nivel) or (tend == -1 and O[ent_i] > nivel):
            ent = O[ent_i]  # hueco a través del nivel: se llena a la apertura
        riesgo = atr1[rup] if stop == 'atr1h' else 0.5 * row['atr']
        if not np.isfinite(riesgo) or riesgo <= 0:
            continue
        lado = -tend if invertida else tend
        pnl, horas = simular(H, L, C, ent_i, lado, ent, riesgo, salida)
        ops.append({'fecha': idx[ent_i], 'lado': lado, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': horas,
                    'stop_pb': riesgo / ent * 1e4})
    return pd.DataFrame(ops)


def main():
    h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
    h1 = h1[h1.index >= pd.Timestamp('2018-12-01', tz='UTC')]
    ctx = b27.contexto(d1)
    ctx = ctx[ctx.index >= pd.Timestamp('2019-01-01', tz='UTC')]
    variantes = {}
    for st in STOPS:
        for s in SALIDAS:
            df = operaciones(h1, ctx, st, s)
            m, v = tramos(df)
            variantes[f'{st}·{s}'] = {'df': df, 'muestra': stats(m), 'validacion_oculta': stats(v)}
    print('MUESTRA (elegir aquí):')
    for k, x in variantes.items():
        s = x['muestra']
        print(f"  {k:12s} n={s['n']} sem={s['por_semana']} ac={s['aciertos_pct']}% RB={s['RB_medio']} R_exn={s['R_neto_exness']} t={s['t_R_exness']} meses+={s['meses_pos_pct']}% stop_pb={x['df']['stop_pb'].median():.0f}")
    elegida = max(variantes, key=lambda k: (variantes[k]['muestra']['R_neto_exness'], variantes[k]['muestra']['meses_pos_pct']))
    st, s = elegida.split('·')
    df = variantes[elegida]['df']
    m, v = tramos(df)
    inv = operaciones(h1, ctx, st, s, invertida=True); im, iv = tramos(inv)
    res = {
        'hipotesis': 'B041', 'elegida': elegida, 'variantes_probadas': len(variantes),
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
    motor.registrar('B041', 'Retesteo del extremo de ayer tras su ruptura a favor del mom20 (orden límite en el nivel roto)',
                    'Día D: tras el primer cierre de 1 h más allá del máximo (mínimo) de ayer a favor del momentum de 20 días, orden límite en el nivel roto durante 24 h; stop 1 ATR de 1 h o 0,5 ATR diario; 3R/5R/móvil, 48 h.',
                    {k: res[k] for k in ('elegida', 'variantes_probadas', 'muestra', 'validacion', 'invertida', 'azar', 'otras_variantes_muestra', 'otras_variantes_validacion')},
                    codigo='btc/hipotesis/b041_retesteo_extremo_ayer.py', estado='seguimiento' if pasa else 'rechazada',
                    nota='Pasa el filtro' if pasa else 'No pasa el filtro')
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b041_resultado.json'), 'w') as fh:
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
