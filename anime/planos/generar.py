"""Arma los textos listos para copiar a partir de personajes.txt y cap01.txt.
Uso: python3 generar.py"""
import os, re
D = os.path.dirname(os.path.abspath(__file__))
ESTILO = ("Hand-drawn 2D Japanese TV anime style, clean confident linework, cel shading with two shadow tones, "
          "painterly watercolor backgrounds, warm cinematic light, soft film grain, original character design, 16:9. "
          "No text, no watermark, no 3D render, no photorealism.")
leer = lambda n: [l for l in open(os.path.join(D, n), encoding="utf-8").read().split("\n") if l.strip()]
P = {}
for l in leer("personajes.txt"):
    c, nom, desc = l.split("|"); P[c] = (nom, desc)

bloques = []
for l in leer("cap01.txt"):
    if l.startswith("#"):
        c, t, s = l[1:].split("|"); bloques.append((c, t, int(s), []))
    else:
        s, tipo, ch, acc, aud = l.split("|")
        ch = [x for x in ch.split(",") if x]
        for x in ch: assert x in P, x
        # cada personaje citado debe nombrarse en la acción
        for x in ch:
            n = P[x][1].split(":")[0]
            assert n in acc or n == "LEO" and "boy" in acc or "feet" in acc or "hand" in acc, (n, acc)
        bloques[-1][3].append((int(s), tipo, ch, acc, aud))

tot = nuevos = flow = reus = 0; indice = []; usados = {}
for c, t, s, pl in bloques:
    suma = sum(p[0] for p in pl); assert suma == s, f"{c}: suma {suma}, debe dar {s}"
    out = [f"# Capítulo 1 · {c} · {t}", "", f"{len(pl)} planos · {s//60}:{s%60:02d}", ""]
    for i, (d, tipo, ch, acc, aud) in enumerate(pl, 1):
        pid = f"{c}-{i:02d}"; tot += 1
        out.append(f"## {pid} · {d} s" + (" · FLOW" if tipo == "F" else ""))
        if ch: out.append("**Referencias:** " + ", ".join(P[x][0] for x in ch) + "  ")
        out.append(f"**Sonido:** {aud}\n")
        if tipo == "R":
            reus += 1; out.append(f"*{acc}.*\n"); continue
        nuevos += 1; flow += tipo == "F"
        for x in ch: usados[x] = usados.get(x, 0) + 1
        out.append("```text\n" + " ".join([ESTILO, acc.rstrip(".") + "."] + [P[x][1] for x in ch]) + "\n```\n")
    f = f"cap01-{c}.md"; open(os.path.join(D, f), "w", encoding="utf-8").write("\n".join(out))
    indice.append(f"| [{c}]({f}) | {t} | {s//60}:{s%60:02d} | {len(pl)} | {sum(p[1]=='F' for p in pl)} |")

out = ["# Personajes del capítulo 1", "",
 "Primero se genera **una hoja por personaje** y se guarda. Esa imagen se usa como referencia en todos sus planos.",
 "Van ordenados por cantidad de planos: los primeros son los más importantes.", "",
 "Para Leo, Hana, Lucía y Emi, hacer primero **Leo a los 37** y usar esa hoja como referencia para las otras edades y para su familia, así se nota el parecido.", ""]
for x in sorted(P, key=lambda k: -usados.get(k, 0)):
    out += [f"## {P[x][0]} · {usados.get(x,0)} planos", "```text\n" + ESTILO +
      " Character reference sheet on a plain light background: full body front view, side view, back view, and four facial expressions. " + P[x][1] + "\n```", ""]
open(os.path.join(D, "cap01-PERSONAJES.md"), "w", encoding="utf-8").write("\n".join(out))

out = ["# Capítulo 1: planos", "",
 f"{tot} planos: **{nuevos} para generar** ({flow} en Flow y {nuevos-flow} en WanGP) y {reus} que se reutilizan o se hacen en el editor. A esto se suman los 18 del [gancho](../03-CAPITULO-01.md), la apertura y el cierre.", "",
 "| Archivo | Escena | Duración | Planos | En Flow |", "|---|---|---|---|---|"] + indice + ["",
 "**Diálogos en español, japonés e inglés:** [cap01-DIALOGOS.md](cap01-DIALOGOS.md)", "",
 "## Cómo usarlos",
 "1. Generar las hojas de [cap01-PERSONAJES.md](cap01-PERSONAJES.md).",
 "2. Abrir una escena, cargar las **referencias** que indica el plano y copiar su texto.",
 "3. Elegir la duración indicada. Si la herramienta no la ofrece, usar la inmediata superior y recortar.",
 "4. Guardar cada clip con su código, por ejemplo `A3-14.mp4`.", "",
 "- **FLOW** marca los planos que vale la pena hacer ahí. El resto va en WanGP.",
 "- Los planos con **V.I.** (voz interior) o **V.O.** llevan la boca cerrada: la voz se agrega después.",
 "- Hacer primero la imagen fija y animarla solo cuando guste. Gasta mucho menos.",
 "- Para cambiar un plano, editar `cap01.txt` y ejecutar `python3 generar.py`: se rehacen todos los archivos. Si cambia un diálogo, actualizar `cap01-traducciones.txt` y ejecutar `python3 dialogos.py`."]
open(os.path.join(D, "README.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print(tot, nuevos, flow, reus, sum(b[2] for b in bloques))
