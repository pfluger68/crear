"""BTC · B015: reacción a una cascada de liquidaciones (vela de 1 h extrema con volumen extremo).
Pregunta: tras una vela de 1 h con movimiento y volumen extremos (proxy de liquidaciones forzadas),
¿el precio revierte (los liquidados vuelven) o continúa, en las 4-24 h siguientes?

Diseño fijado antes de mirar resultados (velas de 1 h de Binance):
- Evento: |retorno de la vela| > 4 desvíos de los retornos de 1 h de las 168 h previas
  Y volumen > 3 veces la mediana de volumen de las 168 h previas.
- PRINCIPAL: ir EN CONTRA de la vela (desvanecer), entrada en la apertura de la vela siguiente,
  salida por tiempo a las 12 h. Una operación a la vez.
- Variantes (contadas, 4 en total): desvanecer 4 h, 12 h, 24 h; y la invertida (seguir) a 12 h.
  La variante se elige SOLO con la muestra (2019 -> 06-2024); la validación se mira una vez.
- Azar sin mirar el futuro: misma dirección y horizonte, abierta en una vela de 1 h al azar de OTRO
  día del mismo tramo. 300 repeticiones.
Costos: 10 pb (motor) y costo_broker de Exness (≈2 pb). A 24 h pasa la noche: swap aparte (no incluido).
"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import motor
from motor import usar, cargar, registrar
A = usar('btc'); COD = 'btc/hipotesis/b015_cascada_liquidacion.py'
C10, CEX = A['costo_pb'], A['costo_broker']
h = cargar('1h')
o, c, v = h.o.values, h.c.values, h.v.values
n = len(h)
r = np.log(c / o)
sd = pd.Series(r).rolling(168).std().shift(1).values
vm = pd.Series(v).rolling(168).median().shift(1).values
ev = (np.abs(r) > 4 * sd) & (v > 3 * vm)
corte = pd.Timestamp(motor.CORTE, tz='UTC')
HZ = {'f4': 4, 'f12': 12, 'f24': 24}

filas, libre = [], -1
for i in np.flatnonzero(ev):
    e = i + 1
    if e < libre or e + 24 >= n:
        continue
    lado = -int(np.sign(r[i]))  # desvanecer
    fila = dict(i=e, fecha=h.index[e], lado=lado, mov_pb=r[i] * 1e4)
    for k, hz in HZ.items():
        fila[k] = lado * math.log(c[e + hz - 1] / o[e])
    filas.append(fila); libre = e + 12
F = pd.DataFrame(filas)
F['tramo'] = np.where(F.fecha < corte, 'muestra', 'validacion')
F['seguir12'] = -F.f12


def st(x, costo):
    x = np.asarray(x) - costo / 1e4
    if len(x) < 2:
        return {'n': len(x)}
    m, s = x.mean(), x.std(ddof=1); t = m / (s / math.sqrt(len(x)))
    return {'n': len(x), 'media_pb': round(m * 1e4, 1), 't': round(t, 2), 'p': round(math.erfc(abs(t) / math.sqrt(2)), 4),
            'aciertos_pct': round(float((x > 0).mean()) * 100, 1)}


rng = np.random.default_rng(15)
dias = h.index.normalize()
def azar(sub, col):
    hz = 12 if col == 'seguir12' else HZ[col]
    sg = -1 if col == 'seguir12' else 1
    idx = np.flatnonzero((h.index < corte) if sub.tramo.iloc[0] == 'muestra' else (h.index >= corte))
    idx = idx[(idx > 170) & (idx < n - 30)]
    medias = []
    for _ in range(300):
        rr = []
        for _, f in sub.iterrows():
            j = rng.choice(idx)
            while dias[j] == dias[f.i]:
                j = rng.choice(idx)
            rr.append(sg * f.lado * math.log(c[j + hz - 1] / o[j]))
        medias.append(np.mean(rr))
    return round(float(np.mean(medias)) * 1e4, 1), round(float(np.percentile(medias, 95)) * 1e4, 1)


fase = 'validacion' if '--validacion' in sys.argv else 'muestra'
tramos = ('muestra', 'validacion') if fase == 'validacion' else ('muestra',)
res = {}
for col in ('f4', 'f12', 'f24', 'seguir12'):
    res[col] = {}
    for tr_ in tramos:
        s = F[F.tramo == tr_]
        res[col][tr_] = {'bruta_pb': round(s[col].mean() * 1e4, 1), 'neta10': st(s[col], C10), 'neta_exness': st(s[col], CEX),
                         'azar_media_p95_pb': azar(s, col),
                         'tras_caida_bruta_pb': round(s[s.lado == 1][col].mean() * 1e4, 1),
                         'tras_subida_bruta_pb': round(s[s.lado == -1][col].mean() * 1e4, 1),
                         'n_tras_caida': int((s.lado == 1).sum())}
        print(col, tr_, json.dumps(res[col][tr_], ensure_ascii=False))
print('eventos por tramo:', F.tramo.value_counts().to_dict(), '| movimiento medio |pb|: %.0f' % F.mov_pb.abs().mean())

if '--registrar' in sys.argv:
    elegida = sys.argv[sys.argv.index('--registrar') + 1]
    p = res[elegida]
    resultado = {'horizonte': HZ.get(elegida, 12), 'costo_pb': C10, 'variante_elegida': elegida,
                 'muestra': dict(p['muestra']['neta10'], media_bruta_pb=p['muestra']['bruta_pb']),
                 'validacion': dict(p['validacion']['neta10'], media_bruta_pb=p['validacion']['bruta_pb']),
                 'detalle': res}
    est = registrar('B015', 'Cascada de liquidación (vela 1 h extrema con volumen extremo)',
                    'Vela de 1 h con |ret| > 4 desvíos (168 h) y volumen > 3x la mediana: desvanecerla o seguirla 4-24 h.',
                    resultado, COD, nota=sys.argv[-1])
    print('Veredicto:', est)
