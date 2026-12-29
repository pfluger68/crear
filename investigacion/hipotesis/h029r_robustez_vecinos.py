"""H029R (oro) · Robustez de H029 a parámetros vecinos y por qué perdió en 2021-24 (estudio del 29-12, sin elegir).

Misma regla exacta de H029 en seguimiento (sesgo EMA20/EMA50 diario de ayer · vela de 1 h que toca la EMA de 1 h y
cierra a favor · impulso previo en 12 velas · stop en el extremo de 4 velas ± 0,1 ATR · 24 h · una por día · solo
lunes a viernes), cambiando SOLO:
  - EMA de 1 h: 15, 20, 25, 30
  - impulso: 0,75 / 1,0 / 1,25 / 1,5 ATR de 1 h
  - objetivo: 2,5R / 3R / 3,5R
Rejilla fijada antes de mirar: 48 combinaciones (incluye la regla en seguimiento: EMA 20 · 1,0 ATR · 3R).
No se elige ninguna. Lectura prevista: robusta si la mayoría de los vecinos da R neto Exness > 0 en los dos tramos;
regla de régimen si solo la validación es positiva (como H035, 28-12).
Régimen: por trimestre, R medio de la regla en seguimiento contra la "eficiencia de tendencia" del oro en ese
trimestre (|retorno del trimestre| / suma de |retornos diarios|) y el % de días con sesgo EMA activo.
No cambia la regla en seguimiento.
Uso: python3 investigacion/hipotesis/h029r_robustez_vecinos.py
"""
import os, sys, json
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import motor
import h029_continuacion_retroceso_ema20 as h29

EMAS = (15, 20, 25, 30)
IMPULSOS = (0.75, 1.0, 1.25, 1.5)
OBJETIVOS = ('2.5R', '3R', '3.5R')


def senales(x, imp):
    t = x['t_ema'].to_numpy()
    o, h, l, c, e, a = (x[k].to_numpy() for k in ('o', 'h', 'l', 'c', 'ema20', 'atr'))
    hm, lm, l4, h4 = (x[k].to_numpy() for k in ('hmax12', 'lmin12', 'lmin4', 'hmax4'))
    larga = (t == 1) & (l <= e) & (c > e) & (c > o) & (hm >= e + imp * a)
    corta = (t == -1) & (h >= e) & (c < e) & (c < o) & (lm <= e - imp * a)
    wd = x.index.weekday.to_numpy()
    out = []
    for i in np.where(larga | corta)[0]:
        if wd[i] >= 5:
            continue
        lado = 1 if larga[i] else -1
        out.append((int(i), lado, float(l4[i] - 0.1 * a[i] if lado == 1 else h4[i] + 0.1 * a[i])))
    return out


def operaciones(x, imp, salida, max_h=24, invertida=False):
    H, L, O, C = (x[k].to_numpy() for k in 'hloc'); a = x.atr.to_numpy(); idx = x.index
    ops, libre, dias = [], 0, set()
    for i, lado, stop in senales(x, imp):
        j = i + 1
        if j >= len(C) or j < libre:
            continue
        dia = idx[i].normalize()
        if dia in dias:
            continue
        ent = O[j]; riesgo = (ent - stop) * lado
        if not (0.25 * a[i] <= riesgo <= 3 * a[i]):
            continue
        sl = -lado if invertida else lado
        pnl, horas = h29.simular(H, L, C, j, sl, ent, riesgo, salida, max_h)
        dias.add(dia); libre = j + horas
        ops.append({'fecha': idx[j], 'i': j, 'lado': sl, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': horas})
    return pd.DataFrame(ops)


def regimen(x0, broker):
    """R por trimestre de la regla en seguimiento vs. eficiencia de tendencia del oro y % de días con sesgo."""
    df = operaciones(x0, 1.0, '3R')
    f = pd.DatetimeIndex(df.fecha).tz_convert(None)
    Rn = pd.Series(((df.pnl - broker / 1e4 * df.ent) / df.riesgo).values, index=f)
    q = Rn.groupby(f.to_period('Q')).agg(['mean', 'sum', 'count'])
    d = motor.cargar('1d'); d = d[d.index >= x0.index[0]]
    di = d.index.tz_convert(None) if d.index.tz is not None else d.index
    r = np.log(d.c).diff(); r.index = di
    ef = r.groupby(di.to_period('Q')).apply(lambda s: abs(s.sum()) / s.abs().sum() if s.abs().sum() > 0 else np.nan)
    e20 = d.c.ewm(span=20, adjust=False).mean(); e50 = d.c.ewm(span=50, adjust=False).mean()
    ses = pd.Series(np.where((d.c > e20) & (e20 > e50), 1, np.where((d.c < e20) & (e20 < e50), -1, 0)), index=di)
    act = ses.ne(0).groupby(di.to_period('Q')).mean()
    # autocorrelación de los retornos de 1 h por trimestre (signo: + continuación, − reversión)
    r1 = np.log(x0.c).diff(); i1 = x0.index.tz_convert(None)
    ac = pd.Series(r1.values, index=i1).groupby(i1.to_period('Q')).apply(lambda s: s.autocorr(1))
    t = pd.DataFrame({'R_medio': q['mean'], 'R_total': q['sum'], 'n': q['count'], 'eficiencia': ef,
                      'dias_sesgo_pct': act * 100, 'autocorr_1h': ac}).dropna(subset=['R_medio'])
    corr_ef = float(t.R_medio.corr(t.eficiencia)); corr_ac = float(t.R_medio.corr(t.autocorr_1h))
    corr_ses = float(t.R_medio.corr(t.dias_sesgo_pct))
    # por mitades de eficiencia (mediana de todos los trimestres)
    med = t.eficiencia.median()
    alto = t[t.eficiencia >= med]; bajo = t[t.eficiencia < med]
    # misma lectura por año
    anio = pd.DataFrame({'R_medio': Rn.groupby(f.year).mean(), 'n': Rn.groupby(f.year).size(),
                         'eficiencia': r.groupby(di.year).apply(lambda s: abs(s.sum()) / s.abs().sum()),
                         'ret_pct': r.groupby(di.year).sum().apply(lambda v: (np.exp(v) - 1) * 100),
                         'dias_sesgo_pct': ses.ne(0).groupby(di.year).mean() * 100,
                         'autocorr_1h': pd.Series(r1.values, index=i1).groupby(i1.year).apply(lambda s: s.autocorr(1))}).dropna(subset=['R_medio'])
    return {'trimestres': {str(k): {kk: round(float(vv), 3) for kk, vv in row.items()} for k, row in t.iterrows()},
            'anios': {int(k): {kk: round(float(vv), 3) for kk, vv in row.items()} for k, row in anio.iterrows()},
            'corr_R_eficiencia': round(corr_ef, 2), 'corr_R_autocorr1h': round(corr_ac, 2),
            'corr_R_dias_sesgo': round(corr_ses, 2),
            'trimestres_eficiencia_alta': {'n': len(alto), 'R_medio': round(float(alto.R_medio.mean()), 3),
                                           'pos_pct': round(float((alto.R_total > 0).mean() * 100), 1)},
            'trimestres_eficiencia_baja': {'n': len(bajo), 'R_medio': round(float(bajo.R_medio.mean()), 3),
                                           'pos_pct': round(float((bajo.R_total > 0).mean() * 100), 1)},
            'mediana_eficiencia': round(float(med), 3)}


def main():
    x00 = h29.preparar('oro')
    costo, broker = motor.ACTIVOS['oro']['costo_pb'], motor.ACTIVOS['oro']['costo_broker']
    filas = []
    for ema in EMAS:
        x = x00.copy(); x['ema20'] = x.c.ewm(span=ema, adjust=False).mean()
        for imp in IMPULSOS:
            for obj in OBJETIVOS:
                df = operaciones(x, imp, obj); m, v = h29.tramos(df)
                sm, sv = h29.stats(m, costo, broker), h29.stats(v, costo, broker)
                inv = operaciones(x, imp, obj, invertida=True); im, iv = h29.tramos(inv)
                fila = {'ema': ema, 'impulso_atr': imp, 'objetivo': obj}
                for k, s in (('m', sm), ('v', sv)):
                    for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 't_R_exness', 'meses_pos_pct', 'peor_racha'):
                        fila[f'{k}_{kk}'] = s.get(kk)
                fila['inv_m'] = h29.stats(im, costo, broker).get('R_neto_exness')
                fila['inv_v'] = h29.stats(iv, costo, broker).get('R_neto_exness')
                filas.append(fila)
                print(f"EMA{ema} imp{imp} {obj:4s} | M n={fila['m_n']} ac={fila['m_aciertos_pct']} R={fila['m_R_neto_exness']} t={fila['m_t_R_exness']} mes+={fila['m_meses_pos_pct']}"
                      f" | V n={fila['v_n']} ac={fila['v_aciertos_pct']} R={fila['v_R_neto_exness']} t={fila['v_t_R_exness']} mes+={fila['v_meses_pos_pct']} | inv {fila['inv_m']}/{fila['inv_v']}")
    t = pd.DataFrame(filas)
    agr = lambda col: {str(k): {'R_m': round(float(g.m_R_neto_exness.mean()), 3), 'R_v': round(float(g.v_R_neto_exness.mean()), 3),
                                'pos_m': int((g.m_R_neto_exness > 0).sum()), 'pos_v': int((g.v_R_neto_exness > 0).sum()), 'celdas': len(g)}
                       for k, g in t.groupby(col)}
    res = {'id': 'H029R', 'combinaciones': len(t),
           'positivas_ambos_tramos': int(((t.m_R_neto_exness > 0) & (t.v_R_neto_exness > 0)).sum()),
           'positivas_muestra': int((t.m_R_neto_exness > 0).sum()), 'positivas_validacion': int((t.v_R_neto_exness > 0).sum()),
           'mediana_R_muestra': round(float(t.m_R_neto_exness.median()), 3),
           'mediana_R_validacion': round(float(t.v_R_neto_exness.median()), 3),
           'rango_R_muestra': [float(t.m_R_neto_exness.min()), float(t.m_R_neto_exness.max())],
           'rango_R_validacion': [float(t.v_R_neto_exness.min()), float(t.v_R_neto_exness.max())],
           'mediana_meses_pos_muestra': round(float(t.m_meses_pos_pct.median()), 1),
           'mediana_meses_pos_validacion': round(float(t.v_meses_pos_pct.median()), 1),
           'invertida_negativa_celdas': int(((t.inv_m < 0).astype(int) + (t.inv_v < 0).astype(int)).sum()),
           'por_ema': agr('ema'), 'por_impulso': agr('impulso_atr'), 'por_objetivo': agr('objetivo'),
           'regimen': regimen(x00, broker), 'rejilla': filas}
    print(json.dumps({k: v for k, v in res.items() if k not in ('rejilla', 'regimen')}, ensure_ascii=False))
    rg = res['regimen']
    print(json.dumps({k: v for k, v in rg.items() if k != 'trimestres'}, ensure_ascii=False))
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h029r_resultado.json'), 'w'),
              ensure_ascii=False, indent=1, default=str)
    resumen = (f"48 vecinos (EMA 15/20/25/30 × impulso 0,75-1,5 ATR × 2,5/3/3,5R), sin elegir: positivas muestra "
               f"{res['positivas_muestra']}/48, validación {res['positivas_validacion']}/48, ambos {res['positivas_ambos_tramos']}/48; "
               f"mediana R neto Exness {res['mediana_R_muestra']} / {res['mediana_R_validacion']}. "
               f"Régimen: corr. trimestral R vs. eficiencia de tendencia {rg['corr_R_eficiencia']}, vs. autocorr. 1 h {rg['corr_R_autocorr1h']}.")
    motor.registrar('H029R', 'Robustez de H029 a parámetros vecinos y régimen',
                    'Misma regla de H029 con EMA 15-30, impulso 0,75-1,5 ATR y objetivo 2,5-3,5R, sin elegir; y R por trimestre vs. tendencia del oro.',
                    resumen, codigo='hipotesis/h029r_robustez_vecinos.py', estado='descriptivo',
                    nota='Estudio de estabilidad: no cambia la regla en seguimiento.')
    return res


if __name__ == '__main__':
    main()
