"""Resultados en vivo de las operaciones del plan diario, por nota (A, B y C), desde que existen las notas (30-11-2026).

Para cada plan publicado (el último que se publicó cada día) mide qué pasó con cada operación en las 24 h
siguientes a su publicación, con dos formas de entrar:
- rechazo: la regla del plan. Una vela de 15 m toca la zona y cierra rechazándola (del lado bueno de la entrada,
  vela a favor o mecha de al menos la mitad del rango); se entra en la apertura siguiente. Si antes toca el stop,
  no hay operación.
- orden: orden pendiente en el precio de entrada (se activa al tocarlo, sin esperar el rechazo).
Salida: stop o TP1 (si los dos caen en la misma vela, cuenta el stop). Si a las 48 h sigue abierta se cierra
al precio de ese momento ("tiempo"); si todavía no pasaron 48 h, queda "abierta" con su resultado actual.
Resultado en R (veces lo arriesgado), antes de costos (en Exness el costo es ≈ 0,02 R).

Precios: oro de Hyperliquid (el que muestra Atalaya, igual a Exness en centavos) y BTC/USDT de Binance.
Los planes salen del historial de git y se archivan en investigacion/planes/<activo>/AAAA-MM-DD.json.
Salida: atalaya/resultados-oro.json o atalaya/resultados-btc.json (los muestra atalaya/resultados.html).
Uso: python3 investigacion/resultados_plan.py [oro|btc]
"""
import json, os, subprocess, sys, time, urllib.request
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(BASE)
DESDE = '2026-11-30'
MAX_H = 48
CFG = {'oro': {'json': 'plan-oro.json', 'nombre': 'Oro (XAU/USD)'}, 'btc': {'json': 'plan-btc.json', 'nombre': 'BTC/USDT'}}


def pedir(url, datos=None):
    req = urllib.request.Request(url, data=datos, headers={'User-Agent': 'atalaya', **({'Content-Type': 'application/json'} if datos else {})})
    for k in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except Exception:
            if k == 2:
                raise
            time.sleep(2 * (k + 1))


def velas_15m(activo, desde_ms):
    """[(t_ms, o, h, l, c)] de 15 m desde desde_ms hasta ahora."""
    out, t = [], desde_ms
    ahora = int(time.time() * 1000)
    if activo == 'oro':
        while t < ahora:
            fin = min(ahora, t + 4000 * 900_000)
            d = pedir('https://api.hyperliquid.xyz/info', json.dumps({'type': 'candleSnapshot', 'req': {'coin': 'xyz:GOLD', 'interval': '15m', 'startTime': t, 'endTime': fin}}).encode())
            out += [(int(x['t']), float(x['o']), float(x['h']), float(x['l']), float(x['c'])) for x in d]
            t = fin + 1
    else:
        while True:
            d = pedir(f'https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=15m&startTime={t}&limit=1000')
            out += [(int(x[0]), *map(float, x[1:5])) for x in d]
            if len(d) < 1000:
                break
            t = int(d[-1][0]) + 1
    vistos, res = set(), []
    for v in sorted(out):
        if v[0] not in vistos:
            vistos.add(v[0]); res.append(v)
    return res


def planes(activo):
    """El último plan publicado de cada día (con notas), del historial de git más el archivo."""
    archivo = os.path.join(BASE, 'planes', activo)
    os.makedirs(archivo, exist_ok=True)
    ruta = 'atalaya/' + CFG[activo]['json']
    por_fecha = {}
    for f in os.listdir(archivo):
        if f.endswith('.json'):
            p = json.load(open(os.path.join(archivo, f)))
            por_fecha[p['fecha']] = p
    try:
        log = subprocess.run(['git', '-C', RAIZ, 'log', '--format=%H', '--', ruta], capture_output=True, text=True, check=True).stdout.split()
    except Exception:
        log = []
    vistos_git = set()
    for h in log:  # del más nuevo al más viejo: el primero de cada fecha es el último publicado ese día
        try:
            p = json.loads(subprocess.run(['git', '-C', RAIZ, 'show', f'{h}:{ruta}'], capture_output=True, text=True, check=True).stdout)
        except Exception:
            continue
        if p['fecha'] in vistos_git:
            continue
        vistos_git.add(p['fecha'])
        if p['fecha'] >= DESDE and any('calificacion' in o for o in p.get('operaciones', [])):
            por_fecha[p['fecha']] = p
    actual = json.load(open(os.path.join(RAIZ, ruta)))
    if actual['fecha'] >= DESDE:
        por_fecha[actual['fecha']] = actual
    for fecha, p in por_fecha.items():
        json.dump(p, open(os.path.join(archivo, fecha + '.json'), 'w'), ensure_ascii=False, indent=1)
    return [por_fecha[k] for k in sorted(por_fecha)]


def iso(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime('%Y-%m-%dT%H:%MZ')


def gestionar(lado, px, sl, tp, vs, i0, ahora):
    """Desde la vela i0 (ya dentro). Devuelve dict con resultado, salida, hora y R."""
    riesgo = abs(px - sl)
    r = lambda x: round(((x - px) if lado == 'compra' else (px - x)) / riesgo, 2)
    limite = vs[i0][0] + MAX_H * 3600_000
    for j in range(i0, len(vs)):
        t, o, h, l, c = vs[j]
        if t >= limite:
            return {'resultado': 'tiempo', 'salida': vs[j - 1][4], 'hora_salida': iso(t), 'r': r(vs[j - 1][4])}
        if (l <= sl) if lado == 'compra' else (h >= sl):
            return {'resultado': 'stop', 'salida': sl, 'hora_salida': iso(t), 'r': r(sl)}
        if (h >= tp) if lado == 'compra' else (l <= tp):
            return {'resultado': 'objetivo', 'salida': tp, 'hora_salida': iso(t), 'r': r(tp)}
    return {'resultado': 'abierta', 'salida': vs[-1][4], 'hora_salida': None, 'r': r(vs[-1][4])}


def medir(op, zona, vs, t0, ahora):
    lado, ent, sl, tp = op['lado'], op['entrada'], op['sl'], op['tp1']
    compra = lado == 'compra'
    idx = [k for k, v in enumerate(vs) if t0 <= v[0] < t0 + 24 * 3600_000]
    res = {}
    # orden pendiente en la entrada
    for k in idx:
        t, o, h, l, c = vs[k]
        if (l <= ent) if compra else (h >= ent):
            px = min(o, ent) if compra else max(o, ent)
            if (l <= sl) if compra else (h >= sl):  # en la vela de entrada solo se puede asegurar el stop
                res['orden'] = {'resultado': 'stop', 'entrada_real': px, 'hora_entrada': iso(t), 'salida': sl, 'hora_salida': iso(t), 'r': -1.0}
            else:
                res['orden'] = {'entrada_real': px, 'hora_entrada': iso(t), **gestionar(lado, px, sl, tp, vs, k + 1, ahora)} if k + 1 < len(vs) else \
                    {'resultado': 'abierta', 'entrada_real': px, 'hora_entrada': iso(t), 'salida': c, 'hora_salida': None, 'r': round(((c - px) if compra else (px - c)) / abs(px - sl), 2)}
            break
    # con rechazo en 15 m (la regla del plan)
    for k in idx:
        t, o, h, l, c = vs[k]
        if (l <= sl) if compra else (h >= sl):
            break
        toca = (l <= zona['hasta']) if compra else (h >= zona['desde'])
        if not toca:
            continue
        rango = (h - l) or 1e-9
        rechazo = (c > ent and (c > o or (min(o, c) - l) / rango >= 0.5)) if compra else (c < ent and (c < o or (h - max(o, c)) / rango >= 0.5))
        if rechazo:
            if k + 1 >= len(vs):
                res['rechazo'] = {'resultado': 'señal', 'detalle': 'rechazo en la última vela: entra en la próxima'}
                break
            px = vs[k + 1][1]
            if (px <= sl or px >= tp) if compra else (px >= sl or px <= tp):
                break
            res['rechazo'] = {'entrada_real': px, 'hora_entrada': iso(vs[k + 1][0]), **gestionar(lado, px, sl, tp, vs, k + 1, ahora)}
            break
    ventana_abierta = ahora < t0 + 24 * 3600_000
    for modo in ('orden', 'rechazo'):
        if modo not in res:
            res[modo] = {'resultado': 'esperando' if ventana_abierta else 'no entró'}
    return res


def main(activo):
    lista = planes(activo)
    if not lista:
        print('No hay planes con notas todavía.'); return
    t_ini = min(int(datetime.strptime(p['generado'], '%Y-%m-%dT%H:%MZ').replace(tzinfo=timezone.utc).timestamp() * 1000) for p in lista)
    vs = velas_15m(activo, t_ini - 900_000)
    ahora = vs[-1][0] + 900_000 if vs else int(time.time() * 1000)
    ops = []
    for p in lista:
        t0 = int(datetime.strptime(p['generado'], '%Y-%m-%dT%H:%MZ').replace(tzinfo=timezone.utc).timestamp() * 1000)
        t0 = (t0 // 900_000 + 1) * 900_000  # desde la primera vela completa después de publicar
        for k, op in enumerate(p['operaciones']):
            c = op.get('calificacion')
            if not c:
                continue
            zona = next((z for z in p['zonas'] if z['tipo'] == op['lado'] and z['desde'] <= op['entrada'] <= z['hasta']), None) \
                or {'desde': op['entrada'] - 0.15 * p['atr_1h'], 'hasta': op['entrada'] + 0.15 * p['atr_1h']}
            ops.append({'fecha': p['fecha'], 'publicado': p['generado'], 'lado': op['lado'], 'nota': c['nota'], 'puntos': c['puntos'],
                        'mejor': k == p.get('mejor'), 'a_favor': op.get('a_favor'), 'entrada': op['entrada'], 'sl': op['sl'], 'tp1': op['tp1'],
                        **medir(op, zona, vs, t0, ahora)})
    salida = {'actualizado': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), 'activo': activo, 'nombre': CFG[activo]['nombre'],
              'desde': DESDE, 'operaciones': ops,
              'reglas': 'Ventana de 24 h desde que se publica el plan. "rechazo": la regla del plan (entrar tras una vela de 15 m que rechaza la zona). '
                        '"orden": orden pendiente en el precio de entrada. Salida en stop o TP1, o a las 48 h. R antes de costos.'}
    json.dump(salida, open(os.path.join(RAIZ, 'atalaya', f'resultados-{activo}.json'), 'w'), ensure_ascii=False, indent=1)
    for o in ops:
        print(o['fecha'], o['lado'], o['nota'], '| rechazo:', o['rechazo']['resultado'], o['rechazo'].get('r', ''), '| orden:', o['orden']['resultado'], o['orden'].get('r', ''))


if __name__ == '__main__':
    for a in (sys.argv[1:] or ['oro', 'btc']):
        print('==', a); main(a)
