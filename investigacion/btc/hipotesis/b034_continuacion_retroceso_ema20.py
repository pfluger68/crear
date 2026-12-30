"""B034 · Continuación en retroceso a la EMA 20 de 1 h en días de tendencia (T6 de Raschke), en BTC.

Mismas reglas y variantes que H029 (ver investigacion/hipotesis/h029_continuacion_retroceso_ema20.py),
con motor.usar('btc'): muestra 2019 → 2024-06, validación desde motor.CORTE, costo 10 pb y Exness 2 pb.
Uso: python3 investigacion/btc/hipotesis/b034_continuacion_retroceso_ema20.py
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'hipotesis'))
from h029_continuacion_retroceso_ema20 import main

if __name__ == '__main__':
    main('btc', 'B034')
