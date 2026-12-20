"""B038 · "Sopa de tortuga" (Raschke/Connors): falsa ruptura del extremo de 20 días, con objetivo amplio.

Idea (domingo 20-12): las rupturas fallan seguido en BTC (B002, zonas del 30-11), pero desvanecerlas en niveles
cercanos (B010 semana anterior, B037 fin de semana) no superó al azar. El extremo de 20 días es un nivel mucho más
visible (donde están los stops de los que siguen la tendencia de 4 semanas) y se rompe pocas veces por semana.
Setup clásico de Linda Raschke: el precio marca un nuevo mínimo (máximo) de 20 días, el mínimo previo tenía al
menos 4 días, y vuelve a cerrar dentro → entrar en contra.
  - Nivel: mínimo / máximo de los 20 días UTC completos previos (sin el día de hoy); el extremo debe haberse
    marcado hace ≥ 4 días (si no, es una tendencia en curso, no un nivel viejo).
  - Hoy (00-24 UTC, velas de 1 h): una vela perfora el nivel; en esa vela o las 3 siguientes, una vela CIERRA de
    nuevo dentro → entrar en contra al cierre. Stop: extremo de la perforación, mínimo 1 ATR de 1 h (24 velas).
  - Una operación por día (la primera señal). Si una vela toca los dos niveles, se descarta.
  - Salidas: 3R, 5R o stop móvil (a 1R pasa a la entrada y sigue a 1 stop); máx. 48 h (puede pasar la noche).
    Stop primero si stop y objetivo caen en la misma vela.
Variantes: filtro {todas, a favor del momentum de 20 días (comprar la falsa caída solo con mom20 > 0 y vender la
falsa subida solo con mom20 < 0)} × 3 salidas = 6. Se elige con la MUESTRA (R neto Exness, desempate % meses +);
la validación se mira una vez. Azar sin mirar el futuro: mismo lado, stop en pb y salida, abierta en una vela al
azar de OTRO día del mismo tramo (200 repeticiones, p95 de la media). Invertida: seguir la ruptura (lado contrario,
mismo stop en pb y salida).
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
import motor
motor.usar('btc')
import b027_tendencia_rmultiplo as b27

RNG = np.random.default_rng(38)
FILTROS = ['todas', 'mom']
SALIDAS = ['3R', '5R', 'movil']
stats, tramos, simular = b27.stats, b27.tramos, b27.simular


def contexto(d1):
    d = d1.copy()
    lo20 = d['l'].rolling(20).min(); hi20 = d['h'].rolling(20).max()
    # antigüedad del extremo dentro de la ventana de 20 días (0 = el propio día)
    edad_lo = d['l'].rolling(20).apply(lambda x: 19 - int(np.argmin(x)), raw=True)
    edad_hi = d['h'].rolling(20).apply(lambda x: 19 - int(np.argmax(x)), raw=True)
    mom = d['c'] / d['c'].shift(20) - 1
    ctx = pd.DataFrame({'lo20': lo20, 'hi20': hi20, 'edad_lo': edad_lo, 'edad_hi': edad_hi, 'mom20': mom})
    # con datos hasta AYER; la edad cuenta desde ayer, así que el extremo tiene edad+1 días hoy
    return ctx.shift(1).dropna()


def operaciones(h1, ctx, filtro, salida, invertida=False):
    H, L, O, C = (h1[k].to_numpy() for k in 'hloc')
    idx = h1.index
    pc = np.r_[np.nan, C[:-1]]
    tr = np.nanmax(np.c_[H - L, np.abs(H - pc), np.abs(L - pc)], axis=1)
    atr = pd.Series(tr).rolling(24).mean().to_numpy()
    ops = []
    for dia, row in ctx.iterrows():
        a = idx.searchsorted(dia); b = idx.searchsorted(dia + pd.Timedelta(days=1))
        if b - a < 20 or b + 50 > len(C):
            continue
        ok_lo = row['edad_lo'] + 1 >= 4 and (filtro == 'todas' or row['mom20'] > 0)
        ok_hi = row['edad_hi'] + 1 >= 4 and (filtro == 'todas' or row['mom20'] < 0)
        lo, hi = row['lo20'], row['hi20']
        senal = None
        for i in range(a, b):
            dn, up = L[i] < lo, H[i] > hi
            if dn and up:
                break
            if (dn and ok_lo) or (up and ok_hi):
                lado = 1 if dn else -1
                ext = L[i] if dn else H[i]
                for j in range(i, min(i + 4, b)):
                    ext = min(ext, L[j]) if dn else max(ext, H[j])
                    if (dn and H[j] > hi) or (up and L[j] < lo):
                        break
                    if (dn and C[j] > lo) or (up and C[j] < hi):
                        senal = (j, lado, max(abs(C[j] - ext), atr[j])); break
                break
            if dn or up:  # rompió un nivel que no cumple el filtro: el día queda descartado
                break
        if senal is None:
            continue
        i, lado, riesgo = senal
        if not np.isfinite(riesgo) or riesgo <= 0:
            continue
        if invertida:
            lado = -lado
        ent = C[i]
        pnl, horas = simular(H, L, C, i + 1, lado, ent, riesgo, salida)
        ops.append({'fecha': idx[i], 'lado': lado, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': horas,
                    'stop_pb': riesgo / ent * 1e4})
    return pd.DataFrame(ops)


def azar(h1, ops, salida, reps=200):
    H, L, O, C = (h1[k].to_numpy() for k in 'hloc')
    idx = h1.index
    corte = pd.Timestamp(motor.CORTE, tz='UTC')
    todos = np.arange(30, len(idx) - 50)
    out = {}
    for k, val in (('muestra', False), ('validacion', True)):
        sub = ops[(ops['fecha'] >= corte) == val]
        pool = todos[(idx[todos] >= corte) == val]
        medias = []
        for _ in range(reps):
            r = []
            for _, op in sub.iterrows():
                while True:
                    i = int(pool[RNG.integers(len(pool))])
                    if idx[i].normalize() != op['fecha'].normalize():
                        break
                ent = O[i]; riesgo = op['stop_pb'] / 1e4 * ent
                pnl, _ = simular(H, L, C, i, op['lado'], ent, riesgo, salida)
                r.append((pnl - b27.BROKER / 1e4 * ent) / riesgo)
            medias.append(np.mean(r))
        out[k] = {'R_exness_medio': round(float(np.mean(medias)), 3), 'p95': round(float(np.percentile(medias, 95)), 3)}
    return out


def main():
    h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
    h1 = h1[h1.index >= pd.Timestamp('2019-01-01', tz='UTC')]
    ctx = contexto(d1)
    ctx = ctx[ctx.index >= pd.Timestamp('2019-01-01', tz='UTC')]
    variantes = {}
    for f in FILTROS:
        for s in SALIDAS:
            df = operaciones(h1, ctx, f, s)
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
    inv = operaciones(h1, ctx, f, s, invertida=True); im, iv = tramos(inv)
    res = {
        'hipotesis': 'B038', 'elegida': elegida, 'variantes_probadas': len(variantes),
        'muestra': stats(m), 'validacion': stats(v),
        'stop_pb_mediana': {'muestra': round(float(m['stop_pb'].median()), 0), 'validacion': round(float(v['stop_pb'].median()), 0)},
        'invertida': {'muestra': stats(im), 'validacion': stats(iv)},
        'azar': azar(h1, df, s),
        'otras_variantes_muestra': {k: {kk: x['muestra'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in variantes.items()},
        'otras_variantes_validacion': {k: {kk: x['validacion_oculta'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in variantes.items()},
        'ultimas_senales': df.tail(5).assign(fecha=lambda x: x['fecha'].astype(str)).round(1).to_dict('records'),
    }
    sm, sv = res['muestra'], res['validacion']
    pasa = all(x['R_neto_exness'] > 0 and x['aciertos_pct'] > (x['equilibrio_pct'] or 100) and x['meses_pos_pct'] > 50 for x in (sm, sv))
    res['pasa_filtro_basico'] = bool(pasa)
    pasa = pasa and all(res[k]['R_neto_exness'] > res['azar'][k]['p95'] for k in ('muestra', 'validacion'))
    res['pasa_filtro'] = bool(pasa)
    motor.registrar('B038', 'Sopa de tortuga: falsa ruptura del extremo de 20 días (Raschke)',
                    'Nuevo mínimo/máximo de 20 días (extremo previo de ≥ 4 días) que vuelve a cerrar dentro en ≤ 4 velas de 1 h → en contra; stop extremo/1 ATR 1 h; 3R/5R/móvil, 48 h; filtro todas o a favor de mom20.',
                    {k: res[k] for k in ('elegida', 'variantes_probadas', 'muestra', 'validacion', 'invertida', 'azar', 'otras_variantes_muestra', 'otras_variantes_validacion')},
                    codigo='btc/hipotesis/b038_sopa_tortuga.py', estado='seguimiento' if pasa else 'rechazada',
                    nota='Pasa el filtro' if pasa else 'No pasa el filtro')
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b038_resultado.json'), 'w') as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
    print('ELEGIDA', elegida, 'pasa' if pasa else 'NO pasa', '(básico:', res['pasa_filtro_basico'], ')')
    for k in ('muestra', 'validacion'):
        x = res[k]
        print(k, {kk: x[kk] for kk in ('n', 'por_semana', 'aciertos_pct', 'equilibrio_pct', 'RB_medio', 'R_bruto', 'R_neto_10pb', 'R_neto_exness', 't_R_exness', 'media_bruta_pb', 'neta_10pb', 'neta_exness_pb', 'peor_racha', 'semanas_pos_pct', 'meses_pos_pct', 'pasa_noche_pct', 'R_por_anio')})
        print('  invertida', {kk: res['invertida'][k][kk] for kk in ('n', 'aciertos_pct', 'R_neto_exness', 'meses_pos_pct')}, 'azar', res['azar'][k])
    print('validacion otras', res['otras_variantes_validacion'])
    print('ultimas', res['ultimas_senales'][-3:])
    return res


if __name__ == '__main__':
    main()
