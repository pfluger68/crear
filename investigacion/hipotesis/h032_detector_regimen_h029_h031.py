"""H032: el detector de régimen de H018 aplicado a H029 y H031 (oro).

Idea (2026-12-22, pedido del usuario): H029 (retroceso a la EMA 20 de 1 h) y H031 (ruptura de volatilidad de
Williams) pierden en 2021-24 y ganan desde 2024-07. H018 se adapta al régimen mirando lo que rindió "seguir" en los
últimos casos ya cerrados. Aquí se aplica ese detector, SIN tocar las reglas base (variantes elegidas el 18-12 y el
21-12: H029 ema·3R·24h; H031 00h·k0,8·stop en la apertura·3R).
- Detector: media del R bruto de la regla base en sus últimas N operaciones ya cerradas antes de la entrada actual
  (se considera cerrada 24 h después de entrar, el máximo de las dos reglas: no mira el futuro). Calentamiento con
  las operaciones desde 2021; solo se cuentan las operaciones con el detector ya lleno.
- Modos: "apagar" (operar la regla base solo si la media > 0; si no, no operar) o "invertir" (como H018: base si la
  media > 0, señal invertida con la misma distancia de stop y objetivo si no).
- N = 30, 60 o 120. Rejilla: 2 reglas x 2 modos x 3 N = 12 variantes. Se elige UNA por regla mirando solo la muestra
  (2021-01 -> 2024-06) por R medio neto Exness con n >= 30; la validación se mira una vez (--validar).
- Azar: detector al azar (misma fracción de casos operados / invertidos, sorteada entre las mismas operaciones,
  200 repeticiones). Detector invertido: hacer lo contrario de lo que dice el detector.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import motor
from h026_swing_tendencia5_estructura import stats, CB
import h029_continuacion_retroceso_ema20 as h29
import h031_ruptura_volatilidad_williams as h31

CORTE = pd.Timestamp(motor.CORTE, tz='UTC')


def base_h029():
    x = h29.preparar('oro')
    H, L, C = (x[k].to_numpy() for k in 'hlc')
    ops = h29.operaciones(x, 'ema', '3R', 24, 'oro')
    inv = [h29.simular(H, L, C, int(r.i), -int(r.lado), r.ent, r.riesgo, '3R', 24)[0] / r.riesgo for r in ops.itertuples()]
    return pd.DataFrame({'t': ops.fecha, 'R': ops.pnl / ops.riesgo, 'Rinv': inv, 'riesgo_pb': ops.stop_pb})


def base_h031():
    ev = h31.EV
    ops = h31.operaciones(ev, 0, 0.8, 'apertura', '3R')
    inv = h31.operaciones(ev, 0, 0.8, 'apertura', '3R', invertir=True)
    return pd.DataFrame({'t': ops.t, 'R': ops.R, 'Rinv': inv.R.values, 'riesgo_pb': ops.riesgo_pb})


def detector(b, N):
    """Media del R bruto de las últimas N operaciones base cerradas (entrada + 24 h) antes de cada entrada."""
    t = pd.DatetimeIndex(b.t).values
    cierre = t + np.timedelta64(24, 'h')
    R = b.R.values
    med = np.full(len(b), np.nan)
    for k in range(len(b)):
        cerradas = np.where(cierre[:k] <= t[k])[0]
        if len(cerradas) >= N:
            med[k] = R[cerradas[-N:]].mean()
    return med


def aplicar(b, med, modo, contrario=False):
    ok = ~np.isnan(med)
    on = med > 0
    if contrario:
        on = ~on
    d = b[ok].copy(); on = on[ok]
    if modo == 'apagar':
        d = d[on]
    else:
        d['R'] = np.where(on, d.R, d.Rinv)
    return d[['t', 'R', 'riesgo_pb']]


def azar(b, med, modo, op_real, rep=200, semilla=32):
    rng = np.random.default_rng(semilla)
    d = b[~np.isnan(med)]
    frac = float(np.mean(med[~np.isnan(med)] > 0))
    Rn_b = (d.R - CB / d.riesgo_pb).values; Rn_i = (d.Rinv - CB / d.riesgo_pb).values
    medias = []
    for _ in range(rep):
        on = rng.random(len(d)) < frac
        medias.append(Rn_b[on].mean() if modo == 'apagar' else np.where(on, Rn_b, Rn_i).mean())
    return {'R_medio_neto_azar': round(float(np.mean(medias)), 3), 'p95_azar': round(float(np.percentile(medias, 95)), 3),
            'frac_on': round(frac, 2)}


def semanas(d):
    return max(1.0, (d.t.max() - d.t.min()).days / 7)


def tramo(d, val):
    return d[d.t >= CORTE] if val else d[d.t < CORTE]


if __name__ == '__main__':
    validar = '--validar' in sys.argv
    bases = {'H029': base_h029(), 'H031': base_h031()}
    res = {'variantes_probadas': 12}
    for regla, b in bases.items():
        b = b.sort_values('t').reset_index(drop=True)
        meds = {N: detector(b, N) for N in (30, 60, 120)}
        tabla = {}
        for modo in ('apagar', 'invertir'):
            for N in (30, 60, 120):
                d = tramo(aplicar(b, meds[N], modo), False)
                st = stats(d, semanas(d))
                tabla[f'{modo}|N{N}'] = st
                print(f"{regla} {modo:8s} N={N:3d} n={st['n']:4d} /sem={st.get('por_semana')} ac={st.get('aciertos_pct')} "
                      f"R:B={st.get('rb_medio')} Rneto={st.get('R_medio_neto_exness')} t={st.get('t_neto_exness')} meses+={st.get('meses_positivos_pct')}")
        sb = tramo(b, False); st0 = stats(sb, semanas(sb))
        print(f"{regla} base (sin detector) muestra: n={st0['n']} Rneto={st0['R_medio_neto_exness']} meses+={st0['meses_positivos_pct']}")
        eleg = max([k for k in tabla if tabla[k]['n'] >= 30], key=lambda k: tabla[k]['R_medio_neto_exness'])
        print(regla, 'elegida en la muestra:', eleg)
        r = {'elegida': eleg, 'muestra_todas': tabla}
        if validar:
            modo, N = eleg.split('|'); N = int(N[1:]); med = meds[N]
            for nom, val in (('muestra', False), ('validacion', True)):
                mask = (b.t >= CORTE) if val else (b.t < CORTE)
                bb, mm = b[mask.values].reset_index(drop=True), med[mask.values]
                d = aplicar(bb, mm, modo)
                r[nom] = stats(d, semanas(d))
                r[nom].update(azar(bb, mm, modo, d))
                dc = aplicar(bb, mm, modo, contrario=True)
                r[nom]['detector_invertido'] = stats(dc, semanas(dc))
                bs = bb[~np.isnan(mm)][['t', 'R', 'riesgo_pb']]
                r[nom]['base_sin_detector'] = stats(bs, semanas(bs))
                yr = pd.Series(d.R.values - CB / d.riesgo_pb.values, index=pd.DatetimeIndex(d.t).year)
                r[nom]['R_neto_por_anio'] = {int(k): round(float(v), 3) for k, v in yr.groupby(level=0).mean().items()}
                print(regla, nom, json.dumps(r[nom], ensure_ascii=False))
        res[regla] = r
    if validar:
        json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h032_resultado.json'), 'w'),
                  ensure_ascii=False, indent=1)
