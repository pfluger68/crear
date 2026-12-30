"""Estudio c) 30-12 · H035 (ruptura del extremo de 20 días) y H029 (retroceso a la EMA 20 de 1 h) en otros mercados.

Reglas EXACTAS de las versiones en seguimiento, sin tocar nada:
  - H029: sesgo diario EMA20/EMA50 de ayer, vela de 1 h que toca la EMA 20 de 1 h y cierra a favor tras impulso
    de >= 1 ATR en 12 velas, stop extremo de 4 velas ± 0,1 ATR, objetivo 3R, máx. 24 h, una por día, lun-vie.
  - H035: sesgo EMA20/EMA50 de ayer, primera vela de 1 h que cierra fuera del máx./mín. de 20 días a favor,
    entrada en la apertura siguiente, stop 1,5 ATR de 1 h, 3R, máx. 48 h, cierre el viernes 20 UTC.
Mercados fijados ANTES de mirar: plata (xyz:SILVER) y las otras materias primas de Hyperliquid con velas
(xyz:PLATINUM, xyz:COPPER, xyz:CL). Descarga: investigacion/datos_extra.py.
Historia: Hyperliquid da como mucho 5000 velas de 1 h → solo 2026-06 → hoy (≈ 7 meses), todo dentro del tramo de
validación (después de 2024-07): no hay muestra propia. Se informa solo el período disponible y, como referencia,
el oro (PAXG y XAU de Hyperliquid) en la misma ventana.
Costo: no hay costo medido en Exness para estos mercados → 3 pb supuesto (y 10 pb como sensibilidad); oro 0,5 pb.
Controles: señal invertida y azar (misma geometría en velas al azar de otros días), como en h029.
Uso: python3 investigacion/hipotesis/h035m_otros_mercados.py
"""
import os, sys, json
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import motor
import h029_continuacion_retroceso_ema20 as h29
import h035_ruptura_extremo20_tendencia as h35

MERCADOS = {'PLATA': 'HL_SILVER', 'PLATINO': 'HL_PLATINUM', 'COBRE': 'HL_COPPER', 'PETRÓLEO': 'HL_CL',
            'ORO PAXG (ref.)': 'PAXGUSDT', 'ORO HL (ref.)': 'HL'}


def preparar(fuente):
    h1 = motor.cargar('1h', fuente); d = motor.cargar('1d', fuente)
    e20 = d.c.ewm(span=20, adjust=False).mean(); e50 = d.c.ewm(span=50, adjust=False).mean()
    d['ema'] = np.where((d.c > e20) & (e20 > e50), 1, np.where((d.c < e20) & (e20 < e50), -1, 0))
    d['ema'] = np.where(np.arange(len(d)) < 50, np.nan, d['ema'])     # EMA50 sin calentar: sin sesgo
    ctx = d[['ema']].shift(1); ctx.index = ctx.index.normalize()
    x = h1.copy()
    x['ema20'] = x.c.ewm(span=20, adjust=False).mean()
    pc = x.c.shift(1)
    tr = pd.concat([x.h - x.l, (x.h - pc).abs(), (x.l - pc).abs()], axis=1).max(axis=1)
    x['atr'] = tr.rolling(14).mean()
    x['hmax12'] = x.h.shift(1).rolling(12).max(); x['lmin12'] = x.l.shift(1).rolling(12).min()
    x['lmin4'] = x.l.rolling(4).min(); x['hmax4'] = x.h.rolling(4).max()
    dia = x.index.normalize()
    x['t_ema'] = ctx['ema'].reindex(dia).values
    hi = d.h.shift(1).rolling(20).max(); lo = d.l.shift(1).rolling(20).min()
    hi.index = hi.index.normalize(); lo.index = lo.index.normalize()
    x['hi20'] = hi.reindex(dia).values; x['lo20'] = lo.reindex(dia).values
    return x


def main():
    desde = None
    xs = {k: preparar(f) for k, f in MERCADOS.items()}
    # ventana común: desde la primera vela de 1 h de plata + 1 día (calentamiento de EMA20/ATR de 1 h)
    desde = xs['PLATA'].index[0].normalize() + pd.Timedelta(days=1)
    res, R_sem = {}, {}
    for k, x in xs.items():
        oro = k.startswith('ORO')
        broker = 0.5 if oro else 3.0
        r = {'desde': str(desde.date()), 'hasta': str(x.index[-1]), 'costo_supuesto_pb': broker}
        for regla in ('H029', 'H035'):
            out = {}
            for inv in (False, True):
                if regla == 'H029':
                    df = h29.operaciones(x, 'ema', '3R', 24, 'oro', invertida=inv)
                else:
                    df = h35.operaciones(x, 'ema', 'atr', 48, invertida=inv)
                df = df[df.fecha >= desde].reset_index(drop=True) if len(df) else df
                s = h29.stats(df, 10.0, broker) if len(df) else {'n': 0}
                if inv:
                    out['invertida'] = {kk: s.get(kk) for kk in ('n', 'aciertos_pct', 'R_neto_exness')}
                else:
                    s.pop('R_por_anio', None)
                    out.update(s)
                    if len(df) >= 5:
                        out['azar'] = h29.azar(x[x.index >= desde - pd.Timedelta(days=0)], df.assign(i=df['i'] - x.index.searchsorted(desde)), '3R', 24 if regla == 'H029' else 48, broker, reps=100)
                    f = pd.DatetimeIndex(df['fecha']).tz_convert(None) if len(df) else pd.DatetimeIndex([])
                    Rn = (df['pnl'] - broker / 1e4 * df['ent']) / df['riesgo'] if len(df) else pd.Series(dtype=float)
                    R_sem[(k, regla)] = pd.Series(Rn.values, index=f).groupby(f.to_period('W')).sum() if len(df) else pd.Series(dtype=float)
                    out['R_total'] = round(float(Rn.sum()), 2) if len(df) else 0.0
            r[regla] = out
        res[k] = r
        for regla in ('H029', 'H035'):
            s = r[regla]
            print(f"{k:16s} {regla} n={s.get('n')} ac={s.get('aciertos_pct')}% RB={s.get('RB_medio')} R={s.get('R_neto_exness')} "
                  f"(10pb {s.get('R_neto_10pb')}) t={s.get('t_R_exness')} Rtot={s.get('R_total')} sem+={s.get('semanas_pos_pct')}% "
                  f"mes+={s.get('meses_pos_pct')}% racha={s.get('peor_racha')} azar={s.get('azar')} inv={s['invertida']}")
    # correlación semanal del R con el oro (PAXG)
    corr = {}
    for regla in ('H029', 'H035'):
        base = R_sem[('ORO PAXG (ref.)', regla)]
        for k in ('PLATA', 'PLATINO', 'COBRE', 'PETRÓLEO'):
            a = pd.concat([base, R_sem[(k, regla)]], axis=1).fillna(0)
            if len(a) > 5:
                corr[f'{regla} oro–{k}'] = round(float(a.corr().iloc[0, 1]), 2)
    res['correlacion_semanal_con_oro'] = corr
    print('correlación semanal del R con el oro:', corr)
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h035m_resultado.json'), 'w'),
              ensure_ascii=False, indent=1, default=str)


if __name__ == '__main__':
    main()
