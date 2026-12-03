"""BTC · B018: el fin de semana anticipa el lunes.
Pregunta: el movimiento de sábado+domingo (mercado sin EE. UU. ni CME, volumen bajo) ¿continúa o se
corrige el lunes, cuando vuelven los institucionales (CME reabre el domingo 23 UTC, Wall Street 13:30)?

Diseño fijado antes de mirar resultados (velas de 1 h de Binance):
- W = log(cierre domingo 23:59 / apertura sábado 00:00) en UTC.
- PRINCIPAL 'seguir24': lunes 00 UTC -> lunes 24 UTC, en la dirección de W (una operación por semana).
- Variantes (contadas, 4 en total): seguir24; desvanecer24 (la invertida); seguir24 solo si |W| > mediana
  de |W| de las 52 semanas previas ('seguir_grande'); seguir13 (lunes 13 -> 24 UTC, solo la sesión de EE. UU.).
  La variante se elige SOLO con la muestra (2019 -> 06-2024); la validación se mira una vez (--validacion).
- Azar sin mirar el futuro: misma dirección y ventana horaria, aplicada a un día al azar de OTRA semana
  del mismo tramo (cualquier día de la semana). 300 repeticiones.
Costos: 10 pb (motor) y costo_broker de Exness (≈2 pb). Cierra antes de 24 h, pero cruza el rollover de
Exness (≈21-22 UTC): cobra 1 swap (el lunes, no triple).
"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import motor
from motor import usar, cargar, registrar
A = usar('btc'); COD = 'btc/hipotesis/b018_finde_lunes.py'
C10, CEX = A['costo_pb'], A['costo_broker']
h = cargar('1h')
o, c = h.o.values, h.c.values
pos = {t: k for k, t in enumerate(h.index)}
corte = pd.Timestamp(motor.CORTE, tz='UTC')
H = pd.Timedelta(hours=1)


def ret(t0, t1):  # apertura de la vela t0 -> cierre de la vela t1 - 1h
    a, b = pos.get(t0), pos.get(t1 - H)
    if a is None or b is None:
        return None
    return math.log(c[b] / o[a])


lunes = sorted({t.normalize() for t in h.index if t.weekday() == 0})
filas = []
for L in lunes:
    W = ret(L - pd.Timedelta(days=2), L)
    r24 = ret(L, L + pd.Timedelta(days=1)); r13 = ret(L + 13 * H, L + pd.Timedelta(days=1))
    if None in (W, r24, r13) or W == 0:
        continue
    filas.append(dict(fecha=L, W=W, lado=int(np.sign(W)), r24=r24, r13=r13))
F = pd.DataFrame(filas)
F['medW'] = F.W.abs().rolling(52).median().shift(1)
F['tramo'] = np.where(F.fecha < corte, 'muestra', 'validacion')
F['seguir24'] = F.lado * F.r24
F['desvanecer24'] = -F.seguir24
F['seguir13'] = F.lado * F.r13
F['seguir_grande'] = np.where(F.W.abs() > F.medW, F.seguir24, np.nan)
VAR = {'seguir24': ('r24', 1, 0), 'desvanecer24': ('r24', -1, 0), 'seguir_grande': ('r24', 1, 0), 'seguir13': ('r13', 1, 13)}


def st(x, costo):
    x = np.asarray(x) - costo / 1e4
    m, s = x.mean(), x.std(ddof=1); t = m / (s / math.sqrt(len(x)))
    return {'n': len(x), 'media_pb': round(m * 1e4, 1), 't': round(t, 2), 'p': round(math.erfc(abs(t) / math.sqrt(2)), 4),
            'aciertos_pct': round(float((x > 0).mean()) * 100, 1)}


rng = np.random.default_rng(18)
dias_all = sorted({t.normalize() for t in h.index})
def azar(sub, col):
    _, sg, ini = VAR[col]
    tr_ = sub.tramo.iloc[0]
    cand = [d for d in dias_all if (d < corte) == (tr_ == 'muestra')][10:-2]
    cache = {}
    def rd(d):
        if d not in cache:
            cache[d] = ret(d + ini * H, d + pd.Timedelta(days=1))
        return cache[d]
    medias = []
    for _ in range(300):
        rr = []
        for _, f in sub.iterrows():
            while True:
                d = cand[rng.integers(len(cand))]
                if abs((d - f.fecha).days) > 3 and rd(d) is not None:
                    break
            rr.append(sg * f.lado * rd(d))
        medias.append(np.mean(rr))
    return round(float(np.mean(medias)) * 1e4, 1), round(float(np.percentile(medias, 95)) * 1e4, 1)


fase = 'validacion' if '--validacion' in sys.argv else 'muestra'
tramos = ('muestra', 'validacion') if fase == 'validacion' else ('muestra',)
res = {}
for col in VAR:
    res[col] = {}
    for tr_ in tramos:
        s = F[(F.tramo == tr_) & F[col].notna()]
        res[col][tr_] = {'bruta_pb': round(s[col].mean() * 1e4, 1), 'neta10': st(s[col], C10), 'neta_exness': st(s[col], CEX),
                         'azar_media_p95_pb': azar(s, col),
                         'tras_finde_alcista_pb': round(s[s.lado == 1][col].mean() * 1e4, 1),
                         'tras_finde_bajista_pb': round(s[s.lado == -1][col].mean() * 1e4, 1)}
        print(col, tr_, json.dumps(res[col][tr_], ensure_ascii=False))
print('lunes por tramo:', F.tramo.value_counts().to_dict(), '| |W| medio pb: %.0f | |lunes| medio pb: %.0f'
      % (F.W.abs().mean() * 1e4, F.r24.abs().mean() * 1e4))

if '--registrar' in sys.argv:
    elegida = sys.argv[sys.argv.index('--registrar') + 1]
    p = res[elegida]
    resultado = {'horizonte': 24, 'costo_pb': C10, 'variante_elegida': elegida,
                 'muestra': dict(p['muestra']['neta10'], media_bruta_pb=p['muestra']['bruta_pb']),
                 'validacion': dict(p['validacion']['neta10'], media_bruta_pb=p['validacion']['bruta_pb']),
                 'detalle': res}
    est = registrar('B018', 'El fin de semana anticipa el lunes',
                    'Retorno sáb+dom (UTC): seguirlo o desvanecerlo el lunes 00-24 UTC (o 13-24 UTC).',
                    resultado, COD, nota=sys.argv[-1])
    print('Veredicto:', est)
