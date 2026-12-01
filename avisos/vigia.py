"""Vigía de alertas de Atalaya: avisa al celular (con ntfy) cuando el precio llega a una alerta que puso
el usuario, aunque Atalaya esté cerrada. Solo lo que puso el usuario: alertas creadas a mano (precio o zona
dibujada) y órdenes pendientes del simulador; nunca el Plan del día ni las zonas automáticas.

Lo corre GitHub Actions cada 5 minutos (.github/workflows/avisos.yml en la rama main).
- Lee la copia sincronizada de Atalaya del gist privado del usuario (secreto ATALAYA_GIST = id del gist).
- El canal de ntfy y el interruptor salen de esa copia (clave atalaya.push, se configura en Atalaya).
- Revisa las velas de 1 minuto desde la última pasada: si alguna tocó el precio de la alerta, avisa.
- Recuerda lo ya avisado en avisos/estado.json (guardado entre pasadas con la caché de Actions).
Solo usa la biblioteca estándar de Python.
"""
import json, os, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone

AQUI = os.path.dirname(os.path.abspath(__file__))
ESTADO = os.path.join(AQUI, 'estado.json')
ATALAYA = 'https://pfluger68.github.io/crear/atalaya/'
VENTANA_MAX = 6 * 3600 * 1000  # no mirar más de 6 h hacia atrás

MERCADOS = {
    **{s: ('binance', s) for s in ['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'SOLUSDT', 'XRPUSDT', 'DOGEUSDT', 'ADAUSDT', 'TRXUSDT', 'AVAXUSDT', 'LINKUSDT', 'PAXGUSDT']},
    'EURUSD': ('kraken', 'ZEURZUSD'), 'GBPUSD': ('kraken', 'ZGBPZUSD'), 'USDCHF': ('kraken', 'USDCHF'), 'USDCAD': ('kraken', 'ZUSDZCAD'),
    'AUDUSD': ('kraken', 'AUDUSD'), 'EURGBP': ('kraken', 'EURGBP'), 'EURCHF': ('kraken', 'EURCHF'),
    'USDJPY': ('hyper', 'xyz:JPY'), 'XAUUSD': ('hyper', 'xyz:GOLD'), 'XAGUSD': ('hyper', 'xyz:SILVER'),
    'WTIUSD': ('hyper', 'xyz:CL'), 'BRENTUSD': ('hyper', 'xyz:BRENTOIL'),
}
NOMBRES = {'BTCUSDT': 'BTC/USDT', 'ETHUSDT': 'ETH/USDT', 'XAUUSD': 'XAU/USD (oro)', 'XAGUSD': 'XAG/USD (plata)', 'WTIUSD': 'WTI (petróleo)',
           'BRENTUSD': 'Brent (petróleo)', 'PAXGUSDT': 'PAXG/USDT', 'USDJPY': 'USD/JPY', 'EURUSD': 'EUR/USD', 'GBPUSD': 'GBP/USD'}


def pedir(url, datos=None, cabeceras=None, intentos=3):
    for k in range(intentos):
        try:
            req = urllib.request.Request(url, data=datos, headers={'User-Agent': 'atalaya-vigia', **(cabeceras or {})})
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read()
        except (urllib.error.URLError, TimeoutError) as e:
            if k == intentos - 1 or (isinstance(e, urllib.error.HTTPError) and e.code in (401, 403, 404)):
                raise
            time.sleep(2 * (k + 1))


def leer_copia(gist):
    """La copia sincronizada de Atalaya. Primero la API (con el token de Actions), después sin token y por último el archivo crudo."""
    intentos = []
    tok = os.environ.get('GITHUB_TOKEN')
    if tok:
        intentos.append({'Authorization': 'Bearer ' + tok, 'Accept': 'application/vnd.github+json'})
    intentos.append({'Accept': 'application/vnd.github+json'})
    for cab in intentos:
        try:
            g = json.loads(pedir('https://api.github.com/gists/' + gist, cabeceras=cab, intentos=1))
            f = g['files']['atalaya.json']
            txt = pedir(f['raw_url']).decode() if f.get('truncated') else f['content']
            return json.loads(txt)
        except Exception as e:
            print('API de gists:', e)
    dueño = os.environ.get('GITHUB_REPOSITORY_OWNER', 'pfluger68')
    return json.loads(pedir(f'https://gist.githubusercontent.com/{dueño}/{gist}/raw/atalaya.json?t={int(time.time())}'))


def velas(mercado, desde_ms):
    """Velas de 1 minuto [(t_ms, o, h, l, c)] desde desde_ms."""
    fuente, sim = MERCADOS[mercado]
    ahora = int(time.time() * 1000)
    if fuente == 'binance':
        d = json.loads(pedir(f'https://data-api.binance.vision/api/v3/klines?symbol={sim}&interval=1m&startTime={desde_ms}&limit=1000'))
        return [(int(x[0]), *map(float, x[1:5])) for x in d]
    if fuente == 'kraken':
        d = json.loads(pedir(f'https://api.kraken.com/0/public/OHLC?pair={sim}&interval=1&since={desde_ms // 1000 - 60}'))
        filas = next(v for k, v in d['result'].items() if k != 'last')
        return [(int(x[0]) * 1000, *map(float, x[1:5])) for x in filas if int(x[0]) * 1000 >= desde_ms]
    cuerpo = json.dumps({'type': 'candleSnapshot', 'req': {'coin': sim, 'interval': '1m', 'startTime': desde_ms, 'endTime': ahora}}).encode()
    d = json.loads(pedir('https://api.hyperliquid.xyz/info', cuerpo, {'Content-Type': 'application/json'}))
    return [(int(x['t']), float(x['o']), float(x['h']), float(x['l']), float(x['c'])) for x in d]


def creada_ms(a):
    """Atalaya arma el id con Date.now() en base 36 más 3 letras al azar."""
    try:
        return int(a['id'][:-3], 36)
    except (KeyError, ValueError):
        return 0


def fmt(x):
    d = 2 if x >= 100 else 4 if x >= 1 else 5
    return f'{x:,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def avisar(canal, titulo, texto, mercado):
    cuerpo = {'topic': canal, 'title': titulo, 'message': texto, 'tags': ['bell'], 'priority': 4, 'click': f'{ATALAYA}#{mercado}'}
    pedir('https://ntfy.sh/', json.dumps(cuerpo).encode(), {'Content-Type': 'application/json'})


def main():
    gist = os.environ.get('ATALAYA_GIST', '').strip()
    if not gist:
        print('Falta el secreto ATALAYA_GIST: no hay nada que vigilar.'); return
    copia = leer_copia(gist)
    datos = copia.get('data', {})
    push = json.loads(datos.get('atalaya.push') or '{}')
    canal = push.get('topic')
    if not push.get('on') or not canal:
        print('Los avisos al celular están apagados en Atalaya.'); return
    alertas = [a for a in json.loads(datos.get('atalaya.alerts') or '{}').get('list', [])
               if a.get('on') and a.get('mkt') in MERCADOS and a.get('tipo') in ('precio', 'zona')]
    estado = json.load(open(ESTADO)) if os.path.exists(ESTADO) else {}
    avisadas = estado.get('avisadas', {})
    ahora = int(time.time() * 1000)
    ultimo = estado.get('ultimo') or ahora - 20 * 60 * 1000
    hoy = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    cache, enviados = {}, 0
    for a in alertas:
        clave = a['id'] if a['tipo'] == 'precio' else f"{a['id']}:{hoy}"
        if clave in avisadas:
            continue
        # velas que empezaron después de crear la alerta y desde la pasada anterior (con 2 min de margen)
        desde = max(ultimo - 2 * 60 * 1000, ahora - VENTANA_MAX)
        creada = creada_ms(a)
        desde = max(desde, (creada // 60000 + 1) * 60000)
        try:
            if a['mkt'] not in cache:
                cache[a['mkt']] = velas(a['mkt'], min(desde, ultimo - 2 * 60 * 1000))
            vs = [v for v in cache[a['mkt']] if v[0] >= desde]
        except Exception as e:
            print('No pude leer velas de', a['mkt'], e); continue
        nombre = NOMBRES.get(a['mkt'], a['mkt'])
        nota = f" · {a['nota']}" if a.get('nota') else ''
        if a['tipo'] == 'precio':
            p = float(a['precio'])
            toque = next((v for v in vs if v[3] <= p <= v[2]), None)
            if toque:
                sube = vs[0][1] < p
                avisar(canal, f'{nombre} {"subió a" if sube else "bajó a"} {fmt(p)}',
                       f'Tu alerta de {nombre} en {fmt(p)} se tocó. Precio ahora: {fmt(vs[-1][4])}.{nota}', a['mkt'])
                avisadas[clave] = ahora; enviados += 1
        else:
            lo, hi = float(a['desde']), float(a['hasta'])
            dentro = [v[3] <= hi and v[2] >= lo for v in vs]
            if any(dentro[k] and (k > 0 and not dentro[k - 1]) for k in range(len(vs))):
                avisar(canal, f'{nombre} entró en tu zona {fmt(lo)}–{fmt(hi)}',
                       f'El precio entró en tu zona de {nombre}. Precio ahora: {fmt(vs[-1][4])}.{nota}', a['mkt'])
                avisadas[clave] = ahora; enviados += 1
    # órdenes pendientes del simulador (también las programa el usuario): avisar cuando el precio llega
    ordenes = [o for o in json.loads(datos.get('atalaya.sim') or '{}').get('pending', []) if o.get('mkt') in MERCADOS]
    for o in ordenes:
        clave = 'orden:' + o['id']
        if clave in avisadas or (o.get('expira') and ahora > o['expira'] + 10 * 60 * 1000):
            continue
        desde = max(ultimo - 2 * 60 * 1000, ahora - VENTANA_MAX, (int(o.get('created', 0)) // 60000 + 1) * 60000)
        try:
            if o['mkt'] not in cache:
                cache[o['mkt']] = velas(o['mkt'], min(desde, ultimo - 2 * 60 * 1000))
            vs = [v for v in cache[o['mkt']] if v[0] >= desde and (not o.get('expira') or v[0] < o['expira'])]
        except Exception as e:
            print('No pude leer velas de', o['mkt'], e); continue
        p, compra, limite = float(o['price']), o['side'] == 'buy', o.get('tipo') == 'limit'
        llega = lambda v: (v[3] <= p if limite else v[2] >= p) if compra else (v[2] >= p if limite else v[3] <= p)
        if any(llega(v) for v in vs):
            nombre = NOMBRES.get(o['mkt'], o['mkt'])
            sl = fmt(float(o['sl'])) if o.get('sl') is not None else '—'
            tp = fmt(float(o['tp'])) if o.get('tp') is not None else '—'
            avisar(canal, f'{nombre}: se activó tu {"compra" if compra else "venta"} en {fmt(p)}',
                   f'Tu orden pendiente del simulador se activó. SL {sl} · TP {tp}. Precio ahora: {fmt(vs[-1][4])}.', o['mkt'])
            avisadas[clave] = ahora; enviados += 1
    # olvidar lo avisado hace más de 30 días
    avisadas = {k: t for k, t in avisadas.items() if ahora - t < 30 * 86400 * 1000}
    json.dump({'ultimo': ahora, 'avisadas': avisadas}, open(ESTADO, 'w'))
    print(f'{len(alertas)} alertas y {len(ordenes)} órdenes vigiladas, {enviados} avisos enviados.')


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print('Error:', e); sys.exit(1)
