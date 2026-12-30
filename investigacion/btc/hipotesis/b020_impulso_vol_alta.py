"""BTC · B020: persistencia intradía en régimen de volatilidad alta.
Pregunta: con la volatilidad de 24 h en su decil más alto (como en la caída del 03/04-12-2026),
¿el movimiento de las últimas 6 h sigue (impulso) o se da vuelta (reversión) en las horas siguientes?
Con vol alta el movimiento esperado es grande frente al costo, que es lo que falta en BTC intradía.

Diseño fijado antes de mirar resultados (velas de 1 h de Binance):
- vol24 = desvío de los retornos log de 1 h de las 24 h previas (incluida la vela actual).
- Régimen alto: vol24 > percentil 90 de vol24 en las 90 días previas (2160 h, desplazado: sin futuro).
- Señal al cierre de la vela t: signo del retorno de 6 h (c_t / c_{t-6}), solo en régimen alto.
- Entrada en la apertura de t+1; salida al cierre de t+H. Operaciones no solapadas.
- Variantes (contadas, 4): seguir 6 h, seguir 12 h, desvanecer 6 h, desvanecer 12 h.
  La variante se elige SOLO con la muestra (2019 -> 06-2024); la validación se mira una vez.
- Azar sin mirar el futuro: misma dirección y misma hora UTC de entrada, en un día al azar de OTRA
  fecha (distinta, a más de 2 días) del mismo tramo, sin condición de régimen. 300 repeticiones.
Costos: 10 pb (motor) y costo_broker de Exness (≈2 pb). 12 h puede pasar la noche (swap).
Uso: python3 b020_impulso_vol_alta.py [--validacion]
"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import motor
from motor import usar, cargar, registrar
A = usar('btc'); COD = 'btc/hipotesis/b020_impulso_vol_alta.py'
C10, CEX = A['costo_pb'], A['costo_broker']
VALID = '--validacion' in sys.argv
h = cargar('1h')
O, C = h.o.values, h.c.values
n = len(h)
lr = np.log(h.c).diff()
vol24 = lr.rolling(24).std()
umbral = vol24.shift(1).rolling(2160, min_periods=1500).quantile(0.90)
alto = (vol24 > umbral).values
ret6 = np.log(h.c / h.c.shift(6)).values
corte = pd.Timestamp(motor.CORTE, tz='UTC')
en_muestra = (h.index < corte)
hora = h.index.hour.values
VARS = {'seguir6': (1, 6), 'seguir12': (1, 12), 'desv6': (-1, 6), 'desv12': (-1, 12)}


def operaciones(lado_var, H):
    idx = np.flatnonzero(alto & ~np.isnan(ret6) & (ret6 != 0))
    idx = idx[idx + H + 1 < n]
    sel, sig = [], -1
    for i in idx:
        if i >= sig:
            sel.append(i); sig = i + H
    sel = np.array(sel)
    lado = lado_var * np.sign(ret6[sel])
    bruto = lado * np.log(C[sel + H] / O[sel + 1])
    return sel, lado, bruto


def st(r, costo):
    r = r - costo / 1e4
    if len(r) < 2:
        return {'n': len(r)}
    m, s = r.mean(), r.std(ddof=1)
    t = m / (s / math.sqrt(len(r)))
    return {'n': int(len(r)), 'media_pb': round(m * 1e4, 1), 't': round(t, 2), 'p': round(math.erfc(abs(t) / math.sqrt(2)), 4),
            'aciertos_pct': round(float((r > 0).mean()) * 100, 1)}


rng = np.random.default_rng(20)
dias = h.index.normalize().values


def azar(sel, lado, H, tramo):
    """Misma hora UTC y dirección, en otra fecha al azar del mismo tramo (sin mirar el futuro)."""
    cand_por_hora = {}
    base = np.flatnonzero((en_muestra if tramo == 'm' else ~en_muestra))
    base = base[base + H + 1 < n]
    for hh in range(24):
        cand_por_hora[hh] = base[hora[base] == hh]
    medias = []
    for _ in range(300):
        rs = []
        for i, l in zip(sel, lado):
            c = cand_por_hora[hora[i]]
            j = c[rng.integers(len(c))]
            while abs((dias[j] - dias[i]) / np.timedelta64(1, 'D')) <= 2:
                j = c[rng.integers(len(c))]
            rs.append(l * math.log(C[j + H] / O[j + 1]))
        medias.append(np.mean(rs) * 1e4)
    return round(float(np.mean(medias)), 1), round(float(np.percentile(medias, 95)), 1)


res = {}
for nombre, (lv, H) in VARS.items():
    sel, lado, bruto = operaciones(lv, H)
    m = en_muestra[sel]
    tramos = [('muestra', m, 'm')] + ([('validacion', ~m, 'v')] if VALID else [])
    res[nombre] = {}
    for tn, mask, tc in tramos:
        b = bruto[mask]
        res[nombre][tn] = {'n': int(mask.sum()), 'bruta_pb': round(float(b.mean()) * 1e4, 1),
                           'neta10': st(b, C10), 'neta_exness': st(b, CEX),
                           'largos_bruta_pb': round(float(b[lado[mask] > 0].mean()) * 1e4, 1),
                           'cortos_bruta_pb': round(float(b[lado[mask] < 0].mean()) * 1e4, 1)}
        if nombre in ('seguir6', 'desv6') or VALID:
            res[nombre][tn]['azar_media_p95'] = azar(sel[mask], lado[mask], H, tc)
    print(nombre, json.dumps(res[nombre], ensure_ascii=False))

if VALID and '--registrar' in sys.argv:
    elegida = sys.argv[sys.argv.index('--registrar') + 1]
    r = res[elegida]
    resultado = {'variante_elegida': elegida, 'variantes_probadas': 4,
                 'muestra': {**r['muestra']['neta10'], 'media_bruta_pb': r['muestra']['bruta_pb']},
                 'validacion': {**r['validacion']['neta10'], 'media_bruta_pb': r['validacion']['bruta_pb']},
                 'exness': {'muestra': r['muestra']['neta_exness'], 'validacion': r['validacion']['neta_exness']},
                 'azar_media_p95': {'muestra': r['muestra']['azar_media_p95'], 'validacion': r['validacion']['azar_media_p95']},
                 'todas': res}
    est = registrar('B020', 'Impulso intradía con volatilidad alta',
                    'Con vol de 24 h > p90 de los 90 días previos, seguir o desvanecer el retorno de 6 h durante 6-12 h (1 h).',
                    resultado, codigo=COD, estado=sys.argv[sys.argv.index('--registrar') + 2],
                    nota=sys.argv[sys.argv.index('--registrar') + 3])
    print('registrada', est)
