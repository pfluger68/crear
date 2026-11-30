"""BTC · B012: régimen de volatilidad.
Pregunta: ¿el percentil de la volatilidad realizada de 7 días (frente al año previo) decide si
funcionan las rupturas (seguir) o las reversiones (desvanecer) en horizontes de días?

Diseño fijado antes de mirar resultados (velas diarias, entrada en la apertura siguiente):
- vol7 = desviación de los retornos diarios de 7 días; pct = rango de vol7 dentro de los 365 días previos.
- Régimen bajo: pct < 0,30; alto: pct > 0,70.
- Señal base: ruptura de 20 días (cierre > máximo de cierres de los 20 días previos → +1; < mínimo → -1).
- Horizonte 5 días. Prueba principal: SEGUIR la ruptura en régimen BAJO (compresión → expansión).
- Controles: la misma en régimen alto, sin filtro, y todas invertidas (desvanecer).
Se cuentan todas las variantes (8) como pruebas.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
from motor import usar, cargar, evaluar, registrar, resumen
usar('btc'); COD = 'btc/hipotesis/b012_regimen_volatilidad.py'
d = cargar('1d')
r = np.log(d.c).diff()
vol7 = r.rolling(7).std()
pct = vol7.rolling(365).apply(lambda x: (x[:-1] < x[-1]).mean(), raw=True)
hi20, lo20 = d.c.shift(1).rolling(20).max(), d.c.shift(1).rolling(20).min()
base = pd.Series(0, index=d.index); base[d.c > hi20] = 1; base[d.c < lo20] = -1
HZ = 5
filtros = {'bajo': pct < 0.30, 'alto': pct > 0.70, 'todos': pct.notna()}
out = {}
for nom, f in filtros.items():
    for lado, k in (('seguir', 1), ('desvanecer', -1)):
        s = (base * k).where(f, 0)
        res = evaluar(s, d, HZ)
        out[f'{lado}_{nom}'] = res
        print(f'{lado:10s} {nom:5s}', resumen(res))
principal = out['seguir_bajo']
nota = ('Prueba principal: seguir la ruptura de 20 d en régimen de vol baja (pct<0,30), 5 d. '
        'Variantes (6): ' + '; '.join(f"{k}: muestra {v['muestra'].get('media_pb')} pb (p={v['muestra'].get('p')}), "
                                     f"valid {v['validacion'].get('media_pb')} pb (p={v['validacion'].get('p')})"
                                     for k, v in out.items()))
est = registrar('B012', 'Régimen de volatilidad', 'Seguir la ruptura de 20 días solo con vol 7 d en percentil < 30 del año previo; 5 días.',
                principal, COD, nota=nota)
print('Veredicto principal:', est)
