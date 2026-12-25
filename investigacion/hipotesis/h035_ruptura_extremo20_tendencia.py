"""H035 (oro) · Ruptura del extremo de 20 días A FAVOR de la tendencia, intradía/1-2 días, objetivo 3R.

Idea (2026-12-25): equivalente en el oro de B042 (BTC: ruptura del extremo de 20 días a favor de la tendencia, +0,3R en
los dos tramos pero pocos meses +). Distinta de H024 (extremo de AYER), H033 (falsa ruptura, en contra) y H031 (Williams).
Pocas entradas (extremos de 4 semanas) y stop corto en 1 h frente al recorrido posible → R:B alto.
Reglas fijadas ANTES de mirar resultados:
  - Nivel: máximo (mínimo) de las velas diarias de PAXG de los 20 días previos (sin hoy).
  - Señal: primera vela de 1 h del día (lunes a viernes) que CIERRA por encima del máximo (compra) o por debajo
    del mínimo (venta). Una señal por lado y día; nunca dos operaciones abiertas a la vez.
  - Tendencia (filtro opcional): sesgo diario de AYER EMA20/EMA50 (el del plan y H029): compra solo si sesgo +1,
    venta solo si −1. Sin filtro: ambas.
  - Entrada: apertura de la vela siguiente. Stop: (a) extremo de las 4 últimas velas de 1 h ∓ 0,1 ATR(14) de 1 h,
    o (b) 1,5 ATR de 1 h. Se descarta si el riesgo es < 0,25 o > 4 ATR de 1 h.
  - Salida: 3R o máximo 24/48 h a mercado; cierre forzado el viernes 20 UTC (CFD sin fin de semana).
    Stop primero si stop y objetivo caen en la misma vela.
Variantes: filtro (ninguno/ema) × stop (ext4/atr) × 24/48 h = 8. Se elige SOLO con la muestra (R neto Exness, n >= 30).
Controles: azar de otros días del mismo tramo (misma dirección y stop en pb, de h029) y señal invertida.
Uso: python3 investigacion/hipotesis/h035_ruptura_extremo20_tendencia.py
"""
import os, sys, json
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import motor
import h029_continuacion_retroceso_ema20 as h29

ACTIVO = 'oro'
N = 20


def preparar():
    x = h29.preparar(ACTIVO)          # añade ema20, atr, lmin4/hmax4 y t_ema (sesgo de ayer)
    d = motor.cargar('1d')
    hi = d.h.shift(1).rolling(N).max(); lo = d.l.shift(1).rolling(N).min()
    hi.index = hi.index.normalize(); lo.index = lo.index.normalize()
    dia = x.index.normalize()
    x['hi20'] = hi.reindex(dia).values; x['lo20'] = lo.reindex(dia).values
    return x


def senales(x, filtro):
    C = x.c.to_numpy(); hi = x.hi20.to_numpy(); lo = x.lo20.to_numpy(); t = x.t_ema.to_numpy()
    dia = x.index.normalize(); wd = x.index.weekday.to_numpy()
    out, usados = [], set()
    for i in range(len(C)):
        if wd[i] >= 5 or not np.isfinite(hi[i]):
            continue
        for lado, cond in ((1, C[i] > hi[i]), (-1, C[i] < lo[i])):
            if not cond or (lado, dia[i]) in usados:
                continue
            usados.add((lado, dia[i]))
            if filtro == 'ema' and t[i] != lado:
                continue
            out.append((i, lado))
    return out


def operaciones(x, filtro, stop_tipo, max_h, invertida=False):
    H, L, O, C = (x[k].to_numpy() for k in 'hloc'); a = x.atr.to_numpy(); idx = x.index
    lmin4, hmax4 = x.lmin4.to_numpy(), x.hmax4.to_numpy()
    ops, libre = [], 0
    for i, lado in senales(x, filtro):
        j = i + 1
        if j >= len(C) or j < libre or idx[j].weekday() >= 5:
            continue
        ent = O[j]
        if stop_tipo == 'ext4':
            stop = lmin4[i] - 0.1 * a[i] if lado == 1 else hmax4[i] + 0.1 * a[i]
        else:
            stop = ent - lado * 1.5 * a[i]
        riesgo = (ent - stop) * lado
        if not (0.25 * a[i] <= riesgo <= 4 * a[i]):
            continue
        # cierre forzado el viernes 20 UTC
        mh = max_h
        viernes = idx[j].normalize() + pd.Timedelta(days=(4 - idx[j].weekday()) % 7, hours=20)
        mh = int(max(1, min(mh, (viernes - idx[j]) / pd.Timedelta(hours=1))))
        sl = -lado if invertida else lado
        r_eff = riesgo if not invertida else riesgo     # invertida: misma distancia de stop y objetivo 3R
        pnl, horas = h29.simular(H, L, C, j, sl, ent, r_eff, '3R', mh)
        libre = j + horas
        ops.append({'fecha': idx[j], 'i': j, 'lado': sl, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': horas,
                    'stop_pb': riesgo / ent * 1e4, 'objetivo_tocado': bool(abs(pnl - 3 * riesgo) < 1e-9)})
    return pd.DataFrame(ops)


def main():
    x = preparar()
    costo, broker = motor.ACTIVOS[ACTIVO]['costo_pb'], motor.ACTIVOS[ACTIVO]['costo_broker']
    variantes = {}
    for f in ('ninguno', 'ema'):
        for st in ('ext4', 'atr'):
            for mh in (24, 48):
                df = operaciones(x, f, st, mh)
                m, v = h29.tramos(df)
                variantes[f'{f}·{st}·{mh}h'] = {'df': df, 'muestra': h29.stats(m, costo, broker), 'val': h29.stats(v, costo, broker)}
    print('MUESTRA (elegir aquí):')
    for k, z in variantes.items():
        s = z['muestra']
        print(f"  {k:18s} n={s['n']} ac={s.get('aciertos_pct')}% RB={s.get('RB_medio')} Rexn={s.get('R_neto_exness')} t={s.get('t_R_exness')} meses+={s.get('meses_pos_pct')}%")
    cand = {k: z for k, z in variantes.items() if z['muestra']['n'] >= 30}
    eleg = max(cand, key=lambda k: (cand[k]['muestra']['R_neto_exness'], cand[k]['muestra']['meses_pos_pct']))
    f, st, mh = eleg.split('·'); mh = int(mh[:-1])
    df = variantes[eleg]['df']; m, v = h29.tramos(df)
    inv = operaciones(x, f, st, mh, invertida=True); im, iv = h29.tramos(inv)
    obj = {k: round(float(t['objetivo_tocado'].mean() * 100), 1) for k, t in (('muestra', m), ('validacion', v))}
    res = {'id': 'H035', 'activo': ACTIVO, 'variantes_probadas': len(variantes), 'elegida': eleg,
           'muestra': h29.stats(m, costo, broker), 'validacion': h29.stats(v, costo, broker), 'objetivo_tocado_pct': obj,
           'azar': {'muestra': h29.azar(x, m.reset_index(drop=True), '3R', mh, broker),
                    'validacion': h29.azar(x, v.reset_index(drop=True), '3R', mh, broker)},
           'invertida': {'muestra': h29.stats(im, costo, broker), 'validacion': h29.stats(iv, costo, broker)},
           'otras_muestra': {k: {kk: z['muestra'].get(kk) for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, z in variantes.items()},
           'otras_validacion': {k: {kk: z['val'].get(kk) for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, z in variantes.items()}}
    print('ELEGIDA', eleg, '| objetivo tocado %', obj)
    for k in ('muestra', 'validacion'):
        print(k.upper(), json.dumps({kk: vv for kk, vv in res[k].items() if kk != 'R_por_anio'}, ensure_ascii=False))
        print('   por año', res[k]['R_por_anio'], '| azar', res['azar'][k],
              '| invertida', {kk: res['invertida'][k].get(kk) for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')})
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h035_resultado.json'), 'w'),
              ensure_ascii=False, indent=1, default=str)
    return res


if __name__ == '__main__':
    main()
