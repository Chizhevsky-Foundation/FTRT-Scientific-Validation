#!/usr/bin/env python3
"""Contraste DONKI del detector de geometría planetaria FTRT.

Preregistrado en PROPUESTA.md (23-12-2026), aprobado por Benjamín:
«Adelanté». Definiciones y orbes sin tocar tras ver datos:
  aspectos orbe ±6°, figuras orbe ±8°, 8 planetas, ventana ±3 días
  primaria (±15/±30 sensibilidad), T = Σ sin(Δλ)·sqrt(mu_i·mu_j),
  controles 3:1 emparejados por fase Schwabe (±1 año) y estación,
  permutación 20.000, corrección Bonferroni, semilla fija.
Hipótesis con signo: tensión ↑ y coherencia ↓ en eventos mayores;
figuras de tensión (T cuadratura, gran cruz) más frecuentes en evento.

Operacionalización declarada (la propuesta decía «evento solar mayor»
sin umbrales; se fijan aquí antes de calcular geometría):
  GST con Kp máximo >= 5 (G1+), FLR clase X, CME con análisis
  mostAccurate y velocidad >= 1000 km/s. Día de evento = unión.
Desviación técnica declarada: DONKI vía servicio directo CCMC
(ccmc.gsfc.nasa.gov/DONKI/WS/get) en bloques de 60 días, porque
api.nasa.gov con DEMO_KEY limita a 50 peticiones/día y el rango
2010-2024 exige 92 bloques por endpoint. Misma fuente de datos.

Uso: python src/geometria/contraste_donki.py
Salidas: data/geometria/eventos_donki.csv y, en results/geometria/,
contraste_datos.csv y resultados_contraste.json. Datos crudos DONKI
en data/geometria/datos_donki/ (caché descargable, fuera de Git:
se regenera sola al ejecutar, ver docs/geometria/README.md).
"""
import itertools
import json
import math
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from skyfield.api import Loader

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "geometria"
RESULTS = ROOT / "results" / "geometria"
CACHE = DATA / "datos_donki"
CACHE.mkdir(parents=True, exist_ok=True)
RESULTS.mkdir(parents=True, exist_ok=True)
SEED = 20261223
rng = np.random.default_rng(SEED)

START, END = date(2010, 1, 1), date(2024, 12, 31)
load = Loader(str(Path.home() / ".cache/ftrt-ephemeris"))
ts = load.timescale()
eph = load("de440s.bsp")
SUN = eph["sun"]
PLANETS = {
    "Mercurio": ("mercury barycenter", 0.000173),
    "Venus": ("venus barycenter", 0.002564),
    "Tierra": ("earth barycenter", 0.003146),
    "Marte": ("mars barycenter", 0.000337),
    "Júpiter": ("jupiter barycenter", 1.0),
    "Saturno": ("saturn barycenter", 0.29943),
    "Urano": ("uranus barycenter", 0.04569),
    "Neptuno": ("neptune barycenter", 0.05375),
}
NAMES = list(PLANETS)
NUCLEO4 = ["Venus", "Tierra", "Júpiter", "Saturno"]

# ---------------------------------------------------------------- DONKI
def fetch_chunk(args):
    ep, s, e = args
    fn = CACHE / f"{ep}_{s}_{e}.json"
    if fn.exists():
        return ep, json.loads(fn.read_text())
    url = (f"https://ccmc.gsfc.nasa.gov/DONKI/WS/get/{ep}"
           f"?startDate={s}&endDate={e}")
    if ep == "CMEAnalysis":
        url += "&mostAccurateOnly=true&speed=1000"
    for attempt in range(4):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "ftrt-contraste/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read().decode())
            fn.write_text(json.dumps(data))
            return ep, data
        except Exception as ex:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))

def download(ep):
    chunks, s = [], START
    while s <= END:
        e = min(s + timedelta(days=59), END)
        chunks.append((ep, s.isoformat(), e.isoformat()))
        s = e + timedelta(days=1)
    out = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for _, data in pool.map(fetch_chunk, chunks):
            out.extend(data)
    print(f"{ep}: {len(out)} registros crudos")
    return out

def event_days():
    gst, flr, cme = download("GST"), download("FLR"), download("CMEAnalysis")
    rows = []
    for g in gst:
        kps = [k["kpIndex"] for k in g.get("allKpIndex") or []]
        if kps and max(kps) >= 5:
            rows.append((g["startTime"][:10], "GST", max(kps)))
    for f in flr:
        if (f.get("classType") or "").startswith("X"):
            rows.append((f["peakTime"][:10], "FLR_X",
                         float(f["classType"][1:] or 0)))
    for c in cme:
        if (c.get("speed") or 0) >= 1000:
            rows.append((c["associatedCMEstartTime"][:10], "CME_1000",
                         c["speed"]))
    ev = pd.DataFrame(rows, columns=["fecha", "tipo", "magnitud"])
    ev["fecha"] = pd.to_datetime(ev["fecha"])
    ev = ev[(ev.fecha >= str(START)) & (ev.fecha <= str(END))]
    ev.to_csv(DATA / "eventos_donki.csv", index=False)
    print(ev.groupby("tipo").size().to_dict(),
          "días de evento únicos:", ev.fecha.nunique())
    return ev

# ---------------------------------------------------------------- geometría
def positions_for(dates):
    """lon/lat eclípticas heliocéntricas, distancia y mu por planeta."""
    t = ts.utc([d.year for d in dates], [d.month for d in dates],
               [d.day for d in dates], 12)
    lon, lat, mu = {}, {}, {}
    for name, (body, mass) in PLANETS.items():
        vec = (eph[body] - SUN).at(t)
        la, lo, dist = vec.ecliptic_latlon()
        lon[name] = lo.degrees % 360.0
        lat[name] = la.degrees
        mu[name] = mass / dist.au ** 3
    return lon, lat, mu

def sep_arr(a, b):
    d = np.abs(a - b) % 360.0
    return np.minimum(d, 360.0 - d)

def geometry(dates):
    lon, lat, mu = positions_for(dates)
    n = len(dates)
    T = np.zeros(n); T4 = np.zeros(n)
    E = sum(mu[k] for k in NAMES)
    # vectores unitarios 3D y tensor de marea
    V = np.zeros((n, 3)); tens = np.zeros((n, 3, 3))
    for k in NAMES:
        lo, la = np.radians(lon[k]), np.radians(lat[k])
        u = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo),
                      np.sin(la)], axis=1)
        V += mu[k][:, None] * u
        tens += mu[k][:, None, None] * (
            3 * u[:, :, None] * u[:, None, :] - np.eye(3))
    FTRT_V = np.linalg.norm(V, axis=1)
    FTRT_T = np.linalg.norm(tens, axis=(1, 2)) / math.sqrt(6)
    C = FTRT_T / E
    for a, b in itertools.combinations(NAMES, 2):
        w = np.sin(np.radians(sep_arr(lon[a], lon[b]))) * np.sqrt(mu[a] * mu[b])
        T += w
        if a in NUCLEO4 and b in NUCLEO4:
            T4 += w
    return lon, {"T": T, "T_nucleo4": T4, "E": E, "FTRT_V": FTRT_V,
                 "FTRT_T": FTRT_T, "C": C}

def figures_day(lons, orb=8.0):
    """Figuras preregistradas para un día. lons: dict nombre->grados."""
    def is_(a, b, ang):
        d = abs(lons[a] - lons[b]) % 360.0
        return abs(min(d, 360.0 - d) - ang) <= orb
    out = {"T_cuadratura": 0, "gran_cruz": 0, "gran_trigono": 0,
           "desfile": 0}
    for a, b in itertools.combinations(NAMES, 2):
        if is_(a, b, 180):
            for c in NAMES:
                if c not in (a, b) and is_(a, c, 90) and is_(b, c, 90):
                    out["T_cuadratura"] += 1
    for quad in itertools.combinations(NAMES, 4):
        for (a, b), (c, d) in [((quad[0], quad[1]), (quad[2], quad[3])),
                               ((quad[0], quad[2]), (quad[1], quad[3])),
                               ((quad[0], quad[3]), (quad[1], quad[2]))]:
            if (is_(a, b, 180) and is_(c, d, 180) and
                    all(is_(x, y, 90) for x in (a, b) for y in (c, d))):
                out["gran_cruz"] += 1
    for trio in itertools.combinations(NAMES, 3):
        if all(is_(x, y, 120) for x, y in itertools.combinations(trio, 2)):
            out["gran_trigono"] += 1
    sl = sorted(lons.values())
    ext = sl + [x + 360.0 for x in sl]
    if any(ext[i + 4] - ext[i] <= 90.0 for i in range(8)):
        out["desfile"] = 1
    return out

# ---------------------------------------------------------------- fase Schwabe
MINIMA = [date(2008, 12, 1), date(2019, 12, 1), date(2030, 12, 1)]
def schwabe_phase(d):
    prev = max(m for m in MINIMA if m <= d)
    return (d - prev).days / 365.25

# ---------------------------------------------------------------- contraste
def signflip_p(diffs, nperm=20000):
    diffs = np.asarray(diffs, float)
    obs = diffs.mean()
    signs = rng.choice([-1.0, 1.0], size=(nperm, len(diffs)))
    perm = (signs * diffs).mean(axis=1)
    p = (np.sum(np.abs(perm) >= abs(obs)) + 1) / (nperm + 1)
    return obs, p

def auc(ev, ct):
    from scipy.stats import rankdata
    r = rankdata(np.concatenate([ev, ct]))
    return (r[:len(ev)].sum() - len(ev) * (len(ev) + 1) / 2) / (len(ev) * len(ct))

def main():
    ev = event_days()
    event_set = sorted(set(ev.fecha.dt.date))
    # geometría diaria con margen para ventanas ±30
    d0, d1 = date(2009, 11, 15), date(2025, 1, 31)
    dates = [d0 + timedelta(days=i) for i in range((d1 - d0).days + 1)]
    lon, geo = geometry(dates)
    idx = {d: i for i, d in enumerate(dates)}
    figs = {orb: [figures_day({k: lon[k][i] for k in NAMES}, orb)
                  for i in range(len(dates))] for orb in (8.0, 4.0, 10.0)}
    # percentil de T frente a distribución mensual 1859-2024 (día 15)
    md = [date(y, m, 15) for y in range(1859, 2025) for m in range(1, 13)]
    _, mgeo = geometry(md)
    T_ref = np.sort(mgeo["T"])
    pct = lambda v: 100.0 * np.searchsorted(T_ref, v) / len(T_ref)

    def window(d, half):
        i = idx[d]
        sl = slice(i - half, i + half + 1)
        f8 = figs[8.0][i - half:i + half + 1]
        return {
            "T": geo["T"][sl].mean(), "T_pct": pct(geo["T"][sl].mean()),
            "T_nucleo4": geo["T_nucleo4"][sl].mean(),
            "C": geo["C"][sl].mean(), "FTRT_V": geo["FTRT_V"][sl].mean(),
            "FTRT_E": geo["E"][sl].mean(),
            "fig_tension": int(any(f["T_cuadratura"] or f["gran_cruz"]
                                   for f in f8)),
            "n_T_cuadratura": max(f["T_cuadratura"] for f in f8),
            "n_gran_cruz": max(f["gran_cruz"] for f in f8),
            "fig_alineacion": int(any(f["desfile"] or f["gran_trigono"]
                                      for f in f8)),
            "desfile": int(any(f["desfile"] for f in f8)),
            "gran_trigono": int(any(f["gran_trigono"] for f in f8)),
        }

    # controles: sin evento mayor en ±3 días, emparejados 3:1
    ev_ord = np.array([d.toordinal() for d in event_set])
    cand = []
    d = START
    while d <= END:
        if np.min(np.abs(ev_ord - d.toordinal())) > 3:
            cand.append(d)
        d += timedelta(days=1)
    cand_phase = np.array([schwabe_phase(d) for d in cand])
    cand_month = np.array([d.month for d in cand])
    used = np.zeros(len(cand), bool)
    rows = []
    order = rng.permutation(len(event_set))
    controls_of = {}
    for oi in order:
        d = event_set[oi]
        ph = schwabe_phase(d)
        pool = np.where((cand_month == d.month) &
                        (np.abs(cand_phase - ph) <= 1.0) & ~used)[0]
        if len(pool) < 3:  # reutilizar si el emparejamiento agota el pool
            pool = np.where((cand_month == d.month) &
                            (np.abs(cand_phase - ph) <= 1.0))[0]
        pick = rng.choice(pool, size=3, replace=False)
        used[pick] = True
        controls_of[d] = [cand[j] for j in pick]
    for d in event_set:
        rows.append({"fecha": d, "grupo": "evento", "fase": schwabe_phase(d),
                     **window(d, 3)})
        for c in controls_of[d]:
            rows.append({"fecha": c, "grupo": "control",
                         "fase": schwabe_phase(c), "evento_ref": d,
                         **window(c, 3)})
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS / "contraste_datos.csv", index=False)
    evd = df[df.grupo == "evento"].reset_index(drop=True)
    ctd = df[df.grupo == "control"]
    print(f"eventos {len(evd)} controles {len(ctd)} "
          f"(únicos {ctd.fecha.nunique()})")

    # diferencias emparejadas evento - media de sus 3 controles
    res = {"n_eventos": int(len(evd)), "n_controles": int(len(ctd)),
           "controles_unicos": int(ctd.fecha.nunique()),
           "eventos_por_tipo": ev.groupby("tipo").size().to_dict(),
           "variables": {}}
    ctrl_mean = ctd.groupby("evento_ref").mean(numeric_only=True)
    primary = ["T", "C", "fig_tension", "fig_alineacion"]
    for var in primary + ["T_pct", "T_nucleo4", "FTRT_V", "FTRT_E",
                          "n_T_cuadratura", "n_gran_cruz", "desfile",
                          "gran_trigono"]:
        diffs = evd[var].values - ctrl_mean.loc[evd.fecha, var].values
        obs, p = signflip_p(diffs)
        res["variables"][var] = {
            "media_evento": float(evd[var].mean()),
            "media_control": float(ctd[var].mean()),
            "dif_emparejada": float(obs),
            "d_pareada": float(obs / diffs.std(ddof=1)),
            "auc": float(auc(evd[var].values, ctd[var].values)),
            "p_permutacion": float(p),
            "p_bonferroni4": float(min(1.0, 4 * p)) if var in primary else None,
        }
        print(var, res["variables"][var])

    # regresión logística con fase y estación como covariables
    import statsmodels.api as sm
    X = pd.DataFrame({
        "T_std": (df["T"] - df["T"].mean()) / df["T"].std(),
        "C_std": (df["C"] - df["C"].mean()) / df["C"].std(),
        "fig_tension": df.fig_tension,
        "fase": df.fase,
        "sin_mes": np.sin(2 * np.pi * df.fecha.apply(lambda x: x.month) / 12),
        "cos_mes": np.cos(2 * np.pi * df.fecha.apply(lambda x: x.month) / 12),
    })
    y = (df.grupo == "evento").astype(int)
    fit = sm.Logit(y, sm.add_constant(X)).fit(disp=0)
    res["logistica"] = {k: {"coef": float(fit.params[k]),
                            "p": float(fit.pvalues[k])} for k in X.columns}
    print(res["logistica"])
    # diagnóstico post hoc declarado: el catálogo CMEAnalysis no es
    # homogéneo en el tiempo (170 CME>=1000 en 2024 frente a 36 en 2014);
    # regresión añadiendo año y contraste por tipo de evento.
    X2 = X.assign(anio=df.fecha.apply(lambda x: x.year) - 2017)
    fit2 = sm.Logit(y, sm.add_constant(X2)).fit(disp=0)
    res["logistica_con_anio"] = {k: {"coef": float(fit2.params[k]),
                                     "p": float(fit2.pvalues[k])}
                                 for k in X2.columns}
    print(res["logistica_con_anio"])
    res["por_tipo_posthoc"] = {}
    ev_types = ev.groupby(ev.fecha.dt.date)["tipo"].apply(set)
    for tipo in ("GST", "FLR_X", "CME_1000"):
        sub = [d for d in event_set if tipo in ev_types.get(d, set())]
        res["por_tipo_posthoc"][tipo] = {"n_dias": len(sub)}
        subdf = evd[evd.fecha.isin(sub)]
        for var in ("T", "C", "fig_tension", "desfile"):
            diffs = (subdf[var].values -
                     ctrl_mean.loc[subdf.fecha, var].values)
            obs, p = signflip_p(diffs)
            res["por_tipo_posthoc"][tipo][var] = {
                "dif": float(obs), "p": float(p),
                "media_evento": float(subdf[var].mean())}
    print(res["por_tipo_posthoc"])
    # tasas base anuales de geometría (todos los días) como diagnóstico
    res["base_anual"] = {}
    for yr in range(2010, 2025):
        ii = [i for i, d in enumerate(dates) if d.year == yr]
        res["base_anual"][str(yr)] = {
            "T_media": float(geo["T"][ii].mean()),
            "desfile_frac": float(np.mean([figs[8.0][i]["desfile"]
                                           for i in ii])),
            "fig_tension_frac": float(np.mean(
                [bool(figs[8.0][i]["T_cuadratura"] or
                      figs[8.0][i]["gran_cruz"]) for i in ii]))}
    print(res["base_anual"])

    # validación cruzada por bloques de años (AUC fuera de bloque)
    from sklearn.linear_model import LogisticRegression
    years = df.fecha.apply(lambda x: x.year).values
    aucs = []
    for yr in range(2012, 2025, 3):
        te = (years >= yr) & (years < yr + 3)
        if y[te].sum() < 10 or y[~te].sum() < 10:
            continue
        m = LogisticRegression(max_iter=1000).fit(X[~te], y[~te])
        aucs.append(float(auc(m.predict_proba(X[te])[:, 1][y[te].values == 1],
                              m.predict_proba(X[te])[:, 1][y[te].values == 0])))
    res["auc_cv_bloques"] = aucs
    print("AUC CV bloques:", aucs)

    # sensibilidades declaradas: ventana ±15/±30 y orbes ±4/±10 (figuras)
    res["sensibilidades"] = {}
    for half in (15, 30):
        for var in ("T", "C"):
            diffs = []
            for d in event_set:
                i = idx[d]
                evv = geo[var][i - half:i + half + 1].mean()
                ctv = np.mean([geo[var][idx[c] - half:idx[c] + half + 1].mean()
                               for c in controls_of[d]])
                diffs.append(evv - ctv)
            obs, p = signflip_p(np.array(diffs))
            res["sensibilidades"][f"{var}_ventana{half}"] = {
                "dif": float(obs), "p": float(p)}
    for orb in (4.0, 10.0):
        diffs = []
        for d in event_set:
            i = idx[d]
            evv = any(figs[orb][j]["T_cuadratura"] or figs[orb][j]["gran_cruz"]
                      for j in range(i - 3, i + 4))
            ctv = np.mean([any(figs[orb][j]["T_cuadratura"] or
                               figs[orb][j]["gran_cruz"]
                               for j in range(idx[c] - 3, idx[c] + 4))
                           for c in controls_of[d]])
            diffs.append(evv - ctv)
        obs, p = signflip_p(np.array(diffs, float))
        res["sensibilidades"][f"fig_tension_orbe{orb:g}"] = {
            "dif": float(obs), "p": float(p)}
    print(res["sensibilidades"])

    # diagnóstico post hoc de era: el emparejamiento por fase ±1 año
    # admite controles del ciclo anterior (10-12 años), y la geometría
    # tiene tendencia secular (desfile base 0,14 en 2015, 0,84 en 2024).
    ev_idx = evd.set_index("fecha")
    ctd2 = ctd.copy()
    ctd2["dyear"] = [abs(c.year - r.year)
                     for c, r in zip(ctd2.fecha, ctd2.evento_ref)]
    res["diagnostico_era_posthoc"] = {
        "distancia_anios_control": {str(k): int(v) for k, v in
                                    ctd2.dyear.value_counts()
                                    .sort_index().items()}}
    for label, sub in [("controles_dyear_le2", ctd2[ctd2.dyear <= 2]),
                       ("eventos_2010_2019",
                        ctd2[[r.year <= 2019 for r in ctd2.evento_ref]]),
                       ("eventos_2020_2024",
                        ctd2[[r.year >= 2020 for r in ctd2.evento_ref]])]:
        m = sub.groupby("evento_ref").mean(numeric_only=True)
        common = ev_idx.index.intersection(m.index)
        entry = {"n_eventos": int(len(common))}
        for var in ("T", "C", "fig_tension", "desfile"):
            diffs = (ev_idx.loc[common, var].values -
                     m.loc[common, var].values)
            obs, p = signflip_p(diffs)
            entry[var] = {"dif": float(obs), "p": float(p)}
        res["diagnostico_era_posthoc"][label] = entry
    print(res["diagnostico_era_posthoc"])

    (RESULTS / "resultados_contraste.json").write_text(
        json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print("OK")

if __name__ == "__main__":
    main()
