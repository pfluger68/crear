"""Estudio 30-12 · B042 en otros mercados (no re-optimiza la regla en seguimiento).

La regla exacta de B042 (orden stop en el extremo de 20 días previos, primer toque en 1 h, solo a favor de la SMA 200
diaria de ayer, stop 0,5 ATR(14) diario, objetivo 5R, máx. 48 h, una por día) aplicada sin cambios a ETHUSDT, SOLUSDT,
BNBUSDT y XRPUSDT (fijados antes de mirar). Costo: el de Exness de BTC (2 pb) y, como sensibilidad, 10 pb (no hay
medición propia del costo de Exness en estas criptos; en la práctica su spread suele ser mayor que el de BTC).
Tramos: muestra < 2024-07-01 ≤ validación. Además: correlación mensual del R de B042 en BTC y en ETH, y la cartera
BTC+ETH (meses positivos).
Requiere: python3 investigacion/btc/datos_extra.py
Uso: python3 investigacion/btc/estudio_b042_otros_mercados.py
"""
import os, sys, json
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, '..')); sys.path.insert(0, os.path.join(BASE, 'hipotesis'))
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
import motor
motor.usar('btc')
import b042_ruptura_20d_tortugas as b42
import b027_tendencia_rmultiplo as b27
from estudio_robustez_b042 import contexto, CLAVES

MERCADOS = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'BNBUSDT', 'XRPUSDT']
EXTRA = ('R_bruto', 'R_neto_10pb')


def cargar(sym, iv):
    df = pd.read_csv(os.path.join(motor.DATOS, f'{sym}_{iv}.csv'))
    df['fecha'] = pd.to_datetime(df['t'], unit='s', utc=True)
    return df.set_index('fecha').drop(columns='t')


def correr(sym):
    h1 = cargar(sym, '1h'); d1 = cargar(sym, '1d')
    h1 = h1[h1.index >= pd.Timestamp('2018-12-01', tz='UTC')]
    ctx = contexto(d1, 20); ctx = ctx[ctx.index >= pd.Timestamp('2019-01-01', tz='UTC')]
    df = b42.operaciones(h1, ctx, 'sma200', 0.5, '5R')
    inv = b42.operaciones(h1, ctx, 'sma200', 0.5, '5R', invertida=True)
    return df, inv, str(ctx.index[0].date())


def r_mes(df):
    Rn = (df['pnl'] - b27.BROKER / 1e4 * df['ent']) / df['riesgo']
    return Rn.groupby(df['fecha'].dt.to_period('M')).sum()


def main():
    res, ops = {}, {}
    for s in MERCADOS:
        df, inv, desde = correr(s)
        ops[s] = df
        m, v = b27.tramos(df); im, iv = b27.tramos(inv)
        fila = {'desde': desde}
        for q, x, y in (('muestra', m, im), ('validacion', v, iv)):
            st = b27.stats(x)
            fila[q] = {c: st.get(c) for c in CLAVES + EXTRA} if st['n'] else {'n': 0}
            fila[q]['invertida_R_exness'] = b27.stats(y).get('R_neto_exness') if len(y) else None
        res[s] = fila
        for q in ('muestra', 'validacion'):
            z = fila[q]
            print(f"{s} {q[:5]} n={z.get('n')} ac={z.get('aciertos_pct')} RB={z.get('RB_medio')} R={z.get('R_neto_exness')} "
                  f"R10={z.get('R_neto_10pb')} t={z.get('t_R_exness')} m+={z.get('meses_pos_pct')} inv={z.get('invertida_R_exness')}")
    # correlación mensual BTC-ETH y cartera
    mb, me = r_mes(ops['BTCUSDT']), r_mes(ops['ETHUSDT'])
    meses = pd.period_range(min(mb.index.min(), me.index.min()), max(mb.index.max(), me.index.max()), freq='M')
    mb, me = mb.reindex(meses, fill_value=0), me.reindex(meses, fill_value=0)
    corte = pd.Period(motor.CORTE[:7], 'M')
    cart = mb + me
    corr = {'total': round(float(mb.corr(me)), 2), 'muestra': round(float(mb[meses < corte].corr(me[meses < corte])), 2),
            'validacion': round(float(mb[meses >= corte].corr(me[meses >= corte])), 2)}
    # mismo día y mismo lado
    db = ops['BTCUSDT'].assign(d=ops['BTCUSDT']['fecha'].dt.date).set_index('d')['lado']
    de = ops['ETHUSDT'].assign(d=ops['ETHUSDT']['fecha'].dt.date).set_index('d')['lado']
    comun = db.index.intersection(de.index)
    solape = {'dias_btc': int(len(db)), 'dias_eth': int(len(de)), 'mismo_dia': int(len(comun)),
              'mismo_dia_mismo_lado': int((db.loc[comun] == de.loc[comun]).sum()),
              'pct_de_btc_con_eth_mismo_lado': round(100 * float((db.loc[comun] == de.loc[comun]).sum()) / len(db), 1)}
    def pos(x):
        x = x[x != 0]  # meses sin operación no cuentan
        return round(100 * float((x > 0).mean()), 1)
    cartera = {q: {'meses_pos_btc': pos(mb[f]), 'meses_pos_eth': pos(me[f]), 'meses_pos_btc_eth': pos(cart[f]),
                   'R_mes_medio_btc_eth': round(float(cart[f].mean()), 2), 'peor_mes_btc_eth': round(float(cart[f].min()), 2)}
               for q, f in (('muestra', meses < corte), ('validacion', meses >= corte))}
    print('corr', corr, solape, cartera)
    json.dump({'estudio': 'B042 en otros mercados', 'fecha': '2026-12-30', 'regla': '20 d, 0,5 ATR diario, SMA 200, 5R, 48 h',
               'costo': 'Exness de BTC (2 pb) para todos; 10 pb como sensibilidad', 'mercados': res,
               'correlacion_mensual_btc_eth': corr, 'solape_btc_eth': solape, 'cartera_btc_eth': cartera},
              open(os.path.join(BASE, 'estudio_b042_otros_mercados.json'), 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
