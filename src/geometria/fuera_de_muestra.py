#!/usr/bin/env python3
"""Prueba fuera de muestra del detector de geometría FTRT.

Preregistrada en PREREGISTRO-FUERA-DE-MUESTRA.md antes de descargar
datos nuevos: catálogo GST Kp>=5 + FLR X 2025-01-01 a 2026-12-24
(DONKI vía CCMC, misma fuente que el contraste original), controles
caso-cruce misma era 3:1 (30-365 días, mes ±1, sin evento en ±15 días,
pool restringido al periodo fuera de muestra), definiciones/orbes sin
tocar, ventana ±3 días, permutación de signos 20.000, Bonferroni x4,
SSN SILSO suavizado como covariable. Semilla 20261224.
Reutiliza geometría de contraste_donki.py y diseño de contraste_era.py.
Uso: python src/geometria/fuera_de_muestra.py
Salidas: data/geometria/eventos_fuera_de_muestra.csv y, en
results/geometria/, fuera_de_muestra_datos.csv y
resultados_fuera_de_muestra.json. Lee data/geometria/silso_sn_ms.txt;
caché DONKI en data/geometria/datos_donki/ (fuera de Git).
"""
import json
import urllib.request
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

import contraste_donki as base
import contraste_era as era

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "geometria"
RESULTS = ROOT / "results" / "geometria"
START, END = date(2025, 1, 1), date(2026, 12, 24)
era.START, era.END = START, END
era.rng = np.random.default_rng(20261224)


def fetch(ep):
    chunks, s = [], START
    while s <= END:
        e = min(s + timedelta(days=59), END)
        chunks.append((s, e))
        s = e + timedelta(days=1)
    out = []
    for s, e in chunks:
        fn = DATA / "datos_donki" / f"{ep}_{s}_{e}.json"
        fn.parent.mkdir(parents=True, exist_ok=True)
        if fn.exists():
            out.extend(json.loads(fn.read_text()))
            continue
        url = (f"https://ccmc.gsfc.nasa.gov/DONKI/WS/get/{ep}"
               f"?startDate={s}&endDate={e}")
        req = urllib.request.Request(
            url, headers={"User-Agent": "ftrt-fuera-de-muestra/1.0"})
        with urllib.request.urlopen(req, timeout=120) as r:
            data = json.loads(r.read().decode())
        fn.write_text(json.dumps(data))
        out.extend(data)
    print(f"{ep}: {len(out)} registros crudos")
    return out


def event_days():
    rows = []
    for g in fetch("GST"):
        kps = [k["kpIndex"] for k in g.get("allKpIndex") or []]
        if kps and max(kps) >= 5:
            rows.append((g["startTime"][:10], "GST", max(kps)))
    for f in fetch("FLR"):
        if (f.get("classType") or "").startswith("X"):
            rows.append((f["peakTime"][:10], "FLR_X",
                         float(f["classType"][1:] or 0)))
    ev = pd.DataFrame(rows, columns=["fecha", "tipo", "magnitud"])
    ev["fecha"] = pd.to_datetime(ev["fecha"])
    ev = ev[(ev.fecha >= str(START)) & (ev.fecha <= str(END))]
    DATA.mkdir(parents=True, exist_ok=True)
    ev.to_csv(DATA / "eventos_fuera_de_muestra.csv", index=False)
    print(ev.groupby("tipo").size().to_dict(),
          "días de evento únicos:", ev.fecha.nunique(),
          "rango:", ev.fecha.min(), ev.fecha.max())
    return ev


def silso_ssn():
    """SSN suavizado SILSO V2.0 diario; ffill tras el último disponible."""
    rows = []
    for line in (DATA / "silso_sn_ms.txt").read_text().splitlines():
        p = line.split()
        if len(p) >= 5 and float(p[3]) >= 0:
            rows.append((date(int(p[0]), int(p[1]), 15), float(p[3])))
    s = pd.Series({pd.Timestamp(d): v for d, v in rows}).sort_index()
    print("SSN suavizado disponible hasta:", s.index.max().date())
    daily = s.reindex(pd.date_range("2024-01-01", "2027-01-31", freq="D"))
    return daily.interpolate(limit_area="inside").ffill().bfill()


def main():
    ev = event_days()
    event_set = sorted(set(ev.fecha.dt.date))
    d0, d1 = date(2024, 12, 15), date(2027, 1, 15)
    dates = [d0 + timedelta(days=i) for i in range((d1 - d0).days + 1)]
    lon, geo = base.geometry(dates)
    idx = {d: i for i, d in enumerate(dates)}
    figs = {orb: [base.figures_day({k: lon[k][i] for k in base.NAMES}, orb)
                  for i in range(len(dates))] for orb in (8.0, 4.0, 10.0)}
    md = [date(y, m, 15) for y in range(1859, 2025) for m in range(1, 13)]
    _, mgeo = base.geometry(md)
    T_ref = np.sort(mgeo["T"])
    pct = lambda v: 100.0 * np.searchsorted(T_ref, v) / len(T_ref)

    df, res = era.run_design(event_set, set(event_set), geo, figs, idx,
                             pct, "fuera de muestra GST+FLR_X")
    res["rango"] = [str(START), str(END)]
    res["eventos_por_tipo"] = ev.groupby("tipo").size().to_dict()
    ssn = silso_ssn()
    df["ssn"] = [float(ssn[pd.Timestamp(d)]) for d in df.fecha]
    RESULTS.mkdir(parents=True, exist_ok=True)
    df.to_csv(RESULTS / "fuera_de_muestra_datos.csv", index=False)

    import statsmodels.api as sm
    X = pd.DataFrame({
        "T_std": (df["T"] - df["T"].mean()) / df["T"].std(),
        "C_std": (df["C"] - df["C"].mean()) / df["C"].std(),
        "fig_tension": df.fig_tension.astype(float),
        "ssn_std": (df["ssn"] - df["ssn"].mean()) / df["ssn"].std(),
        "sin_mes": np.sin(2 * np.pi * df.fecha.apply(lambda x: x.month) / 12),
        "cos_mes": np.cos(2 * np.pi * df.fecha.apply(lambda x: x.month) / 12),
    })
    y = (df.grupo == "evento").astype(int)
    fit = sm.Logit(y, sm.add_constant(X)).fit(disp=0)
    res["logistica_ssn"] = {k: {"coef": float(fit.params[k]),
                                "p": float(fit.pvalues[k])}
                            for k in X.columns}
    print("logística SSN:", res["logistica_ssn"])

    res["secundarios"] = {}
    for label, tipos in [("solo_GST", ["GST"]), ("solo_FLR_X", ["FLR_X"])]:
        sub = sorted(set(ev[ev.tipo.isin(tipos)].fecha.dt.date))
        _, r = era.run_design(sub, set(event_set), geo, figs, idx, pct, label)
        res["secundarios"][label] = r

    (RESULTS / "resultados_fuera_de_muestra.json").write_text(
        json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print("OK")


if __name__ == "__main__":
    main()
