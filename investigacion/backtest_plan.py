"""Prueba hacia atrás del plan diario: ¿las zonas del plan tienen ventaja? ¿las notas A rinden más que las C?

Para cada día desde 2023 (desde cuando hay velas de 15 m) rehace el plan con los datos que existían
a la hora en que se publica (oro 07:00 UTC, BTC 00:00 UTC) y simula sus operaciones las 24 h siguientes:

- Entrada con confirmación (la regla del plan): una vela de 15 m toca la zona y cierra rechazándola
  (cierra del lado bueno de la entrada y es vela a favor o tiene mecha de al menos la mitad del rango).
  Se entra en la apertura de la vela siguiente. Si antes de eso el precio toca el stop, no hay operación.
- Entrada directa (comparación): orden límite en el precio de entrada, sin esperar confirmación.
- Salida: stop o primer objetivo (si los dos caen en la misma vela, cuenta el stop); si a las 48 h
  sigue abierta, se cierra al precio de ese momento.
- Costos: oro 3 pb, BTC 10 pb por operación.
- Formas de salir (sección "salidas"): todo en TP1, todo en TP2, stop a la entrada al tocar TP1 y
  apuntar a TP2, o mitad en TP1 y el resto a TP2 con stop en la entrada.
- Azar (lo que hay que superar): la misma operación (lado, y stop y objetivo en proporción al precio)
  abierta en 30 velas al azar del mismo tramo. No se sortea dentro del mismo día: eso miraría el futuro
  (el precio ya venía hacia la zona) y hacía ver al plan mejor de lo que es (error corregido el 2026-11-30). Si el plan no le gana a esto, las zonas no aportan.

Muestra: 2023-01 → 2024-06 · Validación: 2024-07 → hoy.
Uso: python3 investigacion/backtest_plan.py [oro|btc]
"""
import json, os, sys
import numpy as np
import pandas as pd
import motor
from plan_diario import construir, CONFIG
from calificar import calificar

BASE = os.path.dirname(os.path.abspath(__file__))
HORA = {'oro': 7, 'btc': 0}
MAX_BARRAS = 48 * 4  # 48 h de velas de 15 m
rng = np.random.default_rng(7)


def salir(lado, sl, tp, h, l, c, i0):
    """Recorre desde la vela i0 (ya dentro). Devuelve (precio de salida, motivo)."""
    fin = min(len(c) - 1, i0 + MAX_BARRAS)
    for j in range(i0, fin + 1):
        if lado == 'compra':
            if l[j] <= sl: return sl, 'stop'
            if h[j] >= tp: return tp, 'objetivo'
        else:
            if h[j] >= sl: return sl, 'stop'
            if l[j] <= tp: return tp, 'objetivo'
    return c[fin], 'tiempo'


SALIDAS = ('tp1', 'tp2', 'be_tp2', 'mitad')


def salir_variante(modo, lado, px, sl, tp1, tp2, h, l, c, i0):
    """Precio de salida medio para cada forma de salir (stop primero si hay duda en la misma vela).
    tp1: todo en TP1 · tp2: todo en TP2 · be_tp2: al tocar TP1 el stop pasa a la entrada y se apunta a TP2 ·
    mitad: la mitad sale en TP1, el resto con stop en la entrada apunta a TP2."""
    if modo == 'tp1':
        return salir(lado, sl, tp1, h, l, c, i0)[0]
    if modo == 'tp2':
        return salir(lado, sl, tp2, h, l, c, i0)[0]
    fin = min(len(c) - 1, i0 + MAX_BARRAS)
    compra = lado == 'compra'
    for j in range(i0, fin + 1):
        if (l[j] <= sl) if compra else (h[j] >= sl):
            return sl
        if (h[j] >= tp1) if compra else (l[j] <= tp1):
            if (h[j] >= tp2) if compra else (l[j] <= tp2):
                return tp2 if modo == 'be_tp2' else (tp1 + tp2) / 2
            sal2, _ = salir(lado, px, tp2, h, l, c, j + 1) if j + 1 <= fin else (c[fin], '')
            return sal2 if modo == 'be_tp2' else (tp1 + sal2) / 2
    return c[fin]


def resultado(lado, entrada, salida, riesgo, costo_pb):
    pb = ((salida / entrada - 1) if lado == 'compra' else (entrada / salida - 1)) * 1e4 - costo_pb
    r = (pb / 1e4 * entrada) / riesgo
    return pb, r


def simular(op, zona, m15, i_ini, i_fin, costo_pb):
    o_, h, l, c = m15.o.values, m15.h.values, m15.l.values, m15.c.values
    lado, ent, sl, tp = op['lado'], op['entrada'], op['sl'], op['tp1']
    riesgo = abs(ent - sl)
    res = {}
    # entrada directa (límite)
    for i in range(i_ini, i_fin):
        toca = l[i] <= ent if lado == 'compra' else h[i] >= ent
        if toca:
            px = min(o_[i], ent) if lado == 'compra' else max(o_[i], ent)  # si abre pasada la entrada, entra en la apertura
            # en la vela de entrada solo se puede asegurar el stop (no sabemos el orden): stop si lo toca
            if (lado == 'compra' and l[i] <= sl) or (lado == 'venta' and h[i] >= sl):
                sal, mot = sl, 'stop'
            else:
                sal, mot = salir(lado, sl, tp, h, l, c, i + 1)
            res['directa'] = (*resultado(lado, px, sal, abs(px - sl), costo_pb), mot)
            break
    # entrada con confirmación
    for i in range(i_ini, i_fin):
        if lado == 'compra':
            if l[i] <= sl: break
            if l[i] <= zona['hasta']:
                rango = h[i] - l[i] or 1e-9
                if c[i] > ent and (c[i] > o_[i] or (min(o_[i], c[i]) - l[i]) / rango >= 0.5):
                    if i + 1 >= len(c): break
                    px = o_[i + 1]
                    if px <= sl or px >= tp: break
                    sal, mot = salir(lado, sl, tp, h, l, c, i + 1)
                    res['confirmada'] = (*resultado(lado, px, sal, abs(px - sl), costo_pb), mot)
                    for modo in SALIDAS:
                        sv = salir_variante(modo, lado, px, sl, tp, op['tp2'], h, l, c, i + 1)
                        res['sal_' + modo] = resultado(lado, px, sv, abs(px - sl), costo_pb)[0]
                    break
        else:
            if h[i] >= sl: break
            if h[i] >= zona['desde']:
                rango = h[i] - l[i] or 1e-9
                if c[i] < ent and (c[i] < o_[i] or (h[i] - max(o_[i], c[i])) / rango >= 0.5):
                    if i + 1 >= len(c): break
                    px = o_[i + 1]
                    if px >= sl or px <= tp: break
                    sal, mot = salir(lado, sl, tp, h, l, c, i + 1)
                    res['confirmada'] = (*resultado(lado, px, sal, abs(px - sl), costo_pb), mot)
                    for modo in SALIDAS:
                        sv = salir_variante(modo, lado, px, sl, tp, op['tp2'], h, l, c, i + 1)
                        res['sal_' + modo] = resultado(lado, px, sv, abs(px - sl), costo_pb)[0]
                    break
    # azar: misma geometría, momento al azar del mismo día
    azar = []
    d_sl, d_tp = abs(ent - sl), abs(tp - ent)
    # velas al azar del mismo tramo (cualquier día), con stop y objetivo en proporción al precio:
    # sortear dentro del mismo día usaría información del futuro (el precio ya iba hacia la zona)
    lo, hi = TRAMO_IDX[0] if m15.index[i_ini] < pd.Timestamp(motor.CORTE, tz='UTC') else TRAMO_IDX[1]
    for i in rng.integers(lo, hi, 30):
        px = o_[i]; k_sl, k_tp = d_sl / ent, d_tp / ent
        s_, t_ = (px * (1 - k_sl), px * (1 + k_tp)) if lado == 'compra' else (px * (1 + k_sl), px * (1 - k_tp))
        sal, _ = salir(lado, s_, t_, h, l, c, i)
        azar.append(resultado(lado, px, sal, px * k_sl, costo_pb)[0])
    res['azar'] = float(np.mean(azar))
    return res


def correr(activo):
    motor.usar(activo)
    cfg = CONFIG[activo]
    fuente = cfg['fuente'] if activo == 'btc' else 'PAXGUSDT'  # el oro de Hyperliquid tiene poca historia
    costo = motor.ACTIVOS[activo]['costo_pb']
    d1, h1, m15 = (motor.cargar(iv, fuente) for iv in ('1d', '1h', '15m'))
    global TRAMO_IDX
    k = m15.index.searchsorted(pd.Timestamp(motor.CORTE, tz='UTC'))
    TRAMO_IDX = ((0, k - MAX_BARRAS), (k, len(m15) - MAX_BARRAS))
    h4 = h1.resample('4h').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last', 'v': 'sum'}).dropna()
    dias = pd.date_range(m15.index[0].normalize() + pd.Timedelta(days=30), m15.index[-1].normalize() - pd.Timedelta(days=2), tz='UTC')
    filas = []
    for dia in dias:
        if activo == 'oro' and dia.weekday() >= 5:
            continue  # el plan del oro se publica de lunes a viernes
        ahora = dia + pd.Timedelta(hours=HORA[activo])
        i_ini = m15.index.searchsorted(ahora)
        i_fin = m15.index.searchsorted(ahora + pd.Timedelta(hours=24))
        if i_fin - i_ini < 80:
            continue
        try:
            plan = construir(d1[d1.index < dia], h4[h4.index <= ahora - pd.Timedelta(hours=4)],
                             h1[h1.index <= ahora - pd.Timedelta(hours=1)], m15.iloc[:i_ini], cfg, ahora)
        except (IndexError, ValueError):
            continue
        calificar(plan, activo)
        for k, op in enumerate(plan['operaciones']):
            tipo = op['lado']
            zona = next((z for z in plan['zonas'] if z['tipo'] == tipo and z['desde'] <= op['entrada'] <= z['hasta']), None)
            if not zona:
                continue
            r = simular(op, zona, m15, i_ini, i_fin, costo)
            fila = {'fecha': dia, 'lado': tipo, 'nota': op['calificacion']['nota'], 'puntos': op['calificacion']['puntos'],
                    'mejor': k == plan['mejor'], 'a_favor': op['a_favor'], 'sesgo': plan['sesgo'], 'azar_pb': r['azar']}
            for modo in SALIDAS:
                if 'sal_' + modo in r:
                    fila['sal_' + modo] = r['sal_' + modo]
            for modo in ('directa', 'confirmada'):
                if modo in r:
                    fila[modo + '_pb'], fila[modo + '_r'], fila[modo + '_salida'] = r[modo]
            filas.append(fila)
    return pd.DataFrame(filas)


def resumir(df, col):
    x = df[col].dropna()
    n = len(x)
    if n < 2:
        return {'n': n}
    t = x.mean() / (x.std(ddof=1) / np.sqrt(n))
    return {'n': n, 'media_pb': round(x.mean(), 1), 'aciertos_%': round((x > 0).mean() * 100, 1), 't': round(t, 2),
            'p': round(motor._p_valor(t), 4)}


def informe(df, activo):
    df['tramo'] = np.where(df.fecha < motor.CORTE, 'muestra', 'validación')
    out = {'activo': activo, 'dias': int(df.fecha.nunique()), 'operaciones_planeadas': len(df)}
    grupos = {'todas': df, 'A': df[df.nota == 'A'], 'B': df[df.nota == 'B'], 'C': df[df.nota == 'C'],
              'mejor del día (★)': df[df.mejor], 'a favor del sesgo': df[df.a_favor], 'contra el sesgo': df[~df.a_favor],
              'compras': df[df.lado == 'compra'], 'ventas': df[df.lado == 'venta']}
    for nombre, g in grupos.items():
        out[nombre] = {}
        for tramo in ('muestra', 'validación'):
            gt = g[g.tramo == tramo]
            out[nombre][tramo] = {
                'confirmada': resumir(gt, 'confirmada_pb'),
                'confirmada_R': round(gt['confirmada_r'].mean(), 3) if 'confirmada_r' in gt and gt['confirmada_r'].notna().any() else None,
                'directa': resumir(gt, 'directa_pb'),
                'azar_misma_geometria': round(gt.azar_pb.mean(), 1) if len(gt) else None,
                'entra_%_confirmada': round(gt['confirmada_pb'].notna().mean() * 100, 1) if len(gt) else None,
            }
    # ¿le gana al azar? diferencia apareada operación por operación
    for tramo in ('muestra', 'validación'):
        gt = df[(df.tramo == tramo) & df.confirmada_pb.notna()]
        d = gt.confirmada_pb - gt.azar_pb
        out.setdefault('plan_menos_azar', {})[tramo] = resumir(pd.DataFrame({'d': d}), 'd')
    # formas de salir (entrada confirmada), en todas, sin las C y solo A
    filtros = {'todas': df, 'sin C': df[df.nota != 'C'], 'solo A': df[df.nota == 'A'],
               'sin C, a favor del sesgo': df[(df.nota != 'C') & df.a_favor]}
    out['salidas'] = {f: {m: {t: resumir(g[g.tramo == t], 'sal_' + m) for t in ('muestra', 'validación')}
                          for m in SALIDAS} for f, g in filtros.items()}
    return out


if __name__ == '__main__':
    activos = sys.argv[1:] or ['oro', 'btc']
    for a in activos:
        df = correr(a)
        carpeta = BASE if a == 'oro' else os.path.join(BASE, 'btc')
        df.to_csv(os.path.join(BASE, 'datos', f'backtest_plan_{a}.csv'), index=False)
        res = informe(df, a)
        json.dump(res, open(os.path.join(carpeta, 'backtest_plan.json'), 'w'), ensure_ascii=False, indent=1, default=str)
        print(json.dumps(res, ensure_ascii=False, indent=1, default=str))
