"""H035R (oro) · Robustez de H035 a parámetros vecinos (estudio del 28-12, sin elegir la mejor).

Misma regla exacta de H035 en seguimiento (filtro sesgo EMA20/EMA50 de ayer · stop en ATR de 1 h · 3R · 48 h ·
cierre forzado el viernes 20 UTC, una señal por lado y día, nunca dos abiertas), cambiando SOLO:
  - días del extremo: 10, 15, 20, 25, 30, 55
  - stop: 1,0 / 1,5 / 2,0 ATR de 1 h
Rejilla fijada antes de mirar: 18 combinaciones. No se elige ninguna; se informa la rejilla completa.
Lectura prevista: robusta si la mayoría de los vecinos dan R neto Exness > 0 en los dos tramos y parecido al de 20 días;
casualidad si solo 20 (o 20 con 1,5 ATR) queda positiva.
No cambia la regla en seguimiento (H035 sigue con 20 días y 1,5 ATR).
Uso: python3 investigacion/hipotesis/h035r_robustez_vecinos.py
"""
import os, sys, json
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import motor
import h029_continuacion_retroceso_ema20 as h29
import h035_ruptura_extremo20_tendencia as h35

DIAS = (10, 15, 20, 25, 30, 55)
STOPS = (1.0, 1.5, 2.0)


def operaciones(x, mult, max_h=48, invertida=False):
    H, L, O, C = (x[k].to_numpy() for k in 'hloc'); a = x.atr.to_numpy(); idx = x.index
    ops, libre = [], 0
    for i, lado in h35.senales(x, 'ema'):
        j = i + 1
        if j >= len(C) or j < libre or idx[j].weekday() >= 5:
            continue
        ent = O[j]; riesgo = mult * a[i]
        if not (0.25 * a[i] <= riesgo <= 4 * a[i]):
            continue
        viernes = idx[j].normalize() + pd.Timedelta(days=(4 - idx[j].weekday()) % 7, hours=20)
        mh = int(max(1, min(max_h, (viernes - idx[j]) / pd.Timedelta(hours=1))))
        sl = -lado if invertida else lado
        pnl, horas = h29.simular(H, L, C, j, sl, ent, riesgo, '3R', mh)
        libre = j + horas
        ops.append({'fecha': idx[j], 'i': j, 'lado': sl, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': horas,
                    'stop_pb': riesgo / ent * 1e4})
    return pd.DataFrame(ops)


def main():
    x0 = h29.preparar('oro')
    d = motor.cargar('1d')
    costo, broker = motor.ACTIVOS['oro']['costo_pb'], motor.ACTIVOS['oro']['costo_broker']
    dia = x0.index.normalize()
    filas = []
    for n in DIAS:
        x = x0.copy()
        hi = d.h.shift(1).rolling(n).max(); lo = d.l.shift(1).rolling(n).min()
        hi.index = hi.index.normalize(); lo.index = lo.index.normalize()
        x['hi20'] = hi.reindex(dia).values; x['lo20'] = lo.reindex(dia).values
        for mult in STOPS:
            df = operaciones(x, mult)
            m, v = h29.tramos(df)
            sm, sv = h29.stats(m, costo, broker), h29.stats(v, costo, broker)
            inv = operaciones(x, mult, invertida=True); im, iv = h29.tramos(inv)
            fila = {'dias': n, 'stop_atr': mult}
            for k, s in (('m', sm), ('v', sv)):
                for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 't_R_exness', 'meses_pos_pct', 'peor_racha'):
                    fila[f'{k}_{kk}'] = s.get(kk)
            fila['inv_m'] = h29.stats(im, costo, broker).get('R_neto_exness')
            fila['inv_v'] = h29.stats(iv, costo, broker).get('R_neto_exness')
            filas.append(fila)
            print(f"{n:2d}d {mult:.1f}ATR | M n={fila['m_n']} ac={fila['m_aciertos_pct']} R={fila['m_R_neto_exness']} t={fila['m_t_R_exness']} mes+={fila['m_meses_pos_pct']}"
                  f" | V n={fila['v_n']} ac={fila['v_aciertos_pct']} R={fila['v_R_neto_exness']} t={fila['v_t_R_exness']} mes+={fila['v_meses_pos_pct']} | inv {fila['inv_m']}/{fila['inv_v']}")
    t = pd.DataFrame(filas)
    pos_ambos = int(((t.m_R_neto_exness > 0) & (t.v_R_neto_exness > 0)).sum())
    res = {'id': 'H035R', 'combinaciones': len(t), 'positivas_ambos_tramos': pos_ambos,
           'positivas_muestra': int((t.m_R_neto_exness > 0).sum()), 'positivas_validacion': int((t.v_R_neto_exness > 0).sum()),
           'mediana_R_muestra': round(float(t.m_R_neto_exness.median()), 3),
           'mediana_R_validacion': round(float(t.v_R_neto_exness.median()), 3),
           'mediana_meses_pos_muestra': round(float(t.m_meses_pos_pct.median()), 1),
           'mediana_meses_pos_validacion': round(float(t.v_meses_pos_pct.median()), 1),
           'por_dias': {int(n): {'R_m': round(float(g.m_R_neto_exness.mean()), 3), 'R_v': round(float(g.v_R_neto_exness.mean()), 3)} for n, g in t.groupby('dias')},
           'por_stop': {float(s): {'R_m': round(float(g.m_R_neto_exness.mean()), 3), 'R_v': round(float(g.v_R_neto_exness.mean()), 3)} for s, g in t.groupby('stop_atr')},
           'rejilla': filas}
    print(json.dumps({k: v for k, v in res.items() if k != 'rejilla'}, ensure_ascii=False))
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h035r_resultado.json'), 'w'),
              ensure_ascii=False, indent=1, default=str)
    resumen = (f"18 vecinos (10/15/20/25/30/55 días × stop 1/1,5/2 ATR), sin elegir: positivas en los dos tramos {pos_ambos}/18; "
               f"mediana R neto Exness {res['mediana_R_muestra']} / {res['mediana_R_validacion']}; "
               f"meses + mediana {res['mediana_meses_pos_muestra']} / {res['mediana_meses_pos_validacion']} %.")
    motor.registrar('H035R', 'Robustez de H035 a parámetros vecinos',
                    'Misma regla de H035 con 10-55 días y stop 1-2 ATR de 1 h, sin elegir la mejor.',
                    resumen, codigo='hipotesis/h035r_robustez_vecinos.py', estado='descriptivo',
                    nota='Estudio de estabilidad: no cambia la regla en seguimiento.')
    return res


if __name__ == '__main__':
    main()
