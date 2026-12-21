"""Une los diálogos en español de cap01.txt con cap01-traducciones.txt.
Avisa si falta una línea o si alguna no entra en su plano. Uso: python3 dialogos.py"""
import os, re
D = os.path.dirname(os.path.abspath(__file__))
leer = lambda n: [l for l in open(os.path.join(D, n), encoding="utf-8").read().split("\n") if l.strip()]
T = {}
for l in leer("cap01-traducciones.txt"):
    i, ja, en = l.split("|"); assert i not in T, i; T[i] = (ja, en)
sin_par = lambda s: re.sub(r"\s*\([^)]*\)", "", s).strip()
def segundos_ja(s):  # estimación: 1 mora por kana, 2 por kanji, 7 moras por segundo
    return sum(2 if "\u4e00" <= c <= "\u9fff" else 1 if "\u3040" <= c <= "\u30ff" else 0 for c in s) / 7
out = ["# Capítulo 1: diálogos en tres idiomas", "",
 "Los 90 segundos del gancho están en [03-CAPITULO-01.md](../03-CAPITULO-01.md). El código es el del plano.", "",
 "**Falta la revisión de un hablante nativo** de japonés y de inglés antes de grabar la versión final.", "",
 "## Voces", "Una sola muestra por personaje, siempre la misma, en los tres idiomas.", "",
 "| Personaje | Cómo suena | En japonés se nombra a sí mismo |", "|---|---|---|",
 "| Leo adulto, y la voz interior de Ren | Grave, tranquila, algo ronca, humor seco | 俺 (*ore*) |",
 "| Leo niño | Clara, seria, habla poco | 僕 (*boku*) |",
 "| Hana | Suave, siempre a punto de callarse. Más ronca en el contestador | お母さん |",
 "| Kimi | Cálida, pausada | 私 |", "| Tadeo | Baja, lenta | |",
 "| Don Ernesto | Enorme, risueña | |", "| Rosa | Firme, con angustia contenida | |",
 "| Voz de niña (Sorene) | Frágil, con eco. **No debe parecerse a la de la mujer de las ruinas** | |",
 "| Daigo | Potente, emocional, cómica | 俺 |", "| Sayo | Dulce, cansada, muy cercana | |", ""]
esc = None; n = 0; vistos = set(); avisos = []
for l in leer("cap01.txt"):
    if l[0] == "#":
        esc, tit, _ = l[1:].split("|"); n = 0; nuevo = True; continue
    n += 1; d, _, _, _, aud = l.split("|")
    if ": " not in aud: continue
    if nuevo:
        out += ["", f"## {esc} · {tit}", "", "| Plano | Seg. | Quién | Español latino | 日本語 | English |", "|---|---|---|---|---|---|"]; nuevo = False
    partes = aud.split(" / "); sj = we = 0
    for k, p in enumerate(partes):
        i = f"{esc}-{n:02d}" + ("ab"[k] if len(partes) > 1 else "")
        quien, es = p.split(": ", 1); quien = quien.replace("Voces en idioma extraño. ", "")
        ja, en = T[i]; vistos.add(i); sj += segundos_ja(ja); we += len(en.split())
        out.append(f"| {i} | {d} | {quien} | {sin_par(es)} | {ja} | {en} |")
    if sj > int(d): avisos.append(f"JA largo {esc}-{n:02d}: {sj:.1f}s en {d}s")
    if we / int(d) > 2.9: avisos.append(f"EN largo {esc}-{n:02d}: {we} palabras en {d}s")
assert vistos == set(T), set(T) - vistos
open(os.path.join(D, "cap01-DIALOGOS.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print(len(T), "líneas"); print("\n".join(avisos) or "Todas entran en su plano")
