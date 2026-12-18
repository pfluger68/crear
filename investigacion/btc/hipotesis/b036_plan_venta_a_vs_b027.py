"""B036 · Medición (sin variantes nuevas): en los días en que el plan de BTC da una venta A a favor del sesgo
bajista, ¿rinde más el plan ("rebote a la zona", entrada con rechazo en 15 m, stop y TP1 del plan, 48 h) o la
entrada por ruptura del mínimo de ayer de B027 tal cual (T3·5R: momentum de 20 días, stop 0,5 ATR14 diario,
objetivo 5R, 48 h), sin re-optimizar?
- Días: plan reconstruido desde 2023 (`h030.entradas_plan('btc')`), con al menos una venta A a favor y sesgo bajista.
- Plan: las ventas A de ese día que entraron con rechazo (TP1). B027: su operación de ese día si fue una venta
  (si el momentum de 20 días era alcista, B027 no vende ese día: cuenta como "sin operación").
- Se informa cada uno sobre sus propias operaciones y, por día, la suma de R (los días sin operación = 0).
Uso: python3 investigacion/btc/hipotesis/b036_plan_venta_a_vs_b027.py
"""
import os, sys, json
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..')); sys.path.insert(0, os.path.join(AQUI, '..', '..', 'hipotesis')); sys.path.insert(0, AQUI)
import numpy as np, pandas as pd
import motor
from h029_continuacion_retroceso_ema20 import stats
from h030_plan_favor_rb15 import entradas_plan, resultados
import b027_tendencia_rmultiplo as b027


def main():
    df, m15 = entradas_plan('btc')
    costo, broker = motor.ACTIVOS['btc']['costo_pb'], motor.ACTIVOS['btc']['costo_broker']
    va = df[(df.lado == -1) & (df.nota == 'A') & df.a_favor & (df.sesgo == 'bajista')]
    dias = pd.DatetimeIndex(sorted(set(va.dia)))
    plan = resultados(va[va.i >= 0], m15, 'tp1')
    h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
    ctx = b027.contexto(d1); ctx = ctx[ctx.index >= pd.Timestamp('2019-01-01', tz='UTC')]
    b = b027.operaciones(h1, ctx, 'T3', '5R')
    b['dia'] = b.fecha.dt.normalize()
    bb = b[b.dia.isin(dias) & (b.lado == -1)].copy()
    corte = pd.Timestamp(motor.CORTE, tz='UTC')
    res = {'id': 'B036', 'dias_venta_A_bajista': {'muestra': int((dias < corte).sum()), 'validacion': int((dias >= corte).sum())}}
    for nombre, ops in (('plan_rebote_tp1', plan), ('b027_ruptura_5R', bb)):
        ops = ops.copy()
        Rn = (ops.pnl - broker / 1e4 * ops.ent) / ops.riesgo
        ops['dia'] = ops.fecha.dt.normalize()
        pordia = pd.Series(Rn.values, index=ops.dia).groupby(level=0).sum().reindex(dias, fill_value=0)
        res[nombre] = {}
        for tr, m in (('muestra', ops.fecha < corte), ('validacion', ops.fecha >= corte)):
            pd_ = pordia[(pordia.index < corte) if tr == 'muestra' else (pordia.index >= corte)]
            s = stats(ops[m], costo, broker)
            s['R_exness_por_dia_del_set'] = round(float(pd_.mean()), 3)
            s['dias_con_operacion_pct'] = round(float((pd_ != 0).mean() * 100), 1)
            res[nombre][tr] = s
    # días con las dos
    pdia = plan.assign(dia=plan.fecha.dt.normalize()); comunes = set(pdia.dia) & set(bb.dia)
    res['dias_con_ambas'] = len(comunes)
    for k in ('plan_rebote_tp1', 'b027_ruptura_5R'):
        for tr in ('muestra', 'validacion'):
            s = res[k][tr]
            print(k, tr, {x: s.get(x) for x in ('n', 'por_semana', 'aciertos_pct', 'RB_medio', 'equilibrio_pct', 'R_neto_exness', 'R_neto_10pb', 't_R_exness', 'meses_pos_pct', 'peor_racha', 'R_exness_por_dia_del_set', 'dias_con_operacion_pct')})
    print('dias', res['dias_venta_A_bajista'], 'con ambas', res['dias_con_ambas'])
    json.dump(res, open(os.path.join(AQUI, 'b036_resultado.json'), 'w'), ensure_ascii=False, indent=1, default=str)


if __name__ == '__main__':
    main()
