"""Seguimiento en vivo de H029 (oro): continuación en retroceso a la EMA 20 de 1 h en días de tendencia.

Reglas EXACTAS de la variante elegida con la muestra el 18-12 (ema · 3R · 24 h), sin re-optimizar nada:
  - Tendencia del día (datos hasta el cierre de AYER): cierre > EMA20 > EMA50 diarias → solo compras;
    cierre < EMA20 < EMA50 → solo ventas; si no, no se opera.
  - Señal en una vela de 1 h ya cerrada: compra si el mínimo toca la EMA 20 de 1 h, cierra por encima y la vela es
    alcista, y en las 12 velas previas el máximo superó la EMA 20 + 1 ATR(14) de 1 h. Espejo para ventas.
  - Entrada a la apertura de la vela siguiente. Stop: extremo de las últimas 4 velas ∓ 0,1 ATR. Se descarta si el
    riesgo es < 0,25 o > 3 ATR de 1 h. Objetivo 3R. Máximo 24 h, luego a mercado. Una por día, de lunes a viernes.
Fuente: PAXG/USDT 1 h (la misma del backtest). Seguimiento desde el 2026-12-18 15 UTC (después de fijar la regla).

Uso: python3 investigacion/datos.py oro && python3 investigacion/seguimiento_h029.py
Actualiza la clave "H029" de investigacion/seguimiento.json e imprime el estado de hoy.
"""
import os, sys, json
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE); sys.path.insert(0, os.path.join(BASE, 'hipotesis'))
import pandas as pd
import motor
import h029_continuacion_retroceso_ema20 as h

DESDE = pd.Timestamp('2026-12-18 15:00', tz='UTC')
FILTRO, SALIDA, MAX_H = 'ema', '3R', 24
SEG = os.path.join(BASE, 'seguimiento.json')


def main():
    x = h.preparar('oro')
    broker = motor.ACTIVOS['oro']['costo_broker']
    ops = h.operaciones(x, FILTRO, SALIDA, MAX_H, 'oro')
    ops = ops[ops.fecha >= DESDE] if len(ops) else ops
    ultima = x.index[-1]
    casos = []
    for _, o in ops.iterrows():
        cerrada = o['i'] + o['horas'] - 1 < len(x) - 1 or o['horas'] >= MAX_H
        R = o['pnl'] / o['riesgo']
        casos.append({
            'entrada_utc': o['fecha'].strftime('%Y-%m-%d %H:%M'),
            'lado': 'compra' if o['lado'] == 1 else 'venta',
            'entrada': round(float(o['ent']), 2),
            'stop': round(float(o['ent'] - o['lado'] * o['riesgo']), 2),
            'objetivo': round(float(o['ent'] + o['lado'] * 3 * o['riesgo']), 2),
            'estado': 'cerrada' if cerrada else 'abierta',
            'horas': int(o['horas']),
            'R_bruto': round(float(R), 2),
            'R_exness': round(float((o['pnl'] - broker / 1e4 * o['ent']) / o['riesgo']), 2),
        })
    cerr = [c for c in casos if c['estado'] == 'cerrada']
    hoy = x.iloc[-1]
    tv = x['t_ema'].dropna()
    t = int(tv.iloc[-1]) if len(tv) else 0   # si hoy aún no tiene vela diaria, la tendencia del último día con datos
    estado = {
        'ultima_vela_utc': ultima.strftime('%Y-%m-%d %H:%M'),
        'tendencia_hoy': {1: 'alcista (solo compras)', -1: 'bajista (solo ventas)'}.get(t, 'sin tendencia (no se opera)'),
        'ema20_1h': round(float(hoy['ema20']), 2),
        'atr_1h': round(float(hoy['atr']), 2),
        'impulso_previo': bool((t == 1 and hoy['hmax12'] >= hoy['ema20'] + hoy['atr']) or
                               (t == -1 and hoy['lmin12'] <= hoy['ema20'] - hoy['atr'])),
    }
    d = json.load(open(SEG))
    d['H029'] = {
        'regla': ('Tendencia de ayer (cierre vs EMA20 y EMA50 diarias). A favor: vela de 1 h que toca la EMA 20 de 1 h y '
                  'cierra del lado de la tendencia, vela a favor, tras un impulso de ≥ 1 ATR de 1 h en las 12 velas previas. '
                  'Entrada en la apertura de la vela siguiente; stop en el extremo de 4 velas ± 0,1 ATR; objetivo 3R; '
                  'máximo 24 h; una por día, lunes a viernes. PAXG 1 h. Sin dinero real.'),
        'desde': DESDE.strftime('%Y-%m-%d %H:%M UTC'),
        'backtest': 'Muestra −0,027R neto Exness (meses + 43 %); validación +0,196R (t 2,2; meses + 53 %); supera al azar en los dos tramos.',
        'casos': casos,
        'resumen': {'cerradas': len(cerr), 'aciertos': sum(c['R_bruto'] > 0 for c in cerr),
                    'R_exness_total': round(sum(c['R_exness'] for c in cerr), 2)},
        'hoy': estado,
    }
    json.dump(d, open(SEG, 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(d['H029']['resumen'], ensure_ascii=False))
    print(json.dumps(estado, ensure_ascii=False))
    for c in casos:
        print(c)


if __name__ == '__main__':
    main()
