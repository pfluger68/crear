"""B035 · El plan de BTC, solo a favor del sesgo con entrada por rechazo, salida a 1,5R (y 2R como comparación).

Mismas reglas que H030 (ver investigacion/hipotesis/h030_plan_favor_rb15.py), con el plan de BTC (00 UTC).
Uso: python3 investigacion/btc/hipotesis/b035_plan_favor_rb15.py
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'hipotesis'))
from h030_plan_favor_rb15 import main

if __name__ == '__main__':
    main('btc', 'B035')
