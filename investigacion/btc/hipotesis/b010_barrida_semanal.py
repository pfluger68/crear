"""BTC · B010: barridas de liquidez del máximo / mínimo de la semana anterior.
Pregunta: si BTC supera el máximo (mínimo) de la semana anterior y vuelve a cerrar dentro en <= 4 h,
¿revierte hacia la mitad del rango de esa semana en 1-2 días?

Diseño fijado antes de mirar resultados (velas de 1 h; semana = lunes 00 UTC -> domingo 24 UTC):
- Barrida alcista: una vela supera el máximo de la semana previa (PWH). Si en esa vela o en las 3
  siguientes una vela CIERRA por debajo de PWH -> venta en la apertura siguiente.
  Simétrico en el mínimo (PWL) -> compra. Solo la primera barrida de cada lado por semana.
- PRINCIPAL: stop = extremo de la barrida (máx. desde que rompió) + 0,5 ATR(1 h, 14);
  objetivo = mitad del rango de la semana previa; salida por tiempo a las 48 h.
- Variantes (contadas): salida fija a 24 h sin stop; salida fija a 48 h sin stop; principal invertida.
- Azar sin mirar el futuro: misma dirección y mismas distancias de stop/objetivo (en %), abierta en
  una vela de 1 h al azar de OTRO día del mismo tramo. 300 repeticiones.
- Elección de la variante solo con la muestra (2019 -> 06-2024); validación mirada una vez.
Costos: 10 pb (motor) y costo_broker de Exness (≈2 pb). Si pasa la noche: swap aparte (no incluido).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import math, json
import numpy as np, pandas as pd
import motor
from motor import usar, cargar, registrar
A = usar('btc'); COD = 'btc/hipotesis/b010_barrida_semanal.py'
C10, CEX = A['costo_pb'], A['costo_broker']
h = cargar('1h')
o, hi, lo, c = (h[k].values for k in 'ohlc')
n = len(h)
tr = np.maximum(hi - lo, np.maximum(abs(hi - np.r_[c[0], c[:-1]]), abs(lo - np.r_[c[0], c[:-1]])))
atr = pd.Series(tr).rolling(14).mean().values
semana = h.index.tz_localize(None).to_period('W-SUN')
w = h.groupby(semana).agg(H=('h', 'max'), L=('l', 'min'))
prev = w.shift(1)
PWH = prev.H.reindex(semana).values; PWL = prev.L.reindex(semana).values
sem_id = np.asarray(semana.astype(str))
corte = pd.Timestamp(motor.CORTE, tz='UTC')


def simular(i, lado, sl, tp, maxh=48):
    """Entra en o[i]; devuelve retorno log bruto. Stop primero si ambos en la misma vela."""
    e = o[i]
    for j in range(i, min(i + maxh, n)):
        if sl is not None:
            if (lado == -1 and hi[j] >= sl) or (lado == 1 and lo[j] <= sl):
                return lado * math.log(sl / e)
        if tp is not None:
            if (lado == -1 and lo[j] <= tp) or (lado == 1 and hi[j] >= tp):
                return lado * math.log(tp / e)
    return lado * math.log(c[min(i + maxh, n) - 1] / e)


# Detectar señales
senales = []  # (i_entrada, lado, extremo)
hecho = set()
for i in range(15, n - 50):
    if np.isnan(PWH[i]):
        continue
    for lado, nivel, rompe in ((-1, PWH[i], hi[i] > PWH[i]), (1, PWL[i], lo[i] < PWL[i])):
        clave = (sem_id[i], lado)
        if clave in hecho or not rompe:
            continue
        hecho.add(clave)
        ext = hi[i] if lado == -1 else lo[i]
        for k in range(i, min(i + 4, n - 1)):
            if sem_id[k] != sem_id[i]:
                break
            ext = max(ext, hi[k]) if lado == -1 else min(ext, lo[k])
            dentro = c[k] < nivel if lado == -1 else c[k] > nivel
            if dentro:
                senales.append((k + 1, lado, ext, (PWH[i] + PWL[i]) / 2, atr[k]))
                break

# Evitar solapes: una operación a la vez (orden temporal)
filas = []
libre = -1
for i, lado, ext, mid, a in senales:
    if i < libre:
        continue
    sl = ext - lado * 0.5 * a
    tp = mid
    if (tp - o[i]) * lado <= 0:  # la mitad ya quedó atrás: no hay objetivo
        continue
    r_p = simular(i, lado, sl, tp)
    filas.append(dict(i=i, fecha=h.index[i], lado=lado, sl_pct=abs(sl / o[i] - 1), tp_pct=abs(tp / o[i] - 1),
                      principal=r_p, f24=lado * math.log(c[min(i + 24, n) - 1] / o[i]),
                      f48=lado * math.log(c[min(i + 48, n) - 1] / o[i])))
    libre = i + 48
F = pd.DataFrame(filas)
F['tramo'] = np.where(F.fecha < corte, 'muestra', 'validacion')


def st(r, costo):
    r = np.asarray(r) - costo / 1e4
    if len(r) < 2:
        return {'n': len(r)}
    m, s = r.mean(), r.std(ddof=1); t = m / (s / math.sqrt(len(r)))
    return {'n': len(r), 'media_pb': round(m * 1e4, 1), 't': round(t, 2), 'p': round(math.erfc(abs(t) / math.sqrt(2)), 4),
            'aciertos_pct': round(float((r > 0).mean()) * 100, 1)}


# Azar: velas al azar de otros días del mismo tramo, misma dirección y distancias
rng = np.random.default_rng(10)
dias = h.index.normalize()
def azar(sub, col):
    medias = []
    idx_tramo = np.flatnonzero((h.index < corte) if sub.tramo.iloc[0] == 'muestra' else (h.index >= corte))
    idx_tramo = idx_tramo[idx_tramo < n - 50]
    for _ in range(300):
        rr = []
        for _, f in sub.iterrows():
            while True:
                j = rng.choice(idx_tramo)
                if dias[j] != dias[f.i]:
                    break
            if col == 'principal':
                e = o[j]; lado = f.lado
                rr.append(simular(j, lado, e * (1 + lado * -f.sl_pct), e * (1 + lado * f.tp_pct)))
            else:
                hz = 24 if col == 'f24' else 48
                rr.append(f.lado * math.log(c[min(j + hz, n) - 1] / o[j]))
        medias.append(np.mean(rr))
    return round(float(np.mean(medias)) * 1e4, 1), round(float(np.percentile(medias, 95)) * 1e4, 1)


res = {}
for col in ('principal', 'f24', 'f48'):
    res[col] = {}
    for tr_ in ('muestra', 'validacion'):
        s = F[F.tramo == tr_]
        res[col][tr_] = {'bruta_pb': round(s[col].mean() * 1e4, 1), 'neta10': st(s[col], C10),
                         'neta_exness': st(s[col], CEX), 'azar_media_p95_pb': azar(s, col) if col == 'principal' or tr_ == 'muestra' else None,
                         'compras_bruta_pb': round(s[s.lado == 1][col].mean() * 1e4, 1),
                         'ventas_bruta_pb': round(s[s.lado == -1][col].mean() * 1e4, 1)}
        print(col, tr_, json.dumps(res[col][tr_], ensure_ascii=False))
# Invertida de la principal (mismo stop/objetivo reflejados no tiene sentido; se invierte la dirección con salida 48 h)
inv = {tr_: st(-F[F.tramo == tr_].f48, C10) for tr_ in ('muestra', 'validacion')}
print('invertida (48 h, 10 pb):', inv)
print('duración: stop medio %.2f %%, objetivo medio %.2f %%' % (F.sl_pct.mean() * 100, F.tp_pct.mean() * 100))

if __name__ == '__main__' and '--registrar' in sys.argv:
    p = res['principal']
    resultado = {'horizonte': '<=48 h (stop/objetivo)', 'costo_pb': C10,
                 'muestra': dict(p['muestra']['neta10'], media_bruta_pb=p['muestra']['bruta_pb']),
                 'validacion': dict(p['validacion']['neta10'], media_bruta_pb=p['validacion']['bruta_pb']),
                 'detalle': res, 'invertida_48h': inv}
    est = registrar('B010', 'Barridas de liquidez del máximo/mínimo semanal',
                    'Si BTC supera el máximo (mínimo) de la semana anterior y vuelve a cerrar dentro en <= 4 h, '
                    'operar en contra hacia la mitad del rango semanal (stop extremo + 0,5 ATR 1 h, máx. 48 h).',
                    resultado, COD, nota=sys.argv[-1])
    print('Veredicto:', est)
