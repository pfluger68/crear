"""Falsa ruptura de las zonas del plan diario (idea surgida de backtest_ruptura.py: romper una zona
rinde peor que el azar en el oro, en la muestra y en la validación).

Dos variantes fijadas antes de mirar resultados, sin ajustar después:
- inversa: cuando una vela de 15 m cierra fuera de la zona, entrar EN CONTRA en la apertura siguiente.
- falla: después de cerrar fuera, si en las 8 velas siguientes (2 h) vuelve a cerrar del lado original
  de la zona, entrar en contra en la apertura siguiente.
Stop: el extremo alcanzado desde la ruptura más 0,3 ATR de 1 h, con un mínimo de 1 ATR de 1 h.
Objetivos 1,5 R y 2 R; salida a las 48 h. Una por lado y por día. Azar: 30 velas del mismo tramo.
Ojo: la idea nació viendo la validación de la ruptura, así que esta validación es menos limpia.
Uso: python3 investigacion/backtest_falsa_ruptura.py [oro|btc]
"""
import json, os, sys
import numpy as np
import pandas as pd
import motor
from backtest_plan import salir, resultado, resumir
from backtest_ruptura import datos, planes

BASE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(23)
OBJ = (1.5, 2.0)


def correr(activo):
    motor.usar(activo); costo = motor.ACTIVOS[activo]['costo_pb']
    d1, h4, h1, m15 = datos(activo)
    lista = planes(activo, d1, h4, h1, m15)
    o_, h, l, c = m15.o.values, m15.h.values, m15.l.values, m15.c.values
    kc = m15.index.searchsorted(pd.Timestamp(motor.CORTE, tz='UTC'))
    tramos = ((0, kc - 192), (kc, len(m15) - 192))
    filas = []
    for dia, plan, i_ini, i_fin in lista:
        atr = plan['atr_1h']
        # ruptura hacia arriba de una zona de venta -> se opera venta (en contra), y al revés
        for ruptura in ('arriba', 'abajo'):
            zonas = [z for z in plan['zonas'] if z['tipo'] == ('venta' if ruptura == 'arriba' else 'compra')]
            lado = 'venta' if ruptura == 'arriba' else 'compra'
            hecho = set()
            for i in range(i_ini, i_fin - 1):
                z = next((z for z in zonas if ((c[i] > z['hasta'] and o_[i] <= z['hasta']) if ruptura == 'arriba'
                          else (c[i] < z['desde'] and o_[i] >= z['desde']))), None)
                if z is None:
                    continue
                borde = z['hasta'] if ruptura == 'arriba' else z['desde']
                entradas = {'inversa': i + 1}
                for j in range(i + 1, min(i + 9, i_fin - 1)):
                    if (c[j] < borde) if ruptura == 'arriba' else (c[j] > borde):
                        entradas['falla'] = j + 1; break
                for modo, e in entradas.items():
                    if modo in hecho or e >= len(c):
                        continue
                    hecho.add(modo)
                    px = o_[e]
                    ext = h[i:e].max() if ruptura == 'arriba' else l[i:e].min()
                    sl = max(ext + 0.3 * atr, px + atr) if lado == 'venta' else min(ext - 0.3 * atr, px - atr)
                    riesgo = abs(px - sl)
                    fila = {'fecha': dia, 'modo': modo, 'lado': lado}
                    for k in OBJ:
                        tp = px - k * riesgo if lado == 'venta' else px + k * riesgo
                        fila[f'r{k}'] = resultado(lado, px, salir(lado, sl, tp, h, l, c, e)[0], riesgo, costo)[0]
                        lo, hi = tramos[0] if e < kc else tramos[1]; q = riesgo / px; az = []
                        for j in rng.integers(lo, hi, 30):
                            p2 = o_[j]
                            s2, t2 = (p2 * (1 + q), p2 * (1 - k * q)) if lado == 'venta' else (p2 * (1 - q), p2 * (1 + k * q))
                            az.append(resultado(lado, p2, salir(lado, s2, t2, h, l, c, j)[0], p2 * q, costo)[0])
                        fila[f'az{k}'] = float(np.mean(az))
                    filas.append(fila)
                if len(hecho) == 2:
                    break
    df = pd.DataFrame(filas)
    df['tramo'] = np.where(df.fecha < motor.CORTE, 'muestra', 'validación')
    out = {}
    for modo in ('inversa', 'falla'):
        for k in OBJ:
            for t in ('muestra', 'validación'):
                g = df[(df.modo == modo) & (df.tramo == t)]
                r = resumir(g, f'r{k}'); r['azar'] = round(g[f'az{k}'].mean(), 1)
                d = resumir(pd.DataFrame({'d': g[f'r{k}'] - g[f'az{k}']}), 'd'); r['menos_azar'] = d.get('media_pb'); r['t_vs_azar'] = d.get('t')
                out.setdefault(modo, {}).setdefault(f'{k} R', {})[t] = r
    return out


if __name__ == '__main__':
    for a in sys.argv[1:] or ['oro', 'btc']:
        res = correr(a)
        json.dump(res, open(os.path.join(BASE if a == 'oro' else os.path.join(BASE, 'btc'), 'backtest_falsa_ruptura.json'), 'w'), ensure_ascii=False, indent=1)
        print('==', a)
        for modo, ks in res.items():
            for k, t in ks.items():
                m, v = t['muestra'], t['validación']
                print(f"{modo:8s} {k} | muestra n{m['n']:4d} {m['media_pb']:6} t{m['t']:6} vs azar {m['menos_azar']} (t {m['t_vs_azar']}) | valid n{v['n']:4d} {v['media_pb']:6} t{v['t']:6} vs azar {v['menos_azar']} (t {v['t_vs_azar']})")
