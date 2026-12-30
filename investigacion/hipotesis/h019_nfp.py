"""H019: el oro alrededor del informe de empleo de EE. UU. (NFP).

Idea (2026-12-04, día de NFP): el dato de empleo mueve el oro mucho más que una hora normal, así que el
movimiento esperado es grande frente al costo. ¿La reacción de la primera(s) hora(s) continúa o revierte?

Fechas: regla de la BLS (tercer viernes tras la semana que contiene el día 12; si es feriado, el jueves
anterior), con las excepciones del cierre del gobierno de 2025. Hora: 8:30 de Nueva York = 12:30 UTC en
horario de verano de EE. UU. y 13:30 UTC en invierno. En velas de 1 h la publicación cae dentro de la vela T0
(12 o 13 UTC). Comprobación sin mirar retornos: el rango de la vela T0 frente a la mediana de esa hora en los
20 días hábiles previos (debe ser claramente mayor si las fechas están bien).

Señal (PAXG 1 h desde 2021): reacción r = log(cierre de T0+k-1 / apertura de T0), k = 1 o 2 velas.
Entrada a la apertura de T0+k, siguiendo o revirtiendo r; salida al cierre H velas después (H = 2, 6, 24).
Rejilla: 2 (k) x 3 (H) x 2 (seguir/revertir) = 12 variantes. Se elige UNA en la muestra (mayor t neto con
3 pb) y la validación se mira una vez.
Azar: mismas direcciones y horizonte, entrando a la misma hora UTC de OTROS días hábiles (no NFP) del mismo
tramo; 1000 sorteos.
"""
import sys, os, json, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
import motor
from motor import cargar, evaluar, registrar, resumen, _stats

motor.usar('oro')
h1 = cargar('1h')
C3, CB = motor.ACTIVOS['oro']['costo_pb'], motor.ACTIVOS['oro']['costo_broker']
corte = pd.Timestamp(motor.CORTE, tz='UTC')
o, c, hh, ll = h1.o.values, h1.c.values, h1.h.values, h1.l.values
idx = h1.index
pos_de = {t: i for i, t in enumerate(idx)}

FERIADOS = {dt.date(2020, 7, 3), dt.date(2025, 7, 4), dt.date(2026, 7, 3)}
# Cierre del gobierno de 2025: no hubo informe el 3-10 ni el 7-11; septiembre salió el jueves 20-11 y
# octubre/noviembre el martes 16-12.
QUITAR = {dt.date(2025, 10, 3), dt.date(2025, 11, 7), dt.date(2025, 12, 5)}
AGREGAR = {dt.date(2025, 11, 20), dt.date(2025, 12, 16)}


def fecha_nfp(anio, mes):
    """Mes de referencia (anio, mes) -> fecha de publicación."""
    d12 = dt.date(anio, mes, 12)
    sabado = d12 + dt.timedelta(days=(5 - d12.weekday()) % 7)
    f = sabado + dt.timedelta(days=6 + 14)  # tercer viernes después
    if f.month == 1 and f.day <= 3:  # la BLS corre la publicación de enero una semana (2021, 2025, 2026)
        f += dt.timedelta(days=7)
    while f in FERIADOS:
        f -= dt.timedelta(days=1)
    return f


def es_verano_eeuu(d):
    marzo = dt.date(d.year, 3, 8); dom2 = marzo + dt.timedelta(days=(6 - marzo.weekday()) % 7)
    nov = dt.date(d.year, 11, 1); dom1 = nov + dt.timedelta(days=(6 - nov.weekday()) % 7)
    return dom2 <= d < dom1


fechas = set()
for a in range(2020, 2027):
    for m in range(1, 13):
        fechas.add(fecha_nfp(a, m))
fechas = sorted((fechas - QUITAR) | AGREGAR)
fechas = [f for f in fechas if dt.date(2021, 1, 15) <= f <= dt.date(2026, 12, 3)]
T0 = []
for f in fechas:
    hora = 12 if es_verano_eeuu(f) else 13
    t = pd.Timestamp(f.isoformat(), tz='UTC') + pd.Timedelta(hours=hora)
    if t in pos_de:
        T0.append(pos_de[t])
T0 = np.array(T0)

# Comprobación de fechas: rango de T0 frente a la mediana de esa hora en los 20 días hábiles previos
rng_bar = np.log(hh / ll)
ratios = []
for p in T0:
    previos = [p - 24 * d for d in range(1, 29) if p - 24 * d >= 0 and idx[p - 24 * d].dayofweek < 5][:20]
    ratios.append(rng_bar[p] / np.median(rng_bar[previos]))
ratios = np.array(ratios)
print(f'NFP en datos: {len(T0)} (muestra {(idx[T0] < corte).sum()}, validación {(idx[T0] >= corte).sum()})')
print(f'rango T0 / mediana de la hora: mediana {np.median(ratios):.2f}; >1,5 en {np.mean(ratios > 1.5) * 100:.0f} %')
print('fechas con ratio < 1,2:', [str(idx[p].date()) for p, r in zip(T0, ratios) if r < 1.2])

laboral = np.flatnonzero(idx.dayofweek < 5)
nfp_dias = set(idx[T0].normalize())
no_nfp = laboral[~np.isin(idx[laboral].normalize(), list(nfp_dias))]


def casos(k, H, lado):
    p = T0[(T0 + k + H) < len(idx)]
    r = np.log(c[p + k - 1] / o[p])
    d = np.sign(r) * (1 if lado == 'seguir' else -1)
    e = p + k
    bruto = d * np.log(c[e + H - 1] / o[e])
    return e, d, bruto


def partes(e, bruto):
    out = {}
    for nom, m in (('muestra', idx[e] < corte), ('validacion', idx[e] >= corte)):
        b = bruto[m]
        s = {'n': int(m.sum()), 'bruta_pb': round(b.mean() * 1e4, 2), 'aciertos_pct': round(float((b > 0).mean()) * 100, 1)}
        for et, cst in (('neta3', C3), ('neta_exness', CB)):
            st = _stats(b - cst / 1e4)
            s[et] = {'media_pb': st.get('media_pb'), 't': st.get('t'), 'p': st.get('p')}
        out[nom] = s
    return out


variantes = []
for k in (1, 2):
    for H in (2, 6, 24):
        for lado in ('seguir', 'revertir'):
            e, d, b = casos(k, H, lado)
            variantes.append({'k': k, 'H': H, 'lado': lado, **partes(e, b)})

print('\nREJILLA (solo muestra):')
for v in variantes:
    m = v['muestra']
    print(f"  k={v['k']} H={v['H']:>2} {v['lado']:8s} n={m['n']} bruta {m['bruta_pb']:+7.1f} pb  t3 {m['neta3']['t']:+.2f}")
# |reacción| media, para saber si el movimiento es grande frente al costo
for k in (1, 2):
    r = np.abs(np.log(c[T0 + k - 1] / o[T0])) * 1e4
    print(f'|reacción| k={k}: media {r.mean():.0f} pb, mediana {np.median(r):.0f} pb')

elegida = max(variantes, key=lambda v: v['muestra']['neta3']['t'])
k, H, lado = elegida['k'], elegida['H'], elegida['lado']
print('\nELEGIDA en muestra:', k, H, lado)

if '--validar' not in sys.argv:
    sys.exit()

e, d, b = casos(k, H, lado)
res_p = partes(e, b)
inv = partes(e, -b)
rng = np.random.default_rng(19)


def azar(m):
    ee, dd = e[m], d[m]
    real = (dd * np.log(c[ee + H - 1] / o[ee])).mean()
    en_v = idx[no_nfp] >= corte
    pool = {hr: no_nfp[(idx[no_nfp].hour == hr) & (en_v == (idx[ee[0]] >= corte)) & (no_nfp + H < len(idx))]
            for hr in set(idx[ee].hour)}
    medias = np.array([np.mean(dd * np.log(c[(s := np.array([rng.choice(pool[idx[q].hour]) for q in ee])) + H - 1] / o[s]))
                       for _ in range(1000)])
    return {'azar_media_bruta_pb': round(medias.mean() * 1e4, 2), 'azar_p95_pb': round(np.percentile(medias, 95) * 1e4, 2),
            'pct_azar_peor': round(float((medias < real).mean()) * 100, 1)}


az = {'muestra': azar(idx[e] < corte), 'validacion': azar(idx[e] >= corte)}
por_anio = {int(a): {'n': int((idx[e].year == a).sum()), 'bruta_pb': round(b[idx[e].year == a].mean() * 1e4, 1)}
            for a in sorted(set(idx[e].year))}
print('MUESTRA   ', json.dumps(res_p['muestra'], ensure_ascii=False))
print('VALIDACIÓN', json.dumps(res_p['validacion'], ensure_ascii=False))
print('INVERTIDA', {t: (inv[t]['bruta_pb'], inv[t]['neta3']['t']) for t in inv})
print('AZAR', az)
print('POR AÑO', por_anio)

s_full = pd.Series(0, index=idx)
s_full.iloc[e - 1] = d.astype(int)
res = evaluar(s_full, h1, horizonte=H)
res.update({'variantes_probadas': len(variantes), 'elegida': {'k': k, 'H': H, 'lado': lado},
            'comprobacion_fechas': {'n': int(len(T0)), 'ratio_rango_mediana': round(float(np.median(ratios)), 2)},
            'detalle': {**res_p, 'invertida': inv, 'azar': az, 'por_anio': por_anio},
            'rejilla_muestra': [{'k': v['k'], 'H': v['H'], 'lado': v['lado'], 'n': v['muestra']['n'],
                                 'bruta_pb': v['muestra']['bruta_pb'], 't3': v['muestra']['neta3']['t']} for v in variantes]})
print(resumen(res))
if '--registrar' in sys.argv:
    i = sys.argv.index('--registrar')
    nota = sys.argv[i + 1] if len(sys.argv) > i + 1 else ''
    print('estado:', registrar('H019', 'Reacción del oro al informe de empleo (NFP): seguir o revertir',
                               'Tras la primera o dos primeras horas desde la publicación del NFP (12:30/13:30 UTC), seguir o '
                               'revertir la reacción durante 2, 6 o 24 h.', res, codigo='hipotesis/h019_nfp.py', nota=nota))
