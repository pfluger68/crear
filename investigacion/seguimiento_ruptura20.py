"""Seguimiento en vivo de la ruptura del extremo de 20 días a favor de la tendencia: B042 (BTC) y H035 (oro).

Pedido por el usuario el 26-12. Las dos dieron R positivo en muestra y validación pero menos del 50 % de meses
positivos, así que NO son reglas validadas: se siguen sin dinero real, con las reglas EXACTAS de la variante elegida
con la muestra, sin re-optimizar nada.

B042 · BTC (variante sma200 · 0.5atr · 5R), Binance BTCUSDT 1 h:
  - Niveles del día: máximo y mínimo de las 20 velas diarias previas (hasta ayer).
  - Entrada con orden stop en el primer nivel que toque una vela de 1 h del día (si salta, a la apertura).
    Si la misma vela toca los dos, no hay operación ese día. Una por día.
  - Solo a favor de la SMA 200 diaria de ayer (compra si cierre > SMA200, venta si <).
  - Stop 0,5 ATR(14) diario; objetivo 5R; máximo 48 h a mercado. Pasa la noche: swap.
H035 · oro (variante ema · atr · 48h), PAXG 1 h:
  - Niveles: máximo y mínimo de las 20 velas diarias previas.
  - Señal: primera vela de 1 h (lunes a viernes) que CIERRA fuera del nivel, solo a favor del sesgo diario de ayer
    (cierre vs EMA20 y EMA50, el del plan y H029). Entrada en la apertura de la vela siguiente.
  - Stop 1,5 ATR(14) de 1 h (se descarta si el riesgo es < 0,25 o > 4 ATR); objetivo 3R; máximo 48 h;
    cierre forzado el viernes 20 UTC. Nunca dos abiertas a la vez.

B042_ETH · ETH (pedido del usuario el 30-12): la misma regla exacta de B042 en Binance ETHUSDT 1 h, desde el 30-12.

Uso: python3 investigacion/datos.py btc && python3 investigacion/seguimiento_ruptura20.py btc
     python3 investigacion/btc/datos_extra.py ETHUSDT && python3 investigacion/seguimiento_ruptura20.py eth
     python3 investigacion/datos.py oro && python3 investigacion/seguimiento_ruptura20.py oro
Actualiza la clave "B042" de investigacion/btc/seguimiento.json o "H035" de investigacion/seguimiento.json.
"""
import os, sys, json
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import warnings; warnings.filterwarnings('ignore')
import pandas as pd
import motor


def _caso(o, R_obj, broker, n, max_h):
    cerrada = o['i'] + o['horas'] - 1 < n - 1 or o['horas'] >= max_h
    return {
        'entrada_utc': o['fecha'].strftime('%Y-%m-%d %H:%M'),
        'lado': 'compra' if o['lado'] == 1 else 'venta',
        'entrada': round(float(o['ent']), 2),
        'stop': round(float(o['ent'] - o['lado'] * o['riesgo']), 2),
        'objetivo': round(float(o['ent'] + o['lado'] * R_obj * o['riesgo']), 2),
        'estado': 'cerrada' if cerrada else 'abierta',
        'horas': int(o['horas']),
        'R_bruto': round(float(o['pnl'] / o['riesgo']), 2),
        'R_exness': round(float((o['pnl'] - broker / 1e4 * o['ent']) / o['riesgo']), 2),
    }


def _cargar_sym(sym, iv):
    df = pd.read_csv(os.path.join(motor.DATOS, f'{sym}_{iv}.csv'))
    df['fecha'] = pd.to_datetime(df['t'], unit='s', utc=True)
    return df.set_index('fecha').drop(columns='t')


def btc(sym='BTCUSDT', desde='2026-12-24'):
    """B042 en BTC (regla fijada el 24-12) o, con sym='ETHUSDT', la misma regla exacta en ETH (pedido del 30-12)."""
    motor.usar('btc')
    sys.path.insert(0, os.path.join(BASE, 'btc', 'hipotesis'))
    import b042_ruptura_20d_tortugas as b42
    import b027_tendencia_rmultiplo as b27
    DESDE = pd.Timestamp(desde, tz='UTC')
    if sym == 'BTCUSDT':
        h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
    else:   # datos de investigacion/btc/datos_extra.py; diario completo para la SMA 200
        h1 = _cargar_sym(sym, '1h'); d1 = _cargar_sym(sym, '1d')
    # datos.py guarda solo velas cerradas: se agrega una fila para el día siguiente a la última vela diaria, así
    # contexto() (que usa datos hasta AYER) también da los niveles de hoy. No cambia ningún valor histórico.
    d1 = pd.concat([d1, d1.iloc[[-1]].set_axis([d1.index[-1] + pd.Timedelta(days=1)])])
    ctx = b42.contexto(d1)
    H, L, O, C = (h1[k].to_numpy() for k in 'hloc'); idx = h1.index
    ops = []
    # mismo bucle que b42.operaciones, sin exigir velas futuras (en vivo el último día está incompleto)
    for dia, row in ctx[ctx.index >= DESDE].iterrows():
        a = idx.searchsorted(dia); b = idx.searchsorted(dia + pd.Timedelta(days=1))
        hi, lo = row['hi20'], row['lo20']
        i = tend = ent = None
        for j in range(a, b):
            ta, tb = H[j] >= hi, L[j] <= lo
            if ta and tb:
                break
            if ta:
                i, tend, ent = j, 1, max(O[j], hi); break
            if tb:
                i, tend, ent = j, -1, min(O[j], lo); break
        if i is None:
            continue
        if (tend == 1 and row['c'] < row['sma200']) or (tend == -1 and row['c'] > row['sma200']):
            continue
        riesgo = 0.5 * row['atr']
        pnl, horas = b27.simular(H, L, C, i, tend, ent, riesgo, '5R')
        ops.append({'fecha': idx[i], 'i': i, 'lado': tend, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': horas})
    broker = motor.ACTIVOS['btc']['costo_broker']   # en ETH: el de BTC (2 pb), optimista; medir el real en la demo
    casos = [_caso(o, 5, broker, len(C), b27.MAX_H) for o in ops]
    hoy = ctx.iloc[-1]
    lado_ok = 'solo compras (cierre de ayer sobre la SMA 200)' if hoy['c'] > hoy['sma200'] else 'solo ventas (cierre de ayer bajo la SMA 200)'
    estado = {'dia': str(ctx.index[-1].date()), 'precio': round(float(C[-1]), 2), 'ultima_vela_utc': idx[-1].strftime('%Y-%m-%d %H:%M'),
              'maximo_20d': round(float(hoy['hi20']), 2), 'minimo_20d': round(float(hoy['lo20']), 2),
              'sma200_d': round(float(hoy['sma200']), 2), 'permitido': lado_ok,
              'stop_distancia': round(float(0.5 * hoy['atr']), 2)}
    if sym == 'ETHUSDT':
        return 'B042_ETH', os.path.join(BASE, 'btc', 'seguimiento.json'), casos, estado, {
            'regla': ('B042 en ETH, regla exacta de BTC sin cambios: orden stop en el máximo (mínimo) de las 20 velas diarias previas, '
                      'primer toque en 1 h; solo a favor de la SMA 200 diaria de ayer; stop 0,5 ATR diario; objetivo 5R; máx. 48 h; '
                      'una por día. Binance ETHUSDT 1 h. Costo: el de BTC en Exness (optimista). Sin dinero real.'),
            'desde': DESDE.strftime('%Y-%m-%d UTC'),
            'backtest': 'Estudio del 30-12: muestra +0,19R neto (aciertos 33 %, meses + 41 %); validación +0,41R (38 %, meses + 48 %). Correlación mensual con B042 en BTC 0,31.'}
    return 'B042', os.path.join(BASE, 'btc', 'seguimiento.json'), casos, estado, {
        'regla': ('Orden stop en el máximo (mínimo) de las 20 velas diarias previas, primer toque en 1 h del día; solo a favor '
                  'de la SMA 200 diaria de ayer; stop 0,5 ATR diario; objetivo 5R; máx. 48 h; una por día. Binance 1 h. Sin dinero real.'),
        'desde': DESDE.strftime('%Y-%m-%d UTC'),
        'backtest': 'Muestra +0,29R neto Exness (aciertos 32 %, meses + 39 %); validación +0,35R (37 %, meses + 48 %); bate al azar en los dos tramos.'}


def oro():
    motor.usar('oro')
    sys.path.insert(0, os.path.join(BASE, 'hipotesis'))
    import h035_ruptura_extremo20_tendencia as h35
    DESDE = pd.Timestamp('2026-12-25', tz='UTC')        # regla fijada el 25-12
    x = h35.preparar()
    # niveles de 20 días con las velas diarias cerradas hasta ayer, indexados por el día al que aplican
    # (igual que h35 en la historia; además da los de hoy aunque la vela diaria de hoy aún no exista)
    d = motor.cargar('1d')
    hi = d.h.rolling(20).max(); lo = d.l.rolling(20).min()
    hi.index = hi.index.normalize() + pd.Timedelta(days=1); lo.index = lo.index.normalize() + pd.Timedelta(days=1)
    dia = x.index.normalize()
    x['hi20'] = hi.reindex(dia).values; x['lo20'] = lo.reindex(dia).values
    ops = h35.operaciones(x, 'ema', 'atr', 48)
    ops = ops[ops.fecha >= DESDE] if len(ops) else ops
    broker = motor.ACTIVOS['oro']['costo_broker']
    casos = [_caso(o, 3, broker, len(x), 48) for _, o in ops.iterrows()]
    hoy = x.iloc[-1]
    tv = x['t_ema'].dropna(); t = int(tv.iloc[-1]) if len(tv) else 0
    estado = {'ultima_vela_utc': x.index[-1].strftime('%Y-%m-%d %H:%M'), 'precio_paxg': round(float(hoy['c']), 2),
              'maximo_20d': round(float(hoy['hi20']), 2), 'minimo_20d': round(float(hoy['lo20']), 2),
              'permitido': {1: 'solo compras (cierre 1 h sobre el máximo)', -1: 'solo ventas (cierre 1 h bajo el mínimo)'}.get(t, 'sin tendencia: no se opera'),
              'stop_distancia': round(float(1.5 * hoy['atr']), 2)}
    return 'H035', os.path.join(BASE, 'seguimiento.json'), casos, estado, {
        'regla': ('Vela de 1 h (lun-vie) que cierra fuera del máximo/mínimo de las 20 velas diarias previas, solo a favor del sesgo '
                  'diario de ayer (EMA20/EMA50); entrada en la apertura siguiente; stop 1,5 ATR de 1 h; objetivo 3R; máx. 48 h; '
                  'cierre el viernes 20 UTC. PAXG 1 h (Hyperliquid/Exness difieren unos dólares). Sin dinero real.'),
        'desde': DESDE.strftime('%Y-%m-%d UTC'),
        'backtest': 'Muestra +0,05R neto Exness (aciertos 33 %, meses + 44 %); validación +0,37R (41 %, meses + 60 %).'}


def main(activo):
    clave, ruta, casos, estado, meta = {'btc': btc, 'eth': lambda: btc('ETHUSDT', '2026-12-30'), 'oro': oro}[activo]()
    cerr = [c for c in casos if c['estado'] == 'cerrada']
    d = json.load(open(ruta)) if os.path.exists(ruta) else {}
    d[clave] = dict(meta, casos=casos,
                    resumen={'cerradas': len(cerr), 'aciertos': sum(c['R_bruto'] > 0 for c in cerr),
                             'R_exness_total': round(sum(c['R_exness'] for c in cerr), 2)},
                    hoy=estado)
    json.dump(d, open(ruta, 'w'), ensure_ascii=False, indent=1)
    print(clave, json.dumps(d[clave]['resumen'], ensure_ascii=False))
    print(json.dumps(estado, ensure_ascii=False))
    for c in casos:
        print(c)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'oro')
