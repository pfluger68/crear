"""H016: reacción a velas horarias extremas, con filtro de régimen adaptativo.

Idea (2026-12-01): una vela de 1 h muy grande (dato de EE. UU., noticia) mueve mucho frente al costo.
¿Lo que sigue es continuación o reversión? Como el oro cambió de régimen en 2024 (H003/H004),
además de "seguir" y "revertir" fijos se prueba un filtro adaptativo que no conoce la fecha del cambio:
seguir si las últimas K velas extremas YA TERMINADAS rindieron a favor del movimiento, revertir si no.

Diseño (fijado antes de mirar la validación; PAXG 1 h desde 2021, días laborables):
- z = retorno de la vela / desviación típica de los retornos de las 720 h anteriores (solo pasado).
- Vela extrema: |z| >= umbral. Entrada a la apertura de la vela siguiente; salida al cierre H velas después.
- Reglas: 'seguir' (dirección de la vela), 'revertir' (contraria), 'adaptativa' (K = 10 eventos previos
  cuyo resultado ya se conocía en el momento de la señal).
- Rejilla: 3 reglas x H en {4, 12, 24} x umbral en {3, 4} = 18 variantes.
  Se elige UNA mirando solo la muestra (mayor t neto con 3 pb) y la validación se mira una vez.
- Azar: misma cantidad de operaciones, misma dirección y horizonte, en horas al azar de OTROS días
  laborables del mismo tramo (500 repeticiones).
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
import motor
from motor import cargar, evaluar, registrar, resumen, _stats, _no_solapar

motor.usar('oro')
h1 = cargar('1h')
C3, CB = motor.ACTIVOS['oro']['costo_pb'], motor.ACTIVOS['oro']['costo_broker']
corte = pd.Timestamp(motor.CORTE, tz='UTC')
o, c = h1.o.values, h1.c.values
n = len(h1)
ret = np.log(h1.c / h1.c.shift(1))
sd = ret.shift(1).rolling(720, min_periods=360).std()
z = (ret / sd).values
laboral = (h1.index.dayofweek < 5)
fecha = h1.index.normalize().values
en_val = (h1.index >= corte)


def senal(regla, H, umbral, K=10):
    ev = np.flatnonzero((np.abs(np.nan_to_num(z)) >= umbral) & laboral)
    ev = ev[ev + H + 1 < n]
    lado_mov = np.sign(z[ev]).astype(int)
    seguir_r = lado_mov * np.log(c[ev + H] / o[ev + 1])   # resultado de seguir cada evento
    fin = ev + H                                          # vela en que se conoce el resultado
    s = np.zeros(n, dtype=int)
    for k, i in enumerate(ev):
        if regla == 'seguir':
            s[i] = lado_mov[k]
        elif regla == 'revertir':
            s[i] = -lado_mov[k]
        else:
            previos = seguir_r[:k][fin[:k] < i][-K:]
            if len(previos) < K:
                continue
            s[i] = lado_mov[k] if previos.mean() > 0 else -lado_mov[k]
    return s


def operaciones(s, H):
    pos = np.flatnonzero(s != 0)
    pos = pos[pos + H + 1 < n]
    pos = _no_solapar(pos, H)
    bruto = s[pos] * np.log(c[pos + H] / o[pos + 1])
    return pos, bruto


def tramo(bruto, m):
    b = bruto[m]
    r = {'n': int(m.sum())}
    if r['n'] >= 2:
        r['bruta_pb'] = round(b.mean() * 1e4, 2)
        r['neta3'] = _stats(b - C3 / 1e4)
        r['neta_exness_pb'] = round((b.mean() - CB / 1e4) * 1e4, 2)
        r['t_exness'] = _stats(b - CB / 1e4)['t']
    return r


rejilla = []
for regla in ('seguir', 'revertir', 'adaptativa'):
    for H in (4, 12, 24):
        for u in (3, 4):
            s = senal(regla, H, u)
            pos, bruto = operaciones(s, H)
            m = ~en_val[pos]
            t = tramo(bruto, m)
            rejilla.append({'regla': regla, 'H': H, 'umbral': u, 'muestra': t})
            print(f"{regla:10s} H={H:2d} u={u}  muestra n={t['n']:3d} bruta={t.get('bruta_pb')} "
                  f"t3={t.get('neta3', {}).get('t')}")

# Elección SOLO con la muestra
elegible = [r for r in rejilla if r['muestra']['n'] >= 30]
mejor = max(elegible, key=lambda r: r['muestra']['neta3']['t'])
print('\nELEGIDA (solo muestra):', mejor['regla'], mejor['H'], mejor['umbral'])

# Validación una vez: la elegida y su invertida
s = senal(mejor['regla'], mejor['H'], mejor['umbral'])
H = mejor['H']
pos, bruto = operaciones(s, H)
mv = en_val[pos]
res_v = tramo(bruto, mv)
res_m = tramo(bruto, ~mv)
inv_v = tramo(-bruto, mv)
inv_m = tramo(-bruto, ~mv)

# Azar: horas al azar de otros días laborables del mismo tramo, misma dirección y horizonte
rng = np.random.default_rng(16)
cand = np.flatnonzero(laboral & (np.arange(n) + H + 1 < n) & (np.arange(n) > 720))
def azar(mask_tramo):
    p = pos[mask_tramo]
    lados = s[p]
    pool = cand[en_val[cand] == en_val[p[0]]] if len(p) else cand
    medias = []
    for _ in range(500):
        sel = rng.choice(pool, size=len(p))
        mismo = fecha[sel] == fecha[p]
        while mismo.any():
            sel[mismo] = rng.choice(pool, size=int(mismo.sum()))
            mismo = fecha[sel] == fecha[p]
        medias.append(np.mean(lados * np.log(c[sel + H] / o[sel + 1])))
    medias = np.array(medias)
    real = bruto[mask_tramo].mean()
    return {'azar_media_bruta_pb': round(medias.mean() * 1e4, 2),
            'azar_p95_pb': round(np.percentile(medias, 95) * 1e4, 2),
            'pct_azar_peor': round(float((medias < real).mean()) * 100, 1)}

az_m, az_v = azar(~mv), azar(mv)
print('MUESTRA   ', json.dumps(res_m, ensure_ascii=False), az_m)
print('VALIDACIÓN', json.dumps(res_v, ensure_ascii=False), az_v)
print('INVERTIDA muestra', inv_m.get('bruta_pb'), inv_m.get('neta3', {}).get('t'),
      '| validación', inv_v.get('bruta_pb'), inv_v.get('neta3', {}).get('t'))

# Registro con el motor (neta 3 pb) + detalle
res = evaluar(pd.Series(s, index=h1.index), h1, horizonte=H)
res.update({'variantes_probadas': len(rejilla), 'elegida': {k: mejor[k] for k in ('regla', 'H', 'umbral')},
            'detalle': {'muestra': res_m, 'validacion': res_v, 'azar_muestra': az_m, 'azar_validacion': az_v,
                        'invertida_muestra': inv_m, 'invertida_validacion': inv_v},
            'rejilla_muestra': [{'regla': r['regla'], 'H': r['H'], 'umbral': r['umbral'], 'n': r['muestra']['n'],
                                 'bruta_pb': r['muestra'].get('bruta_pb'),
                                 't3': r['muestra'].get('neta3', {}).get('t')} for r in rejilla]})
print(resumen(res))
if '--registrar' in sys.argv:
    nota = sys.argv[sys.argv.index('--registrar') + 1] if len(sys.argv) > sys.argv.index('--registrar') + 1 else ''
    print('estado:', registrar('H016', 'Velas horarias extremas (seguir/revertir/adaptativa)',
                               'Tras una vela de 1 h con |z|>=3-4, seguir, revertir o decidir según las últimas 10 velas extremas ya resueltas.',
                               res, codigo='hipotesis/h016_velas_extremas.py', nota=nota))
