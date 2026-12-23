"""H033 (oro) · "Sopa de tortugas": falsa ruptura del extremo de N días (Raschke y Connors), con objetivo 3R o stop móvil.

Idea (2026-12-23): familia distinta de las probadas (no es continuación ni zonas del plan ni el extremo de AYER, H007).
Cuando el precio perfora el mínimo (máximo) de los últimos N días y vuelve a cerrar dentro en pocas horas, los stops
de los que perseguían la ruptura ya saltaron; se entra en contra de la ruptura con el stop detrás del nuevo extremo.
Pocas entradas (extremos de varias semanas) y stop corto frente al recorrido posible → R:B alto.
Reglas fijadas ANTES de mirar resultados:
  - Nivel: mínimo (máximo) de las velas diarias de PAXG de los N días previos (sin hoy); el extremo debe tener al menos
    4 días de antigüedad (regla original: el viejo extremo no es de ayer).
  - Ruptura: una vela de 1 h cuyo mínimo perfora el nivel. Señal: dentro de las 6 velas de 1 h siguientes a la primera
    perforación (incluida), una vela cierra de nuevo por encima del nivel (compra). Espejo para ventas.
  - Entrada: apertura de la vela siguiente. Stop: extremo desde la perforación − 0,1 ATR de 1 h (14).
    Se descarta si el riesgo es < 0,25 o > 4 ATR de 1 h. Oro: solo de lunes a viernes. Una señal por nivel y día;
    nunca dos operaciones abiertas a la vez.
  - Salidas: 3R o stop móvil (al ganar 1R el stop va a la entrada y luego sigue a 1R del extremo favorable);
    máximo 24 h o 48 h, luego a mercado. Stop primero si stop y objetivo caen en la misma vela.
Variantes: N 10/20 × salida 3R/móvil × 24/48 h = 8. Se elige SOLO con la muestra (R neto Exness, n >= 30).
Controles (los de H029): azar con velas de otros días del mismo tramo (misma dirección y stop en pb); señal invertida.
Uso: python3 investigacion/hipotesis/h033_sopa_tortugas.py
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
    x = motor.cargar('1h'); d = motor.cargar('1d')
    pc = x.c.shift(1)
    tr = pd.concat([x.h - x.l, (x.h - pc).abs(), (x.l - pc).abs()], axis=1).max(axis=1)
    x['atr'] = tr.rolling(14).mean()
    niveles = {}
    for N in (10, 20):
        lo = d.l.shift(1).rolling(N).min(); hi = d.h.shift(1).rolling(N).max()
        # antigüedad del extremo: posición del mínimo/máximo dentro de la ventana (0 = hace N días)
        pos_lo = d.l.shift(1).rolling(N).apply(lambda v: N - 1 - int(np.argmin(v)), raw=True)
        pos_hi = d.h.shift(1).rolling(N).apply(lambda v: N - 1 - int(np.argmax(v)), raw=True)
        lo = lo.where(pos_lo >= 3); hi = hi.where(pos_hi >= 3)   # 0 = ayer → >=3 son al menos 4 días atrás
        dia = x.index.normalize()
        lo.index = lo.index.normalize(); hi.index = hi.index.normalize()
        niveles[N] = (lo.reindex(dia).to_numpy(), hi.reindex(dia).to_numpy())
    return x, niveles


def senales(x, niv):
    lo, hi = niv
    H, L, C = (x[k].to_numpy() for k in 'hlc'); a = x['atr'].to_numpy()
    dia = x.index.normalize(); wd = x.index.weekday.to_numpy()
    out, usados = [], set()
    for lado, nivel in ((1, lo), (-1, hi)):
        rompe = (L < nivel) if lado == 1 else (H > nivel)
        for i0 in np.where(rompe)[0]:
            clave = (lado, dia[i0])
            if clave in usados or wd[i0] >= 5 or not np.isfinite(nivel[i0]):
                continue
            usados.add(clave)
            ext = L[i0] if lado == 1 else H[i0]
            for i in range(i0, min(i0 + 6, len(C) - 1)):
                if dia[i] != dia[i0] and not np.isfinite(nivel[i]):
                    break
                ext = min(ext, L[i]) if lado == 1 else max(ext, H[i])
                if (lado == 1 and C[i] > nivel[i0]) or (lado == -1 and C[i] < nivel[i0]):
                    stop = ext - 0.1 * a[i] if lado == 1 else ext + 0.1 * a[i]
                    out.append((i, lado, float(stop)))
                    break
    return sorted(out)


def operaciones(x, niv, salida, max_h, invertida=False):
    H, L, O, C = (x[k].to_numpy() for k in 'hloc'); a = x['atr'].to_numpy(); idx = x.index
    ops, libre = [], 0
    for i, lado, stop in senales(x, niv):
        j = i + 1
        if j >= len(C) or j < libre or idx[j].weekday() >= 5:
            continue
        ent = O[j]; riesgo = (ent - stop) * lado
        if not (0.25 * a[i] <= riesgo <= 4 * a[i]):
            continue
        sl = -lado if invertida else lado
        pnl, horas = h29.simular(H, L, C, j, sl, ent, riesgo, salida, max_h)
        libre = j + horas
        ops.append({'fecha': idx[j], 'i': j, 'lado': sl, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': horas,
                    'stop_pb': riesgo / ent * 1e4, 'objetivo_tocado': bool(salida != 'movil' and abs(pnl - 3 * riesgo) < 1e-9)})
    return pd.DataFrame(ops)


def main():
    x, niveles = preparar()
    costo, broker = motor.ACTIVOS[ACTIVO]['costo_pb'], motor.ACTIVOS[ACTIVO]['costo_broker']
    variantes = {}
    for N in (10, 20):
        for s in ('3R', 'movil'):
            for mh in (24, 48):
                df = operaciones(x, niveles[N], s, mh)
                m, v = h29.tramos(df)
                variantes[f'N{N}·{s}·{mh}h'] = {'df': df, 'muestra': h29.stats(m, costo, broker), 'val': h29.stats(v, costo, broker)}
    print('MUESTRA (elegir aquí):')
    for k, z in variantes.items():
        s = z['muestra']
        print(f"  {k:14s} n={s['n']} ac={s.get('aciertos_pct')}% RB={s.get('RB_medio')} Rexn={s.get('R_neto_exness')} t={s.get('t_R_exness')} meses+={s.get('meses_pos_pct')}%")
    cand = {k: z for k, z in variantes.items() if z['muestra']['n'] >= 30}
    eleg = max(cand, key=lambda k: (cand[k]['muestra']['R_neto_exness'], cand[k]['muestra']['meses_pos_pct']))
    N, s, mh = eleg.split('·'); N = int(N[1:]); mh = int(mh[:-1])
    df = variantes[eleg]['df']; m, v = h29.tramos(df)
    inv = operaciones(x, niveles[N], s, mh, invertida=True); im, iv = h29.tramos(inv)
    obj = {k: round(float(t['objetivo_tocado'].mean() * 100), 1) for k, t in (('muestra', m), ('validacion', v))}
    res = {'id': 'H033', 'activo': ACTIVO, 'variantes_probadas': len(variantes), 'elegida': eleg,
           'muestra': h29.stats(m, costo, broker), 'validacion': h29.stats(v, costo, broker), 'objetivo_tocado_pct': obj,
           'azar': {'muestra': h29.azar(x, m.reset_index(drop=True), s, mh, broker),
                    'validacion': h29.azar(x, v.reset_index(drop=True), s, mh, broker)},
           'invertida': {'muestra': h29.stats(im, costo, broker), 'validacion': h29.stats(iv, costo, broker)},
           'otras_muestra': {k: {kk: z['muestra'].get(kk) for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, z in variantes.items()},
           'otras_validacion': {k: {kk: z['val'].get(kk) for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, z in variantes.items()}}
    print('ELEGIDA', eleg, '| objetivo tocado %', obj)
    for k in ('muestra', 'validacion'):
        print(k.upper(), json.dumps({kk: vv for kk, vv in res[k].items() if kk != 'R_por_anio'}, ensure_ascii=False))
        print('   por año', res[k]['R_por_anio'], '| azar', res['azar'][k],
              '| invertida', {kk: res['invertida'][k].get(kk) for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')})
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h033_resultado.json'), 'w'),
              ensure_ascii=False, indent=1, default=str)
    return res


if __name__ == '__main__':
    main()
