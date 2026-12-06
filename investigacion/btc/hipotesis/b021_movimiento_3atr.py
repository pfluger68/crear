"""BTC · B021 (era la pendiente B016): ¿un movimiento de > 2,5 ATR diarios en 3 días continúa 1-2 días?
B016 proponía comprar tras una subida grande (impulso). Con el régimen actual (caídas de 13-14 % el
03/04-12-2026) se mira también el lado bajista, fijando todo antes de ver resultados.

Diseño (velas de 4 h armadas desde las de 1 h de Binance):
- ATRd = ATR(14) de velas diarias, del día ANTERIOR completo (sin futuro), llevado a cada vela de 4 h.
- m = (cierre_t - cierre_{t-18}) / ATRd  (18 velas de 4 h = 3 días).
- Señal al cierre de la vela t de 4 h si |m| > 2,5. Entrada en la apertura de t+1; salida al cierre de t+H.
  Operaciones no solapadas (por variante).
- Variantes (contadas, 4): seguir subidas 24 h, seguir subidas 48 h, seguir caídas 24 h, seguir caídas 48 h.
  Se elige SOLO con la muestra (2019 -> 06-2024); la validación se mira una vez (--validacion).
- Invertida: desvanecer (bruta con signo contrario) con su neta.
- Azar sin mirar el futuro: misma dirección y misma hora UTC de entrada, en otra fecha al azar
  (a más de 3 días) del mismo tramo. 300 repeticiones.
Costos: 10 pb (motor) y costo_broker de Exness (≈ 2 pb). Pasa 1-2 noches: suma swap en Exness.
Uso: python3 b021_movimiento_3atr.py [--validacion [--registrar VAR ESTADO NOTA]]
"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import motor
from motor import usar, cargar, registrar
A = usar('btc'); COD = 'btc/hipotesis/b021_movimiento_3atr.py'
C10, CEX = A['costo_pb'], A['costo_broker']
VALID = '--validacion' in sys.argv

h1 = cargar('1h')
h = h1.resample('4h').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
d = h1.resample('1D').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
tr = pd.concat([d.h - d.l, (d.h - d.c.shift()).abs(), (d.l - d.c.shift()).abs()], axis=1).max(axis=1)
atr = tr.rolling(14).mean().shift(1)          # ATR conocido al empezar cada día (día anterior completo)
atr4 = atr.reindex(h.index.normalize()).values
O, C = h.o.values, h.c.values
n = len(h)
m = (h.c - h.c.shift(18)).values / atr4
corte = pd.Timestamp(motor.CORTE, tz='UTC')
en_muestra = h.index < corte
hora = h.index.hour.values
dias = h.index.normalize().values
UMB = 2.5
VARS = {'sube24': (1, 6), 'sube48': (1, 12), 'cae24': (-1, 6), 'cae48': (-1, 12)}


def operaciones(dir_mov, H):
    cond = (m > UMB) if dir_mov > 0 else (m < -UMB)
    idx = np.flatnonzero(cond & ~np.isnan(m))
    idx = idx[idx + H + 1 < n]
    sel, sig = [], -1
    for i in idx:
        if i >= sig:
            sel.append(i); sig = i + H
    sel = np.array(sel, dtype=int)
    lado = np.full(len(sel), dir_mov)              # seguir el movimiento
    bruto = lado * np.log(C[sel + H] / O[sel + 1])
    return sel, lado, bruto


def st(r, costo):
    r = r - costo / 1e4
    if len(r) < 2:
        return {'n': int(len(r))}
    mm, s = r.mean(), r.std(ddof=1)
    t = mm / (s / math.sqrt(len(r)))
    return {'n': int(len(r)), 'media_pb': round(mm * 1e4, 1), 't': round(t, 2),
            'p': round(math.erfc(abs(t) / math.sqrt(2)), 4), 'aciertos_pct': round(float((r > 0).mean()) * 100, 1)}


rng = np.random.default_rng(21)


def azar(sel, lado, H, tramo):
    base = np.flatnonzero(en_muestra if tramo == 'm' else ~en_muestra)
    base = base[base + H + 1 < n]
    por_hora = {hh: base[hora[base] == hh] for hh in range(0, 24, 4)}
    medias = []
    for _ in range(300):
        rs = []
        for i, l in zip(sel, lado):
            c = por_hora[hora[i]]
            j = c[rng.integers(len(c))]
            while abs((dias[j] - dias[i]) / np.timedelta64(1, 'D')) <= 3:
                j = c[rng.integers(len(c))]
            rs.append(l * math.log(C[j + H] / O[j + 1]))
        medias.append(np.mean(rs) * 1e4)
    return round(float(np.mean(medias)), 1), round(float(np.percentile(medias, 95)), 1)


res = {}
for nombre, (dm, H) in VARS.items():
    sel, lado, bruto = operaciones(dm, H)
    mk = en_muestra[sel]
    tramos = [('muestra', mk, 'm')] + ([('validacion', ~mk, 'v')] if VALID else [])
    res[nombre] = {}
    for tn, mask, tc in tramos:
        b = bruto[mask]
        res[nombre][tn] = {'n': int(mask.sum()), 'bruta_pb': round(float(b.mean()) * 1e4, 1),
                           'neta10': st(b, C10), 'neta_exness': st(b, CEX),
                           'invertida_neta10': st(-b, C10),
                           'azar_media_p95': azar(sel[mask], lado[mask], H, tc)}
    print(nombre, json.dumps(res[nombre], ensure_ascii=False))

if VALID and '--registrar' in sys.argv:
    k = sys.argv.index('--registrar')
    eleg, estado, nota = sys.argv[k + 1], sys.argv[k + 2], sys.argv[k + 3]
    r = res[eleg]
    resultado = {'variante_elegida': eleg, 'variantes_probadas': 4, 'umbral_atr': UMB,
                 'muestra': {**r['muestra']['neta10'], 'media_bruta_pb': r['muestra']['bruta_pb']},
                 'validacion': {**r['validacion']['neta10'], 'media_bruta_pb': r['validacion']['bruta_pb']},
                 'exness': {'muestra': r['muestra']['neta_exness'], 'validacion': r['validacion']['neta_exness']},
                 'azar_media_p95': {'muestra': r['muestra']['azar_media_p95'], 'validacion': r['validacion']['azar_media_p95']},
                 'todas': res}
    print('registrada', registrar('B021', 'Seguir un movimiento de > 2,5 ATR diarios en 3 días (4 h)',
                                  'Tras subir o caer > 2,5 ATR(14) diarios en 3 días (velas de 4 h), seguir el movimiento 24-48 h.',
                                  resultado, codigo=COD, estado=estado, nota=nota))
