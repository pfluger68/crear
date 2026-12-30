"""Descarga velas de otros mercados de Hyperliquid (contratos xyz:) para probar reglas del oro fuera del oro.

Mercados fijados ANTES de mirar resultados (estudio 30-12 "Ruptura de 20 días y H029 en otros mercados"):
xyz:SILVER (plata, el principal), xyz:PLATINUM, xyz:COPPER y xyz:CL (petróleo). Todas las materias primas de
Hyperliquid con velas; ninguna se elige por su resultado.
Historia: Hyperliquid solo lista estos contratos desde fines de 2025 / inicios de 2026 y devuelve como mucho 5000
velas por pedido; se pide en ventanas hacia atrás hasta que no haya más datos.
No modifica datos.py. CSV en investigacion/datos/HL_<MERCADO>_<intervalo>.csv (no se suben).
Uso: python3 investigacion/datos_extra.py [xyz:SILVER ...]
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datos import _get, _escribir, DIR

MERCADOS = ['xyz:SILVER', 'xyz:PLATINUM', 'xyz:COPPER', 'xyz:CL']
SEG = {'1h': 3600, '1d': 86400}


def hl_historia(coin, intervalo):
    nombre = coin.split(':')[-1]
    path = os.path.join(DIR, f'HL_{nombre}_{intervalo}.csv')
    fin = int(time.time() * 1000)
    paso = SEG[intervalo] * 1000 * 4900
    filas = {}
    hasta = fin
    for _ in range(20):
        datos = _get('https://api.hyperliquid.xyz/info', {'type': 'candleSnapshot', 'req': {
            'coin': coin, 'interval': intervalo, 'startTime': hasta - paso, 'endTime': hasta}})
        nuevos = 0
        for d in datos or []:
            if d['T'] < fin and d['t'] / 1000 not in filas:
                filas[d['t'] / 1000] = [d['t'] / 1000, float(d['o']), float(d['h']), float(d['l']), float(d['c']), float(d['v'])]
                nuevos += 1
        if not nuevos:
            break
        hasta = int(min(filas) * 1000) - 1
    _escribir(path, [filas[k] for k in sorted(filas)])
    return path, len(filas)


if __name__ == '__main__':
    for c in (sys.argv[1:] or MERCADOS):
        for iv in ('1d', '1h'):
            print(*hl_historia(c, iv))
