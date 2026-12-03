"""H018: detector de régimen por autocorrelación reciente (solo pasado), probado sobre H017 y H003 a la vez.

Idea (2026-12-03): seis pruebas (H003, H004, H010, H012, H016, H017) muestran reversión antes de 2024-07 y
continuación débil después. Si el régimen cambia despacio, la dirección que rindió en los últimos N casos
ya resueltos debería anticipar la del caso siguiente. H016 lo probó con las últimas 10 velas extremas (muy
pocas, falló); aquí se usan 60 o 120 casos y señales con movimiento esperado grande (franja de 12-20 UTC y
apertura de Londres).

Señales base (PAXG 1 h desde 2021, lunes a viernes):
- 'nyc' (base de H017): m = log(cierre 11 UTC / apertura 22 UTC de ayer). Entrada a la apertura de las 12 UTC,
  salida al cierre H velas después (H = 4 → 16 UTC, H = 8 → 20 UTC). Filtro de tamaño: todos o |m| >= p75 de
  los 60 días previos.
- 'londres' (H003): primera vela de 07-11 UTC que cierra fuera del rango 00-07 UTC; entrada a la apertura
  siguiente, salida 4 h después.
Regla adaptativa: puntaje = media del retorno "siguiendo" de los últimos N casos de la misma base cuyo cierre
ya ocurrió antes de la entrada actual. Puntaje > 0 → seguir; < 0 → revertir.
Rejilla: nyc (2 filtros x H 4/8 x N 60/120 = 8) + londres (N 60/120 = 2) = 10 variantes.
Se elige UNA en la muestra (mayor t neto con 3 pb, n >= 30) y la validación se mira una vez (--validar).
Además se informa la muestra partida en dos mitades (2021-2022 y 2023-2024H1), para no depender solo del corte.
Azar: mismas direcciones y horizonte, entrando a la misma hora de OTROS días hábiles del mismo tramo.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
import motor
from motor import cargar, evaluar, registrar, resumen, _stats

motor.usar('oro')
h1 = cargar('1h')
C3, CB = motor.ACTIVOS['oro']['costo_pb'], motor.ACTIVOS['oro']['costo_broker']
corte = pd.Timestamp(motor.CORTE, tz='UTC')
mitad = pd.Timestamp('2023-01-01', tz='UTC')
o, c, hh, ll = h1.o.values, h1.c.values, h1.h.values, h1.l.values
n = len(h1)
idx = h1.index
pos_de = {t: i for i, t in enumerate(idx)}


def base_nyc():
    ev, m = [], []
    for t, i in pos_de.items():
        if t.hour != 12 or t.dayofweek >= 5 or i + 10 >= n:
            continue
        j = pos_de.get(t - pd.Timedelta(hours=14)); k = pos_de.get(t - pd.Timedelta(hours=1))
        if j is None or k is None:
            continue
        ev.append(i); m.append(np.log(c[k] / o[j]))
    ev, m = np.array(ev), np.array(m)
    p75 = pd.Series(np.abs(m)).shift(1).rolling(60, min_periods=40).quantile(0.75).values
    return ev, np.sign(m).astype(int), np.abs(m), p75


def base_londres():
    dia = idx.normalize()
    asia = h1[idx.hour < 7].groupby(dia[idx.hour < 7]).agg(ah=('h', 'max'), al=('l', 'min'))
    x = h1.join(asia, on=dia)
    ev, lado, visto = [], [], set()
    for i in range(n - 6):
        t = idx[i]
        if t.dayofweek >= 5 or not (7 <= t.hour <= 11) or dia[i] in visto or np.isnan(x.ah.iloc[i]):
            continue
        s = 1 if c[i] > x.ah.iloc[i] else (-1 if c[i] < x.al.iloc[i] else 0)
        if s:
            visto.add(dia[i]); ev.append(i + 1); lado.append(s)    # entra en la apertura de la vela siguiente
    return np.array(ev), np.array(lado)


def ret_seguir(ev, lado, H):
    return lado * np.log(c[ev + H - 1] / o[ev])


def adaptativa(ev, lado, H, N, sel):
    """Lado a operar en cada evento de sel, usando solo casos anteriores ya cerrados (de la misma base y filtro)."""
    r = ret_seguir(ev, lado, H)
    fin = ev + H - 1
    elegidos = np.flatnonzero(sel)
    out = np.zeros(len(ev), dtype=int)
    for a, k in enumerate(elegidos):
        prev = elegidos[:a]
        prev = prev[fin[prev] < ev[k]][-N:]
        if len(prev) < N:
            continue
        sc = r[prev].mean()
        out[k] = lado[k] * (1 if sc > 0 else -1)
    return out


def tramo(b):
    r = {'n': int(len(b))}
    if r['n'] >= 2:
        r['bruta_pb'] = round(b.mean() * 1e4, 2)
        r['t_bruta'] = _stats(b)['t']
        r['neta3'] = _stats(b - C3 / 1e4)
        r['neta_exness_pb'] = round((b.mean() - CB / 1e4) * 1e4, 2)
        r['t_exness'] = _stats(b - CB / 1e4)['t']
        r['aciertos_pct'] = round(float((b > 0).mean()) * 100, 1)
    return r


ev_n, lado_n, absm, p75 = base_nyc()
ev_l, lado_l = base_londres()
variantes = []
for filtro in ('todos', '>=p75'):
    sel = ~np.isnan(p75) if filtro == 'todos' else (~np.isnan(p75) & (absm >= np.nan_to_num(p75, nan=np.inf)))
    sel &= lado_n != 0
    for H in (4, 8):
        for N in (60, 120):
            variantes.append({'base': 'nyc', 'filtro': filtro, 'H': H, 'N': N, 'ev': ev_n, 'lado_op': adaptativa(ev_n, lado_n, H, N, sel)})
for N in (60, 120):
    variantes.append({'base': 'londres', 'filtro': '-', 'H': 4, 'N': N, 'ev': ev_l,
                      'lado_op': adaptativa(ev_l, lado_l, 4, N, np.ones(len(ev_l), bool))})


def partes(v, invertir=False):
    ev, lo = v['ev'], v['lado_op']
    k = lo != 0
    b = lo[k] * np.log(c[ev[k] + v['H'] - 1] / o[ev[k]]) * (-1 if invertir else 1)
    t = idx[ev[k]]
    return b, t


for v in variantes:
    b, t = partes(v)
    v['muestra'] = tramo(b[t < corte])
    print(f"{v['base']:7s} {v['filtro']:6s} H={v['H']} N={v['N']:3d} muestra n={v['muestra']['n']:4d} "
          f"bruta={v['muestra'].get('bruta_pb')} t3={v['muestra'].get('neta3', {}).get('t')}")

mejor = max([v for v in variantes if v['muestra']['n'] >= 30], key=lambda v: v['muestra']['neta3']['t'])
print('\nELEGIDA (solo muestra):', mejor['base'], mejor['filtro'], mejor['H'], mejor['N'])
b, t = partes(mejor)
print('Mitades de la muestra:', tramo(b[t < mitad]).get('bruta_pb'), tramo(b[(t >= mitad) & (t < corte)]).get('bruta_pb'))

if '--validar' not in sys.argv:
    sys.exit(0)

v = mejor
H = v['H']
res_m, res_v = tramo(b[t < corte]), tramo(b[t >= corte])
bi, _ = partes(v, invertir=True)
inv_m, inv_v = tramo(bi[t < corte]), tramo(bi[t >= corte])
mit = {'2021-2022': tramo(b[t < mitad]), '2023-2024H1': tramo(b[(t >= mitad) & (t < corte)])}
# fracción de días en que la regla eligió "seguir"
ev_k = v['ev'][v['lado_op'] != 0]
base_lado = (lado_n if v['base'] == 'nyc' else lado_l)[v['lado_op'] != 0]
seguir = (v['lado_op'][v['lado_op'] != 0] == base_lado)
frac_seguir = {'muestra': round(float(seguir[t < corte].mean()) * 100, 1), 'validacion': round(float(seguir[t >= corte].mean()) * 100, 1)}

rng = np.random.default_rng(18)
lados_op = v['lado_op'][v['lado_op'] != 0]
hora = idx[ev_k].hour.values
laboral = np.flatnonzero((idx.dayofweek < 5) & (np.arange(n) + H + 1 < n) & (np.arange(n) > 1500))


def azar(mask):
    p, lados = ev_k[mask], lados_op[mask]
    real = (lados * np.log(c[p + H - 1] / o[p])).mean()
    en_v = idx[laboral] >= corte
    pool = {hr: laboral[(idx[laboral].hour == hr) & (en_v == (idx[p[0]] >= corte))] for hr in set(hora[mask])}
    medias = []
    for _ in range(500):
        s = np.array([rng.choice(pool[idx[q].hour]) for q in p])
        mismo = idx[s].normalize() == idx[p].normalize()
        while mismo.any():
            for z in np.flatnonzero(mismo):
                s[z] = rng.choice(pool[idx[p[z]].hour])
            mismo = idx[s].normalize() == idx[p].normalize()
        medias.append(np.mean(lados * np.log(c[s + H - 1] / o[s])))
    medias = np.array(medias)
    return {'azar_media_bruta_pb': round(medias.mean() * 1e4, 2), 'azar_p95_pb': round(np.percentile(medias, 95) * 1e4, 2),
            'pct_azar_peor': round(float((medias < real).mean()) * 100, 1)}


az = {'muestra': azar(t < corte), 'validacion': azar(t >= corte)}
por_anio = {int(a): {'n': int((t.year == a).sum()), 'bruta_pb': round(b[t.year == a].mean() * 1e4, 1),
                     'pct_seguir': round(float(seguir[t.year == a].mean()) * 100)} for a in sorted(set(t.year))}
print('MUESTRA   ', json.dumps(res_m, ensure_ascii=False))
print('VALIDACIÓN', json.dumps(res_v, ensure_ascii=False))
print('MITADES', {k: (x.get('bruta_pb'), x.get('neta3', {}).get('t')) for k, x in mit.items()})
print('AZAR', az)
print('INVERTIDA muestra', inv_m.get('bruta_pb'), inv_m.get('neta3', {}).get('t'), '| validación', inv_v.get('bruta_pb'), inv_v.get('neta3', {}).get('t'))
print('% SEGUIR', frac_seguir)
print('POR AÑO', por_anio)

s_full = pd.Series(0, index=idx)
s_full.iloc[ev_k - 1] = lados_op
res = evaluar(s_full, h1, horizonte=H)
res.update({'variantes_probadas': len(variantes),
            'elegida': {'base': v['base'], 'filtro': v['filtro'], 'H': H, 'N': v['N']},
            'detalle': {'muestra': res_m, 'validacion': res_v, 'mitades_muestra': mit, 'azar': az,
                        'invertida_muestra': inv_m, 'invertida_validacion': inv_v, 'pct_seguir': frac_seguir, 'por_anio': por_anio},
            'rejilla_muestra': [{'base': x['base'], 'filtro': x['filtro'], 'H': x['H'], 'N': x['N'], 'n': x['muestra']['n'],
                                 'bruta_pb': x['muestra'].get('bruta_pb'), 't3': x['muestra'].get('neta3', {}).get('t')} for x in variantes]})
print(resumen(res))
if '--registrar' in sys.argv:
    k = sys.argv.index('--registrar')
    nota = sys.argv[k + 1] if len(sys.argv) > k + 1 else ''
    print('estado:', registrar('H018', 'Detector de régimen por autocorrelación reciente (sobre H017 y H003)',
                               'Seguir o revertir la señal base según lo que rindió "seguir" en los últimos N casos ya cerrados (N 60/120).',
                               res, codigo='hipotesis/h018_detector_autocorrelacion.py', nota=nota))
