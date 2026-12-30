"""H030 (oro) / B035 (BTC) · El plan existente, solo a favor del sesgo, con salida corta a 1,5R (y 2R para comparar).

Pregunta (2026-12-18): ¿"acertar más con un objetivo más corto" da algo que el plan con su TP1 no da?
Sin tocar zonas ni stops: el plan se rehace cada día desde 2023 igual que en `backtest_plan.py` (misma hora,
mismo `construir` y `calificar`, misma entrada con rechazo en 15 m, apertura de la vela siguiente). Cambia solo la salida:
  - TP1 del plan (referencia), 1,5R y 2R desde el precio real de entrada; stop del plan; máximo 48 h; stop primero
    si stop y objetivo caen en la misma vela de 15 m.
Universo fijado de antemano: operaciones a favor del sesgo (`a_favor` del plan) con entrada confirmada.
Desglose por nota A / B (las C se informan aparte). La variante principal es 1,5R a favor (A+B+C a favor); 2R y TP1
se muestran como comparación, no se elige entre ellas mirando la validación.
Controles: azar sin mirar el futuro (misma dirección, stop en pb y salida en una vela de 15 m al azar de OTRO día
del mismo tramo; 200 repeticiones → p95 de la media) e invertida (misma entrada y riesgo, lado contrario).
Uso: python3 investigacion/hipotesis/h030_plan_favor_rb15.py [oro|btc]
"""
import os, sys, json
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import motor
from plan_diario import construir, CONFIG
from calificar import calificar
from h029_continuacion_retroceso_ema20 import stats, peor_racha

MAXB = 48 * 4
HORA = {'oro': 7, 'btc': 0}
RNG = np.random.default_rng(30)
CACHE = os.environ.get('TMPDIR', '/tmp')


def salir(lado, ent, sl, tp, H, L, C, i0):
    fin = min(len(C) - 1, i0 + MAXB)
    for j in range(i0, fin + 1):
        if lado == 1:
            if L[j] <= sl: return sl - ent, j - i0 + 1
            if H[j] >= tp: return tp - ent, j - i0 + 1
        else:
            if H[j] >= sl: return ent - sl, j - i0 + 1
            if L[j] <= tp: return ent - tp, j - i0 + 1
    return lado * (C[fin] - ent), fin - i0 + 1


def entrada_confirmada(op, zona, O, H, L, C, i_ini, i_fin):
    """Copia exacta de la regla de rechazo de backtest_plan.simular. Devuelve (i_entrada, precio) o None."""
    lado, ent, sl, tp = op['lado'], op['entrada'], op['sl'], op['tp1']
    for i in range(i_ini, i_fin):
        rango = H[i] - L[i] or 1e-9
        if lado == 'compra':
            if L[i] <= sl: return None
            if L[i] <= zona['hasta'] and C[i] > ent and (C[i] > O[i] or (min(O[i], C[i]) - L[i]) / rango >= 0.5):
                if i + 1 >= len(C): return None
                px = O[i + 1]
                return None if (px <= sl or px >= tp) else (i + 1, px)
        else:
            if H[i] >= sl: return None
            if H[i] >= zona['desde'] and C[i] < ent and (C[i] < O[i] or (H[i] - max(O[i], C[i])) / rango >= 0.5):
                if i + 1 >= len(C): return None
                px = O[i + 1]
                return None if (px >= sl or px <= tp) else (i + 1, px)
    return None


def entradas_plan(activo):
    """Todas las operaciones del plan reconstruido (i = -1 si no hubo entrada confirmada), cacheado."""
    cache = os.path.join(CACHE, f'h030_entradas_{activo}.pkl')
    motor.usar(activo)
    cfg = CONFIG[activo]
    fuente = cfg['fuente'] if activo == 'btc' else 'PAXGUSDT'
    d1, h1, m15 = (motor.cargar(iv, fuente) for iv in ('1d', '1h', '15m'))
    if os.path.exists(cache):
        return pd.read_pickle(cache), m15
    O, H, L, C = (m15[k].to_numpy() for k in 'ohlc')
    h4 = h1.resample('4h').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last', 'v': 'sum'}).dropna()
    dias = pd.date_range(m15.index[0].normalize() + pd.Timedelta(days=30), m15.index[-1].normalize() - pd.Timedelta(days=2), tz='UTC')
    filas = []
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
        for op in plan['operaciones']:
            zona = next((z for z in plan['zonas'] if z['tipo'] == op['lado'] and z['desde'] <= op['entrada'] <= z['hasta']), None)
            if not zona:
                continue
            e = entrada_confirmada(op, zona, O, H, L, C, i_ini, i_fin) or (-1, np.nan)  # -1: no entró (se guarda para B036)
            filas.append({'dia': dia, 'fecha': m15.index[e[0]] if e[0] >= 0 else dia, 'i': e[0], 'ent': e[1], 'lado': 1 if op['lado'] == 'compra' else -1,
                          'sl': op['sl'], 'tp1': op['tp1'], 'nota': op['calificacion']['nota'], 'a_favor': op['a_favor'],
                          'sesgo': plan['sesgo']})
    df = pd.DataFrame(filas)
    df.to_pickle(cache)
    return df, m15


def resultados(df, m15, salida, invertida=False):
    O, H, L, C = (m15[k].to_numpy() for k in 'ohlc')
    out = []
    for r in df.itertuples():
        riesgo = abs(r.ent - r.sl)
        lado = r.lado
        if salida == 'tp1':
            tp = r.tp1
        else:
            k = float(salida[:-1]); tp = r.ent + lado * k * riesgo
        if invertida:
            lado = -lado; sl = r.ent - lado * riesgo; tp = r.ent + lado * abs(tp - r.ent)
        else:
            sl = r.sl
        pnl, barras = salir(lado, r.ent, sl, tp, H, L, C, r.i)
        out.append({'fecha': r.fecha, 'i': r.i, 'lado': lado, 'ent': r.ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': barras / 4,
                    'stop_pb': riesgo / r.ent * 1e4, 'k': abs(tp - r.ent) / riesgo})
    return pd.DataFrame(out, columns=['fecha', 'i', 'lado', 'ent', 'riesgo', 'pnl', 'horas', 'stop_pb', 'k'])


def azar(m15, ops, broker, reps=200):
    O, H, L, C = (m15[k].to_numpy() for k in 'ohlc')
    idx = m15.index; corte = idx.searchsorted(pd.Timestamp(motor.CORTE, tz='UTC'))
    medias = []
    for _ in range(reps):
        r = []
        for op in ops.itertuples():
            lo_i, hi_i = (corte, len(C) - MAXB - 1) if op.i >= corte else (0, corte - MAXB - 1)
            i = int(RNG.integers(lo_i, hi_i))
            while idx[i].normalize() == idx[op.i].normalize():
                i = int(RNG.integers(lo_i, hi_i))
            ent = O[i]; riesgo = op.stop_pb / 1e4 * ent
            pnl, _ = salir(op.lado, ent, ent - op.lado * riesgo, ent + op.lado * op.k * riesgo, H, L, C, i)
            r.append((pnl - broker / 1e4 * ent) / riesgo)
        medias.append(np.mean(r))
    return {'media_R_exness': round(float(np.mean(medias)), 3), 'p95_R_exness': round(float(np.percentile(medias, 95)), 3)}


def main(activo='oro', id_='H030'):
    costo, broker = motor.ACTIVOS[activo]['costo_pb'], motor.ACTIVOS[activo]['costo_broker']
    df, m15 = entradas_plan(activo)
    df = df[df.i >= 0]
    corte = pd.Timestamp(motor.CORTE, tz='UTC')
    grupos = {'a favor (todas)': df[df.a_favor], 'a favor A': df[df.a_favor & (df.nota == 'A')],
              'a favor B': df[df.a_favor & (df.nota == 'B')], 'a favor C': df[df.a_favor & (df.nota == 'C')],
              'a favor A+B, sesgo no neutral': df[df.a_favor & (df.nota != 'C') & (df.sesgo != 'neutral')],
              'contra el sesgo (ref.)': df[~df.a_favor]}
    res = {'id': id_, 'activo': activo, 'variantes_probadas': 2, 'principal': 'a favor (todas) · 1.5R', 'grupos': {}}
    for g, sub in grupos.items():
        res['grupos'][g] = {}
        for sal in ('1.5R', '2R', 'tp1'):
            ops = resultados(sub, m15, sal)
            m, v = ops[ops.fecha < corte], ops[ops.fecha >= corte]
            res['grupos'][g][sal] = {'muestra': stats(m, costo, broker), 'validacion': stats(v, costo, broker)}
            if g in ('a favor (todas)', 'a favor A', 'a favor B') and sal in ('1.5R', '2R'):
                res['grupos'][g][sal]['azar'] = {'muestra': azar(m15, m, broker), 'validacion': azar(m15, v, broker)}
                inv = resultados(sub, m15, sal, invertida=True)
                res['grupos'][g][sal]['invertida'] = {'muestra': stats(inv[inv.fecha < corte], costo, broker),
                                                      'validacion': stats(inv[inv.fecha >= corte], costo, broker)}
    claves = ('n', 'por_semana', 'aciertos_pct', 'RB_medio', 'equilibrio_pct', 'R_neto_exness', 't_R_exness', 'meses_pos_pct', 'peor_racha')
    for g, z in res['grupos'].items():
        for sal, w in z.items():
            for tr in ('muestra', 'validacion'):
                print(f"{g:32s} {sal:5s} {tr[:3]}", {k: w[tr].get(k) for k in claves},
                      ('azar p95 ' + str(w['azar'][tr]['p95_R_exness'])) if 'azar' in w else '',
                      ('inv ' + str(w['invertida'][tr].get('R_neto_exness'))) if 'invertida' in w else '')
    carpeta = os.path.dirname(os.path.abspath(__file__)) if activo == 'oro' else os.path.join(BASE, 'btc', 'hipotesis')
    json.dump(res, open(os.path.join(carpeta, f'{id_.lower()}_resultado.json'), 'w'), ensure_ascii=False, indent=1, default=str)
    return res


if __name__ == '__main__':
    a = sys.argv[1] if len(sys.argv) > 1 else 'oro'
    main(a, 'H030' if a == 'oro' else 'B035')
