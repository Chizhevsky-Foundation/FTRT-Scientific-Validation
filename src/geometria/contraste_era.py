#!/usr/bin/env python3
"""Afinación era del detector de geometría FTRT.

Preregistrado en PREREGISTRO-ERA.md antes de calcular resultados:
catálogo homogéneo GST Kp>=5 + FLR X (CME secundario separado),
controles caso-cruce misma era (30-365 días, mes ±1, sin evento
primario en ±15 días, 3:1), definiciones/orbes sin tocar, ventana
±3 días, permutación de signos 20.000, Bonferroni x4, SSN SILSO
suavizado como covariable. Semilla 20261223.
Reutiliza geometría y caché DONKI de contraste_donki.py.
Uso: python src/geometria/contraste_era.py
Lee data/geometria/eventos_donki.csv (generado por contraste_donki.py)
y data/geometria/silso_sn_ms.txt (se descarga de SILSO si falta).
Salidas en results/geometria/: contraste_era_datos.csv,
resultados_era.json.
"""
import json
import urllib.request
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

import contraste_donki as base

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "geometria"
RESULTS = ROOT / "results" / "geometria"
SEED = 20261223
rng = np.random.default_rng(SEED)
START, END = date(2010, 1, 1), date(2024, 12, 31)


def silso_ssn():
    """SSN mensual suavizado SILSO V2.0 -> serie diaria interpolada."""
    fn = DATA / "silso_sn_ms.txt"
    if not fn.exists():
        url = "https://www.sidc.be/SILSO/DATA/SN_ms_tot_V2.0.txt"
        req = urllib.request.Request(url, headers={"User-Agent": "ftrt-era/1.0"})
        fn.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    rows = []
    for line in fn.read_text().splitlines():
        p = line.split()
        if len(p) >= 5:
            y, m = int(p[0]), int(p[1])
            smooth = float(p[3])  # SN_ms: media mensual suavizada
            if smooth >= 0:
                rows.append((date(y, m, 15), smooth))
    s = pd.Series({pd.Timestamp(d): v for d, v in rows}).sort_index()
    daily = s.reindex(pd.date_range("2009-01-01", "2025-12-31", freq="D"))
    return daily.interpolate().ffill().bfill()


def signflip_p(diffs, nperm=20000):
    diffs = np.asarray(diffs, float)
    obs = diffs.mean()
    signs = rng.choice([-1.0, 1.0], size=(nperm, len(diffs)))
    perm = (signs * diffs).mean(axis=1)
    p = (np.sum(np.abs(perm) >= abs(obs)) + 1) / (nperm + 1)
    return float(obs), float(p)


def run_design(event_set, exclude_set, geo, figs, idx, pct, label):
    """Caso-cruce misma era. exclude_set: días con evento primario."""
    excl_ord = np.array(sorted(d.toordinal() for d in exclude_set))
    # candidatos: sin evento primario en ±15 días
    cand = []
    d = START
    while d <= END:
        if np.min(np.abs(excl_ord - d.toordinal())) > 15:
            cand.append(d)
        d += timedelta(days=1)
    cand_ord = np.array([c.toordinal() for c in cand])
    cand_month = np.array([c.month for c in cand])
    used = np.zeros(len(cand), bool)
    controls_of, dists, sin_control = {}, [], 0
    for d in [event_set[i] for i in rng.permutation(len(event_set))]:
        dm = np.abs(cand_month - d.month)
        dm = np.minimum(dm, 12 - dm)
        dt = np.abs(cand_ord - d.toordinal())
        pool = np.where((dm <= 1) & (dt >= 30) & (dt <= 365) & ~used)[0]
        if len(pool) < 3:
            pool = np.where((dm <= 1) & (dt >= 30) & (dt <= 365))[0]
        if len(pool) < 3:
            sin_control += 1
            continue
        pick = rng.choice(pool, size=3, replace=False)
        used[pick] = True
        controls_of[d] = [cand[j] for j in pick]
        dists.extend(int(dt[j]) for j in pick)
    ev_ok = [d for d in event_set if d in controls_of]
    print(f"[{label}] eventos {len(event_set)} con controles {len(ev_ok)} "
          f"sin control {sin_control} distancia mediana "
          f"{int(np.median(dists))} días (rango {min(dists)}-{max(dists)})")

    def window(d, half=3):
        i = idx[d]
        sl = slice(i - half, i + half + 1)
        f8 = figs[8.0][i - half:i + half + 1]
        return {
            "T": geo["T"][sl].mean(), "T_pct": pct(geo["T"][sl].mean()),
            "T_nucleo4": geo["T_nucleo4"][sl].mean(),
            "C": geo["C"][sl].mean(), "FTRT_V": geo["FTRT_V"][sl].mean(),
            "fig_tension": int(any(f["T_cuadratura"] or f["gran_cruz"]
                                   for f in f8)),
            "n_T_cuadratura": max(f["T_cuadratura"] for f in f8),
            "n_gran_cruz": max(f["gran_cruz"] for f in f8),
            "fig_alineacion": int(any(f["desfile"] or f["gran_trigono"]
                                      for f in f8)),
            "desfile": int(any(f["desfile"] for f in f8)),
            "gran_trigono": int(any(f["gran_trigono"] for f in f8)),
        }

    rows = []
    for d in ev_ok:
        rows.append({"fecha": d, "grupo": "evento", "evento_ref": d,
                     **window(d)})
        for c in controls_of[d]:
            rows.append({"fecha": c, "grupo": "control", "evento_ref": d,
                         "dist_dias": abs((c - d).days), **window(c)})
    df = pd.DataFrame(rows)
    evd = df[df.grupo == "evento"].set_index("fecha")
    ctd = df[df.grupo == "control"]
    ctrl_mean = ctd.groupby("evento_ref").mean(numeric_only=True)
    primary = ["T", "C", "fig_tension", "fig_alineacion"]
    out = {"n_eventos": len(ev_ok), "n_controles": int(len(ctd)),
           "controles_unicos": int(ctd.fecha.nunique()),
           "dist_mediana_dias": int(np.median(dists)),
           "dist_rango": [int(min(dists)), int(max(dists))],
           "variables": {}}
    for var in primary + ["T_pct", "T_nucleo4", "FTRT_V", "desfile",
                          "gran_trigono", "n_T_cuadratura", "n_gran_cruz"]:
        diffs = evd[var].values - ctrl_mean.loc[evd.index, var].values
        obs, p = signflip_p(diffs)
        out["variables"][var] = {
            "media_evento": float(evd[var].mean()),
            "media_control": float(ctd[var].mean()),
            "dif_emparejada": obs,
            "d_pareada": float(obs / diffs.std(ddof=1)),
            "auc": float(base.auc(evd[var].values, ctd[var].values)),
            "p_permutacion": p,
            "p_bonferroni4": float(min(1.0, 4 * p)) if var in primary else None,
        }
        print(f"[{label}] {var}: dif {obs:+.5f} d {out['variables'][var]['d_pareada']:+.3f} "
              f"p {p:.4f} bonf {out['variables'][var]['p_bonferroni4']}")
    # sensibilidades: ventana ±15 (T, C) y orbes figuras
    sens = {}
    for var in ("T", "C"):
        diffs = []
        for d in ev_ok:
            i = idx[d]
            evv = geo[var][i - 15:i + 16].mean()
            ctv = np.mean([geo[var][idx[c] - 15:idx[c] + 16].mean()
                           for c in controls_of[d]])
            diffs.append(evv - ctv)
        obs, p = signflip_p(np.array(diffs))
        sens[f"{var}_ventana15"] = {"dif": obs, "p": p}
    for orb in (4.0, 10.0):
        diffs = []
        for d in ev_ok:
            i = idx[d]
            evv = any(figs[orb][j]["T_cuadratura"] or figs[orb][j]["gran_cruz"]
                      for j in range(i - 3, i + 4))
            ctv = np.mean([any(figs[orb][j]["T_cuadratura"] or
                               figs[orb][j]["gran_cruz"]
                               for j in range(idx[c] - 3, idx[c] + 4))
                           for c in controls_of[d]])
            diffs.append(evv - ctv)
        obs, p = signflip_p(np.array(diffs, float))
        sens[f"fig_tension_orbe{orb:g}"] = {"dif": obs, "p": p}
    out["sensibilidades"] = sens
    print(f"[{label}] sensibilidades {sens}")
    return df, out


def main():
    ev = pd.read_csv(DATA / "eventos_donki.csv", parse_dates=["fecha"])
    prim = ev[ev.tipo.isin(["GST", "FLR_X"])]
    event_set = sorted(set(prim.fecha.dt.date))
    print("eventos primarios GST+FLR_X días únicos:", len(event_set),
          prim.groupby("tipo").size().to_dict())
    # geometría diaria con margen
    d0, d1 = date(2009, 11, 15), date(2025, 1, 31)
    dates = [d0 + timedelta(days=i) for i in range((d1 - d0).days + 1)]
    lon, geo = base.geometry(dates)
    idx = {d: i for i, d in enumerate(dates)}
    figs = {orb: [base.figures_day({k: lon[k][i] for k in base.NAMES}, orb)
                  for i in range(len(dates))] for orb in (8.0, 4.0, 10.0)}
    md = [date(y, m, 15) for y in range(1859, 2025) for m in range(1, 13)]
    _, mgeo = base.geometry(md)
    T_ref = np.sort(mgeo["T"])
    pct = lambda v: 100.0 * np.searchsorted(T_ref, v) / len(T_ref)

    df, res = run_design(event_set, set(event_set), geo, figs, idx, pct,
                         "primario GST+FLR_X")
    ssn = silso_ssn()
    df["ssn"] = [float(ssn[pd.Timestamp(d)]) for d in df.fecha]
    RESULTS.mkdir(parents=True, exist_ok=True)
    df.to_csv(RESULTS / "contraste_era_datos.csv", index=False)

    # logística con SSN como covariable (preregistrada)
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

    # secundarios declarados: solo GST, solo FLR X, CME separado
    res["secundarios"] = {}
    for label, tipos in [("solo_GST", ["GST"]), ("solo_FLR_X", ["FLR_X"]),
                         ("CME_1000", ["CME_1000"])]:
        sub = sorted(set(ev[ev.tipo.isin(tipos)].fecha.dt.date))
        _, r = run_design(sub, set(event_set), geo, figs, idx, pct, label)
        res["secundarios"][label] = r

    (RESULTS / "resultados_era.json").write_text(
        json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print("OK")


if __name__ == "__main__":
    main()
