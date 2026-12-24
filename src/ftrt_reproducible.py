#!/usr/bin/env python3
"""
FTRT reproducible — afinación 1 del cruce FTRT x Stefani (23-12-2026).
Co-creado con Benjamín (MechMind), Chizhevsky Foundation.

DEFINICIÓN CERRADA
----------------------------------------------------------
Efemérides: JPL DE440s vía skyfield (baricentros planetarios, 1849-2150;
posiciones heliocéntricas a las 12:00 UTC del día del evento).
Para cada planeta i:  mu_i = (M_i / M_J) / (d_i / UA)^3   [M_J/UA^3]
con n_i = vector unitario Sol->planeta. Tres lecturas de la misma marea:

  FTRT-E (escalar)   = Σ mu_i
  FTRT-V (vectorial) = | Σ mu_i · n_i |                  (suma direccional m=1)
  FTRT-T (tensorial) = || Σ mu_i · (3 n_i n_iᵀ − I) ||_F / √6
                       (tensor de marea físico m=2; √6 hace que un solo
                        planeta dé FTRT-T = mu_i)
  Coherencia C       = FTRT-T / FTRT-E  ∈ [0,1]  (alineación pura, sin amplitud)

Normalización: se divide por mu_ref = Σ (M_i/M_J)/(a_i/UA)^3 con a_i =
semieje mayor, de modo que FTRT-E ≈ 1 en condiciones típicas. El valor sin
normalizar (M_J/UA^3) también se guarda. La aceleración de marea física
sobre la superficie solar es ~2·G·M_J·R_☉/UA^3 · FTRT-E_sin_norm
≈ 5,3e-11 m/s² por unidad de mu.

Conjuntos de planetas (sensibilidad, declarados antes de mirar):
  nucleo4 = Venus, Tierra, Júpiter, Saturno   (los que pidió Benjamín)
  repo6   = Venus, Tierra, Júpiter, Saturno, Urano, Neptuno (defecto del repo)
  todos8  = los 8 planetas (añade Mercurio y Marte)
  v-e-j   = Venus, Tierra, Júpiter (los de marea dominante de Stefani)
Primario propuesto: todos8. Mercurio entra porque su mu medio (0,0030)
es ~43% del de Venus: excluirlo era el error silencioso del repo.
Marte entra por completitud (mu medio 9,6e-5, ~0,5% del total).
La Luna NO entra como cuerpo aparte: la Tierra se toma como baricentro
Tierra-Luna con masa del sistema; la Luna sola daría mu≈3,9e-5 (~0,2%)
y su efecto ya está dentro de la masa del sistema. Sensibilidad
'todos8+luna' lo comprueba con Tierra centro + Luna aparte.

Contraste: 16 eventos del repo vs magnitud y log10(magnitud), con y sin
Carrington; Pearson/Spearman, permutación (20.000), bootstrap IC95
(10.000), R² y LOOCV-R² para log-magnitud. Comparación con distancia
Sol-baricentro real (DE440s) y alineación S de Stefani recalculada con
longitudes reales. Semilla fija 20261223.

Arqueología: qué dan literalmente las fórmulas del repo, cuánto varían
físicamente las definiciones (muestreo mensual 1859-2024) frente al rango
registrado en el CSV, y cuánto se parecen las columnas registradas
(distancias, baricentro) a las reales.

Uso:  python src/ftrt_reproducible.py   (descarga de440s.bsp ~32 MB la 1ª vez
a ~/.cache/ftrt-ephemeris; requiere skyfield, numpy, scipy)
Salidas: data/eventos_ftrt_reproducible.csv y results/resultados_ftrt_reproducible.json
"""
import csv, json, math
from datetime import date
from pathlib import Path
import numpy as np
from scipy import stats
from skyfield.api import Loader

REPO = Path(__file__).resolve().parents[1]
OUT = REPO
rng = np.random.default_rng(20261223)

load = Loader(str(Path.home() / ".cache/ftrt-ephemeris"))
ts = load.timescale()
eph = load("de440s.bsp")
SUN = eph["sun"]

# nombre -> (cuerpo DE440s, masa sistema [M_J], semieje [UA])
PLANETS = {
    "Mercurio": ("mercury barycenter", 0.000174, 0.38710),
    "Venus":    ("venus barycenter",   0.00257,  0.72333),
    "Tierra":   ("earth barycenter",   0.00319,  1.00000),  # sistema Tierra-Luna
    "Marte":    ("mars barycenter",    0.000339, 1.52371),
    "Jupiter":  ("jupiter barycenter", 1.0,      5.20289),
    "Saturno":  ("saturn barycenter",  0.299,    9.53668),
    "Urano":    ("uranus barycenter",  0.0457,   19.18916),
    "Neptuno":  ("neptune barycenter", 0.0537,   30.06992),
}
SETS = {
    "nucleo4": ["Venus", "Tierra", "Jupiter", "Saturno"],
    "repo6":   ["Venus", "Tierra", "Jupiter", "Saturno", "Urano", "Neptuno"],
    "todos8":  list(PLANETS),
    "v-e-j":   ["Venus", "Tierra", "Jupiter"],
}
MU_REF = {s: sum(PLANETS[p][1] / PLANETS[p][2] ** 3 for p in ps)
          for s, ps in SETS.items()}
AU_RSUN = 215.032

def positions(d: date):
    """Vectores heliocéntricos [UA] de los 8 baricentros + Tierra/Luna centros."""
    t = ts.utc(d.year, d.month, d.day, 12)
    pos = {p: (eph[body] - SUN).at(t).position.au
           for p, (body, _, _) in PLANETS.items()}
    pos["Tierra_centro"] = (eph["earth"] - SUN).at(t).position.au
    pos["Luna"] = (eph["moon"] - SUN).at(t).position.au
    # SUN.at(t) es el vector baricentro->Sol; su norma es la distancia Sol-SSB
    pos["_ssb_rsun"] = float(np.linalg.norm(SUN.at(t).position.au) * AU_RSUN)
    return pos

def ftrt(pos, names, masses=None):
    """(E, V, T, C) sin normalizar [M_J/UA^3] para el conjunto dado."""
    E, vec, tens = 0.0, np.zeros(3), np.zeros((3, 3))
    for p in names:
        r = pos[p]; d = np.linalg.norm(r); n = r / d
        m = (masses or {}).get(p, PLANETS[p][1] if p in PLANETS else 0.0)
        mu = m / d ** 3
        E += mu; vec += mu * n
        tens += mu * (3 * np.outer(n, n) - np.eye(3))
    T = float(np.linalg.norm(tens, "fro") / math.sqrt(6))
    return E, float(np.linalg.norm(vec)), T, (T / E if E else 0.0)

def alineacion_S(pos):
    lam = {p: math.atan2(pos[p][1], pos[p][0]) for p in ("Venus", "Tierra", "Jupiter")}
    return float(np.mean([math.cos(2 * (lam["Venus"] - lam["Jupiter"])),
                          math.cos(2 * (lam["Tierra"] - lam["Jupiter"])),
                          math.cos(2 * (lam["Venus"] - lam["Tierra"]))]))

# ---------------- eventos ----------------
rows = list(csv.DictReader(open(REPO / "data/historia/ftrt_results_registrado.csv")))
ev = []
for row in rows:
    d = date.fromisoformat(row["date"]); pos = positions(d)
    e = dict(fecha=row["date"], nombre=row["name"],
             magnitud=float(row["magnitude"]), kp=float(row["kp"]),
             ftrt_csv=float(row["ftrt_calculated"]),
             alerta_csv=row["alert_level"],
             baricentro_csv=float(row["barycenter_dist_rsun"]),
             dist_jupiter_csv=float(row["jupiter_dist_au"]),
             dist_saturno_csv=float(row["saturn_dist_au"]),
             baricentro_real_rsun=pos["_ssb_rsun"],
             dist_jupiter_real=float(np.linalg.norm(pos["Jupiter"])),
             dist_saturno_real=float(np.linalg.norm(pos["Saturno"])),
             S_stefani=alineacion_S(pos))
    for s, names in SETS.items():
        E, V, T, C = ftrt(pos, names)
        e[f"E_{s}"] = E / MU_REF[s]; e[f"V_{s}"] = V / MU_REF[s]
        e[f"T_{s}"] = T / MU_REF[s]; e[f"C_{s}"] = C
        e[f"E_crudo_{s}"] = E
    # sensibilidad Luna aparte: Tierra centro (0.00315) + Luna (0.0000387)
    pos_luna = dict(pos); pos_luna["Tierra"] = pos["Tierra_centro"]
    E, V, T, C = ftrt(pos_luna, list(PLANETS) + ["Luna"],
                      masses={"Tierra": 0.00315, "Luna": 0.0000387})
    e["E_todos8_luna"] = E / MU_REF["todos8"]; e["T_todos8_luna"] = T / MU_REF["todos8"]
    ev.append(e)

mag = np.array([e["magnitud"] for e in ev]); logmag = np.log10(mag)
sin_carr = np.array([e["nombre"] != "Carrington Event" for e in ev])

def contraste(x, y):
    r, p = stats.pearsonr(x, y); rho, prho = stats.spearmanr(x, y)
    r0 = abs(r); cnt = sum(abs(np.corrcoef(x, rng.permutation(y))[0, 1]) >= r0
                           for _ in range(20000))
    boot = []
    for _ in range(10000):
        idx = rng.integers(0, len(y), len(y))
        if np.std(x[idx]) > 0 and np.std(y[idx]) > 0:
            boot.append(np.corrcoef(x[idx], y[idx])[0, 1])
    # LOOCV R2 de y ~ x
    preds = []
    for i in range(len(y)):
        m = np.ones(len(y), bool); m[i] = False
        Xd = np.column_stack([np.ones(m.sum()), x[m]])
        beta, *_ = np.linalg.lstsq(Xd, y[m], rcond=None)
        preds.append(beta[0] + beta[1] * x[i])
    loocv = 1 - ((y - np.array(preds)) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return dict(r=float(r), p=float(p), rho=float(rho), p_rho=float(prho),
                perm_p=float((cnt + 1) / 20001),
                boot_ic95=[float(np.percentile(boot, 2.5)),
                           float(np.percentile(boot, 97.5))],
                R2=float(r ** 2), LOOCV_R2=float(loocv))

variables = (["ftrt_csv", "baricentro_real_rsun", "S_stefani"] +
             [f"{k}_{s}" for s in SETS for k in "EVTC"] +
             ["E_todos8_luna", "T_todos8_luna"])
stats_out = {}
for v in variables:
    x = np.array([e[v] for e in ev])
    stats_out[v] = {
        "vs_mag": contraste(x, mag),
        "vs_logmag": contraste(x, logmag),
        "vs_logmag_sin_carrington": contraste(x[sin_carr], logmag[sin_carr]),
        "rango_eventos": [float(x.min()), float(x.max())],
    }

# ---------------- cuánto varía físicamente (mensual 1859-2024) ----------------
serie = {f"{k}_{s}": [] for s in SETS for k in "EVTC"}
serie["baricentro_real_rsun"] = []; serie["S_stefani"] = []
d = date(1859, 1, 15)
while d <= date(2024, 12, 15):
    pos = positions(d)
    for s, names in SETS.items():
        E, V, T, C = ftrt(pos, names)
        serie[f"E_{s}"].append(E / MU_REF[s]); serie[f"V_{s}"].append(V / MU_REF[s])
        serie[f"T_{s}"].append(T / MU_REF[s]); serie[f"C_{s}"].append(C)
    serie["baricentro_real_rsun"].append(pos["_ssb_rsun"])
    serie["S_stefani"].append(alineacion_S(pos))
    d = date(d.year + (d.month == 12), d.month % 12 + 1, 15)
variacion = {k: dict(min=float(np.min(v)), max=float(np.max(v)),
                     p5=float(np.percentile(v, 5)), p95=float(np.percentile(v, 95)),
                     ratio_max_min=float(np.max(v) / np.min(v)) if np.min(v) > 0 else None)
             for k, v in serie.items()}

# percentiles de los eventos dentro de la distribución mensual
percentiles = {}
for v in ["E_todos8", "V_todos8", "T_todos8", "C_todos8",
          "baricentro_real_rsun", "S_stefani"]:
    ref = np.array(serie[v])
    percentiles[v] = [float((ref < e[v]).mean() * 100) for e in ev]

# ---------------- arqueología ----------------
# fórmulas literales del repo (src/ftrt_calculator.py, src/utils.py)
avg = {"Jupiter": 5.203, "Saturn": 9.537, "Uranus": 19.191,
       "Neptune": 30.069, "Venus": 0.723, "Earth": 1.000}
masas_repo = {"Jupiter": 1.0, "Saturn": 0.299, "Uranus": 0.0457,
              "Neptune": 0.0537, "Venus": 0.00257, "Earth": 0.00315}
offline_literal = sum(masas_repo[p] * 696000 / avg[p] ** 3 for p in avg)
arqueologia = dict(
    offline_literal_constante=float(offline_literal),
    offline_baricentro=float(abs(avg["Jupiter"] - 5.2) * 0.5),
    online_baricentro_formula=float((5.2 - 1.0) * 0.001),
    utils_baricentro_formula=float(abs((1.0 / 1.299) * (5.203 - 1.0) * 215 * 0.005)),
    ftrt_csv_rango=[float(min(e["ftrt_csv"] for e in ev)),
                    float(max(e["ftrt_csv"] for e in ev))],
    ftrt_csv_ratio=float(max(e["ftrt_csv"] for e in ev) /
                         min(e["ftrt_csv"] for e in ev)),
    dist_jupiter_error_ua=[float(e["dist_jupiter_csv"] - e["dist_jupiter_real"]) for e in ev],
    dist_saturno_error_ua=[float(e["dist_saturno_csv"] - e["dist_saturno_real"]) for e in ev],
    baricentro_csv_vs_real_r=float(np.corrcoef(
        [e["baricentro_csv"] for e in ev],
        [e["baricentro_real_rsun"] for e in ev])[0, 1]),
    ftrt_csv_vs_baricentro_csv_r=float(np.corrcoef(
        [e["ftrt_csv"] for e in ev], [e["baricentro_csv"] for e in ev])[0, 1]),
    ftrt_csv_vs_logmag_R2=float(np.corrcoef(
        [e["ftrt_csv"] for e in ev], logmag)[0, 1] ** 2),
    alertas_inconsistentes=[
        f"{e['fecha']} {e['nombre']}: FTRT {e['ftrt_csv']} etiquetado "
        f"{e['alerta_csv']} (umbrales del repo: <1.5 NORMAL, 1.5-2.5 ELEVADO, "
        f"2.5-4 CRÍTICO, >4 EXTREMO)"
        for e in ev if e["alerta_csv"] != (
            "EXTREMO" if e["ftrt_csv"] >= 4 else "CRÍTICO" if e["ftrt_csv"] >= 2.5
            else "ELEVADO" if e["ftrt_csv"] >= 1.5 else "NORMAL")],
    mu_medio_por_planeta={p: float(m / a ** 3) for p, (_, m, a) in PLANETS.items()},
    mu_ref={s: float(v) for s, v in MU_REF.items()},
)

json.dump(dict(eventos=ev, contraste=stats_out, variacion_mensual_1859_2024=variacion,
               percentiles_eventos=percentiles, arqueologia=arqueologia),
          open(OUT / "results/resultados_ftrt_reproducible.json", "w"), indent=2, ensure_ascii=False)
cols = ["fecha", "nombre", "magnitud", "kp", "ftrt_csv",
        "E_todos8", "V_todos8", "T_todos8", "C_todos8",
        "E_nucleo4", "V_nucleo4", "T_nucleo4", "C_nucleo4",
        "E_repo6", "T_repo6", "E_v-e-j", "T_v-e-j",
        "baricentro_real_rsun", "baricentro_csv", "S_stefani",
        "dist_jupiter_real", "dist_jupiter_csv",
        "dist_saturno_real", "dist_saturno_csv"]
with open(OUT / "data/eventos_ftrt_reproducible.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(cols)
    for e in ev:
        w.writerow([round(e[c], 5) if isinstance(e[c], float) else e[c] for c in cols])

print("=== contraste vs log10(magnitud), n=16 (sin Carrington entre paréntesis) ===")
for v in variables:
    c = stats_out[v]["vs_logmag"]; cs = stats_out[v]["vs_logmag_sin_carrington"]
    print(f"{v:24s} r={c['r']:+.3f} perm_p={c['perm_p']:.4f} rho={c['rho']:+.3f} "
          f"IC95=[{c['boot_ic95'][0]:+.2f},{c['boot_ic95'][1]:+.2f}] "
          f"LOOCV={c['LOOCV_R2']:+.3f}  (sin Carr. r={cs['r']:+.3f})")
print("\n=== variación mensual 1859-2024 (normalizado) ===")
for k, v in variacion.items():
    print(f"{k:24s} min={v['min']:.3f} p5={v['p5']:.3f} p95={v['p95']:.3f} "
          f"max={v['max']:.3f} ratio={v['ratio_max_min']}")
print("\n=== arqueología ===")
print(json.dumps(arqueologia, indent=2, ensure_ascii=False))
print("\n=== eventos ===")
for e in ev:
    print(e["fecha"], e["nombre"][:20], "mag", e["magnitud"],
          "csv", e["ftrt_csv"], "E8", round(e["E_todos8"], 3),
          "V8", round(e["V_todos8"], 3), "T8", round(e["T_todos8"], 3),
          "C8", round(e["C_todos8"], 3), "bari", round(e["baricentro_real_rsun"], 2),
          "S", round(e["S_stefani"], 3))
