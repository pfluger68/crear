"""Estudio 28-12 · Ventas al rebote por nota y régimen (BTC).

Pregunta: ¿las ventas B del plan de BTC tienen ventaja real? En vivo (27-12) iban 3 TP / 1 SL, muy poco para habilitarlas.
Usa la prueba hacia atrás del plan (backtest_plan.py, sin tocarla): rehace el plan de cada día desde 2023 con los datos
de ese momento, lo califica SIN las reglas en vivo (vivo=False: la venta A sigue siendo A) y simula la entrada
con confirmación (la regla del plan), stop o TP1, máx. 48 h.

Agrupa por lado × nota (A/B/C) y por lado × nota × sesgo diario del plan. Para cada grupo y tramo:
n, % aciertos, R:B medio (ganancia media / pérdida media en R), R medio y total netos de Exness (2 pb)
y con 10 pb, % de meses positivos (solo meses con operaciones) y la diferencia frente al azar con la misma geometría.
Nada se elige ni se ajusta: es una medición. Muestra 2023-01 → 2024-06 · validación 2024-07 → hoy (velas de 15 m desde 2023).

Uso: python3 investigacion/btc/estudio_ventas_por_nota.py
"""
import json, os, sys
import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))
import motor
import backtest_plan as bp

COSTO_EX, COSTO_10 = 2.0, 10.0


def metricas(g):
    g = g.dropna(subset=['confirmada_pb'])
    n = len(g)
    if n == 0:
        return {'n': 0}
    pb10 = g.confirmada_pb.values                 # ya trae 10 pb de costo
    k = (g.confirmada_r / g.confirmada_pb).values  # R por pb de esa operación (entrada/riesgo/1e4)
    k = np.where(np.isfinite(k), k, np.nanmedian(k[np.isfinite(k)]) if np.isfinite(k).any() else 0)
    r10 = pb10 * k
    rex = (pb10 + COSTO_10 - COSTO_EX) * k
    gan, per = rex[rex > 0], rex[rex <= 0]
    mes = pd.Series(rex, index=pd.to_datetime(g.fecha).dt.to_period('M')).groupby(level=0).sum()
    return {'n': n, 'aciertos_%': round((rex > 0).mean() * 100, 1),
            'R:B': round(gan.mean() / -per.mean(), 2) if len(gan) and len(per) and per.mean() < 0 else None,
            'R_medio_exness': round(rex.mean(), 3), 'R_total_exness': round(rex.sum(), 1),
            'R_medio_10pb': round(r10.mean(), 3),
            'meses_+_%': round((mes > 0).mean() * 100, 0), 'meses': len(mes),
            'plan_menos_azar_pb': round((g.confirmada_pb - g.azar_pb).mean(), 1),
            't_R': round(rex.mean() / (rex.std(ddof=1) / np.sqrt(n)), 2) if n > 2 and rex.std(ddof=1) > 0 else None}


def main():
    ruta_csv = os.path.join(os.path.dirname(AQUI), 'datos', 'backtest_plan_btc.csv')
    df = bp.correr('btc')
    df.to_csv(ruta_csv, index=False)
    df['tramo'] = np.where(pd.to_datetime(df.fecha) < pd.Timestamp(motor.CORTE, tz='UTC'), 'muestra', 'validación')
    out = {'estudio': 'Ventas al rebote por nota y régimen (BTC)', 'fecha': '2026-12-28',
           'entrada': 'confirmada (regla del plan), stop o TP1, máx. 48 h', 'costos': 'Exness 2 pb; 10 pb aparte',
           'por_lado_nota': {}, 'por_lado_nota_sesgo': {}, 'por_lado_sesgo': {}}
    for (lado, nota), g in df.groupby(['lado', 'nota']):
        out['por_lado_nota'][f'{lado} {nota}'] = {t: metricas(g[g.tramo == t]) for t in ('muestra', 'validación')}
    for (lado, nota, ses), g in df.groupby(['lado', 'nota', 'sesgo']):
        out['por_lado_nota_sesgo'][f'{lado} {nota} · {ses}'] = {t: metricas(g[g.tramo == t]) for t in ('muestra', 'validación')}
    for (lado, ses), g in df.groupby(['lado', 'sesgo']):
        out['por_lado_sesgo'][f'{lado} · {ses}'] = {t: metricas(g[g.tramo == t]) for t in ('muestra', 'validación')}
    json.dump(out, open(os.path.join(AQUI, 'estudio_ventas_por_nota.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    for sec in ('por_lado_nota', 'por_lado_sesgo', 'por_lado_nota_sesgo'):
        print('==', sec)
        for k, v in out[sec].items():
            for t, m in v.items():
                print(f'{k:32s} {t:10s} ' + ' '.join(f'{a}={b}' for a, b in m.items()))


if __name__ == '__main__':
    main()
