#!/usr/bin/env python3
"""Prototipo mínimo: detector de geometría planetaria FTRT.

Propuesta co-creada con Benjamín (MechMind), 23-12-2026.
Su geometría (HelioFisica-FTRT): conjunción, oposición, cuadratura en T
(T-SQUARE, su «tequila») y gran cruz. Aquí se construye el detector que
faltaba: aspectos con orbe declarado y figuras detectadas desde
efemérides reales JPL DE440s (la vía Horizons que él propuso), en vez de
etiquetas escritas a mano.

Definiciones cerradas (preregistradas en PROPUESTA.md, no tocar tras mirar):
  Aspectos por longitud heliocéntrica eclíptica, orbe primario ±6°:
    conjunción 0°, sextil 60°, cuadratura 90°, trígono 120°, oposición 180°
  Figuras:
    T cuadratura : dos planetas en oposición y un tercero en cuadratura
                   con ambos (orbe ±8° por la acumulación de dos aspectos)
    Gran cruz    : cuatro planetas, dos oposiciones cruzadas y las cuatro
                   cuadraturas entre ejes (orbe ±8°)
    Gran trígono : tres planetas en trígono mutuo (orbe ±8°)
    Desfile      : >=5 de los 8 planetas dentro de un arco de 90°
  Planetas: los 8 (Mercurio pesa en marea casi como la Tierra; la Luna va
  dentro del baricentro Tierra-Luna). Sensibilidad declarada: núcleo
  Venus-Tierra-Júpiter-Saturno.
  Puntuación: índice de tensión de Benjamín, corregido y declarado:
    T = Σ_{pares} sin(Δλ) * sqrt(mu_i * mu_j),  mu_i=(M_i/M_J)/(d_i/UA)^3
  sin(Δλ) vale 1 en cuadratura (90°) y 0 en conjunción/oposición: su
  código ya era un detector de cuadraturas. Se normaliza por la mediana
  mensual 1859-2024 para leerlo como percentil.

Uso:  python src/geometria/detector_geometria.py [AAAA-MM-DD ...]
Escribe results/geometria/prototipo_resultados.json.
Sin argumentos prueba las 4 fechas con etiqueta a mano de su repo.
"""
import itertools
import json
import math
import sys
from pathlib import Path

from skyfield.api import Loader

load = Loader(str(Path.home() / ".cache/ftrt-ephemeris"))
ts = load.timescale()
eph = load("de440s.bsp")
SUN = eph["sun"]

# nombre -> (cuerpo DE440s, masa sistema [M_J])
PLANETS = {
    "Mercurio": ("mercury barycenter", 0.000173),
    "Venus": ("venus barycenter", 0.002564),
    "Tierra": ("earth barycenter", 0.003146),   # sistema Tierra-Luna
    "Marte": ("mars barycenter", 0.000337),
    "Júpiter": ("jupiter barycenter", 1.0),
    "Saturno": ("saturn barycenter", 0.29943),
    "Urano": ("uranus barycenter", 0.04569),
    "Neptuno": ("neptune barycenter", 0.05375),
}
ASPECTS = {"conjunción": 0, "sextil": 60, "cuadratura": 90,
           "trígono": 120, "oposición": 180}
ORB_ASPECT = 6.0
ORB_FIGURE = 8.0


def positions(date_str):
    """Longitud heliocéntrica eclíptica (grados) y distancia (UA) por planeta."""
    y, m, d = (int(x) for x in date_str.split("-"))
    t = ts.utc(y, m, d, 12)
    out = {}
    for name, (body, mass) in PLANETS.items():
        vec = (eph[body] - SUN).at(t)
        _, lon, dist = vec.ecliptic_latlon()
        out[name] = {"lon": lon.degrees % 360.0, "dist_ua": dist.au,
                     "mu": mass / dist.au ** 3}
    return out


def sep(a, b):
    """Separación angular mínima 0-180."""
    d = abs(a - b) % 360.0
    return min(d, 360.0 - d)


def aspects(pos, orb=ORB_ASPECT):
    found = []
    for a, b in itertools.combinations(pos, 2):
        s = sep(pos[a]["lon"], pos[b]["lon"])
        for name, angle in ASPECTS.items():
            if abs(s - angle) <= orb:
                found.append({"par": [a, b], "aspecto": name,
                              "separacion": round(s, 1),
                              "orbe": round(abs(s - angle), 1)})
    return found


def _is(pos, a, b, angle, orb=ORB_FIGURE):
    return abs(sep(pos[a]["lon"], pos[b]["lon"]) - angle) <= orb


def figures(pos):
    names = list(pos)
    figs = []
    # T cuadratura: oposición a-b, c en cuadratura con ambos
    for a, b in itertools.combinations(names, 2):
        if not _is(pos, a, b, 180):
            continue
        for c in names:
            if c in (a, b):
                continue
            if _is(pos, a, c, 90) and _is(pos, b, c, 90):
                figs.append({"figura": "T cuadratura", "planetas": [a, b, c],
                             "eje_oposicion": [a, b], "foco": c})
    # Gran cruz: dos oposiciones con cuadraturas entre ejes
    for quad in itertools.combinations(names, 4):
        pairings = [((quad[0], quad[1]), (quad[2], quad[3])),
                    ((quad[0], quad[2]), (quad[1], quad[3])),
                    ((quad[0], quad[3]), (quad[1], quad[2]))]
        for (a, b), (c, d) in pairings:
            if (_is(pos, a, b, 180) and _is(pos, c, d, 180)
                    and all(_is(pos, x, y, 90)
                            for x in (a, b) for y in (c, d))):
                figs.append({"figura": "gran cruz",
                             "planetas": list(quad), "ejes": [[a, b], [c, d]]})
    # Gran trígono
    for trio in itertools.combinations(names, 3):
        if all(_is(pos, x, y, 120)
               for x, y in itertools.combinations(trio, 2)):
            figs.append({"figura": "gran trígono", "planetas": list(trio)})
    # Desfile: arco mínimo que contiene >=5 planetas <= 90°
    lons = sorted((p["lon"], n) for n, p in pos.items())
    ext = lons + [(lon + 360.0, n) for lon, n in lons]
    best = None
    for i in range(len(lons)):
        for k in range(5, 9):
            arc = ext[i + k - 1][0] - ext[i][0]
            if arc <= 90.0 and (best is None or k > best[0]):
                best = (k, round(arc, 1),
                        [ext[i + j][1] for j in range(k)])
    if best:
        figs.append({"figura": "desfile", "planetas": best[2],
                     "n_planetas": best[0], "arco_grados": best[1]})
    return figs


def tension(pos):
    """Índice de tensión de Benjamín, declarado: máximo en cuadratura."""
    total = 0.0
    pairs = []
    for a, b in itertools.combinations(pos, 2):
        s = sep(pos[a]["lon"], pos[b]["lon"])
        w = math.sin(math.radians(s)) * math.sqrt(pos[a]["mu"] * pos[b]["mu"])
        total += w
        pairs.append((round(w, 6), a, b, round(s, 1)))
    pairs.sort(reverse=True)
    return total, pairs[:5]


def analyse(date_str, label=""):
    pos = positions(date_str)
    t, top = tension(pos)
    return {
        "fecha": date_str, "etiqueta_repo": label,
        "longitudes": {n: round(p["lon"], 1) for n, p in pos.items()},
        "aspectos_orbe6": aspects(pos),
        "figuras": figures(pos),
        "tension": round(t, 6),
        "pares_tension_top": [
            {"peso": w, "par": [a, b], "separacion": s} for w, a, b, s in top],
    }


if __name__ == "__main__":
    tests = [("1859-09-01", "GRAND_CROSS (Carrington)"),
             ("2003-10-29", "TRIANGLE / cuadratura Tierra-Venus-Júpiter (Halloween)"),
             ("2024-05-10", "PARADE desfile 6 planetas <90° (mayo 2024)"),
             ("2014-01-07", "sin figura; alineación Stefani S=0,998, evento menor")]
    if len(sys.argv) > 1:
        tests = [(d, "") for d in sys.argv[1:]]
    results = [analyse(d, lab) for d, lab in tests]
    print(json.dumps(results, ensure_ascii=False, indent=2))
    out = (Path(__file__).resolve().parents[2] / "results" / "geometria"
           / "prototipo_resultados.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2),
                   encoding="utf-8")
