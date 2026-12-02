#!/usr/bin/env python3
"""Genera oficina/index.html a partir de los archivos de la empresa.

Lee los agentes (.claude/agents), los comandos (.claude/commands), el estado de cada agente
(empresa/estado-oficina.json), la cartera, la agenda y la bitácora, y los inserta como datos
en oficina/plantilla.html. Uso: python3 oficina/generar.py
"""
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
EMP = RAIZ / "empresa"


def frontmatter(texto):
    datos = {}
    m = re.match(r"---\n(.*?)\n---", texto, re.S)
    if m:
        for linea in m.group(1).splitlines():
            if ":" in linea:
                k, v = linea.split(":", 1)
                datos[k.strip()] = v.strip()
    return datos


def limpiar(s):
    return re.sub(r"\*\*|`|_", "", s).strip()


def seccion(texto, titulo):
    """Devuelve el contenido bajo '## titulo' hasta el próximo '## '."""
    m = re.search(r"^## " + re.escape(titulo) + r".*?$(.*?)(?=^## |\Z)", texto, re.M | re.S)
    return m.group(1) if m else ""


def tabla(texto):
    filas = []
    for linea in texto.splitlines():
        linea = linea.strip()
        if linea.startswith("|") and not re.match(r"^\|[\s\-|:]+\|$", linea):
            filas.append([limpiar(c) for c in linea.strip("|").split("|")])
    return filas


def leer(p):
    return p.read_text(encoding="utf-8") if p.exists() else ""


def main():
    agentes = []
    for p in sorted((RAIZ / ".claude/agents").glob("*.md")):
        fm = frontmatter(leer(p))
        desc = fm.get("description", "")
        agentes.append({"id": fm.get("name", p.stem), "desc": desc.split(". ")[0].rstrip(".") + "."})

    comandos = []
    for p in sorted((RAIZ / ".claude/commands").glob("*.md")):
        fm = frontmatter(leer(p))
        comandos.append({"nombre": "/" + p.stem, "desc": fm.get("description", ""),
                         "arg": fm.get("argument-hint", "")})

    estado = json.loads(leer(EMP / "estado-oficina.json") or "{}")

    cartera = leer(EMP / "cartera.md")
    agenda = leer(EMP / "agenda.md")
    temas = [limpiar(re.sub(r"^\d+\.\s*", "", l.strip()))
             for l in seccion(agenda, "Temas pendientes").splitlines() if re.match(r"\s*\d+\.", l)]
    ultima = [limpiar(l.strip("- ").strip()) for l in seccion(agenda, "Última reunión").splitlines() if l.strip()]

    bitacora = leer(EMP / "bitacora.md").split("\n---\n", 1)[-1]
    entradas = []
    for bloque in re.split(r"^## ", bitacora, flags=re.M)[1:]:
        lineas = bloque.strip().splitlines()
        entradas.append({"titulo": limpiar(lineas[0]),
                         "puntos": [limpiar(l.lstrip("- ")) for l in lineas[1:] if l.strip().startswith("-")]})

    informes = []
    for carpeta in ("informes", "investigacion", "vigilancia"):
        for p in sorted((EMP / carpeta).glob("*.md"), reverse=True):
            primera = next((l for l in leer(p).splitlines() if l.startswith("# ")), "# " + p.stem)
            informes.append({"titulo": limpiar(primera[2:]), "archivo": f"empresa/{carpeta}/{p.name}"})

    datos = {
        "actualizado": estado.get("actualizado", ""),
        "estado": estado.get("agentes", {}),
        "agentes": agentes,
        "comandos": comandos,
        "resumen": tabla(seccion(cartera, "Resumen"))[1:],
        "asignacion": tabla(seccion(cartera, "Asignación actual vs. objetivo")),
        "posiciones": tabla(seccion(cartera, "Posiciones")),
        "temas": temas,
        "ultimaReunion": ultima,
        "bitacora": entradas[:6],
        "informes": informes,
        "memos": len([p for p in (EMP / "memos").glob("*.md")]),
        "actas": len([p for p in (EMP / "actas").glob("*.md")]),
    }

    js = json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")
    plantilla = leer(RAIZ / "oficina/plantilla.html")
    (RAIZ / "oficina/index.html").write_text(plantilla.replace("__DATOS__", js), encoding="utf-8")
    print("oficina/index.html generado:", len(agentes), "agentes,", len(comandos), "comandos")


if __name__ == "__main__":
    main()
