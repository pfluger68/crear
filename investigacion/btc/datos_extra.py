"""Descarga velas de otras criptos de Binance (data-api.binance.vision) para comparar reglas de BTC en otros mercados.

Mercados fijados ANTES de mirar resultados (estudio 30-12 "B042 en otros mercados"): ETHUSDT, SOLUSDT, BNBUSDT, XRPUSDT.
Reutiliza la función binance() de investigacion/datos.py sin modificarla. CSV en investigacion/datos/ (no se suben).
Uso: python3 investigacion/btc/datos_extra.py [SIMBOLO ...]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from datos import binance

MERCADOS = ['ETHUSDT', 'SOLUSDT', 'BNBUSDT', 'XRPUSDT']

if __name__ == '__main__':
    for s in (sys.argv[1:] or MERCADOS):
        for iv, desde in (('1d', '2017-09-01'), ('1h', '2018-12-01')):
            print(*binance(s, iv, desde))
