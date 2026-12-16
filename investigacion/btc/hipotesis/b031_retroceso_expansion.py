"""B031 · Retroceso tras un día de expansión: entrar a favor en la mitad del rango, stop en el extremo de estructura.

Idea (continuación con stop lejano y salida de 1-2 días, sugerida por la conclusión del oro del 15-12: los objetivos
≥ 3R casi no se tocan en el mismo día). Un día UTC de expansión (rango ≥ 1,3 × ATR14 diario del día previo) que
cierra en el 25 % extremo de su rango marca una dirección. Al día siguiente (00-24 UTC) se deja una orden límite a
favor en la mitad del rango de ese día (retroceso del 50 %). Pocas señales por semana.

  Stop (2 opciones):
    'ext' = en el extremo opuesto del día de expansión (estructura lejana; riesgo = 50 % del rango).
    '75'  = en el 75 % de retroceso (riesgo = 25 % del rango).
  Salida (2 opciones): objetivo 3R o 5R, máximo 48 h desde la entrada (pasa 1-2 noches: swap).
  Si en la vela de entrada se toca también el stop, cuenta el stop; el objetivo solo desde la vela siguiente.
  En la misma vela stop y objetivo: cuenta el stop.
Variantes: 2 × 2 = 4. Se elige con la MUESTRA (R neto Exness, desempate % de meses +); la validación se mira una vez.
Azar sin mirar el futuro: la misma geometría (dirección, riesgo en %, objetivo en R, 48 h) abierta a una hora al azar
de otro día del mismo tramo. Invertida: misma entrada y riesgo, sentido contrario.
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import numpy as np, pandas as pd
import motor
motor.usar('btc')

COSTO = motor.ACTIVOS['btc']['costo_pb']
BROKER = motor.ACTIVOS['btc']['costo_broker']
RNG = np.random.default_rng(31)
EXP, EXTREMO = 1.3, 0.25
STOPS = {'ext': 1.0, '75': 0.5}      # riesgo como fracción de la distancia entrada→extremo
OBJS = {'3R': 3, '5R': 5}
H48 = 48


class Datos:
    def __init__(self):
        m = motor.cargar('1h')
        self.idx = m.index
        self.H, self.L, self.O, self.C = (m[k].to_numpy() for k in 'hloc')
        d = m.resample('1D').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
        tr = pd.concat([d.h - d.l, (d.h - d.c.shift()).abs(), (d.l - d.c.shift()).abs()], axis=1).max(axis=1)
        d['atr_prev'] = tr.rolling(14).mean().shift()
        self.d = d
        self.pos = {t: i for i, t in enumerate(m.index)}


def senales(D):
    out = []
    d = D.d
    for t, x in d.iterrows():
        if not x.atr_prev == x.atr_prev:
            continue
        rng = x.h - x.l
        if rng < EXP * x.atr_prev:
            continue
        u = (x.c - x.l) / rng
        lado = 1 if u >= 1 - EXTREMO else (-1 if u <= EXTREMO else 0)
        if lado == 0:
            continue
        i0 = D.pos.get(t + pd.Timedelta(days=1))
        if i0 is None or i0 + 24 + H48 >= len(D.C):
            continue
        out.append({'fecha': t + pd.Timedelta(days=1), 'lado': lado, 'mid': (x.h + x.l) / 2,
                    'ext': x.l if lado == 1 else x.h, 'i0': i0})
    return out


def simular(D, i_ent, lado, ent, riesgo, k, desde_misma=True):
    stop = ent - lado * riesgo; obj = ent + lado * riesgo * k
    fin = min(i_ent + H48 - 1, len(D.C) - 1)
    for j in range(i_ent, fin + 1):
        if (lado == 1 and D.L[j] <= stop) or (lado == -1 and D.H[j] >= stop):
            return lado * (stop - ent), j - i_ent + 1
        if j > i_ent and ((lado == 1 and D.H[j] >= obj) or (lado == -1 and D.L[j] <= obj)):
            return lado * (obj - ent), j - i_ent + 1
    return lado * (D.C[fin] - ent), fin - i_ent + 1


def operar(D, sen, st, ob, invertida=False):
    filas = []
    for s in sen:
        ent = s['mid']; lado = s['lado']
        riesgo = abs(ent - s['ext']) * STOPS[st]
        # orden límite en la mitad durante 24 h
        i_ent = None
        for j in range(s['i0'], s['i0'] + 24):
            if (lado == 1 and D.L[j] <= ent) or (lado == -1 and D.H[j] >= ent):
                i_ent = j; break
        if i_ent is None:
            continue
        if D.O[i_ent] * lado < ent * lado:   # abrió ya pasado el nivel: se llena en la apertura
            ent = D.O[i_ent]
        l2 = -lado if invertida else lado
        pnl, h = simular(D, i_ent, l2, ent, riesgo, OBJS[ob])
        filas.append({'fecha': D.idx[i_ent], 'lado': l2, 'ent': ent, 'riesgo': riesgo, 'pnl': pnl, 'horas': h})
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
        'R_exn_largos': round(float(Rn[df['lado'] == 1].mean()), 3) if (df['lado'] == 1).any() else None,
        'R_exn_cortos': round(float(Rn[df['lado'] == -1].mean()), 3) if (df['lado'] == -1).any() else None,
        'horas_media': round(float(df['horas'].mean()), 1), 'pasa_noche_pct': round(float((df['horas'] > 6).mean() * 100), 1),
        'R_por_anio': {int(k): v for k, v in anio.items()},
    }


def azar(D, df, ob, reps=50):
    corte = pd.Timestamp(motor.CORTE, tz='UTC')
    out = {}
    n = len(D.C) - H48 - 1
    es_m = np.array(D.idx[:n] < corte)
    pool = {True: np.where(es_m)[0], False: np.where(~es_m)[0]}
    for nombre, m in (('muestra', True), ('validacion', False)):
        sub = df[(df['fecha'] < corte) == m]
        medias = []
        for _ in range(reps):
            rs = []
            for _, s in sub.iterrows():
                j = pool[m][RNG.integers(len(pool[m]))]
                if D.idx[j].normalize() == s['fecha'].normalize():
                    continue
                ent = D.O[j]; riesgo = s['riesgo'] / s['ent'] * ent
                pnl, _ = simular(D, j, int(s['lado']), ent, riesgo, OBJS[ob])
                rs.append((pnl - BROKER / 1e4 * ent) / riesgo)
            medias.append(np.mean(rs))
        out[nombre] = {'R_exness_medio': round(float(np.mean(medias)), 3), 'p95': round(float(np.percentile(medias, 95)), 3)}
    return out


def main():
    D = Datos()
    corte = pd.Timestamp(motor.CORTE, tz='UTC')
    sen = senales(D)
    variantes = {}
    for st in STOPS:
        for ob in OBJS:
            df = operar(D, sen, st, ob)
            variantes[f'{st}·{ob}'] = {'df': df, 'muestra': stats(df[df['fecha'] < corte]),
                                       'validacion_oculta': stats(df[df['fecha'] >= corte])}
    print('MUESTRA (elegir aquí):', len(sen), 'señales')
    for k, x in variantes.items():
        s = x['muestra']
        print(f"  {k:8s} n={s['n']} ac={s['aciertos_pct']}% RB={s['RB_medio']} R_exn={s['R_neto_exness']} t={s['t_R_exness']} meses+={s['meses_pos_pct']}%")
    elegida = max(variantes, key=lambda k: (variantes[k]['muestra']['R_neto_exness'], variantes[k]['muestra']['meses_pos_pct']))
    st, ob = elegida.split('·')
    df = variantes[elegida]['df']
    inv = operar(D, sen, st, ob, invertida=True)
    res = {
        'elegida': elegida, 'variantes_probadas': len(variantes), 'senales': len(sen),
        'muestra': stats(df[df['fecha'] < corte]), 'validacion': stats(df[df['fecha'] >= corte]),
        'invertida': {'muestra': stats(inv[inv['fecha'] < corte]), 'validacion': stats(inv[inv['fecha'] >= corte])},
        'azar': azar(D, df, ob),
        'otras_variantes_muestra': {k: {kk: x['muestra'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in variantes.items()},
        'otras_variantes_validacion': {k: {kk: x['validacion_oculta'][kk] for kk in ('n', 'aciertos_pct', 'RB_medio', 'R_neto_exness', 'meses_pos_pct')} for k, x in variantes.items()},
        'ultimas_senales': [{'fecha': str(s['fecha'].date()), 'lado': s['lado'], 'entrada': round(s['mid'], 2), 'extremo': round(s['ext'], 2)} for s in sen[-3:]],
    }
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b031_resultado.json')
    json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1, default=str)
    print('ELEGIDA', elegida)
    for k in ('muestra', 'validacion'):
        print(k.upper(), json.dumps({kk: vv for kk, vv in res[k].items() if kk != 'R_por_anio'}, ensure_ascii=False))
        print('   por año', res[k]['R_por_anio'])
    for k in ('muestra', 'validacion'):
        x = res['invertida'][k]; print('INVERTIDA', k, x['n'], x['aciertos_pct'], x['RB_medio'], x['R_neto_exness'], x['meses_pos_pct'])
    print('AZAR', res['azar'])
    print('VALIDACIÓN otras', res['otras_variantes_validacion'])
    print('ÚLTIMAS', res['ultimas_senales'])
    return res


if __name__ == '__main__':
    res = main()
    v, m = res['validacion'], res['muestra']
    pasa = all(x['R_neto_exness'] > 0 and x['aciertos_pct'] > (x['equilibrio_pct'] or 100) and x['meses_pos_pct'] > 50 for x in (m, v))
    pasa = pasa and v['R_neto_exness'] > res['azar']['validacion']['p95']
    resultado = {k: res[k] for k in ('elegida', 'variantes_probadas', 'senales', 'muestra', 'validacion', 'invertida', 'azar')}
    motor.registrar('B031', 'Retroceso al 50 % tras un día de expansión (stop en estructura, 1-2 días)',
                    'Día UTC con rango ≥ 1,3 ATR14 y cierre en el 25 % extremo; al día siguiente orden límite a favor en la mitad del rango; stop en el extremo opuesto (o en el 75 %); objetivo 3R/5R, máx. 48 h.',
                    resultado, codigo='investigacion/btc/hipotesis/b031_retroceso_expansion.py',
                    estado='en_seguimiento' if pasa else 'rechazada',
                    nota=f"{'Pasa' if pasa else 'No pasa'} el filtro (R neto Exness, aciertos > equilibrio, meses + > 50 % en los dos tramos y validación > p95 del azar). 4 variantes.")
    print('PASA' if pasa else 'NO PASA')
