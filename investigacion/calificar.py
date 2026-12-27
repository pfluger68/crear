"""Califica las operaciones del plan diario (A, B o C) y marca la mejor del día.

Es una lista de chequeo con lo aprendido, todavía no una regla validada: cada día se anota en
seguimiento.json cómo terminó cada operación según su nota, para comprobar con datos si las A
rinden más que las B y las C.

Puntos (máximo 90, se pasan a 0-100):
- A favor del sesgo diario ............ 20
- Peso de la zona de entrada (hasta 6) . 25
- Riesgo/beneficio al primer objetivo .. 20 (≥ 2,5) · 16 (≥ 2) · 10 (≥ 1,5) · 5 (≥ 1,2)
- Cercanía al precio actual (en ATR 1 h) 15 (≤ 1) · 12 (≤ 2) · 8 (≤ 3,5) · 4 (≤ 6)
- Stop de al menos 1 ATR de 1 h ........ 10 (≥ 1) · 5 (≥ 0,7)
Nota: A ≥ 70 · B 50-69 · C < 50.

Uso: python3 investigacion/calificar.py [oro|btc]   (califica el plan ya publicado sin borrar sus notas)
"""
import json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVO = {'oro': 'plan-oro.json', 'btc': 'plan-btc.json'}


def _coma(x, d=1):
    return f'{x:.{d}f}'.replace('.', ',')


def calificar(plan, activo='oro', vivo=False):
    """vivo=True (solo el plan publicado): aplica las reglas decididas con el resultado en vivo.
    Los backtests llaman sin vivo para no cambiar lo ya medido."""
    atr = plan.get('atr_1h') or 1
    precio = plan['precio']
    mejor, mejor_pts = None, -1
    for k, o in enumerate(plan.get('operaciones', [])):
        tipo = 'venta' if o['lado'] == 'venta' else 'compra'
        zonas = [z for z in plan.get('zonas', []) if z['tipo'] == tipo] or plan.get('zonas', [])
        zona = next((z for z in zonas if z['desde'] <= o['entrada'] <= z['hasta']), None) \
            or min(zonas, key=lambda z: abs((z['desde'] + z['hasta']) / 2 - o['entrada']))
        peso = zona.get('peso', 2)
        dist = abs(o['entrada'] - precio) / atr
        stop = abs(o['entrada'] - o['sl']) / atr
        rb = o.get('rb1') or abs(o['tp1'] - o['entrada']) / max(1e-9, abs(o['entrada'] - o['sl']))
        pts, motivos = 0, []
        if o.get('a_favor'):
            pts += 20; motivos.append('a favor del sesgo')
        else:
            motivos.append('contra el sesgo')
        pts += min(peso, 6) / 6 * 25
        motivos.append(f'zona {"fuerte" if peso >= 4 else "media" if peso >= 3 else "débil"} (peso {_coma(peso)})')
        pts += 20 if rb >= 2.5 else 16 if rb >= 2 else 10 if rb >= 1.5 else 5 if rb >= 1.2 else 0
        motivos.append(f'R:B {_coma(rb)}')
        pts += 15 if dist <= 1 else 12 if dist <= 2 else 8 if dist <= 3.5 else 4 if dist <= 6 else 0
        motivos.append(f'a {_coma(dist)} ATR del precio')
        pts += 10 if stop >= 1 else 5 if stop >= 0.7 else 0
        motivos.append(f'stop de {_coma(stop)} ATR' + ('' if stop >= 1 else ' (corto: el ruido puede sacarlo)'))
        if activo == 'btc' and tipo == 'venta':
            motivos.append('no abrirla de 20 a 23 UTC (17 a 20 h de Argentina)')
        puntos = round(pts / 90 * 100)
        nota = 'A' if puntos >= 70 else 'B' if puntos >= 50 else 'C'
        if vivo and activo == 'btc' and tipo == 'venta' and nota == 'A':
            # 26-12, decidido con el usuario: en vivo las ventas A de BTC (rebote a la zona)
            # iban 2 TP / 11 SL (−9,29 R) y B036 ya lo daba negativo fuera de muestra.
            nota = 'C'; o['no_operar'] = True
            motivos.append('venta A de BTC al rebote de zona: NO OPERAR (en vivo 2 TP / 11 SL; regla del 26-12)')
        elif vivo and activo == 'btc' and tipo == 'venta' and nota == 'B':
            # 27-12, decidido con el usuario: las ventas B al rebote tampoco se operan hasta tener evidencia
            # suficiente (3 TP / 1 SL en vivo es muy poco). Se deja la nota B para seguir midiéndolas aparte.
            o['no_operar'] = True
            motivos.append('venta B de BTC al rebote de zona: NO OPERAR hasta tener evidencia (se sigue midiendo; regla del 27-12)')
        o['calificacion'] = {'puntos': puntos, 'nota': nota, 'motivos': motivos}
        if not o.get('no_operar') and puntos > mejor_pts:
            mejor, mejor_pts = k, puntos
    plan['mejor'] = mejor
    return plan


if __name__ == '__main__':
    activo = sys.argv[1] if len(sys.argv) > 1 else 'oro'
    ruta = os.path.join(RAIZ, 'atalaya', ARCHIVO[activo])
    plan = calificar(json.load(open(ruta)), activo, vivo=True)
    json.dump(plan, open(ruta, 'w'), ensure_ascii=False, indent=1)
    for k, o in enumerate(plan['operaciones']):
        c = o['calificacion']
        print(('★ ' if k == plan['mejor'] else '  ') + f"{o['lado']} {o['entrada']}: {c['nota']} ({c['puntos']}) · " + ', '.join(c['motivos']))
