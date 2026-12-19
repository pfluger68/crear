"""B037 · El lunes frente al rango del fin de semana: falsa ruptura (barrida) o ruptura, con objetivo amplio.

Idea (sábado 19-12): el fin de semana BTC opera con poca liquidez y un tercio menos de volatilidad (B001), así que
su máximo y mínimo son niveles "finos". El lunes vuelven los mercados tradicionales y la liquidez. ¿El primer
toque del rango del fin de semana el lunes es una barrida que se revierte (lo habitual en BTC: B002, B003 y las
rupturas de zonas del 30-11 fallan) o una ruptura que sigue? Distinto de B033 (rango del VIERNES roto durante el
fin de semana), B018 (retorno del fin de semana → lunes) y B010 (barridas del rango de la semana anterior).
  - Rango: máximo y mínimo de sábado 00 UTC → lunes 00 UTC (48 velas de 1 h).
  - Ventana: lunes 00-24 UTC. Una operación por lunes (la primera señal).
  - 'falsa': una vela supera un extremo y, en esa vela o las 2 siguientes, una vela CIERRA de nuevo dentro del
    rango → entrar en contra al cierre de esa vela. Stop: el extremo de la barrida, con un mínimo de 1 ATR de 1 h
    (ATR de las 24 velas previas; stops más cortos quedan en el ruido, CONOCIMIENTO).
  - 'ruptura': la primera vela que CIERRA fuera del rango → entrar a favor al cierre; stop 1 ATR de 1 h.
  - Salidas: 3R, 5R o stop móvil (a 1R pasa a la entrada y sigue a 1 stop); máx. 48 h (pasa la noche: swap).
    Si stop y objetivo en la misma vela, cuenta el stop. Si los dos extremos se tocan en la misma vela, se descarta.
Variantes: 2 entradas × 3 salidas = 6. Se elige con la MUESTRA (R neto Exness, desempate % meses +); la validación
se mira una vez. Azar sin mirar el futuro: misma dirección, mismo stop en pb y misma salida, abierta en una hora al
azar de un lunes de OTRA semana del mismo tramo. Invertida: lado contrario, mismo stop en pb y misma salida.
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
import motor
motor.usar('btc')
import b027_tendencia_rmultiplo as b27

RNG = np.random.default_rng(37)
ENTRADAS = ['falsa', 'ruptura']
SALIDAS = ['3R', '5R', 'movil']
stats, tramos, simular = b27.stats, b27.tramos, b27.simular


def operaciones(h1, entrada, salida, invertida=False):
    H, L, O, C = (h1[k].to_numpy() for k in 'hloc')
    idx = h1.index
    pc = np.r_[np.nan, C[:-1]]
    tr = np.nanmax(np.c_[H - L, np.abs(H - pc), np.abs(L - pc)], axis=1)
    atr = pd.Series(tr).rolling(24).mean().to_numpy()
    lunes = [d for d in pd.date_range(idx[0].normalize(), idx[-1].normalize(), freq='D') if d.weekday() == 0]
    ops = []
    for lu in lunes:
        s = idx.searchsorted(lu - pd.Timedelta(days=2)); a = idx.searchsorted(lu); b = idx.searchsorted(lu + pd.Timedelta(days=1))
        if a - s < 44 or b - a < 20 or b + 50 > len(C):
            continue
        hi, lo = H[s:a].max(), L[s:a].min()
        senal = None
        if entrada == 'ruptura':
            for i in range(a, b):
                if H[i] >= hi and L[i] <= lo:
                    break
                if C[i] > hi:
                    senal = (i, 1, atr[i]); break
                if C[i] < lo:
                    senal = (i, -1, atr[i]); break
        else:
            for i in range(a, b):
                up, dn = H[i] >= hi, L[i] <= lo
                if up and dn:
                    break
                if up or dn:
                    rup = 1 if up else -1
                    ext = H[i] if up else L[i]
                    for j in range(i, min(i + 3, b)):
                        ext = max(ext, H[j]) if up else min(ext, L[j])
                        if (up and L[j] <= lo) or (dn and H[j] >= hi):
                            break
                        if (up and C[j] < hi) or (dn and C[j] > lo):
                            senal = (j, -rup, max(abs(ext - C[j]), atr[j])); break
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
    lun = np.where((idx.weekday == 0) & (np.arange(len(idx)) < len(idx) - 50))[0]
    corte = pd.Timestamp(motor.CORTE, tz='UTC')
    out = {}
    for k, val in (('muestra', False), ('validacion', True)):
        sub = ops[(ops['fecha'] >= corte) == val]
        pool = lun[(idx[lun] >= corte) == val]
        medias = []
        for _ in range(reps):
            r = []
            for _, op in sub.iterrows():
                while True:
                    i = int(pool[RNG.integers(len(pool))])
                    if idx[i].to_period('W') != op['fecha'].to_period('W'):
                        break
                ent = O[i]; riesgo = op['stop_pb'] / 1e4 * ent
                pnl, _ = simular(H, L, C, i, op['lado'], ent, riesgo, salida)
                r.append((pnl - b27.BROKER / 1e4 * ent) / riesgo)
            medias.append(np.mean(r))
        out[k] = {'R_exness_medio': round(float(np.mean(medias)), 3), 'p95': round(float(np.percentile(medias, 95)), 3)}
    return out


def main():
    h1 = motor.cargar('1h')
    h1 = h1[h1.index >= pd.Timestamp('2019-01-01', tz='UTC')]
    variantes = {}
    for e in ENTRADAS:
        for s in SALIDAS:
            df = operaciones(h1, e, s)
            m, v = tramos(df)
            variantes[f'{e}·{s}'] = {'df': df, 'muestra': stats(m), 'validacion_oculta': stats(v)}
    print('MUESTRA (elegir aquí):')
    for k, x in variantes.items():
        s = x['muestra']
        print(f"  {k:14s} n={s['n']} ac={s['aciertos_pct']}% RB={s['RB_medio']} R_exn={s['R_neto_exness']} t={s['t_R_exness']} meses+={s['meses_pos_pct']}% stop_pb={x['df']['stop_pb'].median():.0f}")
    elegida = max(variantes, key=lambda k: (variantes[k]['muestra']['R_neto_exness'], variantes[k]['muestra']['meses_pos_pct']))
    e, s = elegida.split('·')
    df = variantes[elegida]['df']
    m, v = tramos(df)
    inv = operaciones(h1, e, s, invertida=True); im, iv = tramos(inv)
    res = {
        'hipotesis': 'B037', 'elegida': elegida, 'variantes_probadas': len(variantes),
        'muestra': stats(m), 'validacion': stats(v),
        'stop_pb_mediana': {'muestra': round(float(m['stop_pb'].median()), 0), 'validacion': round(float(v['stop_pb'].median()), 0)},
        'invertida': {'muestra': stats(im), 'validacion': stats(iv)},
        'azar': azar(h1, df, s),
        'otras_variantes_muestra': {k: {kk: x['muestra'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in variantes.items()},
        'otras_variantes_validacion': {k: {kk: x['validacion_oculta'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in variantes.items()},
    }
    sm, sv = res['muestra'], res['validacion']
    pasa = all(x['R_neto_exness'] > 0 and x['aciertos_pct'] > (x['equilibrio_pct'] or 100) and x['meses_pos_pct'] > 50 for x in (sm, sv))
    res['pasa_filtro_basico'] = bool(pasa)
    # además debe superar al azar (p95 de la media con la misma geometría) en los dos tramos
    pasa = pasa and all(res[k]['R_neto_exness'] > res['azar'][k]['p95'] for k in ('muestra', 'validacion'))
    res['pasa_filtro'] = bool(pasa)
    motor.registrar('B037', 'Lunes frente al rango del fin de semana (falsa ruptura o ruptura)',
                    'Rango sábado 00 → lunes 00 UTC; el lunes, barrida que vuelve a cerrar dentro (en contra) o cierre fuera (a favor); stop extremo/1 ATR 1 h; 3R/5R/móvil, 48 h.',
                    {k: res[k] for k in ('elegida', 'variantes_probadas', 'muestra', 'validacion', 'invertida', 'azar', 'otras_variantes_muestra', 'otras_variantes_validacion')},
                    codigo='btc/hipotesis/b037_rango_finde_lunes.py', estado='seguimiento' if pasa else 'rechazada',
                    nota='Pasa el filtro' if pasa else 'No pasa el filtro')
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b037_resultado.json'), 'w') as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    print('ELEGIDA', elegida, 'pasa' if pasa else 'NO pasa')
    for k in ('muestra', 'validacion'):
        x = res[k]
        print(k, {kk: x[kk] for kk in ('n', 'por_semana', 'aciertos_pct', 'equilibrio_pct', 'RB_medio', 'R_bruto', 'R_neto_10pb', 'R_neto_exness', 't_R_exness', 'media_bruta_pb', 'neta_10pb', 'neta_exness_pb', 'peor_racha', 'semanas_pos_pct', 'meses_pos_pct', 'pasa_noche_pct')})
        print('  invertida', {kk: res['invertida'][k][kk] for kk in ('n', 'aciertos_pct', 'R_neto_exness', 'meses_pos_pct')}, 'azar', res['azar'][k])
    print('validacion otras', res['otras_variantes_validacion'])
    return res


if __name__ == '__main__':
    main()
