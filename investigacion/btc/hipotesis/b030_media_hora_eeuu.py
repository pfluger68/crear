"""B030 · Momentum intradía de la sesión de EE. UU.: la primera media hora anticipa el resto (T4 de ideas_traders.md).

Idea (Gao, Han, Li y Zhou, 2018): el retorno de la primera media hora de la sesión de acciones de EE. UU.
predice el de la última media hora. En BTC se prueba igual (versión fiel) y en una versión de R:B alto, que es
lo que busca el usuario: entrar a favor al terminar la primera media hora con stop corto en su extremo opuesto y
objetivo amplio.

Horario de Nueva York (con horario de verano, vía zona America/New_York), solo lunes a viernes; velas de 30 m.
  Señal (2 opciones):
    'm30' = retorno de la vela de 9:30-10:00 NY (primera media hora).
    'ON'  = retorno de 16:00 NY del día hábil anterior a 10:00 NY (noche + primera media hora, como en el paper).
  Salidas (3 opciones):
    'ult30' = versión fiel: entrar a las 15:30 NY a favor de la señal, salir a las 16:00 NY; stop 1 ATR(14) de 30 m.
    '3R'    = entrar a las 10:00 NY a favor, stop en el extremo opuesto de la vela 9:30-10:00, objetivo 3R,
              cierre a las 16:00 NY (no pasa la noche).
    '5R48'  = igual, objetivo 5R, cierre a las 16:00 NY del día hábil siguiente (pasa 1 noche: swap).
    Si en la misma vela se tocan stop y objetivo, cuenta el stop. Riesgo mínimo 0,15 % (si la vela es menor, se
    usa 0,15 %, para no tener stops dentro del ruido).
Variantes: 2 señales × 3 salidas = 6. Se elige con la MUESTRA (R neto Exness, desempate % de meses +); la
validación se mira una vez. Azar sin mirar el futuro: la misma geometría (dirección, riesgo en %, salida) abierta a
la misma hora NY de otro día hábil al azar del mismo tramo. Invertida: sentido contrario, mismo riesgo y salida.
Necesita velas de 30 m desde 2019 (las descarga si faltan; quedan en investigacion/datos/, fuera del repo).
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import numpy as np, pandas as pd
import motor
motor.usar('btc')

COSTO = motor.ACTIVOS['btc']['costo_pb']
BROKER = motor.ACTIVOS['btc']['costo_broker']
SENALES = ['m30', 'ON']
SALIDAS = ['ult30', '3R', '5R48']
RIESGO_MIN = 0.0015
RNG = np.random.default_rng(30)


def cargar30():
    p = os.path.join(motor.DATOS, 'BTCUSDT_30m.csv')
    if not os.path.exists(p):
        import datos
        datos.binance('BTCUSDT', '30m', '2019-01-01')
    return motor.cargar('30m')


def simular(H, L, C, i0, fin, lado, entrada, riesgo, k):
    stop = entrada - lado * riesgo
    obj = None if k is None else entrada + lado * riesgo * k
    for j in range(i0, fin + 1):
        if (lado == 1 and L[j] <= stop) or (lado == -1 and H[j] >= stop):
            return lado * (stop - entrada), j - i0 + 1
        if obj is not None and ((lado == 1 and H[j] >= obj) or (lado == -1 and L[j] <= obj)):
            return lado * (obj - entrada), j - i0 + 1
    return lado * (C[fin] - entrada), fin - i0 + 1


class Datos:
    def __init__(self):
        m = cargar30()
        self.H, self.L, self.O, self.C = (m[k].to_numpy() for k in 'hloc')
        tr = pd.concat([m['h'] - m['l'], (m['h'] - m['c'].shift()).abs(), (m['l'] - m['c'].shift()).abs()], axis=1).max(axis=1)
        self.atr = tr.rolling(14).mean().shift(1).to_numpy()   # ATR de 30 m hasta la vela anterior
        ny = m.index.tz_convert('America/New_York')
        pos = {t: i for i, t in enumerate(ny)}
        dias = []
        fechas = sorted(set(ny.normalize()))
        prev = None
        for d in fechas:
            if d.weekday() >= 5:
                continue
            i930 = pos.get(d + pd.Timedelta(hours=9, minutes=30))
            i1530 = pos.get(d + pd.Timedelta(hours=15, minutes=30))
            if i930 is None or i1530 is None or i1530 - i930 != 12:
                prev = None
                continue
            i16prev = prev   # índice de la vela que abre a las 16:00 NY del día hábil anterior
            dias.append({'fecha': m.index[i930].normalize(), 'i930': i930, 'i1000': i930 + 1, 'i1530': i1530,
                         'i16prev': i16prev})
            prev = i1530 + 1 if i1530 + 1 < len(m) else None
        self.dias = dias
        # cierre del día hábil siguiente (16:00 NY) para la salida 5R48
        for a, b in zip(dias[:-1], dias[1:]):
            a['fin48'] = b['i1530']
        if dias:
            dias[-1]['fin48'] = None


def senales(D, tipo):
    out = []
    for d in D.dias:
        i = d['i930']
        if tipo == 'm30':
            r = D.C[i] / D.O[i] - 1
        else:
            if d['i16prev'] is None:
                continue
            r = D.C[i] / D.O[d['i16prev']] - 1
        if r == 0:
            continue
        out.append(dict(d, lado=1 if r > 0 else -1, r=r))
    return out


def geometria(D, s, salida, lado):
    """Devuelve (índice de entrada, entrada, riesgo, objetivo k, índice final) o None."""
    if salida == 'ult30':
        i0 = s['i1530']; ent = D.O[i0]; riesgo = D.atr[i0]; fin = i0; k = None
    else:
        i0 = s['i1000']; ent = D.O[i0]; i = s['i930']
        riesgo = ent - D.L[i] if lado == 1 else D.H[i] - ent
        k = 3.0 if salida == '3R' else 5.0
        fin = s['i1530'] if salida == '3R' else s.get('fin48')
        if fin is None:
            return None
    if not riesgo == riesgo:
        return None
    riesgo = max(riesgo, RIESGO_MIN * ent)
    return i0, ent, riesgo, k, fin


def operar(D, sen, salida, invertida=False):
    filas = []
    for s in sen:
        g = geometria(D, s, salida, s['lado'])
        if g is None:
            continue
        i0, ent, riesgo, k, fin = g
        lado = -s['lado'] if invertida else s['lado']
        pnl, velas = simular(D.H, D.L, D.C, i0, fin, lado, ent, riesgo, k)
        filas.append({'fecha': s['fecha'], 'lado': lado, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': velas / 2})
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
        'largos': int((df['lado'] == 1).sum()),
        'R_exn_largos': round(float(Rn[df['lado'] == 1].mean()), 3) if (df['lado'] == 1).any() else None,
        'R_exn_cortos': round(float(Rn[df['lado'] == -1].mean()), 3) if (df['lado'] == -1).any() else None,
        'horas_media': round(float(df['horas'].mean()), 1), 'pasa_noche_pct': round(float((df['horas'] > 7).mean() * 100), 1),
        'R_por_anio': {int(k): v for k, v in anio.items()},
    }


def azar(D, sen, salida, reps=50):
    corte = pd.Timestamp(motor.CORTE, tz='UTC')
    out = {}
    for nombre, es_m in (('muestra', True), ('validacion', False)):
        pool = [d for d in D.dias if (d['fecha'] < corte) == es_m and d.get('fin48') is not None]
        ss = [s for s in sen if (s['fecha'] < corte) == es_m]
        medias = []
        for _ in range(reps):
            rs = []
            for s in ss:
                g0 = geometria(D, s, salida, s['lado'])
                if g0 is None:
                    continue
                _, ent0, riesgo0, k, _ = g0
                d = pool[RNG.integers(len(pool))]
                if d['fecha'] == s['fecha']:
                    continue
                if salida == 'ult30':
                    i0, fin = d['i1530'], d['i1530']
                else:
                    i0 = d['i1000']; fin = d['i1530'] if salida == '3R' else d['fin48']
                ent = D.O[i0]; riesgo = riesgo0 / ent0 * ent
                pnl, _ = simular(D.H, D.L, D.C, i0, fin, s['lado'], ent, riesgo, k)
                rs.append((pnl - BROKER / 1e4 * ent) / riesgo)
            medias.append(np.mean(rs))
        out[nombre] = {'R_exness_medio': round(float(np.mean(medias)), 3), 'p95': round(float(np.percentile(medias, 95)), 3)}
    return out


def main():
    D = Datos()
    corte = pd.Timestamp(motor.CORTE, tz='UTC')
    variantes = {}
    for tipo in SENALES:
        sen = senales(D, tipo)
        for s in SALIDAS:
            df = operar(D, sen, s)
            m = df[df['fecha'] < corte]; v = df[df['fecha'] >= corte]
            variantes[f'{tipo}·{s}'] = {'sen': sen, 'df': df, 'muestra': stats(m), 'validacion_oculta': stats(v)}
    print('MUESTRA (elegir aquí):')
    for k, x in variantes.items():
        s = x['muestra']
        print(f"  {k:10s} n={s['n']} ac={s['aciertos_pct']}% RB={s['RB_medio']} R_exn={s['R_neto_exness']} t={s['t_R_exness']} bruta={s['media_bruta_pb']}pb meses+={s['meses_pos_pct']}%")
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
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b030_resultado.json')
    json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1, default=str)
    print('ELEGIDA', elegida)
    for k in ('muestra', 'validacion'):
        print(k.upper(), json.dumps({kk: vv for kk, vv in res[k].items() if kk != 'R_por_anio'}, ensure_ascii=False))
        print('   por año', res[k]['R_por_anio'])
    for k in ('muestra', 'validacion'):
        x = res['invertida'][k]; print('INVERTIDA', k, x['n'], x['aciertos_pct'], x['RB_medio'], x['R_neto_exness'], x['meses_pos_pct'])
    print('AZAR', res['azar'])
    return res


if __name__ == '__main__':
    res = main()
    v, m = res['validacion'], res['muestra']
    pasa = all(x['R_neto_exness'] > 0 and x['aciertos_pct'] > (x['equilibrio_pct'] or 100) and x['meses_pos_pct'] > 50 for x in (m, v))
    resultado = {k: res[k] for k in ('elegida', 'variantes_probadas', 'muestra', 'validacion', 'invertida', 'azar')}
    motor.registrar('B030', 'Primera media hora de EE. UU. → resto de la sesión (T4)',
                    'Señal = retorno 9:30-10:00 NY (o 16:00 previo→10:00); a favor en la última media hora (fiel) o desde las 10:00 con stop en el extremo opuesto de la primera media hora y objetivo 3R/5R.',
                    resultado, codigo='investigacion/btc/hipotesis/b030_media_hora_eeuu.py',
                    estado='en_seguimiento' if pasa else 'rechazada',
                    nota=f"{'Pasa' if pasa else 'No pasa'} el filtro (R neto Exness, aciertos > equilibrio y meses + > 50 % en los dos tramos). 6 variantes.")
    print('PASA' if pasa else 'NO PASA')
