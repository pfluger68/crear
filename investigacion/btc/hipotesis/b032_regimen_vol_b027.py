"""B032 · Filtro de régimen de volatilidad sobre B027 (T3·5R) SIN re-optimizar B027.

B027 (pista): ruptura del máximo/mínimo de ayer a favor del momentum de 20 días, stop 0,5 ATR14 diario,
objetivo 5R, máx. 48 h. Sus parámetros quedan fijos. Aquí solo se decide CUÁNDO operar según el régimen de
volatilidad conocido al cierre de AYER:
  - todos      : B027 tal cual (referencia).
  - contraccion: ATR5 / ATR60 < 1 (vol reciente menor que la de fondo).
  - expansion  : ATR5 / ATR60 ≥ 1.
  - nr7        : ayer fue el rango más estrecho de 7 días (NR7).
  - no_nr7     : ayer no fue NR7.
Elección mirando SOLO la muestra (R neto Exness, desempate % de meses +), exigiendo n ≥ 150 en la muestra para
que el filtro no sea un recorte casual. Validación una vez. Azar: misma geometría en velas al azar de otros días.
Invertida: dirección contraria con el mismo filtro (además el filtro complementario queda informado).
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import motor
motor.usar('btc')
import b027_tendencia_rmultiplo as b27

FILTROS = ['todos', 'contraccion', 'expansion', 'nr7', 'no_nr7']


def regimen(d1):
    d = d1.copy()
    pc = d['c'].shift(1)
    tr = pd.concat([d['h'] - d['l'], (d['h'] - pc).abs(), (d['l'] - pc).abs()], axis=1).max(axis=1)
    rng = d['h'] - d['l']
    r = pd.DataFrame({'ratio': tr.rolling(5).mean() / tr.rolling(60).mean(),
                      'nr7': (rng <= rng.rolling(7).min()).astype(int)}, index=d.index)
    return r.shift(1)  # con datos hasta AYER


def filtrar(ops, reg, f):
    if f == 'todos' or len(ops) == 0:
        return ops
    r = reg.reindex(ops['fecha'].dt.normalize()).reset_index(drop=True)
    m = {'contraccion': r['ratio'] < 1, 'expansion': r['ratio'] >= 1,
         'nr7': r['nr7'] == 1, 'no_nr7': r['nr7'] == 0}[f]
    return ops[m.fillna(False).to_numpy()].reset_index(drop=True)


def main():
    h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
    ctx = b27.contexto(d1)
    ctx = ctx[ctx.index >= pd.Timestamp('2019-01-01', tz='UTC')]
    reg = regimen(d1)
    base = b27.operaciones(h1, ctx, 'T3', '5R')
    inv_base = b27.operaciones(h1, ctx, 'T3', '5R', invertida=True)
    var = {}
    for f in FILTROS:
        df = filtrar(base, reg, f)
        m, v = b27.tramos(df)
        var[f] = {'df': df, 'muestra': b27.stats(m), 'val': b27.stats(v)}
    print('MUESTRA:')
    for k, x in var.items():
        s = x['muestra']
        print(f"  {k:12s} n={s['n']} ac={s['aciertos_pct']} RB={s['RB_medio']} R_exn={s['R_neto_exness']} t={s['t_R_exness']} meses+={s['meses_pos_pct']}")
    cand = [k for k in FILTROS if k != 'todos' and var[k]['muestra']['n'] >= 150]
    elegida = max(cand, key=lambda k: (var[k]['muestra']['R_neto_exness'], var[k]['muestra']['meses_pos_pct']))
    df = var[elegida]['df']
    m, v = b27.tramos(df)
    inv = filtrar(inv_base, reg, elegida)
    im, iv = b27.tramos(inv)
    az = b27.azar(h1, df, '5R')
    hoy = reg.iloc[-1]
    res = {'elegida': elegida, 'variantes_probadas': len(FILTROS) - 1,
           'muestra': b27.stats(m), 'validacion': b27.stats(v),
           'invertida': {'muestra': b27.stats(im), 'validacion': b27.stats(iv)}, 'azar': az,
           'otras_muestra': {k: {kk: x['muestra'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in var.items()},
           'otras_validacion': {k: {kk: x['val'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in var.items()},
           'regimen_hoy': {'fecha': str(reg.index[-1].date()), 'ratio_atr5_60': round(float(hoy['ratio']), 2), 'nr7_ayer': int(hoy['nr7'])}}
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b032_resultado.json'), 'w'),
              ensure_ascii=False, indent=1, default=str)
    print('ELEGIDA', elegida)
    for k in ('muestra', 'validacion'):
        print(k.upper(), json.dumps({kk: vv for kk, vv in res[k].items()}, ensure_ascii=False))
    for k in ('muestra', 'validacion'):
        x = res['invertida'][k]; print('INVERTIDA', k, x['n'], x['aciertos_pct'], x['R_neto_exness'], x['meses_pos_pct'])
    print('AZAR', az)
    print('VALIDACIÓN otras', res['otras_validacion'])
    print('HOY', res['regimen_hoy'])
    return res


if __name__ == '__main__':
    res = main()
    m, v = res['muestra'], res['validacion']
    pasa = all(x['R_neto_exness'] > 0 and x['aciertos_pct'] > (x['equilibrio_pct'] or 100) and x['meses_pos_pct'] > 50 for x in (m, v))
    pasa = pasa and v['R_neto_exness'] > res['azar']['validacion']['R_exness']
    resultado = {k: res[k] for k in ('elegida', 'variantes_probadas', 'muestra', 'validacion', 'invertida', 'azar')}
    motor.registrar('B032', 'Filtro de régimen de volatilidad sobre B027 (ATR5/ATR60, NR7), sin re-optimizar',
                    'B027 T3·5R fijo; operar solo con ATR5/ATR60 < 1, ≥ 1, ayer NR7 o ayer no NR7 (datos de ayer). Elegir con la muestra (n ≥ 150).',
                    resultado, codigo='investigacion/btc/hipotesis/b032_regimen_vol_b027.py',
                    estado='en_seguimiento' if pasa else 'rechazada',
                    nota=f"{'Pasa' if pasa else 'No pasa'} el filtro (R neto Exness > 0, aciertos > equilibrio y meses + > 50 % en los dos tramos; validación > azar). 4 filtros + referencia.")
    print('PASA' if pasa else 'NO PASA')
