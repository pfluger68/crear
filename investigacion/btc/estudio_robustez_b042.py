"""Estudio 29-12 · Robustez de B042 a parámetros vecinos (no re-optimiza la regla en seguimiento).

Misma regla exacta de B042 (orden stop en el extremo de N días previos, primer toque en 1 h, solo a favor de la
SMA 200 diaria de ayer, objetivo 5R, máx. 48 h, una por día) variando N ∈ {10, 15, 20, 25, 30, 55} y el stop
∈ {0,4; 0,5; 0,6} ATR(14) diario. 18 celdas + señal invertida en cada una. NO se elige la mejor: se mira si el
resultado es positivo y parecido en todas (robusta) o solo alrededor de 20 / 0,5 (casualidad).
Uso: python3 investigacion/btc/estudio_robustez_b042.py
"""
import os, sys, json
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, '..')); sys.path.insert(0, os.path.join(BASE, 'hipotesis'))
import warnings; warnings.filterwarnings('ignore')
import pandas as pd
import motor
motor.usar('btc')
import b042_ruptura_20d_tortugas as b42
import b027_tendencia_rmultiplo as b27

DIAS = [10, 15, 20, 25, 30, 55]
STOPS = [0.4, 0.5, 0.6]
CLAVES = ('n', 'por_semana', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 't_R_exness', 'peor_racha', 'semanas_pos_pct', 'meses_pos_pct')


def contexto(d1, N):
    d = d1.copy(); pc = d['c'].shift(1)
    tr = pd.concat([d['h'] - d['l'], (d['h'] - pc).abs(), (d['l'] - pc).abs()], axis=1).max(axis=1)
    d['atr'] = tr.rolling(14).mean(); d['sma200'] = d['c'].rolling(200).mean()
    d['hi20'] = d['h'].rolling(N).max(); d['lo20'] = d['l'].rolling(N).min()
    return d[['c', 'atr', 'sma200', 'hi20', 'lo20']].shift(1).dropna()


def main():
    h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
    h1 = h1[h1.index >= pd.Timestamp('2018-12-01', tz='UTC')]
    tabla = {}
    for N in DIAS:
        ctx = contexto(d1, N); ctx = ctx[ctx.index >= pd.Timestamp('2019-01-01', tz='UTC')]
        for k in STOPS:
            df = b42.operaciones(h1, ctx, 'sma200', k, '5R')
            inv = b42.operaciones(h1, ctx, 'sma200', k, '5R', invertida=True)
            m, v = b27.tramos(df); im, iv = b27.tramos(inv)
            sm, sv = b27.stats(m), b27.stats(v)
            tabla[f'{N}d·{k}atr'] = {'muestra': {c: sm[c] for c in CLAVES}, 'validacion': {c: sv[c] for c in CLAVES},
                                    'invertida': {'muestra': b27.stats(im)['R_neto_exness'], 'validacion': b27.stats(iv)['R_neto_exness']}}
            print(f"{N:>3}d {k}atr | M n={sm['n']} ac={sm['aciertos_pct']} R={sm['R_neto_exness']} t={sm['t_R_exness']} m+={sm['meses_pos_pct']} "
                  f"| V n={sv['n']} ac={sv['aciertos_pct']} R={sv['R_neto_exness']} t={sv['t_R_exness']} m+={sv['meses_pos_pct']} "
                  f"| inv {tabla[f'{N}d·{k}atr']['invertida']}")
    resumen = {}
    for q in ('muestra', 'validacion'):
        rs = sorted(x[q]['R_neto_exness'] for x in tabla.values())
        resumen[q] = {'positivas': sum(r > 0 for r in rs), 'de': len(rs), 'mediana_R': rs[len(rs) // 2],
                      'min_R': rs[0], 'max_R': rs[-1],
                      'mediana_meses_pos': sorted(x[q]['meses_pos_pct'] for x in tabla.values())[len(rs) // 2]}
    resumen['invertida_negativa'] = sum(x['invertida'][q] < 0 for x in tabla.values() for q in ('muestra', 'validacion'))
    print(json.dumps(resumen, ensure_ascii=False))
    json.dump({'estudio': 'Robustez de B042 a parámetros vecinos', 'fecha': '2026-12-29', 'celdas': len(tabla),
               'tabla': tabla, 'resumen': resumen}, open(os.path.join(BASE, 'estudio_robustez_b042.json'), 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
