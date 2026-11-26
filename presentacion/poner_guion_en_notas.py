"""Copia el guion (GUION_Presentacion_Conjunta.md) a las notas del orador de la presentación conjunta.

Cada sección «### N · Título» del guion va a las notas de la diapositiva N, para leerlo en el modo presentador.

  python presentacion/poner_guion_en_notas.py
"""

import os
import re

from pptx import Presentation

AQUI = os.path.dirname(os.path.abspath(__file__))
GUION = os.path.join(AQUI, "GUION_Presentacion_Conjunta.md")
DECK = os.path.join(AQUI, "Stay_Vertical_Presentacion_Conjunta.pptx")


def secciones(md):
    """{número de diapositiva: texto plano de su guion}."""
    out, actual, lineas = {}, None, []
    for linea in md.splitlines():
        m = re.match(r"^### (\d+) · ", linea)
        if m or linea.startswith("## ") or linea.strip() == "---":
            if actual is not None:
                out[actual] = lineas
            actual, lineas = (int(m.group(1)) if m else None), []
            continue
        if actual is not None:
            lineas.append(linea)
    if actual is not None:
        out[actual] = lineas
    return {n: limpiar(ls) for n, ls in out.items()}


def limpiar(lineas):
    texto, en_codigo = [], False
    for l in lineas:
        if l.startswith("```"):
            en_codigo = not en_codigo
            continue
        if en_codigo:
            texto.append("$ " + l)
            continue
        l = re.sub(r"\*\*(.+?)\*\*", r"\1", l)
        l = re.sub(r"^\*(\(.+\))\*$", r"\1", l)
        l = l.replace("`", "")
        texto.append(l)
    # Sin líneas vacías repetidas ni al inicio o al final
    s = re.sub(r"\n{3,}", "\n\n", "\n".join(texto)).strip()
    return s


def main():
    guion = secciones(open(GUION, encoding="utf-8").read())
    prs = Presentation(DECK)
    n = len(prs.slides)
    faltan = [i for i in range(1, n + 1) if i not in guion]
    if faltan:
        raise SystemExit(f"El guion no tiene texto para las diapositivas {faltan}")
    for i, slide in enumerate(prs.slides, 1):
        parrafos = [p for p in guion[i].split("\n") if p.strip()]
        slide.notes_slide.notes_text_frame.text = "\n".join(parrafos)
    prs.save(DECK)
    print(f"Notas actualizadas en {n} diapositivas: {os.path.relpath(DECK)}")


if __name__ == "__main__":
    main()
