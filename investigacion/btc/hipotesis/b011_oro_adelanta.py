"""BTC · B011: ¿el oro (PAXG) adelanta a BTC?
Diseño fijado antes de mirar resultados:
 1) Descriptivo: correlación de retornos de 1 h BTC(t+k) vs PAXG(t) para k=0..6, por tramo.
 2) Señal: si el retorno de 24 h de PAXG está en el 10 % extremo (umbral calculado SOLO en la muestra),
    operar BTC en la misma dirección 24 h (velas de 1 h, entrada en la apertura siguiente).
    Se evalúa la invertida (BTC en contra del oro) y cada lado por separado.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
from motor import usar, cargar, evaluar, registrar, resumen, CORTE
usar('btc'); COD = 'btc/hipotesis/b011_oro_adelanta.py'
b = cargar('1h'); g = cargar('1h', fuente='PAXGUSDT')
idx = b.index.intersection(g.index); b, g = b.loc[idx], g.loc[idx]
rb, rg = np.log(b.c).diff(), np.log(g.c).diff()
corte = pd.Timestamp(CORTE, tz='UTC'); m = idx < corte
for k in range(7):
    print('k', k, 'muestra', round(rg[m].corr(rb.shift(-k)[m]), 3), 'valid', round(rg[~m].corr(rb.shift(-k)[~m]), 3))
g24 = np.log(g.c / g.c.shift(24))
u = g24[m].abs().quantile(0.90); print('umbral PAXG 24h', round(u * 1e4, 1), 'pb')
s = pd.Series(0, index=idx); s[g24 > u] = 1; s[g24 < -u] = -1
out = {}
for var, ss in (('base', s), ('invertida', -s), ('solo_compra', s.clip(lower=0)), ('solo_venta', s.clip(upper=0))):
    out[var] = evaluar(ss, b, 24); print(var, resumen(out[var]))
cor = {f'k{k}': [round(rg[m].corr(rb.shift(-k)[m]), 3), round(rg[~m].corr(rb.shift(-k)[~m]), 3)] for k in range(7)}
registrar('B011', 'BTC sigue al oro tras un movimiento extremo de 24 h',
          'Si PAXG se mueve más que su percentil 90 (muestra) en 24 h, BTC en la misma dirección 24 h.', out['base'], COD,
          nota='Correlación PAXG(t) vs BTC(t+k) [muestra, validación]: %s. Validación neta pb: invertida %s; solo compra %s; solo venta %s' % (
              cor, out['invertida']['validacion'].get('media_pb'), out['solo_compra']['validacion'].get('media_pb'), out['solo_venta']['validacion'].get('media_pb')))
