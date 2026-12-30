"""H017: momentum intradía — el movimiento de Asia + Londres anticipa la sesión de Nueva York.

Idea (2026-12-02): en índices y bonos está documentado que el retorno de la primera parte del día
predice la última (momentum intradía). En el oro, la franja de 12-15 UTC concentra la volatilidad (H001),
así que el movimiento esperado es grande frente al costo. ¿El movimiento de 22 UTC (ayer) a 12 UTC
—Asia y Londres— marca la dirección de Nueva York (12-16 o 12-20 UTC) o del día siguiente (24 h)?
Distinta de H012 (que usaba solo la primera hora de NY, 13:30-14:30) y de H003 (ruptura del rango asiático).

Diseño (fijado antes de mirar la validación; PAXG 1 h desde 2021, lunes a viernes):
- m = log(cierre de la vela de 11 UTC / apertura de la vela de 22 UTC del día anterior).
- Señal al cierre de las 12 UTC; entrada a la apertura de la vela de 12 UTC; salida al cierre H velas después.
- Filtro de tamaño: |m| frente a los |m| de los 60 días hábiles previos (solo pasado):
  'todos', '>=p50', '>=p75'.
- Regla: 'seguir' (dirección de m) o 'revertir'.
- Rejilla: 2 reglas x H en {4, 8, 24} x 3 filtros = 18 variantes.
  Se elige UNA mirando solo la muestra (mayor t neto con 3 pb) y la validación se mira una vez.
- Azar: misma cantidad de operaciones, misma dirección y horizonte, entrando a las 12 UTC de OTROS días
  hábiles del mismo tramo (500 repeticiones). También horas al azar de otros días.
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
o, c = h1.o.values, h1.c.values
n = len(h1)
pos_de = {t: i for i, t in enumerate(h1.index)}

# Eventos: un día hábil = (índice vela 12 UTC, índice vela 22 UTC del día anterior)
filas = []
for t, i in pos_de.items():
    if t.hour != 12 or t.dayofweek >= 5:
        continue
    j = pos_de.get(t - pd.Timedelta(hours=14))           # 22 UTC del día anterior
    k = pos_de.get(t - pd.Timedelta(hours=1))            # vela de 11 UTC
    if j is None or k is None or i + 25 >= n:
        continue
    filas.append((i, np.log(c[k] / o[j])))
ev = np.array([f[0] for f in filas])
m = np.array([f[1] for f in filas])
absm = pd.Series(np.abs(m))
p50 = absm.shift(1).rolling(60, min_periods=40).quantile(0.5).values
p75 = absm.shift(1).rolling(60, min_periods=40).quantile(0.75).values
valido = ~np.isnan(p50)
en_val = h1.index[ev] >= corte
fecha_ev = h1.index[ev].normalize()


def senal(regla, filtro):
    if filtro == 'todos':
        ok = valido.copy()
    elif filtro == '>=p50':
        ok = valido & (np.abs(m) >= np.nan_to_num(p50, nan=np.inf))
    else:
        ok = valido & (np.abs(m) >= np.nan_to_num(p75, nan=np.inf))
    lado = np.sign(m).astype(int) * (1 if regla == 'seguir' else -1)
    return ok & (lado != 0), lado


def resultado(sel, lado, H):
    p = ev[sel]
    return lado[sel] * np.log(c[p + H - 1] / o[p])     # entra en la apertura de las 12, sale al cierre H velas después


def tramo(b):
    r = {'n': int(len(b))}
    if r['n'] >= 2:
        r['bruta_pb'] = round(b.mean() * 1e4, 2)
        r['t_bruta'] = _stats(b)['t']
        r['neta3'] = _stats(b - C3 / 1e4)
        r['neta_exness_pb'] = round((b.mean() - CB / 1e4) * 1e4, 2)
        r['t_exness'] = _stats(b - CB / 1e4)['t']
    return r


rejilla = []
for regla in ('seguir', 'revertir'):
    for H in (4, 8, 24):
        for filtro in ('todos', '>=p50', '>=p75'):
            sel, lado = senal(regla, filtro)
            b = resultado(sel & ~en_val, lado, H)
            t = tramo(b)
            rejilla.append({'regla': regla, 'H': H, 'filtro': filtro, 'muestra': t})
            print(f"{regla:8s} H={H:2d} {filtro:6s} muestra n={t['n']:3d} bruta={t.get('bruta_pb')} "
                  f"t3={t.get('neta3', {}).get('t')}")

elegible = [r for r in rejilla if r['muestra']['n'] >= 30]
mejor = max(elegible, key=lambda r: r['muestra']['neta3']['t'])
print('\nELEGIDA (solo muestra):', mejor['regla'], mejor['H'], mejor['filtro'])

if '--validar' not in sys.argv:
    sys.exit(0)

regla, H, filtro = mejor['regla'], mejor['H'], mejor['filtro']
sel, lado = senal(regla, filtro)
res_m, res_v = tramo(resultado(sel & ~en_val, lado, H)), tramo(resultado(sel & en_val, lado, H))
inv_m, inv_v = tramo(-resultado(sel & ~en_val, lado, H)), tramo(-resultado(sel & en_val, lado, H))

# Azar sin mirar el futuro: misma dirección y horizonte, en OTROS días hábiles del mismo tramo
rng = np.random.default_rng(17)
laboral_h = np.flatnonzero((h1.index.dayofweek < 5) & (np.arange(n) + H + 1 < n) & (np.arange(n) > 1500))


def azar(mask, modo):
    idx = np.flatnonzero(sel & mask)
    p, lados = ev[idx], lado[idx]
    real = (lados * np.log(c[p + H - 1] / o[p])).mean()
    pool = ev[valido & (en_val == mask[idx[0]])] if modo == '12utc' else \
        laboral_h[(h1.index[laboral_h] >= corte) == mask[idx[0]]]
    medias = []
    for _ in range(500):
        s = rng.choice(pool, size=len(p))
        mismo = h1.index[s].normalize() == h1.index[p].normalize()
        while mismo.any():
            s[mismo] = rng.choice(pool, size=int(mismo.sum()))
            mismo = h1.index[s].normalize() == h1.index[p].normalize()
        medias.append(np.mean(lados * np.log(c[s + H - 1] / o[s])))
    medias = np.array(medias)
    return {'azar_media_bruta_pb': round(medias.mean() * 1e4, 2),
            'azar_p95_pb': round(np.percentile(medias, 95) * 1e4, 2),
            'pct_azar_peor': round(float((medias < real).mean()) * 100, 1)}


az = {f'{tr}_{modo}': azar(msk, modo) for tr, msk in (('muestra', ~en_val), ('validacion', en_val))
      for modo in ('12utc', 'hora')}
print('MUESTRA   ', json.dumps(res_m, ensure_ascii=False))
print('VALIDACIÓN', json.dumps(res_v, ensure_ascii=False))
print('AZAR', az)
print('INVERTIDA muestra', inv_m.get('bruta_pb'), inv_m.get('neta3', {}).get('t'),
      '| validación', inv_v.get('bruta_pb'), inv_v.get('neta3', {}).get('t'))

# Por año (dentro de la elegida), para ver el régimen
anios = h1.index[ev[sel]].year
bsel = resultado(sel, lado, H)
por_anio = {int(a): {'n': int((anios == a).sum()), 'bruta_pb': round(bsel[anios == a].mean() * 1e4, 1)}
            for a in sorted(set(anios))}
print('POR AÑO', por_anio)

s_full = pd.Series(0, index=h1.index)
s_full.iloc[ev[sel] - 1] = lado[sel]          # el motor entra en la apertura de la vela siguiente (12 UTC)
res = evaluar(s_full, h1, horizonte=H)
res.update({'variantes_probadas': len(rejilla), 'elegida': {'regla': regla, 'H': H, 'filtro': filtro},
            'detalle': {'muestra': res_m, 'validacion': res_v, 'azar': az,
                        'invertida_muestra': inv_m, 'invertida_validacion': inv_v, 'por_anio': por_anio},
            'rejilla_muestra': [{'regla': r['regla'], 'H': r['H'], 'filtro': r['filtro'], 'n': r['muestra']['n'],
                                 'bruta_pb': r['muestra'].get('bruta_pb'),
                                 't3': r['muestra'].get('neta3', {}).get('t')} for r in rejilla]})
print(resumen(res))
if '--registrar' in sys.argv:
    nota = sys.argv[sys.argv.index('--registrar') + 1] if len(sys.argv) > sys.argv.index('--registrar') + 1 else ''
    print('estado:', registrar('H017', 'Momentum intradía: Asia + Londres → Nueva York',
                               'El movimiento de 22 UTC (ayer) a 12 UTC marca la dirección de 12 UTC a 16/20 UTC o 24 h; seguir o revertir, con filtro de tamaño.',
                               res, codigo='hipotesis/h017_momentum_intradia.py', nota=nota))
