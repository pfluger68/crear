"""B029 · Días de tendencia de Linda Raschke en la sesión de EE. UU. (T6 de ideas_traders.md).

Idea: un día de tendencia se reconoce temprano por la expansión del rango desde la apertura y porque el precio
cierra cerca del extremo. Se entra a favor y se deja correr (R:B alto, pocas entradas).

Regla (velas de 1 h; horas UTC fijas, sin ajustar por horario de verano):
  - Apertura de la sesión de EE. UU. = apertura de la vela de 13 UTC. Se miran las velas de 13, 14 y 15 UTC.
  - Día de tendencia alcista si a las 16 UTC: (cierre 15 UTC − apertura 13 UTC) ≥ X × ATR14 diario de AYER
    y el cierre de las 15 UTC está en el 20 % superior del rango 13-15 UTC. Bajista, simétrico.
  - Entrada: apertura de la vela de 16 UTC, a mercado. Stop: mitad del rango 13-15 UTC.
  - Salidas: '3R' (objetivo 3R o cierre a las 24 UTC), 'cierre' (sin objetivo, cierre a las 24 UTC; no pasa la
    noche), '5R48' (objetivo 5R o cierre a las 24 UTC del día siguiente; pasa 1 noche: swap).
    Si en la misma vela se tocan stop y objetivo, cuenta el stop.
Variantes: X ∈ {0,3; 0,5} × 3 salidas = 6. Se elige con la MUESTRA (R neto Exness, desempate % de meses +);
la validación se mira una vez.
Azar sin mirar el futuro: la misma geometría (dirección, riesgo en % de la entrada, salida) abierta a las 16 UTC
de otro día al azar del mismo tramo. Invertida: el sentido contrario con el mismo riesgo y la misma salida.
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import numpy as np, pandas as pd
import motor
motor.usar('btc')

COSTO = motor.ACTIVOS['btc']['costo_pb']
BROKER = motor.ACTIVOS['btc']['costo_broker']
XS = [0.3, 0.5]
SALIDAS = ['3R', 'cierre', '5R48']
RNG = np.random.default_rng(29)


def atr_diario(d1):
    pc = d1['c'].shift(1)
    tr = pd.concat([d1['h'] - d1['l'], (d1['h'] - pc).abs(), (d1['l'] - pc).abs()], axis=1).max(axis=1)
    return tr.rolling(14).mean().shift(1).dropna()   # ATR hasta ayer


def simular(H, L, C, i0, fin, lado, entrada, riesgo, k):
    stop = entrada - lado * riesgo
    obj = None if k is None else entrada + lado * riesgo * k
    for j in range(i0, fin + 1):
        if (lado == 1 and L[j] <= stop) or (lado == -1 and H[j] >= stop):
            return lado * (stop - entrada), j - i0 + 1
        if obj is not None and ((lado == 1 and H[j] >= obj) or (lado == -1 and L[j] <= obj)):
            return lado * (obj - entrada), j - i0 + 1
    return lado * (C[fin] - entrada), fin - i0 + 1


def geometria(salida):
    return {'3R': (3.0, 8), 'cierre': (None, 8), '5R48': (5.0, 32)}[salida]   # (objetivo, velas desde 16 UTC)


class Datos:
    def __init__(self):
        h1 = motor.cargar('1h'); d1 = motor.cargar('1d')
        self.h1 = h1
        self.H, self.L, self.O, self.C = (h1[k].to_numpy() for k in 'hloc')
        self.pos = {t: i for i, t in enumerate(h1.index)}
        self.atr = atr_diario(d1)
        dias = []
        for dia, atr in self.atr.items():
            i13 = self.pos.get(dia + pd.Timedelta(hours=13))
            i16 = self.pos.get(dia + pd.Timedelta(hours=16))
            if i13 is None or i16 is None or i16 - i13 != 3:
                continue
            dias.append((dia, atr, i13, i16))
        self.dias = dias


def senales(D, X):
    out = []
    for dia, atr, i13, i16 in D.dias:
        o = D.O[i13]; hi = D.H[i13:i16].max(); lo = D.L[i13:i16].min(); c = D.C[i16 - 1]
        if hi <= lo:
            continue
        pos = (c - lo) / (hi - lo)
        if c - o >= X * atr and pos >= 0.8:
            lado = 1
        elif o - c >= X * atr and pos <= 0.2:
            lado = -1
        else:
            continue
        ent = D.O[i16]; mid = (hi + lo) / 2
        riesgo = lado * (ent - mid)
        if riesgo <= 0:
            continue
        out.append({'fecha': dia, 'i16': i16, 'lado': lado, 'ent': ent, 'riesgo': riesgo})
    return out


def operar(D, sen, salida, invertida=False):
    k, nv = geometria(salida)
    filas = []
    for s in sen:
        fin = min(s['i16'] + nv - 1, len(D.C) - 1)
        lado = -s['lado'] if invertida else s['lado']
        pnl, horas = simular(D.H, D.L, D.C, s['i16'], fin, lado, s['ent'], s['riesgo'], k)
        filas.append({'fecha': s['fecha'], 'lado': lado, 'ent': s['ent'], 'riesgo': s['riesgo'], 'pnl': pnl, 'horas': horas})
    return pd.DataFrame(filas)


def peor_racha(r):
    m = c = 0
    for x in r:
        c = c + 1 if x < 0 else 0
        m = max(m, c)
    return m


def stats(df):
    if len(df) == 0:
        return {'n': 0}
    pb = df['pnl'] / df['ent'] * 1e4
    R = df['pnl'] / df['riesgo']
    Rn = (df['pnl'] - BROKER / 1e4 * df['ent']) / df['riesgo']
    Rn10 = (df['pnl'] - COSTO / 1e4 * df['ent']) / df['riesgo']
    gan = R[R > 0]; per = R[R <= 0]
    rb = float(gan.mean() / -per.mean()) if len(gan) and len(per) and per.mean() < 0 else float('nan')
    sem = Rn.groupby(df['fecha'].dt.to_period('W')).sum()
    mes = Rn.groupby(df['fecha'].dt.to_period('M')).sum()
    anio = Rn.groupby(df['fecha'].dt.year).mean().round(3).to_dict()
    semanas = (df['fecha'].max() - df['fecha'].min()).days / 7
    t = float(Rn.mean() / (Rn.std(ddof=1) / np.sqrt(len(Rn)))) if len(Rn) > 1 else 0
    return {
        'n': int(len(df)), 'por_semana': round(len(df) / max(semanas, 1), 2),
        'aciertos_pct': round(float((R > 0).mean() * 100), 1),
        'RB_medio': round(rb, 2), 'equilibrio_pct': round(100 / (1 + rb), 1) if rb == rb else None,
        'R_bruto': round(float(R.mean()), 3), 'R_neto_10pb': round(float(Rn10.mean()), 3),
        'R_neto_exness': round(float(Rn.mean()), 3), 't_R_exness': round(t, 2),
        'media_bruta_pb': round(float(pb.mean()), 1), 'neta_10pb': round(float(pb.mean() - COSTO), 1),
        'neta_exness_pb': round(float(pb.mean() - BROKER), 1),
        'riesgo_medio_pb': round(float((df['riesgo'] / df['ent'] * 1e4).mean()), 1),
        'peor_racha': peor_racha(R.tolist()),
        'semanas_pos_pct': round(float((sem > 0).mean() * 100), 1), 'meses_pos_pct': round(float((mes > 0).mean() * 100), 1),
        'meses_con_operacion': int(len(mes)),
        'largos': int((df['lado'] == 1).sum()), 'R_exn_largos': round(float(Rn[df['lado'] == 1].mean()), 3) if (df['lado'] == 1).any() else None,
        'R_exn_cortos': round(float(Rn[df['lado'] == -1].mean()), 3) if (df['lado'] == -1).any() else None,
        'horas_media': round(float(df['horas'].mean()), 1), 'pasa_noche_pct': round(float((df['horas'] > 8).mean() * 100), 1),
        'R_por_anio': {int(k): v for k, v in anio.items()},
    }


def tramo(fechas):
    corte = pd.Timestamp(motor.CORTE, tz='UTC')
    return fechas < corte


def azar(D, sen, salida, reps=50):
    """Misma dirección, riesgo en % y salida, abierta a las 16 UTC de otro día al azar del mismo tramo."""
    k, nv = geometria(salida)
    corte = pd.Timestamp(motor.CORTE, tz='UTC')
    pool = {True: [d for d in D.dias if d[0] < corte], False: [d for d in D.dias if d[0] >= corte]}
    out = {}
    for nombre, es_m in (('muestra', True), ('validacion', False)):
        ss = [s for s in sen if (s['fecha'] < corte) == es_m]
        medias = []
        for _ in range(reps):
            rs = []
            for s in ss:
                dia, atr, i13, i16 = pool[es_m][RNG.integers(len(pool[es_m]))]
                if dia == s['fecha']:
                    continue
                ent = D.O[i16]; riesgo = s['riesgo'] / s['ent'] * ent
                fin = min(i16 + nv - 1, len(D.C) - 1)
                pnl, _ = simular(D.H, D.L, D.C, i16, fin, s['lado'], ent, riesgo, k)
                rs.append((pnl - BROKER / 1e4 * ent) / riesgo)
            medias.append(np.mean(rs))
        out[nombre] = {'R_exness_medio': round(float(np.mean(medias)), 3), 'p95': round(float(np.percentile(medias, 95)), 3)}
    return out


def main():
    D = Datos()
    corte = pd.Timestamp(motor.CORTE, tz='UTC')
    variantes = {}
    for X in XS:
        sen = senales(D, X)
        for s in SALIDAS:
            df = operar(D, sen, s)
            m = df[df['fecha'] < corte]; v = df[df['fecha'] >= corte]
            variantes[f'X{X}·{s}'] = {'sen': sen, 'df': df, 'muestra': stats(m), 'validacion_oculta': stats(v)}
    print('MUESTRA (elegir aquí):')
    for k, x in variantes.items():
        s = x['muestra']
        print(f"  {k:12s} n={s['n']} ac={s['aciertos_pct']}% RB={s['RB_medio']} R_exn={s['R_neto_exness']} t={s['t_R_exness']} meses+={s['meses_pos_pct']}%")
    elegida = max(variantes, key=lambda k: (variantes[k]['muestra']['R_neto_exness'], variantes[k]['muestra']['meses_pos_pct']))
    salida = elegida.split('·')[1]
    sen = variantes[elegida]['sen']; df = variantes[elegida]['df']
    inv = operar(D, sen, salida, invertida=True)
    res = {
        'elegida': elegida, 'variantes_probadas': len(variantes),
        'muestra': stats(df[df['fecha'] < corte]), 'validacion': stats(df[df['fecha'] >= corte]),
        'invertida': {'muestra': stats(inv[inv['fecha'] < corte]), 'validacion': stats(inv[inv['fecha'] >= corte])},
        'azar': azar(D, sen, salida),
        'otras_variantes_muestra': {k: {kk: x['muestra'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in variantes.items()},
        'otras_variantes_validacion': {k: {kk: x['validacion_oculta'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in variantes.items()},
    }
    # última señal disponible (para seguimiento)
    ult = sen[-1]
    res['ultima_senal'] = {'fecha': str(ult['fecha'].date()), 'lado': ult['lado'], 'entrada': round(ult['ent'], 1),
                           'stop': round(ult['ent'] - ult['lado'] * ult['riesgo'], 1)}
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b029_resultado.json')
    json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1, default=str)
    print('ELEGIDA', elegida)
    for k in ('muestra', 'validacion'):
        print(k.upper(), json.dumps({kk: vv for kk, vv in res[k].items() if kk != 'R_por_anio'}, ensure_ascii=False))
        print('   por año', res[k]['R_por_anio'])
    for k in ('muestra', 'validacion'):
        x = res['invertida'][k]; print('INVERTIDA', k, x['n'], x['aciertos_pct'], x['RB_medio'], x['R_neto_exness'], x['meses_pos_pct'])
    print('AZAR', res['azar'])
    print('ULTIMA', res['ultima_senal'])
    return res


if __name__ == '__main__':
    res = main()
    v, m = res['validacion'], res['muestra']
    pasa = all(x['R_neto_exness'] > 0 and x['aciertos_pct'] > (x['equilibrio_pct'] or 100) and x['meses_pos_pct'] > 50 for x in (m, v))
    resultado = {k: res[k] for k in ('elegida', 'variantes_probadas', 'muestra', 'validacion', 'invertida', 'azar')}
    motor.registrar('B029', 'Días de tendencia de Raschke en la sesión de EE. UU. (T6)',
                    'Expansión 13-15 UTC ≥ X ATR diario con cierre en el 20 % extremo; entrar a las 16 UTC a favor, stop en la mitad del rango, 3R/cierre/5R48.',
                    resultado, codigo='investigacion/btc/hipotesis/b029_dia_tendencia_raschke.py',
                    estado='en_seguimiento' if pasa else 'rechazada',
                    nota=f"{'Pasa' if pasa else 'No pasa'} el filtro (R neto Exness, aciertos > equilibrio y meses + > 50 % en los dos tramos). 6 variantes.")
    print('PASA' if pasa else 'NO PASA')
