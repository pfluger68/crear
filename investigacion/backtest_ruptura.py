"""Ruptura de las zonas del plan diario (la lógica inversa al rechazo).

Con el plan de cada día (rehecho igual que en backtest_plan.py), durante las 24 h siguientes:
- Si una vela de 15 m CIERRA por encima de una zona de venta (la atravesó hacia arriba) → compra.
- Si CIERRA por debajo de una zona de compra (la atravesó hacia abajo) → venta.
- Entrada en la apertura siguiente; una sola operación por lado y por día (la primera ruptura).
- Stop: el otro borde de la zona más 0,3 ATR de 1 h, con un mínimo de 1 ATR de 1 h.
- Objetivos probados: 1,5 R · 2 R · 3 R; salida a las 48 h si no tocó nada.
- Azar: la misma operación en 30 velas al azar del mismo tramo (no del mismo día: eso miraría el futuro).
También variantes de filtro: solo a favor del sesgo, y solo en las horas de más movimiento.

Las variantes se eligen mirando la muestra (2023 → junio 2024); la validación se mira al final.
Uso: python3 investigacion/backtest_ruptura.py [oro|btc]
"""
import json, os, sys, pickle
import numpy as np
import pandas as pd
import motor
from plan_diario import construir, CONFIG
from calificar import calificar
from backtest_plan import salir, resultado, resumir, HORA

BASE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(11)
OBJETIVOS = (1.5, 2.0, 3.0)
HORAS_VOL = {'oro': range(12, 16), 'btc': range(13, 17)}


def datos(activo):
    fuente = 'BTCUSDT' if activo == 'btc' else 'PAXGUSDT'
    d1, h1, m15 = (motor.cargar(iv, fuente) for iv in ('1d', '1h', '15m'))
    h4 = h1.resample('4h').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last', 'v': 'sum'}).dropna()
    return d1, h4, h1, m15


def planes(activo, d1, h4, h1, m15):
    """Plan de cada día (con caché, porque rehacerlos tarda)."""
    cache = os.path.join(BASE, 'datos', f'planes_{activo}.pkl')
    if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(os.path.join(BASE, 'plan_diario.py')):
        return pickle.load(open(cache, 'rb'))
    cfg = CONFIG[activo]
    out = []
    dias = pd.date_range(m15.index[0].normalize() + pd.Timedelta(days=30), m15.index[-1].normalize() - pd.Timedelta(days=2), tz='UTC')
    for dia in dias:
        if activo == 'oro' and dia.weekday() >= 5:
            continue
        ahora = dia + pd.Timedelta(hours=HORA[activo])
        i_ini = m15.index.searchsorted(ahora); i_fin = m15.index.searchsorted(ahora + pd.Timedelta(hours=24))
        if i_fin - i_ini < 80:
            continue
        try:
            plan = construir(d1[d1.index < dia], h4[h4.index <= ahora - pd.Timedelta(hours=4)],
                             h1[h1.index <= ahora - pd.Timedelta(hours=1)], m15.iloc[:i_ini], cfg, ahora)
        except (IndexError, ValueError):
            continue
        calificar(plan, activo)
        out.append((dia, plan, i_ini, i_fin))
    pickle.dump(out, open(cache, 'wb'))
    return out


def rupturas(activo, lista, m15, costo):
    o_, h, l, c = m15.o.values, m15.h.values, m15.l.values, m15.c.values
    horas = m15.index.hour.values
    kc = m15.index.searchsorted(pd.Timestamp(motor.CORTE, tz='UTC'))
    tramos = ((0, kc - 192), (kc, len(m15) - 192))  # azar: velas de cualquier día del mismo tramo
    filas = []
    for dia, plan, i_ini, i_fin in lista:
        atr = plan['atr_1h']
        for lado in ('compra', 'venta'):
            # compra: atravesar hacia arriba una zona de venta; venta: atravesar hacia abajo una zona de compra
            zonas = [z for z in plan['zonas'] if z['tipo'] == ('venta' if lado == 'compra' else 'compra')]
            if not zonas:
                continue
            for i in range(i_ini, i_fin - 1):
                z = next((z for z in zonas if ((c[i] > z['hasta'] and o_[i] <= z['hasta']) if lado == 'compra'
                          else (c[i] < z['desde'] and o_[i] >= z['desde']))), None)
                if z is None:
                    continue
                px = o_[i + 1]
                if lado == 'compra':
                    sl = min(z['desde'] - 0.3 * atr, px - atr)
                else:
                    sl = max(z['hasta'] + 0.3 * atr, px + atr)
                riesgo = abs(px - sl)
                fila = {'fecha': dia, 'lado': lado, 'a_favor': plan['sesgo'] in (('alcista', 'neutral') if lado == 'compra' else ('bajista', 'neutral')),
                        'sesgo_puro': plan['sesgo'] == ('alcista' if lado == 'compra' else 'bajista'),
                        'hora_vol': int(horas[i]) in HORAS_VOL[activo], 'peso': z['peso'], 'riesgo_atr': riesgo / atr}
                for k in OBJETIVOS:
                    tp = px + k * riesgo if lado == 'compra' else px - k * riesgo
                    sal, _ = salir(lado, sl, tp, h, l, c, i + 1)
                    fila[f'r{k}'] = resultado(lado, px, sal, riesgo, costo)[0]
                    az = []
                    lo, hi = tramos[0] if i < tramos[1][0] else tramos[1]
                    for j in rng.integers(lo, hi, 30):
                        p2 = o_[j]; q = riesgo / px
                        s2, t2 = (p2 * (1 - q), p2 * (1 + k * q)) if lado == 'compra' else (p2 * (1 + q), p2 * (1 - k * q))
                        az.append(resultado(lado, p2, salir(lado, s2, t2, h, l, c, j)[0], p2 * q, costo)[0])
                    fila[f'az{k}'] = float(np.mean(az))
                filas.append(fila)
                break  # una por lado y por día
    return pd.DataFrame(filas)


def informe(df):
    df['tramo'] = np.where(df.fecha < motor.CORTE, 'muestra', 'validación')
    filtros = {'todas': df, 'a favor del sesgo': df[df.a_favor], 'con el sesgo marcado': df[df.sesgo_puro],
               'horas de movimiento': df[df.hora_vol], 'zona fuerte (peso ≥ 3)': df[df.peso >= 3],
               'compras': df[df.lado == 'compra'], 'ventas': df[df.lado == 'venta']}
    out = {}
    for f, g in filtros.items():
        for k in OBJETIVOS:
            for t in ('muestra', 'validación'):
                gt = g[g.tramo == t]
                r = resumir(gt, f'r{k}')
                r['azar'] = round(gt[f'az{k}'].mean(), 1) if len(gt) else None
                r['bruto'] = round(r.get('media_pb', 0) + COSTO, 1) if 'media_pb' in r else None
                out.setdefault(f, {}).setdefault(f'{k} R', {})[t] = r
    return out


if __name__ == '__main__':
    activos = sys.argv[1:] or ['oro', 'btc']
    for a in activos:
        motor.usar(a)
        COSTO = motor.ACTIVOS[a]['costo_pb']
        d1, h4, h1, m15 = datos(a)
        lista = planes(a, d1, h4, h1, m15)
        df = rupturas(a, lista, m15, COSTO)
        res = informe(df)
        carpeta = BASE if a == 'oro' else os.path.join(BASE, 'btc')
        json.dump(res, open(os.path.join(carpeta, 'backtest_ruptura.json'), 'w'), ensure_ascii=False, indent=1)
        print('==', a, len(df), 'operaciones')
        for f, ks in res.items():
            for k, t in ks.items():
                m, v = t['muestra'], t['validación']
                lin = f"{f:24s} {k:5s} | muestra n{m.get('n',0):4d} {m.get('media_pb','-'):>6} t{m.get('t','-'):>6} azar{m['azar']}"
                if not os.environ.get('SOLO_MUESTRA'):
                    lin += f" | valid n{v.get('n',0):4d} {v.get('media_pb','-'):>6} t{v.get('t','-'):>6} azar{v['azar']}"
                print(lin)
