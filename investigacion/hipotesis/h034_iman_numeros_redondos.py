"""H034 (oro) · Imán de números redondos (H009) con geometría fija de R:B 3.

Idea (2026-12-24): familia no direccional por régimen. Si el precio está cerca de un múltiplo de S USD que todavía
no tocó en el día, ¿lo "atrae"? Se opera HACIA el número redondo con el objetivo exactamente en él y el stop a un
tercio de la distancia, así que el R:B es 3 por construcción (equilibrio 25 %).
Reglas fijadas ANTES de mirar resultados:
  - PAXG 1 h, lunes a viernes; señal al cierre de una vela de 07 a 15 UTC (entrada en la apertura siguiente, ≤ 16 UTC).
  - Nivel: múltiplo de S más cercano al cierre que NO fue tocado desde las 00 UTC del día (incluida la vela de señal).
  - Distancia d = |cierre − nivel| entre dmin y dmax ATR de 1 h (14). Una operación por día (la primera señal) y
    nunca dos abiertas a la vez.
  - Entrada: apertura siguiente; objetivo = nivel; stop = entrada ∓ d'/3 (d' medido desde la entrada); si la entrada
    ya cruzó el nivel, se descarta. Máximo 8 h o 24 h, luego a mercado. Stop primero si caen en la misma vela.
Variantes: S 50/100 × banda (0,5-1,5 / 1-3 ATR) × máx 8/24 h = 8. Se elige SOLO con la muestra (R neto Exness, n ≥ 30).
Controles:
  (a) azar de otros días (motor de H029: misma dirección y stop en pb, objetivo 3R);
  (b) niveles al azar: la misma regla con la rejilla desplazada (offset 1..S−1 USD); se informa el percentil del
      offset 0 (el redondo) entre todos los offsets, por tramo;
  (c) señal invertida: alejarse del nivel con el mismo stop (d/3) y objetivo 3R (= d).
Advertencia: PAXG cotiza con una base frente al oro al contado (hoy ≈ −0,5 %), así que los redondos de PAXG no son
exactamente los del mercado; el control (b) mide justamente eso.
Uso: python3 investigacion/hipotesis/h034_iman_numeros_redondos.py
"""
import os, sys, json
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import motor
import h029_continuacion_retroceso_ema20 as h29

ACTIVO = 'oro'


def preparar():
    motor.usar(ACTIVO)
    x = motor.cargar('1h')
    pc = x.c.shift(1)
    tr = pd.concat([x.h - x.l, (x.h - pc).abs(), (x.l - pc).abs()], axis=1).max(axis=1)
    x['atr'] = tr.rolling(14).mean()
    return x


def operaciones(x, S, banda, max_h, offset=0.0, invertida=False):
    H, L, O, C = (x[k].to_numpy() for k in 'hloc'); a = x['atr'].to_numpy(); idx = x.index
    hora = idx.hour.to_numpy(); wd = idx.weekday.to_numpy(); dia = idx.normalize()
    dmin, dmax = banda
    ops, libre, hecho = [], 0, set()
    hd, ld, dprev = -np.inf, np.inf, None
    for i in range(len(C) - 1):
        if dia[i] != dprev:
            hd, ld, dprev = -np.inf, np.inf, dia[i]
        hd = max(hd, H[i]); ld = min(ld, L[i])
        if wd[i] >= 5 or not (7 <= hora[i] <= 15) or dia[i] in hecho or i + 1 < libre or not np.isfinite(a[i]):
            continue
        base = np.round((C[i] - offset) / S) * S + offset
        cand = [lv for lv in (base - S, base, base + S) if not (ld <= lv <= hd)]
        if not cand:
            continue
        nivel = min(cand, key=lambda lv: abs(lv - C[i]))
        d = abs(nivel - C[i])
        if not (dmin * a[i] <= d <= dmax * a[i]):
            continue
        j = i + 1; ent = O[j]; lado = 1 if nivel > ent else -1
        dp = abs(nivel - ent)
        if (nivel - C[i]) * (nivel - ent) <= 0 or dp <= 0:
            continue
        riesgo = dp / 3
        sl = -lado if invertida else lado
        pnl, horas = h29.simular(H, L, C, j, sl, ent, riesgo, '3R', max_h)
        hecho.add(dia[i]); libre = j + horas
        ops.append({'fecha': idx[j], 'i': j, 'lado': sl, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': horas,
                    'stop_pb': riesgo / ent * 1e4})
    return pd.DataFrame(ops)


def rexn(df, broker):
    if len(df) < 2:
        return float('nan')
    return float(((df['pnl'] - broker / 1e4 * df['ent']) / df['riesgo']).mean())


def main():
    x = preparar()
    costo, broker = motor.ACTIVOS[ACTIVO]['costo_pb'], motor.ACTIVOS[ACTIVO]['costo_broker']
    variantes = {}
    for S in (50, 100):
        for banda in ((0.5, 1.5), (1.0, 3.0)):
            for mh in (8, 24):
                df = operaciones(x, S, banda, mh)
                m, v = h29.tramos(df)
                k = f'S{S}·{banda[0]}-{banda[1]}ATR·{mh}h'
                variantes[k] = {'df': df, 'S': S, 'banda': banda, 'mh': mh,
                                'muestra': h29.stats(m, costo, broker), 'val': h29.stats(v, costo, broker)}
    print('MUESTRA (elegir aquí):')
    for k, z in variantes.items():
        s = z['muestra']
        print(f"  {k:22s} n={s['n']} ac={s.get('aciertos_pct')}% RB={s.get('RB_medio')} Rexn={s.get('R_neto_exness')} t={s.get('t_R_exness')} meses+={s.get('meses_pos_pct')}%")
    cand = {k: z for k, z in variantes.items() if z['muestra']['n'] >= 30}
    eleg = max(cand, key=lambda k: (cand[k]['muestra']['R_neto_exness'], cand[k]['muestra']['meses_pos_pct']))
    z = variantes[eleg]; S, banda, mh = z['S'], z['banda'], z['mh']
    m, v = h29.tramos(z['df'])
    inv = operaciones(x, S, banda, mh, invertida=True); im, iv = h29.tramos(inv)
    # control (b): rejilla desplazada
    offs = list(range(1, S, max(1, S // 25)))
    om, ov = [], []
    for of in offs:
        d2 = operaciones(x, S, banda, mh, offset=float(of)); a2, b2 = h29.tramos(d2)
        om.append(rexn(a2, broker)); ov.append(rexn(b2, broker))
    r0m, r0v = rexn(m, broker), rexn(v, broker)
    pct = lambda r0, arr: round(float(np.mean(np.array(arr) < r0) * 100), 1)
    res = {'id': 'H034', 'activo': ACTIVO, 'variantes_probadas': len(variantes), 'elegida': eleg,
           'muestra': h29.stats(m, costo, broker), 'validacion': h29.stats(v, costo, broker),
           'azar': {'muestra': h29.azar(x, m.reset_index(drop=True), '3R', mh, broker),
                    'validacion': h29.azar(x, v.reset_index(drop=True), '3R', mh, broker)},
           'rejilla_desplazada': {'offsets': len(offs),
                                  'muestra': {'media': round(float(np.nanmean(om)), 3), 'percentil_redondo': pct(r0m, om)},
                                  'validacion': {'media': round(float(np.nanmean(ov)), 3), 'percentil_redondo': pct(r0v, ov)}},
           'invertida': {'muestra': h29.stats(im, costo, broker), 'validacion': h29.stats(iv, costo, broker)},
           'otras_muestra': {k: {kk: q['muestra'].get(kk) for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, q in variantes.items()},
           'otras_validacion': {k: {kk: q['val'].get(kk) for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, q in variantes.items()}}
    print('ELEGIDA', eleg)
    for k in ('muestra', 'validacion'):
        print(k.upper(), json.dumps({kk: vv for kk, vv in res[k].items() if kk != 'R_por_anio'}, ensure_ascii=False))
        print('   por año', res[k]['R_por_anio'], '| azar', res['azar'][k], '| rejilla', res['rejilla_desplazada'][k],
              '| invertida', {kk: res['invertida'][k].get(kk) for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')})
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h034_resultado.json'), 'w'),
              ensure_ascii=False, indent=1, default=str)
    return res


if __name__ == '__main__':
    main()
