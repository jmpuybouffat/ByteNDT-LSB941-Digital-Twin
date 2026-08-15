# -*- coding: utf-8 -*-
"""
BYTE NDT - LSB941 - CIVA-LIKE US SCAN CONTINUATION
==================================================

SAME WORKING FILENAME AS THE SUCCESSFUL R04D BRANCH.

FROZEN INSPECTION LOGIC
-----------------------
PA1 is positioned on the OPPOSITE EXTRADOS and inspects C1 / INTRADOS only.
PA2 is positioned on the OPPOSITE INTRADOS and inspects C2 / EXTRADOS only.

No cross-side EDM analysis is performed.

The script consumes the successful R04D outputs and runs, in ONE execution:

    PA1 -> C1
        target EDMs C1 only
        coherent RF scan
        A-scan / S-scan / B-scan / C-scan, CIVA-like palette
        physical R04D geometry-echo candidates
        G1/G2 RF-assisted tracking WITHOUT inventing G2
        Inspection Health
        local 64x64 FMC
        3D TFM volume
        maximum XYZ
        -6 dB / -12 dB sizing
        XY / XZ / YZ + indication-axis slice

    THEN IMMEDIATELY

    PA2 -> C2
        target EDMs C2 only
        exact same chain

Physics used for the EDM Twin response:
    Kirchhoff-like planar-face term
    + GTD-like end/tip diffraction terms
    + weak Born-like diffuse term when applicable
    + coherent RF phase summation

IMPORTANT SCIENTIFIC BOUNDARY
-----------------------------
- R04D geometric scan, delay laws and full-groove coverage are consumed
  as already validated engineering gates.
- G1/G2 are NOT fabricated. If R04D/RF evidence does not support two
  persistent references, Inspection Health remains PENDING/REVIEW.
- No final C/NC is issued while G1/G2 are not qualified.
- 3 mm target EDM reference is scaled to 50% FSH independently for each exam.
- Rexolite 1422 is now introduced as the working wedge material hypothesis
  with cL = 2.3622 mm/us for Snell-law bookkeeping.
- Steel-side equivalent delay laws remain NOT hardware-ready until exact
  wedge geometry, physical entry reference and vendor timing convention
  are frozen.
"""

from pathlib import Path
import json
import math
import os
import sys
import traceback

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


BUILD_ID = "LSB941_US_DEMO_B006_VOLUMETRIC_EDM_G1G2_CONTEXT_20260815"

PROJECT = Path(r"D:\ARCHIVES_PROJETS\PROJET_BYTENDT_AI")
SCRIPTS = PROJECT / "01_SCRIPTS"

OUT = (
    SCRIPTS
    / "09_RESULTS_REPORTS"
    / "LSB941_TWIN_V1"
    / "US_DEMONSTRATOR"
)
OUT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# INPUTS FROM SUCCESSFUL R04D / VALIDATED GEOMETRY
# ---------------------------------------------------------------------------
SHOTS_CSV = OUT / "BYTE_NDT_LSB941_US_SHOTS.csv"
DELAY_NPZ = OUT / "BYTE_NDT_LSB941_DELAY_LAWS_STEEL_EQUIV.npz"
R04D_CANDIDATES_CSV = OUT / "BYTE_NDT_LSB941_G1_G2_SPECULAR_CANDIDATES.csv"
R04D_TRACKS_CSV = OUT / "BYTE_NDT_LSB941_G1_G2_SPECULAR_TRACKS.csv"
R04D_JSON = OUT / "BYTE_NDT_LSB941_G1_G2_SPECULAR_PATHS.json"
COVERAGE_JSON = OUT / "BYTE_NDT_LSB941_FOCAL_COVERAGE.json"

REF = (
    SCRIPTS
    / "03_SCAN_PATHS"
    / "output"
    / "00_VALID_REFERENCE"
)

C1_CURVE = REF / "C1_INDICATION_Fusion_SAFE.csv"
C2_CURVE = REF / "C2_INDICATION_Fusion_SAFE.csv"
INTRADOS_SURFACE = REF / "LSB941_Intrados.csv"
EXTRADOS_SURFACE = REF / "LSB941_Extrados.csv"

EDM_TABLE = (
    SCRIPTS
    / "09_RESULTS_REPORTS"
    / "LSB941_TWIN_V1"
    / "13_RESTART_VALIDATION_TWIN"
    / "07_REPORTS"
    / "VALIDATION_01_EDM_TABLE.csv"
)

# ---------------------------------------------------------------------------
# FIXED OUTPUT NAMES - OVERWRITTEN, NO VERSION CASCADE
# ---------------------------------------------------------------------------
SCAN_PA1_HTML = OUT / "BYTE_NDT_LSB941_CIVA_SCAN_PA1_C1.html"
SCAN_PA2_HTML = OUT / "BYTE_NDT_LSB941_CIVA_SCAN_PA2_C2.html"
TFM_PA1_HTML = OUT / "BYTE_NDT_LSB941_TFM_3D_PA1_C1.html"
TFM_PA2_HTML = OUT / "BYTE_NDT_LSB941_TFM_3D_PA2_C2.html"
ACTIVE_PA1_HTML = OUT / "BYTE_NDT_LSB941_ACTIVE_SCAN_PA1_C1.html"
ACTIVE_PA2_HTML = OUT / "BYTE_NDT_LSB941_ACTIVE_SCAN_PA2_C2.html"
REPORT_PA1_HTML = OUT / "BYTE_NDT_LSB941_REPORT_PA1_C1.html"
REPORT_PA2_HTML = OUT / "BYTE_NDT_LSB941_REPORT_PA2_C2.html"
REPORT_HTML = OUT / "BYTE_NDT_LSB941_DEMONSTRATOR_REPORT.html"

DETECTIONS_CSV = OUT / "BYTE_NDT_LSB941_DETECTIONS.csv"
HEALTH_CSV = OUT / "BYTE_NDT_LSB941_INSPECTION_HEALTH.csv"
ML_CSV = OUT / "BYTE_NDT_LSB941_ML_FEATURES.csv"
AUDIT_JSON = OUT / "BYTE_NDT_LSB941_DEMONSTRATOR_AUDIT.json"
DEVICE_JSON = OUT / "BYTE_NDT_LSB941_DEVICE_SETTINGS.json"
RF_NPZ = OUT / "BYTE_NDT_LSB941_RF_SCAN.npz"
FMC_PA1_NPZ = OUT / "BYTE_NDT_LSB941_FMC_TFM_PA1_C1.npz"
FMC_PA2_NPZ = OUT / "BYTE_NDT_LSB941_FMC_TFM_PA2_C2.npz"
LOG_OUT = OUT / "BYTE_NDT_LSB941_CIVA_SCAN.log.txt"

DEMO_HOME_HTML = OUT / "BYTE_NDT_LSB941_US_DEMO_SELECT_C1_C2.html"
COMMUNICATION_HOME_HTML = OUT / "BYTE_NDT_LSB941_COMMUNICATION_DEMO.html"
USER_GUIDE_HTML = OUT / "BYTE_NDT_LSB941_USER_GUIDE_FR_EN.html"

DETECTIONS_PA1_CSV = OUT / "BYTE_NDT_LSB941_DETECTIONS_PA1_C1.csv"
DETECTIONS_PA2_CSV = OUT / "BYTE_NDT_LSB941_DETECTIONS_PA2_C2.csv"
HEALTH_PA1_CSV = OUT / "BYTE_NDT_LSB941_HEALTH_PA1_C1.csv"
HEALTH_PA2_CSV = OUT / "BYTE_NDT_LSB941_HEALTH_PA2_C2.csv"

ML_PA1_CSV = OUT / "BYTE_NDT_LSB941_ML_FEATURES_PA1_C1.csv"
ML_PA2_CSV = OUT / "BYTE_NDT_LSB941_ML_FEATURES_PA2_C2.csv"
ML_VARIATION_SCHEMA_JSON = OUT / "BYTE_NDT_LSB941_ML_VARIATION_SCHEMA.json"

DEVICE_LAWS_PA1_CSV = OUT / "BYTE_NDT_LSB941_DEVICE_NEUTRAL_LAWS_PA1_C1.csv"
DEVICE_LAWS_PA2_CSV = OUT / "BYTE_NDT_LSB941_DEVICE_NEUTRAL_LAWS_PA2_C2.csv"
EXCHANGE_MANIFEST_JSON = OUT / "BYTE_NDT_LSB941_EXCHANGE_MANIFEST.json"

EDM_ANALYSIS_PA1_DIR = OUT / "EDM_ANALYSIS_PA1_C1"
EDM_ANALYSIS_PA2_DIR = OUT / "EDM_ANALYSIS_PA2_C2"
EDM_ANALYSIS_PA1_INDEX = OUT / "BYTE_NDT_LSB941_EDM_ANALYSIS_PA1_C1.html"
EDM_ANALYSIS_PA2_INDEX = OUT / "BYTE_NDT_LSB941_EDM_ANALYSIS_PA2_C2.html"
EDM_METROLOGY_PA1_CSV = OUT / "BYTE_NDT_LSB941_EDM_METROLOGY_PA1_C1.csv"
EDM_METROLOGY_PA2_CSV = OUT / "BYTE_NDT_LSB941_EDM_METROLOGY_PA2_C2.csv"

# ---------------------------------------------------------------------------
# FROZEN US PARAMETERS
# ---------------------------------------------------------------------------
F_MHZ = 5.0
C_T_MM_US = 3.23
LAMBDA_MM = C_T_MM_US / F_MHZ

# Working wedge hypothesis for the Digital Twin.
# Rexolite 1422 published velocity of sound: 93,000 in/s = 2.3622 mm/us.
# This freezes the material/velocity hypothesis only. The exact physical wedge
# angle, thickness/profile, array reference and steel-entry geometry still
# require the real hardware definition before device-ready delay-law export.
WEDGE_MATERIAL = "Rexolite 1422"
C_WEDGE_L_MM_US = 2.3622
WEDGE_MATERIAL_STATUS = "PROVISIONAL_WORKING_HYPOTHESIS"
WEDGE_NOMINAL_STEEL_SHEAR_DEG = 45.0

def rexolite_incident_angle_deg(steel_shear_deg):
    """Rexolite longitudinal incidence corresponding to steel shear angle.

    Snell:
        sin(alpha_Rexolite_L) / c_Rexolite_L
        = sin(beta_steel_S) / c_steel_S
    """
    beta = np.deg2rad(np.asarray(steel_shear_deg, dtype=float))
    arg = (C_WEDGE_L_MM_US / C_T_MM_US) * np.sin(beta)
    arg = np.clip(arg, -1.0, 1.0)
    return np.rad2deg(np.arcsin(arg))

WEDGE_NOMINAL_INCIDENT_DEG = float(
    rexolite_incident_angle_deg(WEDGE_NOMINAL_STEEL_SHEAR_DEG)
)

THETA_MIN = 40.0
THETA_MAX = 70.0
THETA_STEP = 2.0
SKEW_MIN = -10.0
SKEW_MAX = 10.0
SKEW_STEP = 2.0

FS_MHZ = 50.0
RF_DT_US = 1.0 / FS_MHZ
RF_TMAX_US = 100.0
RF_T_US = np.arange(0.0, RF_TMAX_US + 0.5 * RF_DT_US, RF_DT_US)

PULSE_SIGMA_US = 0.16
BEAM_SIGMA_MM = 1.25

CAL_REFERENCE_MM = 3.0
CAL_REFERENCE_FSH = 50.0
EVALUATION_THRESHOLD_FSH = 50.0

G1_G2_MIN_TOF_SEPARATION_US = 1.0
GATE_HALF_WIDTH_US = 0.70
PERSISTENCE_STRONG_PERCENT = 50.0

# Geometry-reference Twin gate.
# These are engineering stability gates for the demonstrator, NOT hardware qualification.
GEOMETRY_DTOF_LIMIT_US = 0.80
GEOMETRY_RATIO_LIMIT_DB = 3.0
COUPLING_COMMON_MODE_LIMIT_DB = 3.0

FMC_FS_MHZ = 25.0
FMC_DT_US = 1.0 / FMC_FS_MHZ
FMC_SIGMA_US = 0.18

TFM_GRID_STEP_MM = 0.50
TFM_MIN_HALF_EXTENT_MM = 4.0

EPS = 1e-12

CIVA_LIKE = [
    [0.00, "#000000"],
    [0.08, "#000050"],
    [0.18, "#0000B0"],
    [0.32, "#005CFF"],
    [0.46, "#00CCFF"],
    [0.58, "#00D060"],
    [0.70, "#A0DD00"],
    [0.80, "#FFFF00"],
    [0.90, "#FF9900"],
    [0.96, "#FF3300"],
    [1.00, "#FF0000"],
]


# ============================================================================
# BASIC UTILITIES
# ============================================================================
def unit(v):
    v = np.asarray(v, float)
    n = float(np.linalg.norm(v))
    if n < 1e-12:
        return np.zeros(3, float)
    return v / n


def pulse(t_us, center_us, amp, phase_rad=0.0, sigma_us=PULSE_SIGMA_US):
    dt = np.asarray(t_us, float) - float(center_us)
    env = np.exp(-0.5 * (dt / float(sigma_us)) ** 2)
    carrier = np.cos(2.0 * np.pi * F_MHZ * dt + float(phase_rad))
    return float(amp) * env * carrier


def to_db(a, floor=-40.0):
    a = np.asarray(a, float)
    ref = max(float(np.nanmax(np.abs(a))), EPS)
    db = 20.0 * np.log10(np.maximum(np.abs(a), ref * 1e-8) / ref)
    return np.maximum(db, float(floor))


def read_xyz(path):
    errors = []

    for sep in [",", ";", r"\s+"]:
        try:
            d = pd.read_csv(
                path,
                sep=sep,
                engine="python",
                header=None,
                comment="#",
            )
            n = d.apply(pd.to_numeric, errors="coerce")
            if n.shape[1] >= 3:
                a = n.iloc[:, :3].dropna().to_numpy(float)
                if len(a) >= 2:
                    return a
        except Exception as exc:
            errors.append(str(exc))

    for sep in [",", ";"]:
        try:
            d = pd.read_csv(path, sep=sep, engine="python")
            cols = {str(c).strip().lower(): c for c in d.columns}
            for names in [("x", "y", "z"), ("x_mm", "y_mm", "z_mm")]:
                if all(n in cols for n in names):
                    a = d[[cols[n] for n in names]].apply(
                        pd.to_numeric,
                        errors="coerce",
                    ).dropna().to_numpy(float)
                    if len(a) >= 2:
                        return a
        except Exception as exc:
            errors.append(str(exc))

    raise RuntimeError(f"Impossible de lire XYZ: {path} | {errors[-1:]}")


def read_edm_table(path):
    last = None

    for kw in ({"sep": ";"}, {}, {"sep": ";", "decimal": ","}):
        try:
            d = pd.read_csv(path, **kw)
            req = {
                "edm_id", "edm_name", "side",
                "x_center", "y_center", "z_center", "length_mm"
            }
            if req.issubset(d.columns):
                for c in ["x_center", "y_center", "z_center", "length_mm"]:
                    d[c] = pd.to_numeric(d[c], errors="raise")
                d["side"] = d["side"].astype(str).str.strip().str.upper()
                return d
        except Exception as exc:
            last = exc

    raise RuntimeError(f"EDM table illisible: {path} | {last}")


def find_numeric_column(df, tokens):
    best = None
    best_n = -1

    for c in df.columns:
        name = str(c).lower()
        if not any(t in name for t in tokens):
            continue

        v = pd.to_numeric(df[c], errors="coerce")
        n = int(v.notna().sum())

        if n > best_n:
            best = c
            best_n = n

    return best


def exam_column(df):
    for c in ["source_exam", "exam"]:
        if c in df.columns:
            return c

    for c in df.columns:
        vals = df[c].astype(str)
        if vals.str.contains("PA1_C1|PA2_C2", regex=True, na=False).any():
            return c

    return None


def scan_percent_column(df):
    for c in ["scan_percent", "scanner_percent", "scan_pct"]:
        if c in df.columns:
            return c
    return find_numeric_column(df, ["scan", "percent", "pct"])


def path_length_column(df):
    return find_numeric_column(
        df,
        ["closed_path", "path_length", "path_mm", "range_mm", "length_mm"]
    )


def tof_column(df):
    return find_numeric_column(df, ["tof"])


def ensure_candidate_tof(df):
    d = df.copy()
    tc = tof_column(d)

    if tc is not None:
        d["_tof_us"] = pd.to_numeric(d[tc], errors="coerce")
        return d

    pc = path_length_column(d)

    if pc is None:
        raise RuntimeError("R04D candidate: aucune colonne ToF/path reconnue.")

    d["_tof_us"] = pd.to_numeric(d[pc], errors="coerce") / C_T_MM_US
    return d


def candidate_scan_percent(df, shots_exam):
    sc = scan_percent_column(df)

    if sc is not None:
        return pd.to_numeric(df[sc], errors="coerce").to_numpy(float)

    if "pa_index" in df.columns:
        mapping = (
            shots_exam[["pa_index", "scan_percent"]]
            .drop_duplicates("pa_index")
            .set_index("pa_index")["scan_percent"]
        )
        return pd.to_numeric(
            df["pa_index"],
            errors="coerce"
        ).map(mapping).to_numpy(float)

    return np.full(len(df), np.nan)


def nearest_curve_tangent(curve, q):
    curve = np.asarray(curve, float)
    q = np.asarray(q, float)

    i = int(np.argmin(np.sum((curve - q[None, :]) ** 2, axis=1)))

    if i == 0:
        t = curve[1] - curve[0]
    elif i == len(curve) - 1:
        t = curve[-1] - curve[-2]
    else:
        t = curve[i + 1] - curve[i - 1]

    return unit(t), i


def local_surface_normal(surface, q, k=48):
    surface = np.asarray(surface, float)
    q = np.asarray(q, float)

    d2 = np.sum((surface - q[None, :]) ** 2, axis=1)
    kk = min(max(12, int(k)), len(surface))
    idx = np.argpartition(d2, kk - 1)[:kk]
    Q = surface[idx]

    X = Q - np.mean(Q, axis=0)
    cov = X.T @ X / max(len(Q) - 1, 1)

    w, V = np.linalg.eigh(cov)
    return unit(V[:, np.argmin(w)])


def ray_miss(P, D, Q):
    V = Q - P
    along = np.sum(V * D, axis=1)
    closest = P + np.maximum(along, 0.0)[:, None] * D
    miss = np.linalg.norm(Q[None, :] - closest, axis=1)
    return along, miss


def element_offsets(npz):
    return (
        np.asarray(npz["element_dx_mm"], float),
        np.asarray(npz["element_dy_mm"], float),
    )


def aperture_elements(shot, dx, dy):
    P = np.array(
        [shot.pa_x_mm, shot.pa_y_mm, shot.pa_z_mm],
        float
    )
    u = unit([
        shot.aperture_u_x,
        shot.aperture_u_y,
        shot.aperture_u_z,
    ])
    v = unit([
        shot.aperture_v_x,
        shot.aperture_v_y,
        shot.aperture_v_z,
    ])

    return (
        P[None, :]
        + dx[:, None] * u[None, :]
        + dy[:, None] * v[None, :]
    )


# ============================================================================
# R04D GEOMETRY REFERENCES - DO NOT INVENT G2
# ============================================================================
def select_reference_tracks(exam, candidates, track_summary, shots_exam, r04d_json):
    ec = exam_column(track_summary)
    if ec is None:
        raise RuntimeError("R04D tracks: colonne exam/source_exam introuvable.")

    s = track_summary[
        track_summary[ec].astype(str) == exam
    ].copy()

    if s.empty:
        return {
            "G1": None,
            "G2": None,
            "status": "NO_R04D_TRACKS"
        }

    if "track_rank_score" in s.columns:
        s = s.sort_values(
            ["track_rank_score"],
            ascending=False
        )
    elif "PA_persistence_percent" in s.columns:
        s = s.sort_values(
            ["PA_persistence_percent"],
            ascending=False
        )

    lock = (
        r04d_json.get(exam, {}).get("lock", {})
        if isinstance(r04d_json.get(exam, {}), dict)
        else {}
    )

    lock_g1 = lock.get("G1_track_id")
    lock_g2 = lock.get("G2_track_id")

    def row_for_track(track_id):
        if track_id is None or "track_id" not in s.columns:
            return None
        q = s[pd.to_numeric(s["track_id"], errors="coerce") == int(track_id)]
        return None if q.empty else q.iloc[0]

    g1 = row_for_track(lock_g1)
    g2 = row_for_track(lock_g2)

    # If R04D did not lock G1, use strongest physical track as candidate.
    if g1 is None:
        g1 = s.iloc[0]

    # If R04D did not lock G2, select only a DISTINCT second physical track
    # and label it candidate. Never force a duplicate/artificial family.
    if g2 is None:
        tof1 = float(g1.get("ToF_median_us", np.nan))
        for _, r in s.iloc[1:].iterrows():
            tof2 = float(r.get("ToF_median_us", np.nan))
            if (
                np.isfinite(tof1)
                and np.isfinite(tof2)
                and abs(tof2 - tof1) >= G1_G2_MIN_TOF_SEPARATION_US
            ):
                g2 = r
                break

    def track_descriptor(name, row, locked_id):
        if row is None:
            return None

        track_id = (
            int(row["track_id"])
            if "track_id" in row and pd.notna(row["track_id"])
            else None
        )

        persistence = float(
            row.get("PA_persistence_percent", np.nan)
        )

        longest = float(
            row.get("longest_run_percent", np.nan)
        )

        tof = float(
            row.get("ToF_median_us", np.nan)
        )

        return {
            "name": name,
            "track_id": track_id,
            "ToF_median_us": tof,
            "PA_persistence_percent": persistence,
            "longest_run_percent": longest,
            "path_type": str(row.get("dominant_path_type", "")),
            "S1_face_id": (
                int(row["dominant_S1_face_id"])
                if "dominant_S1_face_id" in row
                and pd.notna(row["dominant_S1_face_id"])
                else None
            ),
            "S2_face_id": (
                int(row["dominant_S2_face_id"])
                if "dominant_S2_face_id" in row
                and pd.notna(row["dominant_S2_face_id"])
                else None
            ),
            "lock_status": (
                "LOCKED_BY_R04D"
                if locked_id is not None
                and track_id == int(locked_id)
                else "RF_ASSISTED_PHYSICAL_CANDIDATE"
            )
        }

    G1 = track_descriptor("G1", g1, lock_g1)
    G2 = track_descriptor("G2", g2, lock_g2)

    if G1 is not None and G2 is not None:
        if (
            G1["lock_status"] == "LOCKED_BY_R04D"
            and G2["lock_status"] == "LOCKED_BY_R04D"
        ):
            status = "TWO_REFERENCES_LOCKED_BY_R04D"
        else:
            status = "G1_G2_PHYSICAL_CANDIDATES_RF_REVIEW"
    elif G1 is not None:
        status = "ONLY_G1_PHYSICAL_CANDIDATE"
    else:
        status = "NO_REFERENCE_CANDIDATE"

    return {
        "G1": G1,
        "G2": G2,
        "status": status
    }


def candidate_rows_for_track(
    exam,
    track,
    candidates,
    shots_exam
):
    if track is None:
        return pd.DataFrame()

    ec = exam_column(candidates)
    d = candidates.copy()

    if ec is not None:
        d = d[d[ec].astype(str) == exam].copy()

    if "track_id" in d.columns and track.get("track_id") is not None:
        d = d[
            pd.to_numeric(
                d["track_id"],
                errors="coerce"
            ) == int(track["track_id"])
        ].copy()

    d = ensure_candidate_tof(d)
    d["_scan_percent"] = candidate_scan_percent(d, shots_exam)

    return d[
        np.isfinite(d["_tof_us"])
        & np.isfinite(d["_scan_percent"])
    ].copy()


def track_baseline(
    exam,
    track,
    candidates,
    shots_exam,
    scan_grid
):
    rows = candidate_rows_for_track(
        exam,
        track,
        candidates,
        shots_exam
    )

    if rows.empty:
        if track is None:
            return None

        return np.full(
            len(scan_grid),
            float(track["ToF_median_us"]),
            dtype=float
        )

    xs = []
    ys = []

    for s in scan_grid:
        q = rows[
            np.abs(rows["_scan_percent"] - s) <= 4.0
        ]

        if len(q):
            xs.append(float(s))
            ys.append(float(np.median(q["_tof_us"])))

    if len(xs) >= 2:
        return np.interp(
            scan_grid,
            np.asarray(xs),
            np.asarray(ys)
        )

    return np.full(
        len(scan_grid),
        float(np.median(rows["_tof_us"])),
        dtype=float
    )


def geometry_candidate_rf(
    exam,
    candidates,
    shots_exam,
    scan_grid
):
    """
    Build geometry-echo RF directly from physical R04D candidates.

    Every pulse originates from an R04D closed specular candidate.
    No arbitrary second mesh hit and no artificial G2 pulse is inserted.
    """
    ec = exam_column(candidates)
    d = candidates.copy()

    if ec is not None:
        d = d[d[ec].astype(str) == exam].copy()

    if d.empty:
        return np.zeros(
            (len(scan_grid), len(RF_T_US)),
            dtype=np.float32
        )

    d = ensure_candidate_tof(d)
    d["_scan_percent"] = candidate_scan_percent(d, shots_exam)

    closure_col = find_numeric_column(
        d,
        ["closure_error", "closure_deg"]
    )
    path_col = path_length_column(d)

    if closure_col is not None:
        closure = pd.to_numeric(
            d[closure_col],
            errors="coerce"
        ).fillna(5.0).to_numpy(float)
    else:
        closure = np.full(len(d), 3.0, float)

    if path_col is not None:
        path = pd.to_numeric(
            d[path_col],
            errors="coerce"
        ).fillna(100.0).to_numpy(float)
    else:
        path = (
            pd.to_numeric(
                d["_tof_us"],
                errors="coerce"
            ).fillna(30.0).to_numpy(float)
            * C_T_MM_US
        )

    raw_amp = (
        np.exp(
            -0.5 * (closure / 3.0) ** 2
        )
        / np.sqrt(np.maximum(path, 1.0))
    )

    # Scale remains in the same raw-domain order as EDM reflection terms.
    raw_amp *= 1.0

    b = np.zeros(
        (len(scan_grid), len(RF_T_US)),
        dtype=np.float32
    )

    for (_, r), amp in zip(d.iterrows(), raw_amp):
        s = float(r["_scan_percent"])
        tof = float(r["_tof_us"])

        if not np.isfinite(s) or not np.isfinite(tof):
            continue

        i = int(np.argmin(np.abs(scan_grid - s)))

        b[i] += pulse(
            RF_T_US,
            tof,
            float(amp),
            phase_rad=0.0
        ).astype(np.float32)

    return b


# ============================================================================
# EDM PHYSICS - TARGET SIDE ONLY
# ============================================================================
def edm_response_for_all_shots(
    shots_exam,
    edm_row,
    ccurve,
    controlled_surface
):
    P = shots_exam[
        ["pa_x_mm", "pa_y_mm", "pa_z_mm"]
    ].to_numpy(float)

    D = shots_exam[
        ["ray_x", "ray_y", "ray_z"]
    ].to_numpy(float)

    D /= np.maximum(
        np.linalg.norm(D, axis=1)[:, None],
        1e-12
    )

    Q = np.array(
        [
            float(edm_row.x_center),
            float(edm_row.y_center),
            float(edm_row.z_center),
        ],
        float
    )

    L = float(edm_row.length_mm)

    axis, _ = nearest_curve_tangent(
        ccurve,
        Q
    )

    surf_n = local_surface_normal(
        controlled_surface,
        Q
    )

    face_n = unit(
        np.cross(
            surf_n,
            axis
        )
    )

    # Face-normal sign is irrelevant for |dot|.
    if np.linalg.norm(face_n) < 1e-9:
        # Robust fallback: perpendicular to axis and mean incident direction.
        mean_inc = unit(Q - np.mean(P, axis=0))
        face_n = unit(np.cross(axis, mean_inc))

    tip1 = Q - 0.5 * L * axis
    tip2 = Q + 0.5 * L * axis

    # Center path / beam proximity.
    V = Q[None, :] - P
    range_center = np.linalg.norm(V, axis=1)
    along = np.sum(V * D, axis=1)
    closest = P + np.maximum(along, 0.0)[:, None] * D
    miss_center = np.linalg.norm(Q[None, :] - closest, axis=1)

    # Tip beam proximity.
    _, miss_tip1 = ray_miss(P, D, tip1)
    _, miss_tip2 = ray_miss(P, D, tip2)

    r1 = np.linalg.norm(tip1[None, :] - P, axis=1)
    r2 = np.linalg.norm(tip2[None, :] - P, axis=1)

    forward = along > 0.0

    beam_face = np.exp(
        -0.5 * (miss_center / BEAM_SIGMA_MM) ** 2
    )

    # Kirchhoff: pulse-echo planar contribution stronger when incidence is
    # closer to the EDM face normal.
    spec = np.abs(D @ face_n)
    kirchhoff_mag = (
        L
        * spec ** 2
        * beam_face
        / np.sqrt(np.maximum(range_center, 1.0))
    )

    # GTD tips: broader spatial acceptance, independent coherent phases.
    gtd1_mag = (
        0.48
        * math.sqrt(max(L, 0.1))
        * np.exp(
            -0.5 * (
                miss_tip1 / (1.60 * BEAM_SIGMA_MM)
            ) ** 2
        )
        / np.sqrt(np.maximum(r1, 1.0))
    )

    gtd2_mag = (
        0.48
        * math.sqrt(max(L, 0.1))
        * np.exp(
            -0.5 * (
                miss_tip2 / (1.60 * BEAM_SIGMA_MM)
            ) ** 2
        )
        / np.sqrt(np.maximum(r2, 1.0))
    )

    # GTD distributed edge term: finite-edge diffraction along the EDM axis.
    edge_orientation = np.sqrt(np.clip(1.0 - spec ** 2, 0.0, 1.0))
    gtd_edge_mag = (
        0.32
        * math.sqrt(max(L, 0.1))
        * (0.35 + 0.65 * edge_orientation)
        * np.exp(
            -0.5 * (
                miss_center / (1.90 * BEAM_SIGMA_MM)
            ) ** 2
        )
        / np.sqrt(np.maximum(range_center, 1.0))
    )

    # Born: deliberately weak and broad; not dominant for an EDM notch.
    born_mag = (
        0.08
        * L
        * np.exp(
            -0.5 * (
                miss_center / (2.20 * BEAM_SIGMA_MM)
            ) ** 2
        )
        / np.sqrt(np.maximum(range_center, 1.0))
    )

    tof_face = 2.0 * range_center / C_T_MM_US
    tof_tip1 = 2.0 * r1 / C_T_MM_US
    tof_tip2 = 2.0 * r2 / C_T_MM_US

    phase_face = 2.0 * np.pi * F_MHZ * tof_face
    phase_tip1 = 2.0 * np.pi * F_MHZ * tof_tip1 + 0.65
    phase_tip2 = 2.0 * np.pi * F_MHZ * tof_tip2 - 0.65
    phase_edge = phase_face + 0.25 * np.pi
    phase_born = phase_face - 0.35

    face = kirchhoff_mag * np.exp(1j * phase_face)
    tip1_c = gtd1_mag * np.exp(1j * phase_tip1)
    tip2_c = gtd2_mag * np.exp(1j * phase_tip2)
    edge_c = gtd_edge_mag * np.exp(1j * phase_edge)
    born = born_mag * np.exp(1j * phase_born)

    total = face + tip1_c + tip2_c + edge_c + born

    total = np.where(forward, total, 0.0 + 0.0j)
    face = np.where(forward, face, 0.0 + 0.0j)
    tip1_c = np.where(forward, tip1_c, 0.0 + 0.0j)
    tip2_c = np.where(forward, tip2_c, 0.0 + 0.0j)
    edge_c = np.where(forward, edge_c, 0.0 + 0.0j)
    born = np.where(forward, born, 0.0 + 0.0j)

    return {
        "total": total,
        "kirchhoff": face,
        "gtd1": tip1_c,
        "gtd2": tip2_c,
        "gtd_edge": edge_c,
        "born": born,
        "tof_face_us": tof_face,
        "range_center_mm": range_center,
        "miss_center_mm": miss_center,
        "axis": axis,
        "surface_normal": surf_n,
        "face_normal": face_n,
    }


def compute_target_responses(
    exam,
    target_side,
    shots_exam,
    edm,
    ccurve,
    controlled_surface
):
    target = edm[
        edm["side"].astype(str).str.upper() == target_side
    ].copy()

    if target.empty:
        raise RuntimeError(
            f"{exam}: aucune EDM cible {target_side}"
        )

    rows = []
    response_bank = {}

    for _, e in target.iterrows():
        resp = edm_response_for_all_shots(
            shots_exam,
            e,
            ccurve,
            controlled_surface
        )

        mag = np.abs(resp["total"])
        j = int(np.argmax(mag))
        shot = shots_exam.iloc[j]

        response_bank[str(e.edm_id)] = resp

        rows.append({
            "exam": exam,
            "edm_id": str(e.edm_id),
            "edm_name": str(e.edm_name),
            "target_side": target_side,
            "edm_length_mm": float(e.length_mm),

            "edm_x_mm": float(e.x_center),
            "edm_y_mm": float(e.y_center),
            "edm_z_mm": float(e.z_center),

            "best_shot_row": j,
            "pa_index": int(shot.pa_index),
            "scan_percent": float(shot.scan_percent),
            "theta_deg": float(shot.theta_deg),
            "skew_deg": float(shot.skew_deg),
            "delay_law_index": (
                int(shot.delay_law_index)
                if "delay_law_index" in shots_exam.columns
                else -1
            ),

            "path_range_mm": float(
                resp["range_center_mm"][j]
            ),
            "tof_us": float(
                resp["tof_face_us"][j]
            ),
            "perpendicular_miss_mm": float(
                resp["miss_center_mm"][j]
            ),

            "raw_total": float(mag[j]),
            "raw_kirchhoff": float(
                abs(resp["kirchhoff"][j])
            ),
            "raw_gtd": float(
                abs(
                    resp["gtd1"][j]
                    + resp["gtd2"][j]
                    + resp["gtd_edge"][j]
                )
            ),
            "raw_gtd_edge": float(abs(resp["gtd_edge"][j])),
            "raw_born": float(
                abs(resp["born"][j])
            ),

            "axis_x": float(resp["axis"][0]),
            "axis_y": float(resp["axis"][1]),
            "axis_z": float(resp["axis"][2]),

            "surface_normal_x": float(resp["surface_normal"][0]),
            "surface_normal_y": float(resp["surface_normal"][1]),
            "surface_normal_z": float(resp["surface_normal"][2]),

            "face_normal_x": float(resp["face_normal"][0]),
            "face_normal_y": float(resp["face_normal"][1]),
            "face_normal_z": float(resp["face_normal"][2]),
        })

    out = pd.DataFrame(rows)

    # Calibration ONLY with target EDMs of the current exam.
    cal = out[
        np.isclose(
            out["edm_length_mm"],
            CAL_REFERENCE_MM
        )
    ].copy()

    if cal.empty:
        raise RuntimeError(
            f"{exam}: aucune EDM cible 3 mm pour calibration."
        )

    cal_row = cal.loc[
        cal["raw_total"].idxmax()
    ]

    scale = (
        CAL_REFERENCE_FSH
        / max(
            float(cal_row["raw_total"]),
            EPS
        )
    )

    out["amplitude_FSH_percent"] = out["raw_total"] * scale
    out["kirchhoff_FSH_percent"] = out["raw_kirchhoff"] * scale
    out["gtd_FSH_percent"] = out["raw_gtd"] * scale
    out["gtd_edge_FSH_percent"] = out["raw_gtd_edge"] * scale
    out["born_FSH_percent"] = out["raw_born"] * scale

    out["is_calibration_reference"] = False
    out.loc[cal_row.name, "is_calibration_reference"] = True
    out["calibration_raw_reference"] = float(cal_row["raw_total"])
    out["calibration_gain_factor"] = float(scale)

    out["evaluation_50FSH"] = np.where(
        out["amplitude_FSH_percent"]
        >= EVALUATION_THRESHOLD_FSH,
        "ABOVE_50_FSH",
        "BELOW_50_FSH"
    )

    out["final_C_NC"] = "PENDING_G1_G2_QUALIFICATION"

    out["calibration_reference"] = (
        f"{cal_row['edm_name']} "
        f"({CAL_REFERENCE_MM:.0f} mm) -> "
        f"{CAL_REFERENCE_FSH:.0f}% FSH"
    )

    return out, response_bank, float(scale)


def per_pa_best_response(
    shots_exam,
    resp_complex
):
    """
    For each scanner PA position, retain the strongest theta/skew response.
    """
    df = shots_exam[
        ["pa_index", "scan_percent", "theta_deg", "skew_deg"]
    ].copy()

    df["_mag"] = np.abs(resp_complex)

    idx = (
        df.groupby("pa_index")["_mag"]
        .idxmax()
        .to_numpy(int)
    )

    q = df.loc[idx].sort_values("pa_index")

    return q, idx


# ============================================================================
# RF SCAN
# ============================================================================
def build_rf_scan(
    exam,
    shots_exam,
    detections,
    response_bank,
    geometry_raw,
    scale
):
    pa_map = (
        shots_exam[
            ["pa_index", "scan_percent"]
        ]
        .drop_duplicates("pa_index")
        .sort_values("pa_index")
        .reset_index(drop=True)
    )

    scan_grid = pa_map["scan_percent"].to_numpy(float)

    # Geometry-echo raw RF from physical R04D candidates.
    b_raw = geometry_raw.copy()

    # Target EDM responses - target side only.
    target_banks = {}

    for _, d in detections.iterrows():
        resp = response_bank[str(d.edm_id)]
        q, idx = per_pa_best_response(
            shots_exam,
            resp["total"]
        )

        amp_raw = np.abs(
            resp["total"][idx]
        )

        phase = np.angle(
            resp["total"][idx]
        )

        tof = resp["tof_face_us"][idx]

        target_banks[str(d.edm_id)] = {
            "pa_response": q,
            "shot_indices": idx,
            "amp_raw": amp_raw,
            "phase": phase,
            "tof_us": tof,
        }

        for i in range(len(scan_grid)):
            if i >= len(amp_raw):
                continue

            if amp_raw[i] <= 0.0:
                continue

            b_raw[i] += pulse(
                RF_T_US,
                float(tof[i]),
                float(amp_raw[i]),
                phase_rad=float(phase[i])
            ).astype(np.float32)

    b_fsh = b_raw * float(scale)

    return scan_grid, b_fsh, target_banks


def build_a_scan(
    bscan,
    scan_grid,
    scan_percent
):
    i = int(
        np.argmin(
            np.abs(
                scan_grid - float(scan_percent)
            )
        )
    )
    return i, bscan[i].copy()


def build_s_scan(
    shots_exam,
    edm_row,
    response_bank,
    scale
):
    resp = response_bank[str(edm_row.edm_id)]

    pa_index = int(edm_row.pa_index)

    q = shots_exam[
        shots_exam["pa_index"] == pa_index
    ].copy()

    idx_global = q.index.to_numpy(int)

    theta_vals = np.array(
        sorted(q["theta_deg"].unique()),
        float
    )

    sscan = np.zeros(
        (len(theta_vals), len(RF_T_US)),
        dtype=np.float32
    )

    for it, theta in enumerate(theta_vals):
        qt = q[np.isclose(q["theta_deg"], theta)]

        ids = qt.index.to_numpy(int)

        if len(ids) == 0:
            continue

        mags = np.abs(resp["total"][ids])
        jloc = int(np.argmax(mags))
        j = int(ids[jloc])

        amp = abs(resp["total"][j]) * scale
        phase = float(np.angle(resp["total"][j]))
        tof = float(resp["tof_face_us"][j])

        sscan[it] += pulse(
            RF_T_US,
            tof,
            amp,
            phase
        ).astype(np.float32)

    return theta_vals, sscan


def build_c_scan_all_targets(
    shots_exam,
    detections,
    response_bank,
    scale
):
    pa_map = (
        shots_exam[["pa_index", "scan_percent"]]
        .drop_duplicates("pa_index")
        .sort_values("pa_index")
    )
    scan_vals = pa_map["scan_percent"].to_numpy(float)
    skew_vals = np.array(sorted(shots_exam["skew_deg"].unique()), float)
    cmap = np.zeros((len(skew_vals), len(scan_vals)), dtype=np.float32)
    target_ids = detections["edm_id"].astype(str).tolist()

    for ip, (_, prow) in enumerate(pa_map.iterrows()):
        qp = shots_exam[shots_exam["pa_index"] == int(prow.pa_index)]
        for ik, skew in enumerate(skew_vals):
            qk = qp[np.isclose(qp["skew_deg"], skew)]
            if qk.empty:
                continue
            ids = qk.index.to_numpy(int)
            best = 0.0
            for edm_id in target_ids:
                resp = response_bank[str(edm_id)]
                best = max(best, float(np.max(np.abs(resp["total"][ids]))))
            cmap[ik, ip] = best * scale

    return scan_vals, skew_vals, cmap


def build_c_scan(
    shots_exam,
    edm_row,
    response_bank,
    scale
):
    resp = response_bank[str(edm_row.edm_id)]

    pa_map = (
        shots_exam[
            ["pa_index", "scan_percent"]
        ]
        .drop_duplicates("pa_index")
        .sort_values("pa_index")
    )

    scan_vals = pa_map["scan_percent"].to_numpy(float)
    skew_vals = np.array(
        sorted(shots_exam["skew_deg"].unique()),
        float
    )

    cmap = np.zeros(
        (len(skew_vals), len(scan_vals)),
        dtype=np.float32
    )

    for ip, (_, p) in enumerate(pa_map.iterrows()):
        qp = shots_exam[
            shots_exam["pa_index"] == int(p.pa_index)
        ]

        for ik, skew in enumerate(skew_vals):
            qk = qp[
                np.isclose(
                    qp["skew_deg"],
                    skew
                )
            ]

            if qk.empty:
                continue

            ids = qk.index.to_numpy(int)
            cmap[ik, ip] = (
                float(
                    np.max(
                        np.abs(
                            resp["total"][ids]
                        )
                    )
                )
                * scale
            )

    return scan_vals, skew_vals, cmap


# ============================================================================
# G1/G2 EXTRACTION / INSPECTION HEALTH
# ============================================================================
def extract_reference_from_rf(
    name,
    track,
    baseline,
    scan_grid,
    bscan
):
    if track is None or baseline is None:
        return None, None

    rows = []

    for i, s in enumerate(scan_grid):
        expected = float(baseline[i])

        mask = (
            (RF_T_US >= expected - GATE_HALF_WIDTH_US)
            & (RF_T_US <= expected + GATE_HALF_WIDTH_US)
        )

        if not np.any(mask):
            rows.append({
                "scan_percent": float(s),
                "A_FSH_percent": np.nan,
                "ToF_us": np.nan,
                "expected_ToF_us": expected,
                "DeltaToF_us": np.nan,
            })
            continue

        ids = np.flatnonzero(mask)
        j = ids[
            int(
                np.argmax(
                    np.abs(
                        bscan[i, ids]
                    )
                )
            )
        ]

        rows.append({
            "scan_percent": float(s),
            "A_FSH_percent": float(abs(bscan[i, j])),
            "ToF_us": float(RF_T_US[j]),
            "expected_ToF_us": expected,
            "DeltaToF_us": float(RF_T_US[j] - expected),
        })

    d = pd.DataFrame(rows)

    valid = d[
        np.isfinite(d["A_FSH_percent"])
        & np.isfinite(d["ToF_us"])
    ]

    if valid.empty:
        status = "NO_RF_TRACK"
        persistence = 0.0
        amp_cv = np.nan
        tof_std = np.nan
    else:
        persistence = 100.0 * len(valid) / len(d)

        mean_amp = max(
            float(valid["A_FSH_percent"].mean()),
            EPS
        )

        amp_cv = float(
            valid["A_FSH_percent"].std()
            / mean_amp
        )

        tof_std = float(
            valid["DeltaToF_us"].std()
        )

        if (
            persistence >= PERSISTENCE_STRONG_PERCENT
            and tof_std <= 0.80
        ):
            status = "RF_PERSISTENT_CANDIDATE"
        else:
            status = "RF_PROVISIONAL_CANDIDATE"

    summary = {
        "name": name,
        "track_id": track.get("track_id"),
        "geometry_lock_status": track.get("lock_status"),
        "RF_status": status,
        "RF_persistence_percent": persistence,
        "amplitude_CV": amp_cv,
        "DeltaToF_std_us": tof_std,
        "physical_ToF_median_us": track.get("ToF_median_us"),
        "path_type": track.get("path_type"),
        "S1_face_id": track.get("S1_face_id"),
        "S2_face_id": track.get("S2_face_id"),
    }

    return d, summary


def inspection_health(
    exam,
    refs,
    ref_data
):
    g1 = refs.get("G1")
    g2 = refs.get("G2")

    d1 = ref_data.get("G1")
    d2 = ref_data.get("G2")

    if g1 is None:
        return pd.DataFrame(), {
            "exam": exam,
            "status": "STOP_NO_G1",
            "G1": None,
            "G2": None,
        }

    if g2 is None:
        return (
            d1.rename(
                columns={
                    "A_FSH_percent": "A_G1_FSH_percent",
                    "ToF_us": "ToF_G1_us",
                    "DeltaToF_us": "DeltaToF_G1_us",
                }
            ),
            {
                "exam": exam,
                "status": "PENDING_G2_IDENTIFICATION",
                "G1": refs.get("G1_summary"),
                "G2": None,
            }
        )

    a = d1.rename(
        columns={
            "A_FSH_percent": "A_G1_FSH_percent",
            "ToF_us": "ToF_G1_us",
            "DeltaToF_us": "DeltaToF_G1_us",
        }
    )

    b = d2.rename(
        columns={
            "A_FSH_percent": "A_G2_FSH_percent",
            "ToF_us": "ToF_G2_us",
            "DeltaToF_us": "DeltaToF_G2_us",
        }
    )

    keep_b = [
        "scan_percent",
        "A_G2_FSH_percent",
        "ToF_G2_us",
        "DeltaToF_G2_us",
    ]

    h = a.merge(
        b[keep_b],
        on="scan_percent",
        how="outer"
    )

    h["G1_G2_dB"] = (
        20.0
        * np.log10(
            np.maximum(
                h["A_G1_FSH_percent"],
                EPS
            )
            / np.maximum(
                h["A_G2_FSH_percent"],
                EPS
            )
        )
    )

    valid = h.replace(
        [np.inf, -np.inf],
        np.nan
    ).dropna(
        subset=[
            "A_G1_FSH_percent",
            "A_G2_FSH_percent",
            "ToF_G1_us",
            "ToF_G2_us",
        ]
    )

    if valid.empty:
        status = "REVIEW_G1_G2_NO_COMMON_RF"

    else:
        ratio_std = float(
            valid["G1_G2_dB"].std()
        )

        tof_std = max(
            float(valid["DeltaToF_G1_us"].std()),
            float(valid["DeltaToF_G2_us"].std())
        )

        locked_both = (
            refs["G1_summary"]["geometry_lock_status"]
            == "LOCKED_BY_R04D"
            and refs["G2_summary"]["geometry_lock_status"]
            == "LOCKED_BY_R04D"
        )

        if (
            locked_both
            and ratio_std <= 3.0
            and tof_std <= 0.80
        ):
            status = "PASS_GEOMETRY_REFERENCE_STATUS"
        else:
            status = "REVIEW_G1_G2_RF_CANDIDATES"

    return h, {
        "exam": exam,
        "status": status,
        "G1": refs.get("G1_summary"),
        "G2": refs.get("G2_summary"),
    }


def add_geometry_reference_gate(health):
    """
    Gate permanent G1/G2.

    PASS_TWIN_REFERENCE means:
      - G1 and G2 are both present at this scanner position,
      - both DeltaToF stay inside the engineering stability gate,
      - the G1/G2 amplitude ratio stays close to its median.

    This is a Digital-Twin engineering gate only. It does NOT qualify the
    physical identity of G1/G2 on hardware.
    """
    h = health.copy()

    h["GEOMETRY_GATE"] = "REVIEW"
    h["COUPLING_TREND"] = "NOT_AVAILABLE"
    h["G1_dev_dB"] = np.nan
    h["G2_dev_dB"] = np.nan
    h["G1_G2_dev_dB"] = np.nan

    needed = {
        "A_G1_FSH_percent", "A_G2_FSH_percent",
        "ToF_G1_us", "ToF_G2_us",
        "DeltaToF_G1_us", "DeltaToF_G2_us",
        "G1_G2_dB",
    }
    if h.empty or not needed.issubset(h.columns):
        return h

    valid_amp1 = pd.to_numeric(h["A_G1_FSH_percent"], errors="coerce")
    valid_amp2 = pd.to_numeric(h["A_G2_FSH_percent"], errors="coerce")
    ratio = pd.to_numeric(h["G1_G2_dB"], errors="coerce")

    med1 = float(np.nanmedian(valid_amp1[valid_amp1 > 0])) if np.any(valid_amp1 > 0) else np.nan
    med2 = float(np.nanmedian(valid_amp2[valid_amp2 > 0])) if np.any(valid_amp2 > 0) else np.nan
    med_ratio = float(np.nanmedian(ratio)) if np.any(np.isfinite(ratio)) else np.nan

    if np.isfinite(med1) and med1 > 0:
        h["G1_dev_dB"] = 20.0 * np.log10(np.maximum(valid_amp1, EPS) / med1)
    if np.isfinite(med2) and med2 > 0:
        h["G2_dev_dB"] = 20.0 * np.log10(np.maximum(valid_amp2, EPS) / med2)
    if np.isfinite(med_ratio):
        h["G1_G2_dev_dB"] = ratio - med_ratio

    present = (
        np.isfinite(pd.to_numeric(h["ToF_G1_us"], errors="coerce"))
        & np.isfinite(pd.to_numeric(h["ToF_G2_us"], errors="coerce"))
        & np.isfinite(valid_amp1) & (valid_amp1 > 0)
        & np.isfinite(valid_amp2) & (valid_amp2 > 0)
    )

    dtof_ok = (
        np.abs(pd.to_numeric(h["DeltaToF_G1_us"], errors="coerce")) <= GEOMETRY_DTOF_LIMIT_US
    ) & (
        np.abs(pd.to_numeric(h["DeltaToF_G2_us"], errors="coerce")) <= GEOMETRY_DTOF_LIMIT_US
    )

    ratio_ok = (
        np.abs(pd.to_numeric(h["G1_G2_dev_dB"], errors="coerce"))
        <= GEOMETRY_RATIO_LIMIT_DB
    )

    h.loc[present & dtof_ok & ratio_ok, "GEOMETRY_GATE"] = "PASS_TWIN_REFERENCE"

    # Coupling diagnostic only: common-mode movement of G1 and G2.
    d1 = pd.to_numeric(h["G1_dev_dB"], errors="coerce")
    d2 = pd.to_numeric(h["G2_dev_dB"], errors="coerce")
    both = np.isfinite(d1) & np.isfinite(d2)

    stable = both & (np.abs(d1) <= COUPLING_COMMON_MODE_LIMIT_DB) & (
        np.abs(d2) <= COUPLING_COMMON_MODE_LIMIT_DB
    )
    common = both & ~stable & (
        np.abs(d1 - d2) <= COUPLING_COMMON_MODE_LIMIT_DB
    )
    differential = both & ~stable & ~common

    h.loc[stable, "COUPLING_TREND"] = "STABLE"
    h.loc[common, "COUPLING_TREND"] = "COMMON_MODE_SHIFT"
    h.loc[differential, "COUPLING_TREND"] = "DIFFERENTIAL_SHIFT"

    return h


def geometry_gate_summary(health):
    h = add_geometry_reference_gate(health)
    if h.empty or "GEOMETRY_GATE" not in h.columns:
        return {
            "status": "REVIEW_NO_TWO_REFERENCE_DATA",
            "pass_percent": 0.0,
            "pass_points": 0,
            "total_points": int(len(h)),
        }

    total = int(len(h))
    passed = int((h["GEOMETRY_GATE"] == "PASS_TWIN_REFERENCE").sum())
    pct = 100.0 * passed / max(total, 1)

    if total > 0 and passed == total:
        status = "PASS_TWIN_GEOMETRY_GATE"
    elif passed > 0:
        status = "REVIEW_PARTIAL_GEOMETRY_GATE"
    else:
        status = "STOP_GEOMETRY_GATE"

    return {
        "status": status,
        "pass_percent": float(pct),
        "pass_points": passed,
        "total_points": total,
    }



def attach_reference_ratios(
    detections,
    health
):
    d = detections.copy()

    for c in [
        "A_G1_FSH_percent",
        "A_G2_FSH_percent",
        "IND_G1_dB",
        "IND_G2_dB",
        "G1_G2_dB",
    ]:
        d[c] = np.nan

    if health.empty:
        return d

    for i, r in d.iterrows():
        j = int(
            np.argmin(
                np.abs(
                    health["scan_percent"].to_numpy(float)
                    - float(r.scan_percent)
                )
            )
        )

        h = health.iloc[j]

        if "A_G1_FSH_percent" in health.columns:
            A1 = float(h.get("A_G1_FSH_percent", np.nan))
            d.loc[i, "A_G1_FSH_percent"] = A1

            if np.isfinite(A1) and A1 > 0.0:
                d.loc[i, "IND_G1_dB"] = (
                    20.0
                    * math.log10(
                        max(
                            float(r.amplitude_FSH_percent),
                            EPS
                        )
                        / A1
                    )
                )

        if "A_G2_FSH_percent" in health.columns:
            A2 = float(h.get("A_G2_FSH_percent", np.nan))
            d.loc[i, "A_G2_FSH_percent"] = A2

            if np.isfinite(A2) and A2 > 0.0:
                d.loc[i, "IND_G2_dB"] = (
                    20.0
                    * math.log10(
                        max(
                            float(r.amplitude_FSH_percent),
                            EPS
                        )
                        / A2
                    )
                )

        if "G1_G2_dB" in health.columns:
            d.loc[i, "G1_G2_dB"] = float(
                h.get("G1_G2_dB", np.nan)
            )

    return d


# ============================================================================
# FMC / 3D TFM
# ============================================================================
def fmc_pulse(t, center, amp, phase=0.0):
    dt = t - center
    return (
        amp
        * np.exp(
            -0.5
            * (dt / FMC_SIGMA_US) ** 2
        )
        * np.cos(
            2.0 * np.pi * F_MHZ * dt
            + phase
        )
    )


def make_fmc_scatterers(
    center,
    axis,
    face_normal,
    length_mm
):
    center = np.asarray(center, float)
    axis = unit(axis)
    half = 0.5 * float(length_mm)
    scatterers = [
        {"xyz": center, "coef": 1.00, "phase": 0.0, "kind": "Kirchhoff-face"},
        {"xyz": center - half * axis, "coef": 0.50, "phase": +0.65, "kind": "GTD-tip-1"},
        {"xyz": center + half * axis, "coef": 0.50, "phase": -0.65, "kind": "GTD-tip-2"},
    ]
    for k, u in enumerate(np.linspace(-0.40, 0.40, 5)):
        scatterers.append({
            "xyz": center + (u * float(length_mm)) * axis,
            "coef": 0.13,
            "phase": 0.25 * np.pi + 0.10 * (k - 2),
            "kind": f"GTD-edge-{k+1}"
        })
    scatterers.append({"xyz": center, "coef": 0.08, "phase": -0.35, "kind": "Born-diffuse"})
    return scatterers


def synthesize_fmc(
    element_xyz,
    scatterers
):
    all_r = []

    for sc in scatterers:
        r = np.linalg.norm(
            element_xyz - sc["xyz"][None, :],
            axis=1
        )
        all_r.append(r)

    all_r_flat = np.concatenate(all_r)

    tmin = max(
        0.0,
        2.0 * float(np.min(all_r_flat)) / C_T_MM_US - 2.5
    )

    tmax = (
        2.0 * float(np.max(all_r_flat)) / C_T_MM_US
        + 2.5
    )

    t = np.arange(
        tmin,
        tmax + 0.5 * FMC_DT_US,
        FMC_DT_US
    )

    fmc = np.zeros(
        (64, 64, len(t)),
        dtype=np.float32
    )

    for sc, r in zip(scatterers, all_r):
        tof = (
            r[:, None] + r[None, :]
        ) / C_T_MM_US

        spread = (
            1.0
            / np.sqrt(
                np.maximum(
                    r[:, None] * r[None, :],
                    1.0
                )
            )
        )

        for tx in range(64):
            centers = tof[tx]
            amps = float(sc["coef"]) * spread[tx]

            for rx in range(64):
                fmc[tx, rx] += fmc_pulse(
                    t,
                    float(centers[rx]),
                    float(amps[rx]),
                    float(sc["phase"])
                ).astype(np.float32)

    return t, fmc


def tfm_volume(
    element_xyz,
    t,
    fmc,
    center,
    half_extent
):
    center = np.asarray(center, float)

    x = np.arange(
        center[0] - half_extent,
        center[0] + half_extent + 0.25 * TFM_GRID_STEP_MM,
        TFM_GRID_STEP_MM
    )
    y = np.arange(
        center[1] - half_extent,
        center[1] + half_extent + 0.25 * TFM_GRID_STEP_MM,
        TFM_GRID_STEP_MM
    )
    z = np.arange(
        center[2] - half_extent,
        center[2] + half_extent + 0.25 * TFM_GRID_STEP_MM,
        TFM_GRID_STEP_MM
    )

    X, Y, Z = np.meshgrid(
        x, y, z,
        indexing="ij"
    )

    points = np.column_stack(
        [X.ravel(), Y.ravel(), Z.ravel()]
    )

    flat = fmc.reshape(
        64 * 64,
        fmc.shape[-1]
    )

    dt = float(t[1] - t[0])
    t0 = float(t[0])

    img = np.zeros(
        len(points),
        dtype=np.float32
    )

    tx_idx = np.repeat(
        np.arange(64),
        64
    )
    rx_idx = np.tile(
        np.arange(64),
        64
    )
    ch_idx = np.arange(64 * 64)

    chunk = 96

    for i0 in range(0, len(points), chunk):
        q = points[i0:i0 + chunk]

        dist = np.linalg.norm(
            q[:, None, :] - element_xyz[None, :, :],
            axis=2
        )

        tof = (
            dist[:, tx_idx]
            + dist[:, rx_idx]
        ) / C_T_MM_US

        idx = np.rint(
            (tof - t0) / dt
        ).astype(np.int64)

        valid = (
            (idx >= 0)
            & (idx < fmc.shape[-1])
        )

        idx_clip = np.clip(
            idx,
            0,
            fmc.shape[-1] - 1
        )

        vals = flat[
            ch_idx[None, :],
            idx_clip
        ]

        vals = np.where(
            valid,
            vals,
            0.0
        )

        img[i0:i0 + len(q)] = np.abs(
            np.sum(
                vals,
                axis=1
            )
        ).astype(np.float32)

    volume = img.reshape(
        len(x),
        len(y),
        len(z)
    )

    peak = float(
        np.max(volume)
    )

    if peak > 0.0:
        volume = volume / peak

    return x, y, z, volume


def sizing_from_volume(
    x, y, z,
    volume,
    axis,
    surface_normal
):
    imax = int(np.argmax(volume))
    ix, iy, iz = np.unravel_index(
        imax,
        volume.shape
    )

    max_xyz = np.array(
        [x[ix], y[iy], z[iz]],
        float
    )

    e1 = unit(axis)
    e2 = unit(surface_normal)
    e3 = unit(np.cross(e1, e2))

    if np.linalg.norm(e3) < 1e-9:
        e3 = unit(np.cross(e1, np.array([0.0, 0.0, 1.0])))

    e2 = unit(np.cross(e3, e1))

    X, Y, Z = np.meshgrid(
        x, y, z,
        indexing="ij"
    )

    pts = np.column_stack(
        [X.ravel(), Y.ravel(), Z.ravel()]
    )

    rel = pts - max_xyz[None, :]

    p1 = rel @ e1
    p2 = rel @ e2
    p3 = rel @ e3

    flat = volume.ravel()

    def extents(level):
        mask = flat >= level

        if not np.any(mask):
            return {
                "length_mm": 0.0,
                "depth_mm": 0.0,
                "width_mm": 0.0,
            }

        return {
            "length_mm": float(
                np.max(p1[mask]) - np.min(p1[mask])
            ),
            "depth_mm": float(
                np.max(p2[mask]) - np.min(p2[mask])
            ),
            "width_mm": float(
                np.max(p3[mask]) - np.min(p3[mask])
            ),
        }

    minus6 = extents(
        10.0 ** (-6.0 / 20.0)
    )
    minus12 = extents(
        10.0 ** (-12.0 / 20.0)
    )

    return {
        "max_xyz_mm": max_xyz,
        "max_indices": (ix, iy, iz),
        "e1_indication_axis": e1,
        "e2_depth_axis": e2,
        "e3_width_axis": e3,
        "minus6": minus6,
        "minus12": minus12,
    }


def local_indication_slice(
    element_xyz,
    t,
    fmc,
    center,
    e1,
    e2,
    half_extent
):
    a = np.arange(
        -half_extent,
        half_extent + 0.25 * TFM_GRID_STEP_MM,
        TFM_GRID_STEP_MM
    )
    b = np.arange(
        -half_extent,
        half_extent + 0.25 * TFM_GRID_STEP_MM,
        TFM_GRID_STEP_MM
    )

    A, B = np.meshgrid(
        a, b,
        indexing="ij"
    )

    points = (
        center[None, None, :]
        + A[:, :, None] * e1[None, None, :]
        + B[:, :, None] * e2[None, None, :]
    )

    pts = points.reshape(-1, 3)

    flat = fmc.reshape(
        64 * 64,
        fmc.shape[-1]
    )

    dt = float(t[1] - t[0])
    t0 = float(t[0])

    tx_idx = np.repeat(
        np.arange(64),
        64
    )
    rx_idx = np.tile(
        np.arange(64),
        64
    )
    ch = np.arange(64 * 64)

    img = np.zeros(
        len(pts),
        dtype=np.float32
    )

    chunk = 128

    for i0 in range(0, len(pts), chunk):
        q = pts[i0:i0 + chunk]

        dist = np.linalg.norm(
            q[:, None, :] - element_xyz[None, :, :],
            axis=2
        )

        tof = (
            dist[:, tx_idx]
            + dist[:, rx_idx]
        ) / C_T_MM_US

        idx = np.rint(
            (tof - t0) / dt
        ).astype(np.int64)

        valid = (
            (idx >= 0)
            & (idx < fmc.shape[-1])
        )

        idx_clip = np.clip(
            idx,
            0,
            fmc.shape[-1] - 1
        )

        vals = flat[
            ch[None, :],
            idx_clip
        ]

        vals = np.where(
            valid,
            vals,
            0.0
        )

        img[i0:i0 + len(q)] = np.abs(
            np.sum(vals, axis=1)
        ).astype(np.float32)

    img = img.reshape(
        len(a),
        len(b)
    )

    if np.max(img) > 0:
        img /= np.max(img)

    return a, b, img


# ============================================================================
# VISUALS - CIVA-LIKE
# ============================================================================
def add_civa_heatmap(
    fig,
    data,
    x,
    y,
    row,
    col,
    name,
    showscale=False,
    zmin=-40.0,
    zmax=0.0
):
    fig.add_trace(
        go.Heatmap(
            z=to_db(data, floor=zmin),
            x=x,
            y=y,
            colorscale=CIVA_LIKE,
            zmin=zmin,
            zmax=zmax,
            colorbar=(
                dict(title="dB")
                if showscale
                else None
            ),
            showscale=showscale,
            name=name,
            hovertemplate=(
                "X=%{x}<br>Y=%{y}<br>%{z:.1f} dB<extra></extra>"
            )
        ),
        row=row,
        col=col
    )


def active_scan_animation(
    exam,
    target_side,
    shots_exam,
    curve,
    detections,
    health,
    calibration_row,
    response_bank,
    target_banks,
    scale,
    delay_npz,
    output_html,
):
    """
    Technician-facing active 3D inspection page.

    Visible simultaneously:
      - moving PA on the scanner path,
      - actionable sectorial theta and skew,
      - coherent 8x8 steel-side pressure field,
      - Rexolite -> steel Snell pairing for the selected law,
      - instantaneous EDM responses,
      - cumulative 3D scan built as the PA advances,
      - permanent G1/G2 geometry gate,
      - Kirchhoff + GTD tips/edge + Born,
      - links to RF/S-A-B-C, FMC/TFM and the side report.

    The pressure volume is still a steel-side equivalent field. Rexolite 1422
    material and velocity are now included, but the exact physical wedge shape
    and array/interface reference must still be frozen for hardware-ready laws.
    """
    intrados = read_xyz(INTRADOS_SURFACE)
    extrados = read_xyz(EXTRADOS_SURFACE)

    def sample(a, n=3500):
        a = np.asarray(a, float)
        if len(a) <= n:
            return a
        return a[np.linspace(0, len(a) - 1, n).astype(int)]

    intr = sample(intrados)
    extr = sample(extrados)

    pa_map = (
        shots_exam[
            ["pa_index", "scan_percent", "pa_x_mm", "pa_y_mm", "pa_z_mm"]
        ]
        .drop_duplicates("pa_index")
        .sort_values("pa_index")
        .reset_index(drop=True)
    )

    max_frames = 70
    if len(pa_map) > max_frames:
        display_ids = np.unique(
            np.linspace(0, len(pa_map) - 1, max_frames).astype(int)
        )
    else:
        display_ids = np.arange(len(pa_map), dtype=int)

    health_gate = add_geometry_reference_gate(health)
    gate_summary = geometry_gate_summary(health_gate)

    def health_at(scan_percent):
        if health_gate.empty or "scan_percent" not in health_gate.columns:
            return None
        v = pd.to_numeric(
            health_gate["scan_percent"], errors="coerce"
        ).to_numpy(float)
        if not np.any(np.isfinite(v)):
            return None
        j = int(np.nanargmin(np.abs(v - float(scan_percent))))
        return health_gate.iloc[j]

    theta_vals = np.asarray(
        sorted(shots_exam["theta_deg"].unique()), float
    )
    skew_vals = np.asarray(
        sorted(shots_exam["skew_deg"].unique()), float
    )
    theta0 = float(theta_vals[np.argmin(np.abs(theta_vals - 45.0))])
    skew0 = float(skew_vals[np.argmin(np.abs(skew_vals - 0.0))])

    dx, dy = element_offsets(delay_npz)

    def fan_length(P):
        d = np.linalg.norm(curve - P[None, :], axis=1)
        return max(25.0, min(130.0, 1.25 * float(np.nanmin(d))))

    target_rows = detections.sort_values("edm_name").reset_index(drop=True)
    target_ids = target_rows["edm_id"].astype(str).tolist()

    # Browser data bank.
    frame_bank = []

    for ip in display_ids:
        pr = pa_map.iloc[int(ip)]
        pa_index = int(pr.pa_index)
        scan_pct = float(pr.scan_percent)
        P = np.array(
            [pr.pa_x_mm, pr.pa_y_mm, pr.pa_z_mm], float
        )

        q = shots_exam[
            shots_exam["pa_index"] == pa_index
        ].copy()
        if q.empty:
            continue

        q = q.sort_values(["theta_deg", "skew_deg"])
        shot0 = q.iloc[0]
        elems = aperture_elements(shot0, dx, dy)

        dirs = []
        inst_amp = []
        inst_tof = []

        for _, rr in q.iterrows():
            D = unit([rr.ray_x, rr.ray_y, rr.ray_z])
            dirs.append([
                float(rr.theta_deg),
                float(rr.skew_deg),
                float(D[0]), float(D[1]), float(D[2]),
            ])

            row_amps = []
            row_tofs = []
            ridx = int(rr.name)

            for edm_id in target_ids:
                resp = response_bank[edm_id]
                row_amps.append(
                    float(abs(resp["total"][ridx]) * scale)
                )
                row_tofs.append(
                    float(resp["tof_face_us"][ridx])
                )

            inst_amp.append(row_amps)
            inst_tof.append(row_tofs)

        # Cumulative result: strongest result found up to current PA station.
        cumulative = []

        for _, d in target_rows.iterrows():
            edm_id = str(d.edm_id)
            bank = target_banks[edm_id]
            qq = bank["pa_response"].copy().reset_index(drop=True)
            amp = np.asarray(bank["amp_raw"], float) * float(scale)
            tof = np.asarray(bank["tof_us"], float)

            mask = qq["pa_index"].to_numpy(int) <= pa_index

            if not np.any(mask):
                cumulative.append({
                    "name": str(d.edm_name),
                    "amp": 0.0,
                    "theta": np.nan,
                    "skew": np.nan,
                    "tof": np.nan,
                    "x": float(d.edm_x_mm),
                    "y": float(d.edm_y_mm),
                    "z": float(d.edm_z_mm),
                })
                continue

            ids = np.flatnonzero(mask)
            jj = ids[int(np.argmax(amp[ids]))]

            cumulative.append({
                "name": str(d.edm_name),
                "amp": float(amp[jj]),
                "theta": float(qq.iloc[jj].theta_deg),
                "skew": float(qq.iloc[jj].skew_deg),
                "tof": float(tof[jj]),
                "x": float(d.edm_x_mm),
                "y": float(d.edm_y_mm),
                "z": float(d.edm_z_mm),
            })

        hh = health_at(scan_pct)

        if hh is None:
            gate = "REVIEW"
            coupling = "NOT_AVAILABLE"
            g1 = g2 = g1_amp = g2_amp = dt1 = dt2 = ratio = np.nan
        else:
            gate = str(hh.get("GEOMETRY_GATE", "REVIEW"))
            coupling = str(hh.get("COUPLING_TREND", "NOT_AVAILABLE"))
            g1 = float(hh.get("ToF_G1_us", np.nan))
            g2 = float(hh.get("ToF_G2_us", np.nan))
            g1_amp = float(hh.get("A_G1_FSH_percent", np.nan))
            g2_amp = float(hh.get("A_G2_FSH_percent", np.nan))
            dt1 = float(hh.get("DeltaToF_G1_us", np.nan))
            dt2 = float(hh.get("DeltaToF_G2_us", np.nan))
            ratio = float(hh.get("G1_G2_dB", np.nan))

        # B002 automatic acquisition:
        # all theta/skew laws are already calculated. During the initial
        # automatic pass, display the law producing the strongest target
        # response at this scanner station.
        inst_array = np.asarray(inst_amp, dtype=float)
        if inst_array.size and np.any(np.isfinite(inst_array)):
            per_law_max = np.nanmax(inst_array, axis=1)
            auto_law_idx = int(np.nanargmax(per_law_max))
            auto_max_amp = float(per_law_max[auto_law_idx])
            auto_theta = float(dirs[auto_law_idx][0])
            auto_skew = float(dirs[auto_law_idx][1])
        else:
            auto_law_idx = 0
            auto_max_amp = 0.0
            auto_theta = float(dirs[0][0]) if dirs else 45.0
            auto_skew = float(dirs[0][1]) if dirs else 0.0

        frame_bank.append({
            "pa_index": pa_index,
            "scan_percent": scan_pct,
            "P": P.tolist(),
            "elements": elems.astype(float).tolist(),
            "directions": dirs,
            "instant_amp": inst_amp,
            "instant_tof": inst_tof,
            "field_range_mm": float(fan_length(P)),
            "gate": gate,
            "coupling": coupling,
            "g1_tof": g1,
            "g2_tof": g2,
            "g1_amp": g1_amp,
            "g2_amp": g2_amp,
            "g1_dt": dt1,
            "g2_dt": dt2,
            "ratio": ratio,
            "auto_law_idx": auto_law_idx,
            "auto_theta": auto_theta,
            "auto_skew": auto_skew,
            "auto_max_amp": auto_max_amp,
            "cumulative": cumulative,
        })

    if not frame_bank:
        raise RuntimeError(
            f"{exam}: aucune station affichable pour le scan actif"
        )

    # ------------------------------------------------------------------
    # Main 3D scan.
    # ------------------------------------------------------------------
    fig = go.Figure()

    fig.add_trace(go.Scatter3d(
        x=intr[:,0], y=intr[:,1], z=intr[:,2],
        mode="markers",
        marker=dict(size=1.3, color="#666666", opacity=0.18),
        name="INTRADOS"
    ))
    fig.add_trace(go.Scatter3d(
        x=extr[:,0], y=extr[:,1], z=extr[:,2],
        mode="markers",
        marker=dict(size=1.3, color="#BDBDBD", opacity=0.18),
        name="EXTRADOS"
    ))
    fig.add_trace(go.Scatter3d(
        x=pa_map["pa_x_mm"],
        y=pa_map["pa_y_mm"],
        z=pa_map["pa_z_mm"],
        mode="lines",
        line=dict(color="white", width=5),
        name="scanner / PA path"
    ))
    fig.add_trace(go.Scatter3d(
        x=curve[:,0], y=curve[:,1], z=curve[:,2],
        mode="lines",
        line=dict(color="#00FFFF", width=8),
        name=f"controlled groove {target_side}"
    ))
    fig.add_trace(go.Scatter3d(
        x=target_rows["edm_x_mm"],
        y=target_rows["edm_y_mm"],
        z=target_rows["edm_z_mm"],
        mode="markers+text",
        marker=dict(size=5, color="#9A9A9A", opacity=0.55),
        text=target_rows["edm_name"],
        textposition="top center",
        name=f"known EDM geometry {target_side}"
    ))

    # 5 current PA
    fig.add_trace(go.Scatter3d(
        x=[], y=[], z=[],
        mode="markers+text",
        marker=dict(size=10, color="#FFAA00", symbol="diamond"),
        text=[],
        textposition="top center",
        name="CURRENT PA / G1-G2"
    ))

    # 6 continuous coherent field sheet — propagation plane
    fig.add_trace(go.Surface(
        x=[[0.0, 0.0], [0.0, 0.0]],
        y=[[0.0, 0.0], [0.0, 0.0]],
        z=[[0.0, 0.0], [0.0, 0.0]],
        surfacecolor=[[-30.0, -30.0], [-30.0, -30.0]],
        colorscale=CIVA_LIKE,
        cmin=-30.0,
        cmax=0.0,
        opacity=0.88,
        showscale=True,
        colorbar=dict(title="Field dB", x=1.02),
        name="CONTINUOUS US FIELD — main plane",
        hovertemplate="Field %{surfacecolor:.1f} dB<extra></extra>",
    ))

    # 7 second continuous orthogonal field sheet — gives 3D beam thickness.
    fig.add_trace(go.Surface(
        x=[[0.0, 0.0], [0.0, 0.0]],
        y=[[0.0, 0.0], [0.0, 0.0]],
        z=[[0.0, 0.0], [0.0, 0.0]],
        surfacecolor=[[-30.0, -30.0], [-30.0, -30.0]],
        colorscale=CIVA_LIKE,
        cmin=-30.0,
        cmax=0.0,
        opacity=0.38,
        showscale=False,
        name="CONTINUOUS US FIELD — orthogonal plane",
        hovertemplate="Field %{surfacecolor:.1f} dB<extra></extra>",
    ))

    # 8 selected law centreline
    fig.add_trace(go.Scatter3d(
        x=[], y=[], z=[],
        mode="lines",
        line=dict(color="#FFFFFF", width=3),
        name="selected law centreline"
    ))

    # 9 instantaneous target responses
    fig.add_trace(go.Scatter3d(
        x=[], y=[], z=[],
        mode="markers+text",
        marker=dict(
            size=[],
            color=[],
            colorscale=CIVA_LIKE,
            cmin=0.0,
            cmax=max(
                100.0,
                float(target_rows["amplitude_FSH_percent"].max())
            ),
            opacity=0.92,
            colorbar=dict(title="Current %FSH", x=1.12)
        ),
        text=[],
        textposition="bottom center",
        name="instantaneous indication response"
    ))

    # 10 cumulative 3D scan — retained detections while the scanner advances.
    fig.add_trace(go.Scatter3d(
        x=[], y=[], z=[],
        mode="markers+text",
        marker=dict(
            size=[],
            color=[],
            colorscale=CIVA_LIKE,
            cmin=0.0,
            cmax=max(
                100.0,
                float(target_rows["amplitude_FSH_percent"].max())
            ),
            opacity=0.90
        ),
        text=[],
        textposition="top center",
        name="cumulative 3D scan — detections"
    ))

    # 11/12 permanent geometry-reference echoes.
    # Their marker range is reconstructed from pulse-echo ToF (cT*ToF/2) and
    # displayed on the currently selected law. This is a live range marker,
    # not a claim that the physical reflector is a point on a straight ray.
    fig.add_trace(go.Scatter3d(
        x=[], y=[], z=[],
        mode="lines+markers+text",
        line=dict(color="#00FF66", width=5),
        marker=dict(size=8, color="#00FF66", symbol="circle"),
        text=[],
        textposition="top center",
        name="G1 permanent reference echo"
    ))
    fig.add_trace(go.Scatter3d(
        x=[], y=[], z=[],
        mode="lines+markers+text",
        line=dict(color="#FF33FF", width=5),
        marker=dict(size=8, color="#FF33FF", symbol="circle"),
        text=[],
        textposition="top center",
        name="G2 permanent reference echo"
    ))

    mapping = (
        "PA1 on EXTRADOS → C1 INTRADOS"
        if exam == "PA1_C1"
        else "PA2 on INTRADOS → C2 EXTRADOS"
    )

    fig.update_layout(
        title=(
            f"BYTE NDT — ACTIVE CONTINUOUS FIELD + PROGRESSIVE 3D SCAN — {exam}<br>"
            f"<sup>{mapping} | 8x8 / 5 MHz | sabot {WEDGE_MATERIAL} "
            f"(cL={C_WEDGE_L_MM_US:.4f} mm/us) | steel shear | "
            f"theta 40→70° | skew −10→+10°</sup>"
        ),
        scene=dict(
            aspectmode="data",
            bgcolor="black",
            xaxis_title="X [mm]",
            yaxis_title="Y [mm]",
            zaxis_title="Z [mm]",
        ),
        paper_bgcolor="black",
        font=dict(color="white"),
        height=860,
        margin=dict(l=10, r=120, t=90, b=10),
        legend=dict(x=0.01, y=0.99),
    )

    cal_name = str(calibration_row["edm_name"])
    cal_raw = float(calibration_row["raw_total"])
    cal_gain = float(calibration_row["calibration_gain_factor"])

    if exam == "PA1_C1":
        scan_result = SCAN_PA1_HTML
        tfm_result = TFM_PA1_HTML
        report_result = REPORT_PA1_HTML
        analysis_result = EDM_ANALYSIS_PA1_INDEX
    else:
        scan_result = SCAN_PA2_HTML
        tfm_result = TFM_PA2_HTML
        report_result = REPORT_PA2_HTML
        analysis_result = EDM_ANALYSIS_PA2_INDEX

    # Physics decomposition.
    fphys = go.Figure()
    components = [
        ("Kirchhoff face", "kirchhoff_FSH_percent"),
        ("GTD tips + edge", "gtd_FSH_percent"),
        ("GTD edge", "gtd_edge_FSH_percent"),
        ("Born diffuse", "born_FSH_percent"),
    ]
    for label, col in components:
        if col in target_rows.columns:
            fphys.add_trace(go.Bar(
                x=target_rows["edm_name"],
                y=target_rows[col],
                name=label
            ))
    fphys.update_layout(
        barmode="group",
        title="PHYSICS DECOMPOSITION — TARGET EDMs",
        xaxis_title="EDM",
        yaxis_title="Equivalent component [%FSH]",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=430,
        legend=dict(orientation="h"),
    )

    # G1/G2 panel.
    fg = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.10,
        subplot_titles=(
            "G1 / G2 amplitudes",
            "ΔToF G1 / G2 + geometry gate"
        )
    )

    if not health_gate.empty:
        if "A_G1_FSH_percent" in health_gate.columns:
            fg.add_trace(go.Scatter(
                x=health_gate["scan_percent"],
                y=health_gate["A_G1_FSH_percent"],
                mode="lines",
                line=dict(color="lime", width=2),
                name="A_G1"
            ), row=1, col=1)

        if "A_G2_FSH_percent" in health_gate.columns:
            fg.add_trace(go.Scatter(
                x=health_gate["scan_percent"],
                y=health_gate["A_G2_FSH_percent"],
                mode="lines",
                line=dict(color="magenta", width=2),
                name="A_G2"
            ), row=1, col=1)

        if "DeltaToF_G1_us" in health_gate.columns:
            fg.add_trace(go.Scatter(
                x=health_gate["scan_percent"],
                y=health_gate["DeltaToF_G1_us"],
                mode="lines",
                line=dict(color="lime", width=2),
                name="ΔToF G1"
            ), row=2, col=1)

        if "DeltaToF_G2_us" in health_gate.columns:
            fg.add_trace(go.Scatter(
                x=health_gate["scan_percent"],
                y=health_gate["DeltaToF_G2_us"],
                mode="lines",
                line=dict(color="magenta", width=2),
                name="ΔToF G2"
            ), row=2, col=1)

        gate_colors = [
            "#00FF66"
            if x == "PASS_TWIN_REFERENCE"
            else "#FFAA00"
            for x in health_gate["GEOMETRY_GATE"].astype(str)
        ]

        fg.add_trace(go.Scatter(
            x=health_gate["scan_percent"],
            y=np.zeros(len(health_gate)),
            mode="markers",
            marker=dict(size=7, color=gate_colors),
            name="Geometry gate"
        ), row=2, col=1)

    fg.add_hline(
        y=GEOMETRY_DTOF_LIMIT_US,
        line_dash="dot",
        line_color="orange",
        row=2, col=1
    )
    fg.add_hline(
        y=-GEOMETRY_DTOF_LIMIT_US,
        line_dash="dot",
        line_color="orange",
        row=2, col=1
    )
    fg.update_layout(
        title=(
            f"G1/G2 PERMANENT GEOMETRY CRITERION — "
            f"{gate_summary['status']} — "
            f"{gate_summary['pass_percent']:.1f}% PASS"
        ),
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=500,
    )

    rows_html = []
    for _, r in target_rows.sort_values("scan_percent").iterrows():
        rows_html.append(
            "<tr>"
            f"<td>{r.edm_name}</td>"
            f"<td>{r.edm_length_mm:.1f}</td>"
            f"<td>{r.scan_percent:.1f}%</td>"
            f"<td>{r.theta_deg:.1f}°</td>"
            f"<td>{r.skew_deg:.1f}°</td>"
            f"<td>{r.tof_us:.2f}</td>"
            f"<td><b>{r.amplitude_FSH_percent:.1f}</b></td>"
            f"<td>{r.kirchhoff_FSH_percent:.1f}</td>"
            f"<td>{r.gtd_FSH_percent:.1f}</td>"
            f"<td>{r.get('gtd_edge_FSH_percent', np.nan):.1f}</td>"
            f"<td>{r.born_FSH_percent:.1f}</td>"
            f"<td>{r.IND_G1_dB:.2f}</td>"
            f"<td>{r.IND_G2_dB:.2f}</td>"
            f"<td>{r.evaluation_50FSH}</td>"
            "</tr>"
        )

    plot_id = f"active_scan_{exam}"
    plot = fig.to_html(
        full_html=False,
        include_plotlyjs=True,
        div_id=plot_id
    )
    phys_html = fphys.to_html(
        full_html=False,
        include_plotlyjs=False
    )
    gate_html = fg.to_html(
        full_html=False,
        include_plotlyjs=False
    )

    import json as _json
    js_frames = _json.dumps(
        frame_bank,
        separators=(",", ":"),
        allow_nan=True
    )
    js_targets = _json.dumps([
        {
            "id": str(r.edm_id),
            "name": str(r.edm_name),
            "x": float(r.edm_x_mm),
            "y": float(r.edm_y_mm),
            "z": float(r.edm_z_mm),
        }
        for _, r in target_rows.iterrows()
    ], separators=(",", ":"), allow_nan=True)
    js_theta = _json.dumps(theta_vals.tolist())
    js_skew = _json.dumps(skew_vals.tolist())

    controls = f"""
    <div class="controlbox">
      <div class="control-title">
        ACTIVE ULTRASONIC FIELD / CHAMP ULTRASONORE ACTIF
      </div>
      <button id="playScan">▶ REPLAY AUTO SCAN / REJOUER SCAN AUTO</button>
      <button id="pauseScan">❚❚ PAUSE</button>
      <button id="techView">VUE TECHNICIEN / TECH VIEW</button>
      <button id="twinView">VUE TWIN / TWIN VIEW</button>
      <button id="resetAnalysis">↺ RESET ANALYSE / RESET</button>
      <button id="sweepTheta">▶ ANALYSE SECTORIAL 40→70°</button>
      <button id="sweepSkew">▶ ANALYSE SKEW −10→+10°</button>

      <div class="sliderrow">
        <label>Vitesse / Speed</label>
        <select id="speedSelect">
          <option value="360">0.5×</option>
          <option value="190" selected>1×</option>
          <option value="95">2×</option>
          <option value="55">3×</option>
        </select>
      </div>

      <div class="sliderrow">
        <label>Scanner <span id="scanText"></span></label>
        <input id="scanSlider" type="range"
               min="0" max="{len(frame_bank)-1}" step="1" value="0">
      </div>

      <div class="sliderrow">
        <label>
          Sectorial θ acier S =
          <span id="thetaText">{theta0:.0f}°</span>
        </label>
        <input id="thetaSlider" type="range"
               min="0" max="{len(theta_vals)-1}" step="1"
               value="{int(np.argmin(np.abs(theta_vals-theta0)))}">
      </div>

      <div class="sliderrow">
        <label>
          Skew φ =
          <span id="skewText">{skew0:.0f}°</span>
        </label>
        <input id="skewSlider" type="range"
               min="0" max="{len(skew_vals)-1}" step="1"
               value="{int(np.argmin(np.abs(skew_vals-skew0)))}">
      </div>

      <div id="modeStatus" class="live"></div>
      <div id="liveStatus" class="live"></div>
    </div>
    """

    script = f"""
<script>
const FRAME_BANK = {js_frames};
const TARGETS = {js_targets};
const THETA_VALUES = {js_theta};
const SKEW_VALUES = {js_skew};
const PLOT_ID = {repr(plot_id)};

const K = 2.0*Math.PI*{F_MHZ:.12g}/{C_T_MM_US:.12g};
const C_WEDGE_L = {C_WEDGE_L_MM_US:.12g};
const C_STEEL_S = {C_T_MM_US:.12g};

let timer = null;
let thetaTimer = null;
let skewTimer = null;

function norm(v) {{
  return Math.hypot(v[0],v[1],v[2]);
}}

function normalize(v) {{
  const n=Math.max(norm(v),1e-12);
  return [v[0]/n,v[1]/n,v[2]/n];
}}

function cross(a,b) {{
  return [
    a[1]*b[2]-a[2]*b[1],
    a[2]*b[0]-a[0]*b[2],
    a[0]*b[1]-a[1]*b[0]
  ];
}}

function dot(a,b) {{
  return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
}}

function add3(a,b,s=1.0) {{
  return [a[0]+s*b[0],a[1]+s*b[1],a[2]+s*b[2]];
}}

function rexoliteIncidentDeg(betaDeg) {{
  const beta=betaDeg*Math.PI/180.0;
  const x=Math.max(
    -1.0,
    Math.min(1.0,(C_WEDGE_L/C_STEEL_S)*Math.sin(beta))
  );
  return Math.asin(x)*180.0/Math.PI;
}}

function selectedLawIndex(frame, theta, skew) {{
  let best=0, err=1e99;
  for(let i=0;i<frame.directions.length;i++) {{
    const r=frame.directions[i];
    const e=Math.abs(r[0]-theta)+Math.abs(r[1]-skew);
    if(e<err) {{
      err=e;
      best=i;
    }}
  }}
  return best;
}}

function coherentFieldSheets(frame, lawIdx) {{
  const P=frame.P;
  const rr=frame.directions[lawIdx];
  const D=normalize([rr[2],rr[3],rr[4]]);

  let ref=Math.abs(D[2])<0.85 ? [0,0,1] : [0,1,0];
  let U=normalize(cross(D,ref));
  let V=normalize(cross(D,U));

  const elems=frame.elements;
  const L=frame.field_range_mm;

  const nS=24;
  const nT=15;

  function makeSheet(T) {{
    const X=[],Y=[],Z=[],RAW=[];

    for(let is=0;is<nS;is++) {{
      const ss=4.0 + (L-4.0)*is/(nS-1);
      const radius=Math.max(1.5,0.18*ss);

      const xr=[],yr=[],zr=[],ar=[];

      for(let it=0;it<nT;it++) {{
        const t=-radius+2*radius*it/(nT-1);
        const Q=add3(add3(P,D,ss),T,t);

        let re=0,im=0,wsum=0;

        for(let ie=0;ie<elems.length;ie++) {{
          const E=elems[ie];
          const dx=Q[0]-E[0];
          const dy=Q[1]-E[1];
          const dz=Q[2]-E[2];
          const r=Math.max(Math.hypot(dx,dy,dz),1e-6);

          const ep=[
            E[0]-P[0],
            E[1]-P[1],
            E[2]-P[2]
          ];

          const phase=K*r + K*dot(ep,D);
          const w=1.0/r;

          re += w*Math.cos(phase);
          im += w*Math.sin(phase);
          wsum += w;
        }}

        xr.push(Q[0]);
        yr.push(Q[1]);
        zr.push(Q[2]);
        ar.push(Math.hypot(re,im)/Math.max(wsum,1e-12));
      }}

      X.push(xr); Y.push(yr); Z.push(zr); RAW.push(ar);
    }}

    let amax=1e-12;
    for(const row of RAW) {{
      for(const a of row) {{
        if(a>amax) amax=a;
      }}
    }}

    const DB=RAW.map(row => row.map(a => {{
      const db=20*Math.log10(Math.max(a/amax,1e-6));
      return Math.max(-30.0,Math.min(0.0,db));
    }}));

    return {{x:X,y:Y,z:Z,db:DB}};
  }}

  const main=makeSheet(U);
  const ortho=makeSheet(V);
  const E=add3(P,D,L);

  return {{
    main:main,
    ortho:ortho,
    D:D,
    end:E
  }};
}}

function refEchoPath(frame, field, tof, amp, name) {{
  if(!Number.isFinite(Number(tof)) || Number(tof)<=0) {{
    return {{x:[],y:[],z:[],text:[]}};
  }}

  // Pulse-echo one-way range proxy. The actual R04D geometry identity remains
  // the physical validation gate.
  const range=0.5*C_STEEL_S*Number(tof);
  const Q=add3(frame.P,field.D,range);

  const txt=
    name+
    '<br>A='+Number(amp).toFixed(1)+'% FSH'+
    '<br>ToF='+Number(tof).toFixed(2)+' us'+
    '<br>range proxy='+range.toFixed(1)+' mm';

  return {{
    x:[frame.P[0],Q[0]],
    y:[frame.P[1],Q[1]],
    z:[frame.P[2],Q[2]],
    text:['',txt]
  }};
}}

function render() {{
  const fi=parseInt(
    document.getElementById('scanSlider').value
  );
  const ti=parseInt(
    document.getElementById('thetaSlider').value
  );
  const si=parseInt(
    document.getElementById('skewSlider').value
  );

  const theta=THETA_VALUES[ti];
  const skew=SKEW_VALUES[si];
  const frame=FRAME_BANK[fi];

  const lawIdx=selectedLawIndex(
    frame,
    theta,
    skew
  );

  const field=coherentFieldSheets(
    frame,
    lawIdx
  );

  const gatePass=
    frame.gate==='PASS_TWIN_REFERENCE';

  const paColor=
    gatePass ? '#00FF66' : '#FFAA00';

  const amps=frame.instant_amp[lawIdx];
  const tofs=frame.instant_tof[lawIdx];

  const ix=[],iy=[],iz=[],ic=[],isz=[],it=[];

  for(let j=0;j<TARGETS.length;j++) {{
    const a=amps[j];

    if(a>=1.0) {{
      ix.push(TARGETS[j].x);
      iy.push(TARGETS[j].y);
      iz.push(TARGETS[j].z);
      ic.push(a);
      isz.push(5+9*Math.min(a/100.0,1.5));

      it.push(
        TARGETS[j].name+
        '<br>instant '+a.toFixed(1)+'% FSH'+
        '<br>ToF '+tofs[j].toFixed(2)+' us'
      );
    }}
  }}

  const cx=[],cy=[],cz=[],cc=[],csz=[],ct=[];

  for(const d of frame.cumulative) {{
    if(d.amp>=1.0) {{
      cx.push(d.x);
      cy.push(d.y);
      cz.push(d.z);
      cc.push(d.amp);
      csz.push(7+11*Math.min(d.amp/100.0,1.5));

      ct.push(
        d.name+
        '<br>MAX so far '+d.amp.toFixed(1)+'% FSH'+
        '<br>θ '+d.theta.toFixed(1)+'° / skew '+d.skew.toFixed(1)+'°'+
        '<br>ToF '+d.tof.toFixed(2)+' us'
      );
    }}
  }}

  const paText=
    'X='+frame.scan_percent.toFixed(1)+'%<br>'+
    (gatePass?'G1/G2 PASS':'G1/G2 REVIEW');

  const paHover=
    'PA index='+frame.pa_index+
    '<br>GATE='+frame.gate+
    '<br>COUPLING='+frame.coupling+
    '<br>G1 ToF='+Number(frame.g1_tof).toFixed(2)+' us | Δ='+Number(frame.g1_dt).toFixed(2)+' us'+
    '<br>G2 ToF='+Number(frame.g2_tof).toFixed(2)+' us | Δ='+Number(frame.g2_dt).toFixed(2)+' us'+
    '<br>G1/G2='+Number(frame.ratio).toFixed(2)+' dB';

  Plotly.restyle(
    PLOT_ID,
    {{
      x:[[frame.P[0]]],
      y:[[frame.P[1]]],
      z:[[frame.P[2]]],
      text:[[paText]],
      hovertext:[[paHover]],
      hoverinfo:'text',
      'marker.color':paColor
    }},
    [5]
  );

  Plotly.restyle(
    PLOT_ID,
    {{
      x:[field.main.x],
      y:[field.main.y],
      z:[field.main.z],
      surfacecolor:[field.main.db]
    }},
    [6]
  );

  Plotly.restyle(
    PLOT_ID,
    {{
      x:[field.ortho.x],
      y:[field.ortho.y],
      z:[field.ortho.z],
      surfacecolor:[field.ortho.db]
    }},
    [7]
  );

  Plotly.restyle(
    PLOT_ID,
    {{
      x:[[frame.P[0],field.end[0]]],
      y:[[frame.P[1],field.end[1]]],
      z:[[frame.P[2],field.end[2]]]
    }},
    [8]
  );

  Plotly.restyle(
    PLOT_ID,
    {{
      x:[ix],
      y:[iy],
      z:[iz],
      text:[it],
      'marker.color':[ic],
      'marker.size':[isz]
    }},
    [9]
  );

  Plotly.restyle(
    PLOT_ID,
    {{
      x:[cx],
      y:[cy],
      z:[cz],
      text:[ct],
      'marker.color':[cc],
      'marker.size':[csz]
    }},
    [10]
  );

  const g1Path=refEchoPath(
    frame,field,frame.g1_tof,frame.g1_amp,'G1'
  );
  const g2Path=refEchoPath(
    frame,field,frame.g2_tof,frame.g2_amp,'G2'
  );

  Plotly.restyle(
    PLOT_ID,
    {{
      x:[g1Path.x],
      y:[g1Path.y],
      z:[g1Path.z],
      text:[g1Path.text]
    }},
    [11]
  );

  Plotly.restyle(
    PLOT_ID,
    {{
      x:[g2Path.x],
      y:[g2Path.y],
      z:[g2Path.z],
      text:[g2Path.text]
    }},
    [12]
  );

  const alphaRex=rexoliteIncidentDeg(theta);

  document.getElementById(
    'scanText'
  ).textContent=
    frame.scan_percent.toFixed(1)+'%';

  document.getElementById(
    'thetaText'
  ).textContent=
    theta.toFixed(0)+'°';

  document.getElementById(
    'skewText'
  ).textContent=
    skew.toFixed(0)+'°';

  document.getElementById(
    'liveStatus'
  ).innerHTML=
    '<b>'+{repr(mapping)}+'</b>'+
    ' | station '+frame.pa_index+
    ' | θ acier S='+theta.toFixed(0)+'°'+
    ' | skew='+skew.toFixed(0)+'°'+
    ' | α Rexolite L='+alphaRex.toFixed(1)+'°'+
    ' | <span class="'+(gatePass?'pass':'warn')+'">'+
    frame.gate+'</span><br>'+
    'Sabot = Rexolite 1422, cL=2.3622 mm/us (hypothèse de travail). '+
    'Champ affiché = sommation cohérente des 64 éléments côté acier. '+
    'Snell Rexolite→acier est suivi pour la loi sélectionnée; '+
    'la géométrie exacte du sabot reste à figer.<br>'+
    '<b>G1</b>: '+Number(frame.g1_amp).toFixed(1)+'% FSH / '+
    Number(frame.g1_tof).toFixed(2)+' us | '+
    '<b>G2</b>: '+Number(frame.g2_amp).toFixed(1)+'% FSH / '+
    Number(frame.g2_tof).toFixed(2)+' us. '+
    'Les lignes G1/G2 sont des repères de portée issus du ToF; '+
    'les gros marqueurs colorés sont les détections cumulées du 3D scan.';
}}

function clearTimers() {{
  if(timer) clearInterval(timer);
  if(thetaTimer) clearInterval(thetaTimer);
  if(skewTimer) clearInterval(skewTimer);
  timer=null;
  thetaTimer=null;
  skewTimer=null;
}}

document.getElementById(
  'scanSlider'
).addEventListener('input',render);

document.getElementById(
  'thetaSlider'
).addEventListener('input',render);

document.getElementById(
  'skewSlider'
).addEventListener('input',render);

document.getElementById(
  'pauseScan'
).onclick=clearTimers;

function nearestIndex(values, target) {{
  let best=0, err=1e99;
  for(let i=0;i<values.length;i++) {{
    const e=Math.abs(values[i]-target);
    if(e<err) {{
      err=e;
      best=i;
    }}
  }}
  return best;
}}

function setAutoLawForFrame(frame) {{
  document.getElementById('thetaSlider').value =
    nearestIndex(THETA_VALUES, Number(frame.auto_theta));
  document.getElementById('skewSlider').value =
    nearestIndex(SKEW_VALUES, Number(frame.auto_skew));
}}

function startAutomaticAcquisition() {{
  clearTimers();

  const ss=document.getElementById('scanSlider');
  ss.value=0;
  setAutoLawForFrame(FRAME_BANK[0]);
  render();

  let v=0;

  timer=setInterval(()=>{{
    v += 1;

    if(v>=FRAME_BANK.length) {{
      clearTimers();

      const last=FRAME_BANK.length-1;
      ss.value=last;
      setAutoLawForFrame(FRAME_BANK[last]);
      render();

      document.getElementById('modeStatus').innerHTML =
        '<b>SCAN AUTO TERMINE / AUTOMATIC SCAN COMPLETE</b> — '+
        'Les curseurs Scanner / Sectorial / Skew sont maintenant les outils '+
        'd analyse et de variation.';
      return;
    }}

    ss.value=v;
    setAutoLawForFrame(FRAME_BANK[v]);
    render();
  }},Number(document.getElementById('speedSelect').value));
}}

document.getElementById(
  'playScan'
).onclick=startAutomaticAcquisition;

document.getElementById(
  'sweepTheta'
).onclick=()=>{{
  clearTimers();

  thetaTimer=setInterval(()=>{{
    const ss=document.getElementById('thetaSlider');

    let v=parseInt(ss.value)+1;

    if(v>parseInt(ss.max)) {{
      v=0;
    }}

    ss.value=v;
    render();
  }},Math.max(90,Number(document.getElementById('speedSelect').value)));
}};

document.getElementById('techView').onclick=()=>{{
  Plotly.restyle(PLOT_ID, {{visible:false}}, [6,7,8]);
  document.getElementById('modeStatus').innerHTML =
    '<b>VUE TECHNICIEN / TECH VIEW</b> — '+
    'Geometrie + detections + 3D Scan + G1/G2. Champ masque pour une lecture inspection.';
}};

document.getElementById('twinView').onclick=()=>{{
  Plotly.restyle(PLOT_ID, {{visible:true}}, [6,7,8]);
  render();
  document.getElementById('modeStatus').innerHTML =
    '<b>VUE TWIN / TWIN VIEW</b> — Champ coherent + loi active + detections + G1/G2.';
}};

document.getElementById('resetAnalysis').onclick=()=>{{
  clearTimers();
  const ss=document.getElementById('scanSlider');
  const ts=document.getElementById('thetaSlider');
  const ks=document.getElementById('skewSlider');
  ss.value=FRAME_BANK.length-1;
  ts.value=nearestIndex(THETA_VALUES,45.0);
  ks.value=nearestIndex(SKEW_VALUES,0.0);
  Plotly.restyle(PLOT_ID, {{visible:true}}, [6,7,8]);
  render();
  document.getElementById('modeStatus').innerHTML =
    '<b>RESET ANALYSE / ANALYSIS RESET</b> — fin de scan, theta proche 45 deg, skew 0 deg.';
}};

document.getElementById(
  'sweepSkew'
).onclick=()=>{{
  clearTimers();

  skewTimer=setInterval(()=>{{
    const ss=document.getElementById('skewSlider');

    let v=parseInt(ss.value)+1;

    if(v>parseInt(ss.max)) {{
      v=0;
    }}

    ss.value=v;
    render();
  }},Math.max(90,Number(document.getElementById('speedSelect').value)));
}};

render();
window.addEventListener('load',()=>{{
  document.getElementById('modeStatus').innerHTML =
    '<b>SCAN AUTO INITIAL / INITIAL AUTOMATIC SCAN</b> — '+
    'Balayage automatique des lois deja calculees. La loi dominante de chaque '+
    'station est affichee pendant la construction rapide du 3D Scan.';
  setTimeout(startAutomaticAcquisition,700);
}});
</script>
"""

    top_status = f"""
    <div class="cards">
      <div class="card">
        <b>CALIBRATION / ÉTALONNAGE</b><br>
        {cal_name} — 3 mm = <b>50.0 % FSH</b><br>
        raw={cal_raw:.6g} | gain×{cal_gain:.6g}
      </div>

      <div class="card">
        <b>PHYSICS / PHYSIQUE</b><br>
        Rexolite 1422 → steel shear (Snell) + continuous 64-element coherent field<br>
        Kirchhoff face + GTD tips/edge + Born | RF → FMC 64×64 → 3D TFM
      </div>

      <div class="card">
        <b>G1/G2 GEOMETRY GATE</b><br>
        {gate_summary['status']}<br>
        {gate_summary['pass_points']} /
        {gate_summary['total_points']} stations
        ({gate_summary['pass_percent']:.1f}%)
      </div>
    </div>
    """

    nav = f"""
    <div class="nav">
      <a href="{Path(analysis_result).name}">
        CANEVAS EDM / EDM ANALYSIS
      </a>
      <a href="{Path(scan_result).name}">
        RF / S-A-B-C SCANS
      </a>
      <a href="{Path(tfm_result).name}">
        3D FMC / TFM
      </a>
      <a href="{Path(report_result).name}">
        REPORT / RAPPORT {exam}
      </a>
      <a href="{Path(USER_GUIDE_HTML).name}">
        MODE D'EMPLOI / USER GUIDE
      </a>
      <a href="{Path(COMMUNICATION_HOME_HTML).name}">
        ACCUEIL DEMO / DEMO HOME
      </a>
    </div>
    """

    table_html = f"""
    <section>
      <h2>
        FINAL TARGET DETECTIONS / DÉTECTIONS — {exam}
      </h2>
      <table>
        <tr>
          <th>EDM</th>
          <th>L mm</th>
          <th>Xscan</th>
          <th>Theta</th>
          <th>Skew</th>
          <th>ToF us</th>
          <th>%FSH</th>
          <th>Kirchhoff</th>
          <th>GTD tips+edge</th>
          <th>GTD edge</th>
          <th>Born</th>
          <th>IND/G1 dB</th>
          <th>IND/G2 dB</th>
          <th>50% evaluation</th>
        </tr>
        {''.join(rows_html)}
      </table>
    </section>
    """

    html = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>BYTE NDT — ACTIVE US SCAN — {exam}</title>
<style>
body{{
  margin:0;
  padding:12px;
  background:#000;
  color:#fff;
  font-family:Arial,Helvetica,sans-serif
}}
.note,.card,section,.controlbox{{
  background:#111;
  border:1px solid #444;
  border-radius:8px;
  padding:12px;
  margin:10px 0
}}
.cards{{
  display:grid;
  grid-template-columns:repeat(3,1fr);
  gap:10px
}}
.nav{{
  display:flex;
  gap:10px;
  flex-wrap:wrap;
  margin:10px 0
}}
.nav a,button{{
  display:inline-block;
  padding:10px 14px;
  border-radius:7px;
  background:#14344a;
  color:#7ed6ff;
  text-decoration:none;
  border:1px solid #3b6c87;
  font-weight:bold;
  cursor:pointer;
  margin:3px
}}
.control-title{{
  font-size:18px;
  font-weight:bold;
  margin-bottom:8px;
  color:#7ed6ff
}}
.sliderrow{{
  display:grid;
  grid-template-columns:250px 1fr;
  gap:10px;
  align-items:center;
  margin:10px 0
}}
input[type=range]{{
  width:100%
}}
select{{
  width:180px;
  padding:8px;
  background:#0c1821;
  color:#fff;
  border:1px solid #4b7892;
  border-radius:6px
}}
.live{{
  margin-top:10px;
  padding:8px;
  background:#090909;
  border-left:4px solid #7ed6ff;
  line-height:1.5
}}
.pass{{
  color:#55ff88;
  font-weight:bold
}}
.warn{{
  color:#ffcc55;
  font-weight:bold
}}
.grid{{
  display:grid;
  grid-template-columns:1fr 1fr;
  gap:10px
}}
.panel{{
  border:1px solid #333;
  border-radius:8px;
  overflow:hidden
}}
table{{
  border-collapse:collapse;
  width:100%;
  font-size:12px
}}
th,td{{
  border:1px solid #444;
  padding:6px;
  text-align:center
}}
th{{
  background:#222
}}
@media(max-width:1100px){{
  .cards,.grid{{
    grid-template-columns:1fr
  }}
  .sliderrow{{
    grid-template-columns:1fr
  }}
}}
</style>
</head>
<body>

<h1>
BYTE NDT — LSB941 — ACTIVE CONTINUOUS FIELD + PROGRESSIVE 3D SCAN — {exam}
</h1>

{top_status}
{nav}

<div class="note">
<b>LECTURE / HOW TO READ</b><br>
<b>FR :</b> 1) A l ouverture, un scan automatique parcourt la trajectoire et exploite les lois theta/skew deja calculees. A chaque station, la loi dominante est affichee et le 3D Scan se construit.
2) Une fois ce scan termine, les curseurs Scanner / Sectorial / Skew servent a l analyse, aux variations parametriques et a la preparation ML.
3) Le faisceau principal est un champ continu 8x8 cote acier.
4) Rexolite 1422 → acier est suivi par Snell.
5) Les detections restent dans le 3D Scan cumulatif.
6) G1/G2 reste le verrou geometrique permanent; son identite physique doit encore etre validee experimentalement.<br><br>
<b>EN:</b> 1) On opening, an automatic scan runs the scanner path and uses the already-computed theta/skew laws. At each station the dominant law is displayed while the 3D Scan is built.
2) After this pass, Scanner / Sectorial / Skew sliders become analysis and parameter-variation tools for engineering and future ML.
3) The main beam display is a continuous 8x8 steel-side field.
4) Rexolite 1422 → steel is paired through Snell.
5) Detections remain in the cumulative 3D Scan.
6) G1/G2 remains the permanent geometry gate; physical identity still requires experimental validation.
Final qualified C/NC still requires hardware qualification.
</div>

{controls}

<div class="note">
<b>G1/G2 — CRITERE LOCAL DES CONDITIONS DE TIR / LOCAL SHOT-CONDITION CRITERION</b><br>
<b>FR :</b> G1 et G2 sont des echos de geometrie voisins utilises comme references locales.
Ils ne reconstruisent pas l'EDM. G1 et G2 stables = geometrie du tir credible.
Variation commune d'amplitude = suspicion couplage/gain/transmission.
Derive differentielle ou ToF = suspicion position/orientation/chemin.
Variation de l'indication avec G1/G2 stables = information plus specifique de l'indication.<br><br>
<b>EN:</b> G1 and G2 are nearby persistent geometry echoes used as local references.
They do not reconstruct the EDM. Stable G1/G2 = credible firing geometry.
Common amplitude drift = coupling/gain/transmission suspicion.
Differential or ToF drift = position/orientation/path suspicion.
Indication change with stable G1/G2 is stronger indication-specific evidence.
</div>

<div class="panel">
{plot}
</div>

<div class="grid">
  <div class="panel">
    {phys_html}
  </div>
  <div class="panel">
    {gate_html}
  </div>
</div>

{table_html}
{script}

</body>
</html>"""

    Path(output_html).write_text(
        html,
        encoding="utf-8"
    )



def scan_dashboard(
    exam, target_side, shots_exam, curve, detections, scan_grid, bscan,
    strongest, theta_vals, sscan, c_x, c_skew, cscan, refs, health,
    output_html, tfm_x=None, tfm_y=None, tfm_z=None,
    tfm_volume_data=None, sizing=None,
):
    intrados = read_xyz(INTRADOS_SURFACE)
    extrados = read_xyz(EXTRADOS_SURFACE)
    def sample(a, n=4000):
        a=np.asarray(a,float)
        if len(a)<=n: return a
        return a[np.linspace(0,len(a)-1,n).astype(int)]
    intr, extr = sample(intrados), sample(extrados)
    mapping=("PA1 sur EXTRADOS → contrôle C1 INTRADOS" if exam=="PA1_C1"
             else "PA2 sur INTRADOS → contrôle C2 EXTRADOS")

    f3=go.Figure()
    f3.add_trace(go.Scatter3d(x=intr[:,0],y=intr[:,1],z=intr[:,2],mode="markers",
        marker=dict(size=1.4,color="#777777",opacity=0.22),name="INTRADOS"))
    f3.add_trace(go.Scatter3d(x=extr[:,0],y=extr[:,1],z=extr[:,2],mode="markers",
        marker=dict(size=1.4,color="#C0C0C0",opacity=0.22),name="EXTRADOS"))
    pa_path=(shots_exam[["pa_index","pa_x_mm","pa_y_mm","pa_z_mm"]]
             .drop_duplicates("pa_index").sort_values("pa_index"))
    f3.add_trace(go.Scatter3d(x=pa_path.pa_x_mm,y=pa_path.pa_y_mm,z=pa_path.pa_z_mm,
        mode="lines",line=dict(color="white",width=7),name=f"{exam} PA trajectory"))
    f3.add_trace(go.Scatter3d(x=curve[:,0],y=curve[:,1],z=curve[:,2],mode="lines",
        line=dict(color="#00FFFF",width=8),name=f"{target_side} controlled groove"))
    f3.add_trace(go.Scatter3d(x=detections.edm_x_mm,y=detections.edm_y_mm,z=detections.edm_z_mm,
        mode="markers+text",marker=dict(size=7,color=detections.amplitude_FSH_percent,
        colorscale=CIVA_LIKE,cmin=0,cmax=max(100.0,float(detections.amplitude_FSH_percent.max())),
        colorbar=dict(title="%FSH",x=0.98)),
        text=[f"{n}<br>{a:.1f}% FSH" for n,a in zip(detections.edm_name,detections.amplitude_FSH_percent)],
        textposition="top center",name=f"TARGET EDM {target_side}"))

    pa_idx=int(strongest.pa_index)
    qfan=shots_exam[shots_exam.pa_index==pa_idx].copy()
    if not qfan.empty:
        P=qfan[["pa_x_mm","pa_y_mm","pa_z_mm"]].iloc[0].to_numpy(float)
        fan_len=max(25.0,1.08*float(strongest.path_range_mm))
        def fan_trace(df,color,width,name):
            xx=[];yy=[];zz=[]
            for _,rr in df.iterrows():
                D=unit([rr.ray_x,rr.ray_y,rr.ray_z]); E=P+fan_len*D
                xx += [P[0],E[0],None]; yy += [P[1],E[1],None]; zz += [P[2],E[2],None]
            f3.add_trace(go.Scatter3d(x=xx,y=yy,z=zz,mode="lines",
                line=dict(color=color,width=width),name=name))
        fan_trace(qfan,"rgba(0,140,255,0.22)",2,"FULL theta/skew beam lattice")
        fan_trace(qfan[np.isclose(qfan.skew_deg,0.0)],"#00FFFF",4,"SECTORIAL 40→70° @ skew 0°")
        fan_trace(qfan[np.isclose(qfan.theta_deg,float(strongest.theta_deg))],"#FF33FF",4,
                  f"SKEW −10→+10° @ theta {float(strongest.theta_deg):.0f}°")
    f3.update_layout(title=f"3D ULTRASONIC SCAN — {mapping} — SECTORIAL + SKEW",
        scene=dict(aspectmode="data",bgcolor="black",xaxis_title="X [mm]",yaxis_title="Y [mm]",zaxis_title="Z [mm]"),
        paper_bgcolor="black",font=dict(color="white"),height=720,margin=dict(l=10,r=10,t=60,b=10))

    fvol=go.Figure()
    if tfm_volume_data is not None and tfm_x is not None:
        X,Y,Z=np.meshgrid(tfm_x,tfm_y,tfm_z,indexing="ij"); val=np.asarray(tfm_volume_data,float)
        fvol.add_trace(go.Isosurface(x=X.ravel(),y=Y.ravel(),z=Z.ravel(),value=val.ravel(),
            isomin=10**(-12/20),isomax=1.0,surface_count=5,colorscale=CIVA_LIKE,opacity=0.58,
            caps=dict(x_show=False,y_show=False,z_show=False),colorbar=dict(title="TFM norm"),name="TFM 3D −12…0 dB"))
        if sizing is not None:
            m=np.asarray(sizing["max_xyz_mm"],float); e1=unit(sizing["e1_indication_axis"])
            span=max(4.0,float(strongest.edm_length_mm)); A=m-span*e1; B=m+span*e1
            fvol.add_trace(go.Scatter3d(x=[m[0]],y=[m[1]],z=[m[2]],mode="markers+text",
                marker=dict(size=6,color="white"),text=["MAX XYZ"],textposition="top center",name="TFM maximum"))
            fvol.add_trace(go.Scatter3d(x=[A[0],B[0]],y=[A[1],B[1]],z=[A[2],B[2]],mode="lines",
                line=dict(color="yellow",width=6),name="indication axis"))
    fvol.update_layout(title="TRUE 3D TFM VOLUME — palette CIVA — −12 dB to 0 dB",
        scene=dict(aspectmode="data",bgcolor="black",xaxis_title="X [mm]",yaxis_title="Y [mm]",zaxis_title="Z [mm]"),
        paper_bgcolor="black",font=dict(color="white"),height=720,margin=dict(l=10,r=10,t=60,b=10))

    fs=go.Figure(go.Heatmap(z=to_db(sscan,floor=-40),x=RF_T_US,y=theta_vals,colorscale=CIVA_LIKE,zmin=-40,zmax=0,colorbar=dict(title="dB")))
    fs.update_layout(title=f"S-SCAN sectorial — {strongest.edm_name}",xaxis_title="ToF [us]",yaxis_title="Theta [deg]",paper_bgcolor="black",plot_bgcolor="black",font=dict(color="white"),height=460)
    _,ascan=build_a_scan(bscan,scan_grid,float(strongest.scan_percent)); fa=go.Figure()
    fa.add_trace(go.Scatter(x=RF_T_US,y=ascan,mode="lines",line=dict(color="#00FFFF"),name="A-scan RF"))
    ymax=max(float(np.nanmax(np.abs(ascan))),1.0); useful=[float(strongest.tof_us)]
    def vm(x,color,name,dash):
        useful.append(float(x)); fa.add_trace(go.Scatter(x=[x,x],y=[-ymax,ymax],mode="lines",line=dict(color=color,dash=dash,width=2),name=name,hoverinfo="skip"))
    vm(float(strongest.tof_us),"yellow",f"IND {strongest.edm_name}","dash")
    for name,color in [("G1","lime"),("G2","magenta")]:
        tr=refs.get(name)
        if tr is not None and "baseline" in tr:
            vm(float(np.interp(float(strongest.scan_percent),scan_grid,tr["baseline"])),color,name,"dot")
    fa.update_layout(title=f"A-SCAN RF — Xscan {float(strongest.scan_percent):.1f}%",
        xaxis=dict(title="ToF [us]",range=[max(0,min(useful)-5),min(RF_TMAX_US,max(useful)+5)]),yaxis_title="RF / FSH scale",
        paper_bgcolor="black",plot_bgcolor="black",font=dict(color="white"),height=460)
    fb=go.Figure(go.Heatmap(z=to_db(bscan,floor=-40),x=RF_T_US,y=scan_grid,colorscale=CIVA_LIKE,zmin=-40,zmax=0,showscale=False))
    fb.update_layout(title="B-SCAN RF — déplacement complet",xaxis_title="ToF [us]",yaxis_title="Scanner position [%]",paper_bgcolor="black",plot_bgcolor="black",font=dict(color="white"),height=460)
    fc=go.Figure(go.Heatmap(z=to_db(cscan,floor=-40),x=c_x,y=c_skew,colorscale=CIVA_LIKE,zmin=-40,zmax=0,showscale=False))
    fc.add_trace(go.Scatter(x=detections.scan_percent,y=detections.skew_deg,mode="markers+text",marker=dict(size=9,color="white",symbol="x"),text=detections.edm_name,textposition="top center",name="EDM target maxima"))
    fc.update_layout(title=f"C-SCAN GLOBAL — toutes les EDM cibles {target_side}",xaxis_title="Scanner position [%]",yaxis_title="Skew [deg]",paper_bgcolor="black",plot_bgcolor="black",font=dict(color="white"),height=460)

    fp=go.Figure(); names=["Kirchhoff face","GTD tips+edge","GTD edge","Born"]
    vals=[float(strongest.kirchhoff_FSH_percent),float(strongest.gtd_FSH_percent),float(strongest.get("gtd_edge_FSH_percent",0.0)),float(strongest.born_FSH_percent)]
    fp.add_trace(go.Bar(x=names,y=vals,text=[f"{v:.1f}%" for v in vals],textposition="auto"))
    fp.update_layout(title=f"PHYSICS DECOMPOSITION — {strongest.edm_name}",yaxis_title="Equivalent contribution [%FSH]",paper_bgcolor="black",plot_bgcolor="black",font=dict(color="white"),height=460)

    hgate = add_geometry_reference_gate(health)
    fg = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.10,
        subplot_titles=("G1/G2 amplitudes", "G1/G2 ΔToF + geometry gate")
    )
    if not hgate.empty:
        if "A_G1_FSH_percent" in hgate.columns:
            fg.add_trace(go.Scatter(
                x=hgate.scan_percent, y=hgate.A_G1_FSH_percent,
                mode="lines", line=dict(color="lime", width=2),
                name="A_G1 [%FSH]"
            ), row=1, col=1)
        if "A_G2_FSH_percent" in hgate.columns:
            fg.add_trace(go.Scatter(
                x=hgate.scan_percent, y=hgate.A_G2_FSH_percent,
                mode="lines", line=dict(color="magenta", width=2),
                name="A_G2 [%FSH]"
            ), row=1, col=1)
        if "DeltaToF_G1_us" in hgate.columns:
            fg.add_trace(go.Scatter(
                x=hgate.scan_percent, y=hgate.DeltaToF_G1_us,
                mode="lines", line=dict(color="lime", width=2),
                name="ΔToF G1 [us]"
            ), row=2, col=1)
        if "DeltaToF_G2_us" in hgate.columns:
            fg.add_trace(go.Scatter(
                x=hgate.scan_percent, y=hgate.DeltaToF_G2_us,
                mode="lines", line=dict(color="magenta", width=2),
                name="ΔToF G2 [us]"
            ), row=2, col=1)

        # PASS/REVIEW dots on the zero line make the geometry criterion visible.
        gate_colors = [
            "#00FF66" if x == "PASS_TWIN_REFERENCE" else "#FFAA00"
            for x in hgate["GEOMETRY_GATE"].astype(str)
        ]
        fg.add_trace(go.Scatter(
            x=hgate.scan_percent,
            y=np.zeros(len(hgate)),
            mode="markers",
            marker=dict(size=7, color=gate_colors),
            text=[
                f"{g}<br>{c}"
                for g, c in zip(
                    hgate["GEOMETRY_GATE"],
                    hgate["COUPLING_TREND"]
                )
            ],
            hoverinfo="text",
            name="Geometry gate"
        ), row=2, col=1)

    fg.add_hline(
        y=GEOMETRY_DTOF_LIMIT_US,
        line_dash="dot", line_color="orange",
        row=2, col=1
    )
    fg.add_hline(
        y=-GEOMETRY_DTOF_LIMIT_US,
        line_dash="dot", line_color="orange",
        row=2, col=1
    )
    fg.update_yaxes(title_text="Amplitude [%FSH]", row=1, col=1)
    fg.update_yaxes(title_text="ΔToF [us]", row=2, col=1)
    fg.update_xaxes(title_text="Scanner position [%]", row=2, col=1)
    fg.update_layout(
        title=f"GEOMETRY REFERENCE GATE — G1/G2 — {refs['status']}",
        paper_bgcolor="black", plot_bgcolor="black",
        font=dict(color="white"), height=560
    )

    parts=[f3.to_html(full_html=False,include_plotlyjs=True),fvol.to_html(full_html=False,include_plotlyjs=False),fs.to_html(full_html=False,include_plotlyjs=False),fa.to_html(full_html=False,include_plotlyjs=False),fb.to_html(full_html=False,include_plotlyjs=False),fc.to_html(full_html=False,include_plotlyjs=False),fp.to_html(full_html=False,include_plotlyjs=False),fg.to_html(full_html=False,include_plotlyjs=False)]
    rows=[]
    for _,r in detections.iterrows(): rows.append("<tr>"+f"<td>{r.edm_name}</td><td>{r.edm_length_mm:.1f}</td><td>{r.scan_percent:.1f}%</td><td>{r.theta_deg:.1f}°</td><td>{r.skew_deg:.1f}°</td><td>{r.tof_us:.2f}</td><td>{r.amplitude_FSH_percent:.1f}</td></tr>")
    html=f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>BYTE NDT LSB941 {exam}</title><style>
body{{margin:0;padding:14px;background:#000;color:#fff;font-family:Arial,sans-serif}} .header{{border:1px solid #444;border-radius:10px;padding:14px 18px;margin-bottom:14px;background:#111}} .grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px}} .full{{grid-column:1/-1;border:1px solid #333;border-radius:8px;overflow:hidden}} .panel{{border:1px solid #333;border-radius:8px;overflow:hidden}} table{{border-collapse:collapse;width:100%;font-size:13px;margin-top:12px}} th,td{{border:1px solid #444;padding:7px;text-align:center}} th{{background:#222}} @media(max-width:1100px){{.grid{{grid-template-columns:1fr}}.full{{grid-column:1}}}}
</style></head><body><div class="header"><h2>BYTE NDT — LSB941 — COMPLETE CIVA-LIKE ULTRASONIC SCAN — {exam}</h2><b>{mapping}</b><br>8×8 / 64 elements / 5 MHz / REXOLITE 1422 → STEEL SHEAR | θ 40→70° | skew −10→+10° | TARGET EDM {target_side} only | Kirchhoff + GTD tips/edge + Born | coherent RF | FMC/TFM | G1/G2 physical candidates only — no artificial G2.</div><div class="grid"><div class="full">{parts[0]}</div><div class="full">{parts[1]}</div><div class="panel">{parts[2]}</div><div class="panel">{parts[3]}</div><div class="panel">{parts[4]}</div><div class="panel">{parts[5]}</div><div class="panel">{parts[6]}</div><div class="panel">{parts[7]}</div></div><table><tr><th>EDM</th><th>L mm</th><th>Xscan</th><th>Theta</th><th>Skew</th><th>ToF us</th><th>%FSH</th></tr>{''.join(rows)}</table></body></html>'''
    Path(output_html).write_text(html,encoding="utf-8")



# ============================================================================
# B003 — CANEVAS D'ANALYSE PAR EDM / PER-EDM ANALYSIS CANVAS
# ============================================================================
def metrology_reference():
    """References shown in every EDM analysis canvas."""
    half_lambda = 0.5 * LAMBDA_MM
    return {
        "frequency_MHz": float(F_MHZ),
        "steel_shear_velocity_mm_us": float(C_T_MM_US),
        "lambda_shear_mm": float(LAMBDA_MM),
        "half_lambda_mm": float(half_lambda),
        "tfm_voxel_mm": float(TFM_GRID_STEP_MM),
        "voxel_over_lambda": float(TFM_GRID_STEP_MM / LAMBDA_MM),
        "voxel_over_half_lambda": float(TFM_GRID_STEP_MM / half_lambda),
    }


def edm_analysis_canvas(
    exam, target_side, edm_row,
    x, y, z, volume,
    local_a, local_b, local_img,
    sizing,
    theta_vals, sscan,
    scan_grid, bscan,
    health,
    refs,
    output_html,
    npz_path,
):
    """One bilingual technician analysis page for one EDM."""
    output_html = Path(output_html)
    output_html.parent.mkdir(parents=True, exist_ok=True)
    m = metrology_reference()

    ix, iy, iz = sizing["max_indices"]
    xy = volume[:, :, iz].T
    xz = volume[:, iy, :].T
    yz = volume[ix, :, :].T

    cuts = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            "XY au maximum / at maximum",
            "XZ au maximum / at maximum",
            "YZ au maximum / at maximum",
            "Axe indication × profondeur / indication axis × depth",
        )
    )

    def add_cut(data, xx, yy, row, col, show=False):
        cuts.add_trace(
            go.Heatmap(
                z=to_db(data, floor=-40),
                x=xx, y=yy,
                colorscale=CIVA_LIKE,
                zmin=-40, zmax=0,
                xgap=1, ygap=1,
                showscale=show,
                colorbar=(dict(title="dB") if show else None),
                hovertemplate=(
                    "coord1=%{x:.2f} mm<br>"
                    "coord2=%{y:.2f} mm<br>"
                    "%{z:.1f} dB<extra></extra>"
                ),
            ),
            row=row, col=col
        )
        db = to_db(data, floor=-40)
        for level, color, name in [
            (-6.0, "white", "-6 dB"),
            (-12.0, "#FFD34D", "-12 dB"),
        ]:
            cuts.add_trace(
                go.Contour(
                    z=db, x=xx, y=yy,
                    contours=dict(
                        start=level, end=level, size=1,
                        coloring="none", showlabels=False
                    ),
                    line=dict(color=color, width=2),
                    showscale=False,
                    name=name,
                    hoverinfo="skip",
                ),
                row=row, col=col
            )

    add_cut(xy, x, y, 1, 1, True)
    add_cut(xz, x, z, 1, 2, False)
    add_cut(yz, y, z, 2, 1, False)
    add_cut(local_img.T, local_a, local_b, 2, 2, False)

    cuts.update_xaxes(title_text="X [mm]", row=1, col=1)
    cuts.update_yaxes(title_text="Y [mm]", row=1, col=1)
    cuts.update_xaxes(title_text="X [mm]", row=1, col=2)
    cuts.update_yaxes(title_text="Z [mm]", row=1, col=2)
    cuts.update_xaxes(title_text="Y [mm]", row=2, col=1)
    cuts.update_yaxes(title_text="Z [mm]", row=2, col=1)
    cuts.update_xaxes(title_text="Axe indication [mm]", row=2, col=2)
    cuts.update_yaxes(title_text="Profondeur [mm]", row=2, col=2)
    cuts.update_layout(
        title=(
            f"{exam} — {edm_row.edm_name} — TFM 3 VUES + VUE LOCALE"
            f"<br><sup>voxel={m['tfm_voxel_mm']:.2f} mm | "
            f"lambdaS={m['lambda_shear_mm']:.3f} mm | "
            f"lambda/2={m['half_lambda_mm']:.3f} mm</sup>"
        ),
        paper_bgcolor="black", plot_bgcolor="black",
        font=dict(color="white"), height=980,
        margin=dict(l=20,r=20,t=110,b=20),
        legend=dict(orientation="h"),
    )

    # -----------------------------------------------------------------
    # B006 — volumetric TFM response for this EDM.
    #
    # IMPORTANT:
    #   - the -6 dB and -12 dB objects are RESPONSE VOLUMES,
    #     not the physical material volume of the EDM;
    #   - the nominal EDM is shown only by its known centre, axis and length;
    #     no undocumented width/depth is invented.
    # -----------------------------------------------------------------
    X,Y,Z=np.meshgrid(x,y,z,indexing="ij")
    vol=np.asarray(volume,float)
    thr6=10**(-6/20)
    thr12=10**(-12/20)
    voxel=float(TFM_GRID_STEP_MM)
    voxel_volume=voxel**3

    response_volume_minus6_mm3=float(np.sum(vol>=thr6)*voxel_volume)
    response_volume_minus12_mm3=float(np.sum(vol>=thr12)*voxel_volume)

    f3=go.Figure()

    # Outer response envelope at -12 dB.
    f3.add_trace(go.Isosurface(
        x=X.ravel(),y=Y.ravel(),z=Z.ravel(),
        value=vol.ravel(),
        isomin=thr12,
        isomax=min(1.0,thr12+0.002),
        surface_count=1,
        colorscale=[[0,"#1C66FF"],[1,"#1C66FF"]],
        opacity=0.28,
        caps=dict(x_show=False,y_show=False,z_show=False),
        showscale=False,
        name="Volume reponse -12 dB / -12 dB response volume"
    ))

    # Inner response envelope at -6 dB.
    f3.add_trace(go.Isosurface(
        x=X.ravel(),y=Y.ravel(),z=Z.ravel(),
        value=vol.ravel(),
        isomin=thr6,
        isomax=min(1.0,thr6+0.002),
        surface_count=1,
        colorscale=[[0,"#FFD33D"],[1,"#FFD33D"]],
        opacity=0.62,
        caps=dict(x_show=False,y_show=False,z_show=False),
        showscale=False,
        name="Volume reponse -6 dB / -6 dB response volume"
    ))

    max_xyz=np.asarray(sizing["max_xyz_mm"],float)
    e1=unit(sizing["e1_indication_axis"])
    span=max(3.0,0.75*float(edm_row.edm_length_mm))
    A=max_xyz-span*e1
    B=max_xyz+span*e1

    # Reconstructed maximum and reconstructed indication axis.
    f3.add_trace(go.Scatter3d(
        x=[max_xyz[0]],y=[max_xyz[1]],z=[max_xyz[2]],
        mode="markers+text",
        marker=dict(size=7,color="white"),
        text=["MAX TFM / TFM MAX"],
        textposition="top center",
        name="MAX TFM / TFM MAX"
    ))
    f3.add_trace(go.Scatter3d(
        x=[A[0],B[0]],y=[A[1],B[1]],z=[A[2],B[2]],
        mode="lines",
        line=dict(color="white",width=5),
        name="Axe TFM / TFM axis"
    ))

    # Known nominal EDM geometry: centre + axis + known nominal length only.
    edm_center=np.array([
        float(edm_row.edm_x_mm),
        float(edm_row.edm_y_mm),
        float(edm_row.edm_z_mm)
    ],float)
    nominal_axis=unit([
        float(edm_row.axis_x),
        float(edm_row.axis_y),
        float(edm_row.axis_z)
    ])
    half_nom=0.5*float(edm_row.edm_length_mm)
    N1=edm_center-half_nom*nominal_axis
    N2=edm_center+half_nom*nominal_axis

    f3.add_trace(go.Scatter3d(
        x=[edm_center[0]],y=[edm_center[1]],z=[edm_center[2]],
        mode="markers+text",
        marker=dict(size=8,color="#FF4FD8",symbol="diamond"),
        text=["Centre EDM nominal / Nominal EDM centre"],
        textposition="bottom center",
        name="Centre EDM nominal / Nominal EDM centre"
    ))
    f3.add_trace(go.Scatter3d(
        x=[N1[0],N2[0]],y=[N1[1],N2[1]],z=[N1[2],N2[2]],
        mode="lines+markers",
        line=dict(color="#FF4FD8",width=9,dash="dash"),
        marker=dict(size=4,color="#FF4FD8"),
        name="EDM nominale connue / Known nominal EDM"
    ))

    localization_delta=max_xyz-edm_center
    localization_error_mm=float(np.linalg.norm(localization_delta))

    f3.update_layout(
        title=(
            f"VUE VOLUMIQUE EDM / EDM VOLUMETRIC VIEW — {edm_row.edm_name}"
            "<br><sup>"
            "Volumes -6/-12 dB = volumes de REPONSE TFM, pas volume physique du defaut / "
            "response volumes, not physical flaw volume"
            "</sup>"
        ),
        scene=dict(
            aspectmode="data",
            bgcolor="black",
            xaxis_title="X [mm]",
            yaxis_title="Y [mm]",
            zaxis_title="Z [mm]"
        ),
        paper_bgcolor="black",
        font=dict(color="white"),
        height=760,
        margin=dict(l=10,r=10,t=110,b=10),
        updatemenus=[dict(
            type="buttons",
            direction="left",
            x=0.01,y=1.09,
            buttons=[
                dict(
                    label="SUPERPOSITION / OVERLAY",
                    method="update",
                    args=[{"visible":[True,True,True,True,True,True]}]
                ),
                dict(
                    label="TFM -6/-12 dB",
                    method="update",
                    args=[{"visible":[True,True,True,True,False,False]}]
                ),
                dict(
                    label="-6 dB",
                    method="update",
                    args=[{"visible":[False,True,True,True,False,False]}]
                ),
                dict(
                    label="-12 dB",
                    method="update",
                    args=[{"visible":[True,False,True,True,False,False]}]
                ),
                dict(
                    label="EDM NOMINALE / NOMINAL EDM",
                    method="update",
                    args=[{"visible":[False,False,False,False,True,True]}]
                ),
            ],
        )]
    )

    # A-scan at the EDM scanner position.
    _,ascan=build_a_scan(bscan,scan_grid,float(edm_row.scan_percent))
    fa=go.Figure()
    fa.add_trace(go.Scatter(
        x=RF_T_US,y=ascan,mode="lines",
        line=dict(color="#00FFFF"),name="A-scan RF"
    ))
    ymax=max(float(np.nanmax(np.abs(ascan))),1.0)
    fa.add_trace(go.Scatter(
        x=[float(edm_row.tof_us)]*2,y=[-ymax,ymax],
        mode="lines",line=dict(color="yellow",dash="dash",width=2),
        name=f"IND {edm_row.edm_name}"
    ))

    g1_txt="G1 non disponible / G1 not available"
    g2_txt="G2 non disponible / G2 not available"

    # Local geometry-reference context associated with THIS EDM station.
    local_gate="REVIEW_NO_LOCAL_G1_G2"
    local_coupling="NOT_AVAILABLE"
    local_dt_g1=np.nan
    local_dt_g2=np.nan
    local_ratio=np.nan
    local_a_g1=np.nan
    local_a_g2=np.nan
    local_tof_g1=np.nan
    local_tof_g2=np.nan

    def ref_identity_html(name):
        if refs is None:
            return f"{name}: identification physique non transmise / physical identity not provided"
        rr=refs.get(name)
        if rr is None:
            return f"{name}: aucune piste physique distincte / no distinct physical track"
        tid=rr.get("track_id")
        ptype=rr.get("path_type","")
        f1=rr.get("S1_face_id")
        f2=rr.get("S2_face_id")
        lock=rr.get("lock_status","")
        med=rr.get("ToF_median_us",np.nan)
        return (
            f"{name}: track R04D={tid} | path={ptype} | "
            f"S1 face={f1} | S2 face={f2} | "
            f"ToF median={med:.2f} us | {lock}"
        )
    if health is not None and len(health):
        hg=add_geometry_reference_gate(health)
        hp=pd.to_numeric(hg["scan_percent"],errors="coerce").to_numpy(float)
        if np.any(np.isfinite(hp)):
            j=int(np.nanargmin(np.abs(hp-float(edm_row.scan_percent))))
            hr=hg.iloc[j]

            local_gate=str(hr.get("GEOMETRY_GATE","REVIEW_NO_LOCAL_G1_G2"))
            local_coupling=str(hr.get("COUPLING_TREND","NOT_AVAILABLE"))
            local_dt_g1=float(hr.get("DeltaToF_G1_us",np.nan))
            local_dt_g2=float(hr.get("DeltaToF_G2_us",np.nan))
            local_ratio=float(hr.get("G1_G2_dB",np.nan))
            local_a_g1=float(hr.get("A_G1_FSH_percent",np.nan))
            local_a_g2=float(hr.get("A_G2_FSH_percent",np.nan))
            local_tof_g1=float(hr.get("ToF_G1_us",np.nan))
            local_tof_g2=float(hr.get("ToF_G2_us",np.nan))

            for name,color in [("G1","lime"),("G2","magenta")]:
                tcol=f"ToF_{name}_us"
                acol=f"A_{name}_FSH_percent"
                tv=float(hr.get(tcol,np.nan))
                av=float(hr.get(acol,np.nan))
                if np.isfinite(tv):
                    fa.add_trace(go.Scatter(
                        x=[tv,tv],y=[-ymax,ymax],mode="lines",
                        line=dict(color=color,dash="dot",width=2),
                        name=(
                            f"{name} echo geometrie / geometry echo"
                            + (
                                f" — track {refs.get(name,{}).get('track_id')}"
                                if refs is not None and refs.get(name) is not None
                                else ""
                            )
                        )
                    ))
                    txt=f"{name} = {av:.1f}% FSH / ToF {tv:.2f} us"
                    if name=="G1": g1_txt=txt
                    else: g2_txt=txt
    fa.update_layout(
        title=f"A-SCAN RF / RF A-SCAN — {edm_row.edm_name}",
        xaxis_title="ToF [us]",yaxis_title="RF / FSH scale",
        paper_bgcolor="black",plot_bgcolor="black",
        font=dict(color="white"),height=410
    )

    # S-scan specific to the EDM.
    fs=go.Figure(go.Heatmap(
        z=to_db(sscan,floor=-40),x=RF_T_US,y=theta_vals,
        colorscale=CIVA_LIKE,zmin=-40,zmax=0,
        colorbar=dict(title="dB")
    ))
    fs.add_trace(go.Scatter(
        x=[float(edm_row.tof_us)],y=[float(edm_row.theta_deg)],
        mode="markers+text",marker=dict(size=10,color="white",symbol="x"),
        text=[str(edm_row.edm_name)],textposition="top center",
        name="EDM maximum"
    ))
    fs.update_layout(
        title=f"S-SCAN / SECTORIAL SCAN — {edm_row.edm_name}",
        xaxis_title="ToF [us]",yaxis_title="Theta acier S / steel S [deg]",
        paper_bgcolor="black",plot_bgcolor="black",
        font=dict(color="white"),height=410
    )

    # 1D amplitude profile along the reconstructed indication axis,
    # through the local reconstructed maximum depth.
    ib0=int(np.argmin(np.abs(np.asarray(local_b,float))))
    profile=np.asarray(local_img[:,ib0],float)
    if np.max(profile)>0:
        profile=profile/np.max(profile)
    profile_db=20*np.log10(np.maximum(profile,1e-6))

    fprof=go.Figure()
    fprof.add_trace(go.Scatter(
        x=local_a,y=profile,
        mode="lines+markers",
        line=dict(color="#00D9FF",width=3),
        marker=dict(size=4),
        name="Amplitude TFM normalisee / Normalized TFM amplitude"
    ))
    fprof.add_hline(
        y=10**(-6/20),
        line_dash="dash",line_color="white",
        annotation_text="-6 dB"
    )
    fprof.add_hline(
        y=10**(-12/20),
        line_dash="dash",line_color="#FFD34D",
        annotation_text="-12 dB"
    )
    fprof.update_layout(
        title=(
            f"PROFIL D'AMPLITUDE / AMPLITUDE PROFILE — {edm_row.edm_name}"
            "<br><sup>profil reel du volume reconstruit; "
            "zero-to-zero PSF non encore qualifie / actual reconstructed profile; "
            "PSF zero-to-zero not yet qualified</sup>"
        ),
        xaxis_title="Axe indication / Indication axis [mm]",
        yaxis_title="Amplitude TFM normalisee / Normalized TFM amplitude",
        yaxis=dict(range=[0,1.05]),
        paper_bgcolor="black",plot_bgcolor="black",
        font=dict(color="white"),height=420
    )

    # Physics decomposition.
    comps=[
        ("Kirchhoff",float(edm_row.kirchhoff_FSH_percent)),
        ("GTD tips+edge",float(edm_row.gtd_FSH_percent)),
        ("GTD edge",float(edm_row.get("gtd_edge_FSH_percent",0.0))),
        ("Born",float(edm_row.born_FSH_percent)),
    ]
    fp=go.Figure(go.Bar(
        x=[c[0] for c in comps],y=[c[1] for c in comps],
        text=[f"{c[1]:.1f}%" for c in comps],textposition="auto"
    ))
    fp.update_layout(
        title=f"PHYSIQUE / PHYSICS — {edm_row.edm_name}",
        yaxis_title="Contribution equivalente / equivalent contribution [%FSH]",
        paper_bgcolor="black",plot_bgcolor="black",
        font=dict(color="white"),height=380
    )

    m6=sizing["minus6"]; m12=sizing["minus12"]
    known=float(edm_row.edm_length_mm)
    alpha=float(rexolite_incident_angle_deg(float(edm_row.theta_deg)))

    html=f"""<!doctype html>
<html><head><meta charset="utf-8">
<title>BYTE NDT — {exam} — {edm_row.edm_name}</title>
<style>
body{{background:#090a0d;color:#eee;font-family:Arial,sans-serif;margin:18px}}
.cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.card,.note,.panel{{background:#14171c;border:1px solid #3d4650;border-radius:10px;padding:13px;margin:10px 0}}
.panel{{padding:0;overflow:hidden}}
.metric{{font-size:20px;font-weight:bold;color:#78dcff}}
.warn{{color:#ffcf57;font-weight:bold}}
table{{border-collapse:collapse;width:100%;font-size:13px}}
th,td{{border:1px solid #444;padding:7px;text-align:center}}
th{{background:#252a31}}
a{{color:#70d8ff}}
@media(max-width:1050px){{.cards,.grid2{{grid-template-columns:1fr}}}}
</style></head><body>

<h1>BYTE NDT — CANEVAS D'ANALYSE EDM / EDM ANALYSIS CANVAS</h1>
<h2>{exam} — {target_side} — {edm_row.edm_name}</h2>

<div class="cards">
<div class="card">
<b>IDENTIFICATION / IDENTIFICATION</b><br>
EDM connue / known EDM = <span class="metric">{edm_row.edm_name}</span><br>
Longueur nominale / nominal length = <b>{known:.2f} mm</b><br>
Centre XYZ = {float(edm_row.edm_x_mm):.2f},
{float(edm_row.edm_y_mm):.2f},
{float(edm_row.edm_z_mm):.2f} mm
</div>
<div class="card">
<b>ACQUISITION / ACQUISITION</b><br>
Scanner = <b>{float(edm_row.scan_percent):.1f}%</b><br>
Theta acier S = <b>{float(edm_row.theta_deg):.1f}°</b><br>
Skew = <b>{float(edm_row.skew_deg):.1f}°</b><br>
Incidence Rexolite L = <b>{alpha:.1f}°</b><br>
ToF indication = <b>{float(edm_row.tof_us):.2f} us</b>
</div>
<div class="card">
<b>AMPLITUDE + GEOMETRIES / AMPLITUDE + GEOMETRY REFERENCES</b><br>
Indication = <span class="metric">{float(edm_row.amplitude_FSH_percent):.1f}% FSH</span><br>
IND/G1 = {float(edm_row.IND_G1_dB):.2f} dB<br>
IND/G2 = {float(edm_row.IND_G2_dB):.2f} dB<br>
{g1_txt}<br>{g2_txt}
</div>
</div>

<div class="note">
<b>METROLOGIE / METROLOGY — VOXEL, lambda, lambda/2 ET PSF / AND PSF</b><br><br>

<b>FR :</b><br>
1. Les carres des coupes sont les cellules numeriques de la reconstruction TFM:
voxel = <b>{m['tfm_voxel_mm']:.2f} × {m['tfm_voxel_mm']:.2f} × {m['tfm_voxel_mm']:.2f} mm</b>.<br>
2. A {m['frequency_MHz']:.1f} MHz en onde S acier:
lambda = <b>{m['lambda_shear_mm']:.3f} mm</b> et
lambda/2 = <b>{m['half_lambda_mm']:.3f} mm</b>.
Lambda/2 est un <b>repere physique important d'echelle de resolution/diffraction</b>,
mais ce n'est pas une barre d'erreur directe sur la dimension mesuree.<br>
3. La TFM reconstruit une <b>distribution d'amplitude</b>, pas directement
la geometrie exacte de l'EDM. Les dimensions -6 dB et -12 dB sont obtenues
par seuillage de cette reponse d'amplitude.<br>
4. Pour relier la largeur d'une reponse imagee a la resolution du systeme,
la grandeur pertinente est la <b>fonction d'etalement du point (PSF)</b>.
Lorsque la lobe principale presente deux zeros bien definis, sa largeur
<b>zero-a-zero / zero-to-zero</b> est un descripteur utile de resolution.
Elle n'est toutefois pas, a elle seule, la taille geometrique du defaut.<br>
5. Dans ce demonstrateur, la largeur zero-a-zero de la PSF n'est
<b>pas encore qualifiee</b>. Elle devra etre determinee a partir d'un
reflecteur ponctuel/de petite taille ou d'une PSF simulee/experimentale
representative du meme PA, sabot, profondeur, theta/skew et bande passante.<br>
6. L'ecart entre taille EDM connue et taille TFM depend donc de la PSF,
du type de diffusion de l'EDM, de l'ouverture, de la bande passante,
du champ, des angles/skew, du SNR, du seuil (-6/-12 dB) et du voxel.<br><br>

<b>EN:</b><br>
1. Squares in the slices are numerical cells of the TFM reconstruction:
voxel = <b>{m['tfm_voxel_mm']:.2f} × {m['tfm_voxel_mm']:.2f} × {m['tfm_voxel_mm']:.2f} mm</b>.<br>
2. At {m['frequency_MHz']:.1f} MHz in steel shear wave:
lambda = <b>{m['lambda_shear_mm']:.3f} mm</b> and
lambda/2 = <b>{m['half_lambda_mm']:.3f} mm</b>.
Lambda/2 is an <b>important physical resolution/diffraction scale reference</b>,
not a direct error bar on measured flaw size.<br>
3. TFM reconstructs an <b>amplitude distribution</b>, not the exact EDM
geometry directly. -6 dB and -12 dB sizes are obtained by thresholding
that amplitude response.<br>
4. The relevant quantity for relating image width to system resolution is
the <b>point-spread function (PSF)</b>. When the main lobe has two clearly
defined zeros, its <b>zero-to-zero width</b> is a useful resolution descriptor.
It is not, by itself, the geometrical flaw size.<br>
5. In this demonstrator, PSF zero-to-zero width is <b>not yet qualified</b>.
It must be established from a point/small reflector or a representative
simulated/experimental PSF for the same PA, wedge, depth, theta/skew and bandwidth.<br>
6. The difference between known EDM size and TFM size therefore depends on
PSF, EDM scattering, aperture, bandwidth, field, angles/skew, SNR,
threshold (-6/-12 dB) and voxel sampling.
</div>


<div class="card">
<h2>DIMENSIONNEMENT / SIZING</h2>
<table>
<tr><th>Niveau / Level</th><th>L</th><th>W</th><th>D</th><th>L - longueur EDM connue / L - known EDM length</th></tr>
<tr><td>-6 dB</td><td>{m6['length_mm']:.2f} mm</td>
<td>{m6['width_mm']:.2f} mm</td><td>{m6['depth_mm']:.2f} mm</td>
<td>{m6['length_mm']-known:+.2f} mm</td></tr>
<tr><td>-12 dB</td><td>{m12['length_mm']:.2f} mm</td>
<td>{m12['width_mm']:.2f} mm</td><td>{m12['depth_mm']:.2f} mm</td>
<td>{m12['length_mm']-known:+.2f} mm</td></tr>
</table><br>
Maximum XYZ / XYZ maximum = <b>{max_xyz[0]:.2f}, {max_xyz[1]:.2f}, {max_xyz[2]:.2f} mm</b><br>
<span class="warn">Deux decimales affichees ne signifient pas ±0.01 mm
d'incertitude. / Two displayed decimals do not imply ±0.01 mm uncertainty.</span>
</div>

<div class="card">
<h2>CRITERE G1/G2 ASSOCIE A CETTE ETUDE / G1/G2 CRITERION FOR THIS EDM STUDY</h2>

<b>Statut local / Local status:</b>
<span class="metric">{local_gate}</span><br>
<b>Couplage / Coupling trend:</b> {local_coupling}<br>
G1 = {local_a_g1:.1f}% FSH | ToF {local_tof_g1:.2f} us |
DeltaToF {local_dt_g1:+.2f} us<br>
G2 = {local_a_g2:.1f}% FSH | ToF {local_tof_g2:.2f} us |
DeltaToF {local_dt_g2:+.2f} us<br>
G1/G2 = {local_ratio:.2f} dB<br><br>

<b>FR :</b> Ces valeurs accompagnent le sizing de cette EDM. Elles documentent
les conditions locales du tir. Un PASS Twin indique que les references
geometriques satisfont les criteres numeriques du demonstrateur; il ne remplace
pas la qualification physique G1/G2 sur le materiel reel.<br><br>

<b>EN:</b> These values accompany the sizing result for this EDM and document
the local firing conditions. A Twin PASS means the geometry references satisfy
the demonstrator numerical criteria; it does not replace physical G1/G2
qualification on real hardware.
</div>

<div class="card">
<h2>VOLUME DE REPONSE TFM / TFM RESPONSE VOLUME</h2>
<table>
<tr>
<th>Seuil / Threshold</th>
<th>Volume de reponse / Response volume</th>
<th>Interpretation</th>
</tr>
<tr>
<td>-6 dB</td>
<td>{response_volume_minus6_mm3:.3f} mm3</td>
<td>Coeur de reponse / response core</td>
</tr>
<tr>
<td>-12 dB</td>
<td>{response_volume_minus12_mm3:.3f} mm3</td>
<td>Enveloppe plus large / wider response envelope</td>
</tr>
</table><br>

Delta centre TFM - centre EDM nominal / TFM centre - nominal EDM centre:
<b>{localization_delta[0]:+.2f}, {localization_delta[1]:+.2f},
{localization_delta[2]:+.2f} mm</b><br>
Erreur de localisation 3D / 3D localization offset:
<b>{localization_error_mm:.2f} mm</b><br><br>

<span class="warn">
FR: ces volumes sont des volumes de REPONSE reconstruite et ne doivent pas etre
interpretes comme le volume physique de l'EDM.<br>
EN: these are reconstructed RESPONSE volumes and must not be interpreted as
the physical EDM volume.
</span>
</div>

<div class="panel">{f3.to_html(full_html=False,include_plotlyjs=True)}</div>
<div class="panel">{cuts.to_html(full_html=False,include_plotlyjs=False)}</div>
<div class="grid2">
<div class="panel">{fa.to_html(full_html=False,include_plotlyjs=False)}</div>
<div class="panel">{fs.to_html(full_html=False,include_plotlyjs=False)}</div>
</div>
<div class="panel">{fprof.to_html(full_html=False,include_plotlyjs=False)}</div>
<div class="panel">{fp.to_html(full_html=False,include_plotlyjs=False)}</div>

<div class="card">
<h2>G1/G2 — IDENTIFICATION ET SIGNIFICATION / IDENTIFICATION AND PHYSICAL MEANING</h2>
<b>Identification physique / Physical identification:</b><br>
{ref_identity_html("G1")}<br>
{ref_identity_html("G2")}<br><br>

<b>FR :</b> G1 et G2 sont des pistes d'echos speculaires issues de candidats
physiques R04D et suivies dans le RF. Elles correspondent a des interactions
faisceau/geometrie pour des incidences sectorielles/skew; elles ne sont pas
des marqueurs inventes et ne sont pas une reconstruction TFM.
Leur amplitude et leur ToF locaux servent a documenter les conditions du tir
au voisinage de l'EDM. L'identite physique definitive sur la piece reelle
reste a confirmer experimentalement.<br><br>

<b>EN:</b> G1 and G2 are specular-echo tracks originating from physical R04D
candidates and tracked in RF. They correspond to beam/geometry interactions
at sectorial/skew incidences; they are neither invented markers nor TFM
reconstructions. Their local amplitude and ToF document the firing conditions
near the EDM. Final physical identity on the real component still requires
experimental confirmation.
</div>

<div class="card">
<h2>EXPORT / EXPORT</h2>
<a href="{Path(npz_path).name}">{Path(npz_path).name}</a><br>
FMC RF + axes TFM + volume TFM + max XYZ + axes indication/profondeur/largeur
+ sizing -6/-12 dB.
</div>

</body></html>"""
    output_html.write_text(html,encoding="utf-8")

    return {
        "edm_id":str(edm_row.edm_id),
        "edm_name":str(edm_row.edm_name),
        "nominal_length_mm":known,
        "scan_percent":float(edm_row.scan_percent),
        "theta_deg":float(edm_row.theta_deg),
        "skew_deg":float(edm_row.skew_deg),
        "tof_us":float(edm_row.tof_us),
        "amplitude_FSH_percent":float(edm_row.amplitude_FSH_percent),
        "max_x_mm":float(max_xyz[0]),
        "max_y_mm":float(max_xyz[1]),
        "max_z_mm":float(max_xyz[2]),
        "minus6_length_mm":float(m6["length_mm"]),
        "minus6_width_mm":float(m6["width_mm"]),
        "minus6_depth_mm":float(m6["depth_mm"]),
        "minus12_length_mm":float(m12["length_mm"]),
        "minus12_width_mm":float(m12["width_mm"]),
        "minus12_depth_mm":float(m12["depth_mm"]),
        "tfm_voxel_mm":float(m["tfm_voxel_mm"]),
        "lambda_shear_mm":float(m["lambda_shear_mm"]),
        "half_lambda_mm":float(m["half_lambda_mm"]),
        "response_volume_minus6_mm3":float(response_volume_minus6_mm3),
        "response_volume_minus12_mm3":float(response_volume_minus12_mm3),
        "localization_dx_mm":float(localization_delta[0]),
        "localization_dy_mm":float(localization_delta[1]),
        "localization_dz_mm":float(localization_delta[2]),
        "localization_error_mm":float(localization_error_mm),
        "local_geometry_gate":str(local_gate),
        "local_coupling_trend":str(local_coupling),
        "local_delta_tof_g1_us":float(local_dt_g1),
        "local_delta_tof_g2_us":float(local_dt_g2),
        "local_g1_g2_db":float(local_ratio),
        "analysis_html":str(output_html),
        "analysis_npz":str(npz_path),
    }


def write_edm_analysis_index(exam,target_side,rows,output_html):
    """One technician entry page for all EDMs of one groove."""
    cards=[]
    for r in rows:
        cards.append(f"""
        <div class="card">
        <h2>{r['edm_name']}</h2>
        EDM nominale / nominal = <b>{r['nominal_length_mm']:.2f} mm</b><br>
        Max = <b>{r['amplitude_FSH_percent']:.1f}% FSH</b><br>
        Scanner={r['scan_percent']:.1f}% |
        theta={r['theta_deg']:.1f}° | skew={r['skew_deg']:.1f}°<br>
        -6 dB L/W/D =
        {r['minus6_length_mm']:.2f}/
        {r['minus6_width_mm']:.2f}/
        {r['minus6_depth_mm']:.2f} mm<br>
        G1/G2 local = <b>{r.get('local_geometry_gate','REVIEW')}</b><br>
        Offset XYZ TFM/EDM = {r.get('localization_error_mm',np.nan):.2f} mm<br><br>
        <a class="btn" href="{os.path.relpath(r['analysis_html'], Path(output_html).parent)}">
        OUVRIR LE CANEVAS / OPEN ANALYSIS</a>
        </div>
        """)
    html=f"""<!doctype html><html><head><meta charset="utf-8">
<title>BYTE NDT — {exam} — EDM ANALYSIS</title>
<style>
body{{background:#090a0d;color:#eee;font-family:Arial,sans-serif;margin:22px}}
.grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}}
.card{{background:#15181d;border:1px solid #3d4650;border-radius:10px;padding:16px}}
.note{{background:#111820;border-left:4px solid #5bd0ff;padding:13px;margin:14px 0}}
.btn{{display:inline-block;padding:10px 14px;background:#153e59;border:1px solid #4386aa;
border-radius:7px;color:#82ddff;text-decoration:none;font-weight:bold}}
@media(max-width:900px){{.grid{{grid-template-columns:1fr}}}}
</style></head><body>
<h1>BYTE NDT — {exam} — {target_side}</h1>
<h2>CANEVAS D'ANALYSE PAR EDM / PER-EDM ANALYSIS CANVAS</h2>
<div class="note">
<b>FR:</b> Le scan global localise. Le canevas extrait ensuite, pour chaque EDM,
la loi responsable, G1/G2, Kirchhoff/GTD/Born, TFM 3D, XY/XZ/YZ, vue locale,
A-scan, S-scan, -6/-12 dB et metrologie voxel/lambda.<br>
<b>EN:</b> The global scan locates indications. For every EDM this canvas
extracts responsible law, G1/G2, Kirchhoff/GTD/Born, 3D TFM, XY/XZ/YZ,
local view, A-scan, S-scan, -6/-12 dB and voxel/lambda metrology.
</div>
<div class="grid">{''.join(cards)}</div>
</body></html>"""
    Path(output_html).write_text(html,encoding="utf-8")


def tfm_dashboard(
    exam,
    x, y, z,
    volume,
    local_a,
    local_b,
    local_img,
    sizing,
    output_html
):
    ix, iy, iz = sizing["max_indices"]

    xy = volume[:, :, iz].T
    xz = volume[:, iy, :].T
    yz = volume[ix, :, :].T

    fig = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=(
            "XY slice at max",
            "XZ slice at max",
            "YZ slice at max",
            "Indication-axis / depth slice"
        )
    )

    add_civa_heatmap(
        fig,
        xy,
        x,
        y,
        1,
        1,
        "XY",
        showscale=True
    )

    add_civa_heatmap(
        fig,
        xz,
        x,
        z,
        1,
        2,
        "XZ"
    )

    add_civa_heatmap(
        fig,
        yz,
        y,
        z,
        2,
        1,
        "YZ"
    )

    add_civa_heatmap(
        fig,
        local_img.T,
        local_a,
        local_b,
        2,
        2,
        "LOCAL"
    )

    fig.update_xaxes(title_text="X [mm]", row=1, col=1)
    fig.update_yaxes(title_text="Y [mm]", row=1, col=1)

    fig.update_xaxes(title_text="X [mm]", row=1, col=2)
    fig.update_yaxes(title_text="Z [mm]", row=1, col=2)

    fig.update_xaxes(title_text="Y [mm]", row=2, col=1)
    fig.update_yaxes(title_text="Z [mm]", row=2, col=1)

    fig.update_xaxes(
        title_text="Along indication axis [mm]",
        row=2, col=2
    )
    fig.update_yaxes(
        title_text="Depth-normal axis [mm]",
        row=2, col=2
    )

    m6 = sizing["minus6"]
    m12 = sizing["minus12"]

    xyz = sizing["max_xyz_mm"]

    fig.update_layout(
        title=(
            f"BYTE NDT — {exam} — 3D TFM SIZING"
            f"<br><sup>"
            f"MAX XYZ={xyz[0]:.2f}, {xyz[1]:.2f}, {xyz[2]:.2f} mm | "
            f"-6 dB L/W/D={m6['length_mm']:.2f}/{m6['width_mm']:.2f}/{m6['depth_mm']:.2f} mm | "
            f"-12 dB L/W/D={m12['length_mm']:.2f}/{m12['width_mm']:.2f}/{m12['depth_mm']:.2f} mm"
            f"</sup>"
        ),
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=1000,
        margin=dict(l=20, r=20, t=110, b=20)
    )

    fig.write_html(
        output_html,
        include_plotlyjs=True,
        full_html=True
    )


# ============================================================================
# ONE EXAM - PA1/C1 OR PA2/C2
# ============================================================================
def run_exam(
    exam,
    target_side,
    shots,
    candidates,
    track_summary,
    r04d_json,
    edm,
    curve,
    controlled_surface,
    delay_npz,
    scan_html,
    tfm_html,
    fmc_npz,
    analysis_dir,
    analysis_index_html,
    metrology_csv,
    log
):
    log("=" * 80)
    log(f"{exam} — CIVA-LIKE COMPLETE SCAN")
    log("=" * 80)

    qshots = (
        shots[
            shots["exam"] == exam
        ]
        .copy()
        .reset_index(drop=True)
    )

    if qshots.empty:
        raise RuntimeError(
            f"{exam}: no shots"
        )

    detections, response_bank, scale = compute_target_responses(
        exam,
        target_side,
        qshots,
        edm,
        curve,
        controlled_surface
    )

    # R04D references - physical candidates only.
    selected = select_reference_tracks(
        exam,
        candidates,
        track_summary,
        qshots,
        r04d_json
    )

    pa_map = (
        qshots[
            ["pa_index", "scan_percent"]
        ]
        .drop_duplicates("pa_index")
        .sort_values("pa_index")
        .reset_index(drop=True)
    )
    scan_grid = pa_map["scan_percent"].to_numpy(float)

    refs = {
        "status": selected["status"]
    }

    for name in ["G1", "G2"]:
        tr = selected.get(name)
        if tr is None:
            refs[name] = None
            continue

        baseline = track_baseline(
            exam,
            tr,
            candidates,
            qshots,
            scan_grid
        )

        refs[name] = {
            **tr,
            "baseline": baseline
        }

    geom_raw = geometry_candidate_rf(
        exam,
        candidates,
        qshots,
        scan_grid
    )

    scan_grid, bscan, target_banks = build_rf_scan(
        exam,
        qshots,
        detections,
        response_bank,
        geom_raw,
        scale
    )

    ref_data = {}
    refs_health = {
        "status": refs["status"]
    }

    for name in ["G1", "G2"]:
        tr = refs.get(name)

        if tr is None:
            ref_data[name] = None
            refs_health[name] = None
            refs_health[f"{name}_summary"] = None
            continue

        dref, sref = extract_reference_from_rf(
            name,
            tr,
            tr["baseline"],
            scan_grid,
            bscan
        )

        ref_data[name] = dref
        refs_health[name] = tr
        refs_health[f"{name}_summary"] = sref

    health, health_summary = inspection_health(
        exam,
        refs_health,
        ref_data
    )
    health = add_geometry_reference_gate(health)
    geometry_summary = geometry_gate_summary(health)

    detections = attach_reference_ratios(
        detections,
        health
    )

    strongest = (
        detections
        .sort_values(
            "amplitude_FSH_percent",
            ascending=False
        )
        .iloc[0]
    )

    cal_rows = detections[detections["is_calibration_reference"] == True]
    if cal_rows.empty:
        raise RuntimeError(f"{exam}: calibration 3 mm reference not marked")
    calibration_row = cal_rows.iloc[0]

    theta_vals, sscan = build_s_scan(
        qshots,
        strongest,
        response_bank,
        scale
    )

    c_x, c_skew, cscan = build_c_scan_all_targets(
        qshots,
        detections,
        response_bank,
        scale
    )

    # Dashboard final written AFTER FMC/3D-TFM.

    # ------------------------------------------------------------
    # FMC / 3D TFM at strongest target.
    # ------------------------------------------------------------
    best_shot = qshots.iloc[
        int(strongest.best_shot_row)
    ]

    dx, dy = element_offsets(
        delay_npz
    )

    element_xyz = aperture_elements(
        best_shot,
        dx,
        dy
    )

    center = np.array(
        [
            strongest.edm_x_mm,
            strongest.edm_y_mm,
            strongest.edm_z_mm
        ],
        float
    )

    axis = unit([
        strongest.axis_x,
        strongest.axis_y,
        strongest.axis_z
    ])

    surf_n = unit([
        strongest.surface_normal_x,
        strongest.surface_normal_y,
        strongest.surface_normal_z
    ])

    face_n = unit([
        strongest.face_normal_x,
        strongest.face_normal_y,
        strongest.face_normal_z
    ])

    scatterers = make_fmc_scatterers(
        center,
        axis,
        face_n,
        strongest.edm_length_mm
    )

    t_fmc, fmc = synthesize_fmc(
        element_xyz,
        scatterers
    )

    half_extent = max(
        TFM_MIN_HALF_EXTENT_MM,
        0.5 * float(strongest.edm_length_mm) + 2.5
    )

    x, y, z, volume = tfm_volume(
        element_xyz,
        t_fmc,
        fmc,
        center,
        half_extent
    )

    sizing = sizing_from_volume(
        x, y, z,
        volume,
        axis,
        surf_n
    )

    local_a, local_b, local_img = local_indication_slice(
        element_xyz,
        t_fmc,
        fmc,
        sizing["max_xyz_mm"],
        sizing["e1_indication_axis"],
        sizing["e2_depth_axis"],
        half_extent
    )

    tfm_dashboard(
        exam,
        x, y, z,
        volume,
        local_a,
        local_b,
        local_img,
        sizing,
        tfm_html
    )

    scan_dashboard(
        exam, target_side, qshots, curve, detections, scan_grid, bscan,
        strongest, theta_vals, sscan, c_x, c_skew, cscan, refs, health,
        scan_html, tfm_x=x, tfm_y=y, tfm_z=z, tfm_volume_data=volume, sizing=sizing
    )

    active_html = ACTIVE_PA1_HTML if exam == "PA1_C1" else ACTIVE_PA2_HTML
    active_scan_animation(
        exam=exam,
        target_side=target_side,
        shots_exam=qshots,
        curve=curve,
        detections=detections,
        health=health,
        calibration_row=calibration_row,
        response_bank=response_bank,
        target_banks=target_banks,
        scale=scale,
        delay_npz=delay_npz,
        output_html=active_html,
    )

    np.savez_compressed(
        fmc_npz,
        t_us=t_fmc.astype(np.float32),
        fmc=fmc.astype(np.float32),
        tfm_x_mm=x.astype(np.float32),
        tfm_y_mm=y.astype(np.float32),
        tfm_z_mm=z.astype(np.float32),
        tfm_volume=volume.astype(np.float32),
        max_xyz_mm=sizing["max_xyz_mm"].astype(np.float32),
        indication_axis=sizing["e1_indication_axis"].astype(np.float32),
        depth_axis=sizing["e2_depth_axis"].astype(np.float32),
        width_axis=sizing["e3_width_axis"].astype(np.float32),
    )

    # ------------------------------------------------------------
    # B003 — complete analysis canvas for every EDM of this groove.
    # ------------------------------------------------------------
    analysis_dir = Path(analysis_dir)
    analysis_dir.mkdir(parents=True, exist_ok=True)

    per_edm_rows = []
    strongest_id = str(strongest.edm_id)

    for _, erow in detections.sort_values("edm_name").iterrows():
        edm_id = str(erow.edm_id)
        edm_name = str(erow.edm_name)

        page_path = analysis_dir / f"BYTE_NDT_{exam}_{edm_name}_ANALYSIS.html"
        edm_npz = analysis_dir / f"BYTE_NDT_{exam}_{edm_name}_TFM_DATA.npz"

        if edm_id == strongest_id:
            ex, ey, ez = x, y, z
            evolume = volume
            esizing = sizing
            et = t_fmc
            efmc = fmc
            elocal_a, elocal_b, elocal_img = local_a, local_b, local_img
        else:
            best_shot_edm = qshots.iloc[int(erow.best_shot_row)]
            e_elements = aperture_elements(best_shot_edm, dx, dy)

            ecenter = np.array(
                [erow.edm_x_mm, erow.edm_y_mm, erow.edm_z_mm],
                float
            )
            eaxis = unit([erow.axis_x, erow.axis_y, erow.axis_z])
            esurf_n = unit([
                erow.surface_normal_x,
                erow.surface_normal_y,
                erow.surface_normal_z
            ])
            eface_n = unit([
                erow.face_normal_x,
                erow.face_normal_y,
                erow.face_normal_z
            ])

            escatterers = make_fmc_scatterers(
                ecenter,
                eaxis,
                eface_n,
                erow.edm_length_mm
            )
            et, efmc = synthesize_fmc(e_elements, escatterers)

            ehalf_extent = max(
                TFM_MIN_HALF_EXTENT_MM,
                0.5 * float(erow.edm_length_mm) + 2.5
            )
            ex, ey, ez, evolume = tfm_volume(
                e_elements,
                et,
                efmc,
                ecenter,
                ehalf_extent
            )
            esizing = sizing_from_volume(
                ex, ey, ez,
                evolume,
                eaxis,
                esurf_n
            )
            elocal_a, elocal_b, elocal_img = local_indication_slice(
                e_elements,
                et,
                efmc,
                esizing["max_xyz_mm"],
                esizing["e1_indication_axis"],
                esizing["e2_depth_axis"],
                ehalf_extent
            )

        e_theta_vals, e_sscan = build_s_scan(
            qshots,
            erow,
            response_bank,
            scale
        )

        np.savez_compressed(
            edm_npz,
            t_us=et.astype(np.float32),
            fmc=efmc.astype(np.float32),
            tfm_x_mm=np.asarray(ex, np.float32),
            tfm_y_mm=np.asarray(ey, np.float32),
            tfm_z_mm=np.asarray(ez, np.float32),
            tfm_volume=np.asarray(evolume, np.float32),
            max_xyz_mm=np.asarray(esizing["max_xyz_mm"], np.float32),
            indication_axis=np.asarray(esizing["e1_indication_axis"], np.float32),
            depth_axis=np.asarray(esizing["e2_depth_axis"], np.float32),
            width_axis=np.asarray(esizing["e3_width_axis"], np.float32),
            minus6_length_mm=np.float32(esizing["minus6"]["length_mm"]),
            minus6_width_mm=np.float32(esizing["minus6"]["width_mm"]),
            minus6_depth_mm=np.float32(esizing["minus6"]["depth_mm"]),
            minus12_length_mm=np.float32(esizing["minus12"]["length_mm"]),
            minus12_width_mm=np.float32(esizing["minus12"]["width_mm"]),
            minus12_depth_mm=np.float32(esizing["minus12"]["depth_mm"]),
            tfm_voxel_mm=np.float32(TFM_GRID_STEP_MM),
            lambda_shear_mm=np.float32(LAMBDA_MM),
            half_lambda_mm=np.float32(0.5 * LAMBDA_MM),
            nominal_edm_center_mm=np.asarray(
                [erow.edm_x_mm, erow.edm_y_mm, erow.edm_z_mm],
                np.float32
            ),
            nominal_edm_axis=np.asarray(
                [erow.axis_x, erow.axis_y, erow.axis_z],
                np.float32
            ),
            nominal_edm_length_mm=np.float32(erow.edm_length_mm),
            psf_zero_to_zero_status=np.array(
                ["NOT_YET_QUALIFIED"], dtype="U32"
            ),
            response_volume_minus6_mm3=np.float32(
                np.sum(np.asarray(evolume,float)>=10**(-6/20))
                * (TFM_GRID_STEP_MM**3)
            ),
            response_volume_minus12_mm3=np.float32(
                np.sum(np.asarray(evolume,float)>=10**(-12/20))
                * (TFM_GRID_STEP_MM**3)
            ),
            tfm_to_nominal_center_delta_mm=np.asarray(
                np.asarray(esizing["max_xyz_mm"],float)
                - np.asarray(
                    [erow.edm_x_mm,erow.edm_y_mm,erow.edm_z_mm],
                    float
                ),
                np.float32
            ),
        )

        summary_row = edm_analysis_canvas(
            exam=exam,
            target_side=target_side,
            edm_row=erow,
            x=ex, y=ey, z=ez,
            volume=evolume,
            local_a=elocal_a,
            local_b=elocal_b,
            local_img=elocal_img,
            sizing=esizing,
            theta_vals=e_theta_vals,
            sscan=e_sscan,
            scan_grid=scan_grid,
            bscan=bscan,
            health=health,
            refs=refs,
            output_html=page_path,
            npz_path=edm_npz,
        )
        per_edm_rows.append(summary_row)

    write_edm_analysis_index(
        exam,
        target_side,
        per_edm_rows,
        analysis_index_html
    )

    pd.DataFrame(per_edm_rows).to_csv(
        metrology_csv,
        index=False
    )

    # Final C/NC remains intentionally gated by G1/G2 qualification.
    detections["final_C_NC"] = (
        "PENDING_G1_G2_QUALIFICATION"
    )

    log(
        f"{exam}: targets="
        f"{', '.join(detections['edm_name'].astype(str))}"
    )
    log(
        f"{exam}: calibration="
        f"{detections.iloc[0]['calibration_reference']}"
    )
    log(
        f"{exam}: strongest="
        f"{strongest.edm_name} | "
        f"{strongest.amplitude_FSH_percent:.1f}% FSH | "
        f"scan={strongest.scan_percent:.1f}% | "
        f"theta={strongest.theta_deg:.1f} | "
        f"skew={strongest.skew_deg:.1f}"
    )
    log(
        f"{exam}: G1/G2 status="
        f"{health_summary['status']}"
    )
    log(
        f"{exam}: GEOMETRY GATE="
        f"{geometry_summary['status']} | "
        f"{geometry_summary['pass_percent']:.1f}% positions PASS"
    )
    log(
        f"{exam}: CALIBRATION="
        f"{calibration_row.edm_name} 3 mm -> 50% FSH | "
        f"gain x{float(calibration_row.calibration_gain_factor):.6g}"
    )
    log(
        f"{exam}: TFM max XYZ="
        f"{sizing['max_xyz_mm'][0]:.2f}, "
        f"{sizing['max_xyz_mm'][1]:.2f}, "
        f"{sizing['max_xyz_mm'][2]:.2f} mm"
    )
    log(
        f"{exam}: -6 dB L/W/D="
        f"{sizing['minus6']['length_mm']:.2f}/"
        f"{sizing['minus6']['width_mm']:.2f}/"
        f"{sizing['minus6']['depth_mm']:.2f} mm"
    )
    log()

    return {
        "exam": exam,
        "detections": detections,
        "scan_grid": scan_grid,
        "bscan": bscan,
        "health": health,
        "health_summary": health_summary,
        "geometry_summary": geometry_summary,
        "refs": refs,
        "strongest": strongest.to_dict(),
        "calibration": calibration_row.to_dict(),
        "sizing": sizing,
        "active_html": str(active_html),
        "scan_html": str(scan_html),
        "tfm_html": str(tfm_html),
        "fmc_npz": str(fmc_npz),
        "analysis_index_html": str(analysis_index_html),
        "metrology_csv": str(metrology_csv),
        "edm_analysis_rows": per_edm_rows,
    }


# ============================================================================
# COMPACT REPORT
# ============================================================================
def write_report(pa1, pa2, detections, audit):
    rows = []

    for _, r in detections.iterrows():
        rows.append(
            "<tr>"
            f"<td>{r.exam}</td>"
            f"<td>{r.edm_name}</td>"
            f"<td>{r.edm_length_mm:.1f}</td>"
            f"<td>{r.scan_percent:.1f}%</td>"
            f"<td>{r.theta_deg:.1f}</td>"
            f"<td>{r.skew_deg:.1f}</td>"
            f"<td>{r.tof_us:.2f}</td>"
            f"<td>{r.amplitude_FSH_percent:.1f}</td>"
            f"<td>{r.kirchhoff_FSH_percent:.1f}</td>"
            f"<td>{r.gtd_FSH_percent:.1f}</td>"
            f"<td>{r.get('gtd_edge_FSH_percent', np.nan):.1f}</td>"
            f"<td>{r.born_FSH_percent:.1f}</td>"
            f"<td>{r.IND_G1_dB:.2f}</td>"
            f"<td>{r.IND_G2_dB:.2f}</td>"
            f"<td>{r.evaluation_50FSH}</td>"
            f"<td>{r.final_C_NC}</td>"
            "</tr>"
        )

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Byte NDT LSB941 Demonstrator</title>
<style>
body {{font-family: Arial, sans-serif; background:#111; color:#eee; margin:24px}}
h1,h2 {{color:#fff}}
.card {{border:1px solid #555; border-radius:10px; padding:16px; margin:14px 0; background:#181818}}
table {{border-collapse:collapse; width:100%; font-size:13px}}
th,td {{border:1px solid #444; padding:7px; text-align:center}}
th {{background:#252525}}
.pass {{color:#6f6}}
.warn {{color:#ffcc44}}
a {{color:#61dafb}}
</style>
</head>
<body>
<h1>Byte NDT — LSB941 — Demonstrator</h1>

<div class="card">
<b>Frozen inspection:</b><br>
PA1 on EXTRADOS → C1 INTRADOS only<br>
PA2 on INTRADOS → C2 EXTRADOS only<br>
Sectorial 40–70°, skew −10…+10°, 8×8 / 64 elements / 5 MHz / SHEAR.
</div>

<div class="card">
<h2>Inspection Health / Santé de l'examen</h2>
PA1/C1: <b>{pa1["health_summary"]["status"]}</b><br>
PA2/C2: <b>{pa2["health_summary"]["status"]}</b><br><br>
G1/G2 are based on physical R04D closed specular candidates and RF tracking.
No G2 is fabricated. Final C/NC stays gated until G1/G2 are qualified.
</div>

<div class="card">
<h2>Scans type CIVA</h2>
PA1/C1: <a href="{Path(pa1['scan_html']).name}">{Path(pa1['scan_html']).name}</a><br>
PA2/C2: <a href="{Path(pa2['scan_html']).name}">{Path(pa2['scan_html']).name}</a><br>
TFM PA1/C1: <a href="{Path(pa1['tfm_html']).name}">{Path(pa1['tfm_html']).name}</a><br>
TFM PA2/C2: <a href="{Path(pa2['tfm_html']).name}">{Path(pa2['tfm_html']).name}</a>
</div>

<div class="card">
<h2>Detections / Détections</h2>
<table>
<tr>
<th>Exam</th><th>EDM</th><th>Length</th><th>Xscan</th><th>Theta</th>
<th>Skew</th><th>ToF us</th><th>%FSH</th><th>IND/G1 dB</th>
<th>IND/G2 dB</th><th>50% evaluation</th><th>Final C/NC</th>
</tr>
{''.join(rows)}
</table>
</div>

<div class="card">
<h2>Physics / Physique</h2>
Kirchhoff-like face + GTD-like tips/edges + weak Born-like diffuse term,
coherently phase-summed into RF. FMC/TFM uses the 64-element steel-side
equivalent aperture. Hardware wedge/vendor qualification remains a later gate.
</div>

<div class="card">
<h2>3D sizing</h2>
PA1/C1 maximum XYZ: {pa1["sizing"]["max_xyz_mm"]}<br>
PA1/C1 -6 dB: {pa1["sizing"]["minus6"]}<br>
PA1/C1 -12 dB: {pa1["sizing"]["minus12"]}<br><br>
PA2/C2 maximum XYZ: {pa2["sizing"]["max_xyz_mm"]}<br>
PA2/C2 -6 dB: {pa2["sizing"]["minus6"]}<br>
PA2/C2 -12 dB: {pa2["sizing"]["minus12"]}
</div>

</body>
</html>"""

    REPORT_HTML.write_text(
        html,
        encoding="utf-8"
    )


def write_exam_report(exam_result, output_html):
    d = exam_result["detections"].copy()
    health = add_geometry_reference_gate(exam_result["health"])
    gs = geometry_gate_summary(health)

    cal = d[d["is_calibration_reference"] == True]
    if cal.empty:
        cal = d[np.isclose(d["edm_length_mm"], CAL_REFERENCE_MM)].head(1)
    calr = cal.iloc[0]

    sizing = exam_result["sizing"]
    xyz = np.asarray(sizing["max_xyz_mm"], float)

    mapping_fr = (
        "PA1 placé côté EXTRADOS → contrôle de C1 INTRADOS"
        if exam_result["exam"] == "PA1_C1"
        else "PA2 placé côté INTRADOS → contrôle de C2 EXTRADOS"
    )
    mapping_en = (
        "PA1 on EXTRADOS → C1 INTRADOS inspection"
        if exam_result["exam"] == "PA1_C1"
        else "PA2 on INTRADOS → C2 EXTRADOS inspection"
    )

    rows = []
    for _, r in d.sort_values("scan_percent").iterrows():
        rows.append(
            "<tr>"
            f"<td>{r.edm_name}</td>"
            f"<td>{r.edm_length_mm:.1f}</td>"
            f"<td>{r.scan_percent:.1f}%</td>"
            f"<td>{r.theta_deg:.1f}°</td>"
            f"<td>{r.skew_deg:.1f}°</td>"
            f"<td>{r.tof_us:.2f}</td>"
            f"<td>{r.amplitude_FSH_percent:.1f}</td>"
            f"<td>{r.IND_G1_dB:.2f}</td>"
            f"<td>{r.IND_G2_dB:.2f}</td>"
            f"<td>{r.evaluation_50FSH}</td>"
            "</tr>"
        )

    gate_class = "pass" if gs["status"] == "PASS_TWIN_GEOMETRY_GATE" else "warn"

    html = f"""<!doctype html>
<html><head><meta charset="utf-8">
<title>BYTE NDT LSB941 REPORT {exam_result['exam']}</title>
<style>
body{{font-family:Arial,sans-serif;background:#101114;color:#eee;margin:22px}}
.card{{background:#181a1f;border:1px solid #444;border-radius:9px;padding:15px;margin:12px 0}}
.pass{{color:#55ff88}} .warn{{color:#ffcc55}}
table{{border-collapse:collapse;width:100%;font-size:13px}}
th,td{{border:1px solid #444;padding:7px;text-align:center}}
th{{background:#24272e}} a{{color:#54c8ff}}
</style></head><body>
<h1>BYTE NDT — LSB941 — {exam_result['exam']}</h1>
<div class="card"><b>FR:</b> {mapping_fr}<br><b>EN:</b> {mapping_en}</div>

<div class="card">
<h2>1. Étalonnage / Calibration</h2>
<b>{calr.edm_name}</b> — EDM {calr.edm_length_mm:.1f} mm → <b>50.0 % FSH</b><br>
Raw reference = {float(calr.raw_total):.6g}<br>
Gain factor = ×{float(calr.calibration_gain_factor):.6g}<br>
Évaluation / Evaluation threshold = {EVALUATION_THRESHOLD_FSH:.1f} % FSH
</div>

<div class="card">
<h2>2. Verrou géométrique G1/G2 / Geometry gate</h2>
Status: <b class="{gate_class}">{gs['status']}</b><br>
Twin gate PASS = {gs['pass_points']} / {gs['total_points']} positions
({gs['pass_percent']:.1f} %)<br>
Criterion: |ΔToF G1|, |ΔToF G2| ≤ {GEOMETRY_DTOF_LIMIT_US:.2f} us
and |Δ(G1/G2)| ≤ {GEOMETRY_RATIO_LIMIT_DB:.1f} dB.<br>
<b>Decision interpreted relative to the two persistent geometry-reference echoes.</b><br>
Décision interprétée relativement aux deux échos géométriques permanents de référence.<br>
<i>This remains a Digital-Twin engineering gate; physical G1/G2 identity must be
confirmed experimentally before qualified C/NC.</i>
</div>

<div class="card">
<h2>3. Scan actif / Active scan</h2>
<a href="{Path(exam_result['active_html']).name}">Open active 3D scan</a><br>
<a href="{Path(exam_result['scan_html']).name}">Open CIVA-like scan results</a><br>
<a href="{Path(exam_result['tfm_html']).name}">Open 3D TFM sizing</a><br>
<a href="{Path(exam_result['analysis_index_html']).name}">
Open per-EDM analysis canvas / Ouvrir le canevas d'analyse par EDM
</a>
</div>

<div class="card">
<h2>4. Détections / Detections</h2>
<table>
<tr><th>EDM</th><th>L mm</th><th>Xscan</th><th>Theta</th><th>Skew</th>
<th>ToF us</th><th>%FSH</th><th>Kirchhoff</th><th>GTD tips+edge</th>
<th>GTD edge</th><th>Born</th><th>IND/G1 dB</th><th>IND/G2 dB</th>
<th>50% evaluation</th></tr>
{''.join(rows)}
</table>
</div>

<div class="card">
<h2>5. FMC / TFM 3D sizing</h2>
Maximum XYZ / XYZ maximum = {xyz[0]:.2f}, {xyz[1]:.2f}, {xyz[2]:.2f} mm<br>
-6 dB L/W/D =
{sizing['minus6']['length_mm']:.2f} /
{sizing['minus6']['width_mm']:.2f} /
{sizing['minus6']['depth_mm']:.2f} mm<br>
-12 dB L/W/D =
{sizing['minus12']['length_mm']:.2f} /
{sizing['minus12']['width_mm']:.2f} /
{sizing['minus12']['depth_mm']:.2f} mm
</div>

<div class="card">
<h2>6. Modèle physique / Physics</h2>
Kirchhoff face + GTD tips + distributed GTD edge + Born diffuse term,
coherent RF summation, then 64×64 FMC and 3D TFM.<br>
Final qualified C/NC = <b>PENDING G1/G2 hardware qualification</b>.
</div>

<div class="card">
<h2>7. Métrologie TFM / TFM metrology</h2>
Voxel TFM = <b>{TFM_GRID_STEP_MM:.2f} mm</b>.<br>
À 5 MHz en onde S acier: lambda = <b>{LAMBDA_MM:.3f} mm</b>,
lambda/2 = <b>{0.5*LAMBDA_MM:.3f} mm</b>.<br>
FR: le voxel est le pas numérique de reconstruction. Lambda/2 est un repère
physique essentiel d'échelle de résolution/diffraction, mais ni le voxel ni
lambda/2 ne constituent à eux seuls l'incertitude de sizing qualifiée.<br>
EN: voxel pitch is numerical reconstruction sampling. Lambda/2 is an important
physical resolution/diffraction scale reference, but neither voxel nor lambda/2
alone is the qualified sizing uncertainty.
</div>
</body></html>"""

    Path(output_html).write_text(html, encoding="utf-8")




# ============================================================================
# B002 — SEPARATE C1/C2 ENTRY + PORTABLE EXPORTS
# ============================================================================

def write_user_guide(output_html):
    """Short bilingual operating sheet — every step FR + EN."""
    m = metrology_reference()
    html = f"""<!doctype html>
<html><head><meta charset="utf-8">
<title>BYTE NDT — LSB941 — Mode d'emploi / User Guide</title>
<style>
body{{background:#090b0e;color:#eee;font-family:Arial,sans-serif;margin:24px;line-height:1.45}}
.step,.note{{background:#15191f;border:1px solid #3c4652;border-radius:10px;padding:15px;margin:12px 0}}
h1,h2{{color:#fff}} .n{{font-size:24px;color:#72d8ff;font-weight:bold}}
.fr{{margin-top:8px}} .en{{margin-top:8px;color:#c9dce8}}
</style></head><body>
<h1>BYTE NDT — LSB941 — MODE D'EMPLOI / USER GUIDE</h1>

<div class="note">
<div class="fr"><b>FR :</b> Flux normal: scan automatique → vue technicien →
choix EDM → canevas d'analyse → variations scanner/theta/skew → G1/G2 →
TFM/sizing → export.</div>
<div class="en"><b>EN:</b> Normal workflow: automatic scan → technician view →
select EDM → analysis canvas → scanner/theta/skew variations → G1/G2 →
TFM/sizing → export.</div>
</div>

<div class="step"><span class="n">1</span> <b>SCAN AUTOMATIQUE / AUTOMATIC SCAN</b>
<div class="fr"><b>FR :</b> Laisser le scan initial aller au bout. Les lois
theta/skew sont deja calculees; la loi dominante est affichee station par station
pendant la construction du 3D Scan.</div>
<div class="en"><b>EN:</b> Let the initial scan complete. Theta/skew laws are
already calculated; the dominant law is displayed station by station while the
3D Scan is built.</div>
</div>

<div class="step"><span class="n">2</span> <b>VUE TECHNICIEN / TECHNICIAN VIEW</b>
<div class="fr"><b>FR :</b> Masque le champ coherent pour privilegier la
geometrie, les detections, le 3D Scan et G1/G2.</div>
<div class="en"><b>EN:</b> Hides the coherent field and prioritizes component
geometry, detections, the 3D Scan and G1/G2.</div>
</div>

<div class="step"><span class="n">3</span> <b>VUE TWIN / TWIN VIEW</b>
<div class="fr"><b>FR :</b> Restaure le champ coherent, la loi active,
la geometrie, les detections et G1/G2.</div>
<div class="en"><b>EN:</b> Restores the coherent field, active law, geometry,
detections and G1/G2.</div>
</div>

<div class="step"><span class="n">4</span> <b>ANALYSE PARAMETRIQUE / PARAMETRIC ANALYSIS</b>
<div class="fr"><b>FR :</b> Utiliser Scanner, Sectorial 40–70 deg et
Skew -10…+10 deg. La vitesse d'animation est reglable de 0.5x a 3x.</div>
<div class="en"><b>EN:</b> Use Scanner, Sectorial 40–70 deg and Skew
-10…+10 deg. Animation speed can be adjusted from 0.5x to 3x.</div>
</div>

<div class="step"><span class="n">5</span> <b>G1/G2 — CONDITIONS DU TIR / FIRING CONDITIONS</b>
<div class="fr"><b>FR :</b> G1/G2 stables: geometrie locale credible.
Derive commune d'amplitude: couplage/gain/transmission. Derive differentielle
ou ToF: position/orientation/chemin. Une variation d'indication avec G1/G2
stables est plus specifique de l'indication.</div>
<div class="en"><b>EN:</b> Stable G1/G2: credible local geometry. Common
amplitude drift: coupling/gain/transmission. Differential or ToF drift:
position/orientation/path. An indication change with stable G1/G2 is more
indication-specific.</div>
</div>

<div class="step"><span class="n">6</span> <b>CANEVAS EDM / EDM ANALYSIS CANVAS</b>
<div class="fr"><b>FR :</b> Pour chaque EDM: loi responsable, amplitude/ToF,
identification G1/G2, Kirchhoff/GTD/Born, TFM 3D, superposition EDM nominale
vs TFM, coupes XY/XZ/YZ, vue locale, A-scan, S-scan et sizing -6/-12 dB.</div>
<div class="en"><b>EN:</b> For each EDM: responsible law, amplitude/ToF,
G1/G2 identification, Kirchhoff/GTD/Born, 3D TFM, nominal EDM vs TFM overlay,
XY/XZ/YZ slices, local view, A-scan, S-scan and -6/-12 dB sizing.</div>
</div>

<div class="step"><span class="n">7</span> <b>VUE VOLUMIQUE / VOLUMETRIC VIEW</b>
<div class="fr"><b>FR :</b> Les enveloppes -6 dB et -12 dB sont des volumes de
REPONSE TFM. Elles sont superposees au centre, a l'axe et a la longueur nominale
connus de l'EDM. Elles ne representent pas directement le volume physique du defaut.
Le statut local G1/G2 accompagne cette etude.</div>
<div class="en"><b>EN:</b> The -6 dB and -12 dB envelopes are TFM RESPONSE
volumes. They are overlaid with the known nominal EDM centre, axis and length.
They do not directly represent physical flaw volume. Local G1/G2 status
accompanies the study.</div>
</div>

<div class="step"><span class="n">8</span> <b>METROLOGIE / METROLOGY</b>
<div class="fr"><b>FR :</b> Voxel = <b>{m['tfm_voxel_mm']:.2f} mm</b>;
lambda S = <b>{m['lambda_shear_mm']:.3f} mm</b>;
lambda/2 = <b>{m['half_lambda_mm']:.3f} mm</b>.
Le voxel est un pas numerique. Lambda/2 est un repere physique de
resolution/diffraction. La TFM reconstruit une amplitude; la PSF et sa largeur
zero-a-zero devront etre qualifiees pour relier rigoureusement largeur d'image
et resolution.</div>
<div class="en"><b>EN:</b> Voxel = <b>{m['tfm_voxel_mm']:.2f} mm</b>;
steel shear lambda = <b>{m['lambda_shear_mm']:.3f} mm</b>;
lambda/2 = <b>{m['half_lambda_mm']:.3f} mm</b>.
Voxel is numerical sampling. Lambda/2 is a physical resolution/diffraction
reference. TFM reconstructs amplitude; PSF and its zero-to-zero width must be
qualified to rigorously relate image width to resolution.</div>
</div>

<div class="step"><span class="n">9</span> <b>EXPORTS / EXPORTS</b>
<div class="fr"><b>FR :</b> CSV detections/G1-G2/ML, RF-FMC-TFM NPZ,
TFM individuel par EDM, parametres Twin, lois device-neutral et manifeste JSON.</div>
<div class="en"><b>EN:</b> Detection/G1-G2/ML CSV files, RF-FMC-TFM NPZ,
per-EDM TFM files, Twin settings, device-neutral laws and JSON exchange manifest.</div>
</div>

<div class="note">
<b>STATUT / STATUS:</b><br>
<div class="fr"><b>FR :</b> Demonstrateur d'ingenierie Digital Twin en validation
progressive. La decision C/NC qualifiee reste dependante de l'identification
physique G1/G2 et de la qualification materielle.</div>
<div class="en"><b>EN:</b> Engineering Digital Twin demonstrator under progressive
validation. Final qualified C/NC remains dependent on physical G1/G2 identity
and hardware qualification.</div>
</div>
</body></html>"""
    Path(output_html).write_text(html, encoding="utf-8")


def write_communication_home(pa1, pa2, output_html):
    """Intermediate communication page for partners and demonstrations."""
    g1 = geometry_gate_summary(pa1["health"])
    g2 = geometry_gate_summary(pa2["health"])
    n1 = len(pa1["detections"])
    n2 = len(pa2["detections"])
    html = f"""<!doctype html>
<html><head><meta charset="utf-8">
<title>BYTE NDT — LSB941 — Digital Twin Demonstrator</title>
<style>
body{{background:#07090c;color:#f0f3f5;font-family:Arial,sans-serif;margin:0}}
.hero{{padding:34px 28px;background:linear-gradient(135deg,#101923,#071018)}}
.wrap{{max-width:1200px;margin:auto;padding:20px}}
.grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}}
.card{{background:#141920;border:1px solid #33414f;border-radius:12px;padding:18px}}
.kpi{{font-size:28px;font-weight:bold;color:#75dfff}}
.btn{{display:inline-block;margin:7px 5px 0 0;padding:11px 15px;background:#123d58;
border:1px solid #4388ad;border-radius:8px;color:#85dcff;text-decoration:none;font-weight:bold}}
.flow{{background:#0c1218;border-left:5px solid #61d6ff;padding:16px;margin:16px 0;font-size:18px}}
.small{{color:#b8c4cc;font-size:13px}}
@media(max-width:900px){{.grid{{grid-template-columns:1fr}}}}
</style></head><body>
<div class="hero"><div class="wrap">
<h1>BYTE NDT — LSB941 ULTRASONIC DIGITAL TWIN</h1>
<h2>From inspection concept to analyzable and exportable digital inspection</h2>
<p><b>FR :</b> Le Twin relie geometrie, sonde, sabot, lois de tir, champ,
G1/G2, detection, RF/FMC/TFM, sizing, metrologie et exports.<br>
<b>EN:</b> The Twin connects geometry, probe, wedge, firing laws, field,
G1/G2, detection, RF/FMC/TFM, sizing, metrology and exports.</p>
<a class="btn" href="{Path(DEMO_HOME_HTML).name}">OUVRIR DEMO TECHNIQUE / OPEN TECHNICAL DEMO</a>
<a class="btn" href="{Path(USER_GUIDE_HTML).name}">MODE D'EMPLOI / USER GUIDE</a>
</div></div>
<div class="wrap">
<div class="flow">GEOMETRY → PA + REXOLITE → THETA/SKEW → CONTINUOUS FIELD →
G1/G2 → DETECTION → RF/FMC → 3D TFM → SIZING → EDM CANVAS → EXPORT</div>
<div class="grid">
<div class="card"><h2>PA1 → C1</h2>
<b>EXTRADOS → INTRADOS</b><br>
EDM cibles / target EDM: <span class="kpi">{n1}</span><br>
G1/G2 Twin gate: <span class="kpi">{g1['pass_percent']:.1f}%</span> stations PASS<br><br>
<a class="btn" href="{Path(pa1['active_html']).name}">SCAN ACTIF / ACTIVE SCAN</a>
<a class="btn" href="{Path(pa1['analysis_index_html']).name}">CANEVAS EDM</a>
<a class="btn" href="{Path(REPORT_PA1_HTML).name}">RAPPORT / REPORT</a>
</div>
<div class="card"><h2>PA2 → C2</h2>
<b>INTRADOS → EXTRADOS</b><br>
EDM cibles / target EDM: <span class="kpi">{n2}</span><br>
G1/G2 Twin gate: <span class="kpi">{g2['pass_percent']:.1f}%</span> stations PASS<br><br>
<a class="btn" href="{Path(pa2['active_html']).name}">SCAN ACTIF / ACTIVE SCAN</a>
<a class="btn" href="{Path(pa2['analysis_index_html']).name}">CANEVAS EDM</a>
<a class="btn" href="{Path(REPORT_PA2_HTML).name}">RAPPORT / REPORT</a>
</div></div>
<div class="grid">
<div class="card"><h2>Pourquoi G1/G2 / Why G1/G2</h2>
<b>FR :</b> Deux echos de geometrie voisins documentent les conditions locales
du tir et aident a separer couplage/gain, derive geometrique et variation
specifique de l'indication.<br><br>
<b>EN:</b> Two nearby geometry echoes document local firing conditions and help
separate coupling/gain drift, geometry drift and indication-specific variation.
</div>
<div class="card"><h2>Analyse par EDM / Per-EDM analysis</h2>
<b>FR :</b> TFM 3D, superposition EDM nominale/TFM, XY/XZ/YZ, A/S-scan,
loi responsable, Kirchhoff/GTD/Born, G1/G2, -6/-12 dB et metrologie
voxel/lambda/lambda/2/PSF.<br><br>
<b>EN:</b> 3D TFM, nominal EDM/TFM overlay, XY/XZ/YZ, A/S-scan, responsible
law, Kirchhoff/GTD/Born, G1/G2, -6/-12 dB and voxel/lambda/lambda/2/PSF metrology.
</div></div>
<div class="card"><h2>Engineering outputs / Livrables</h2>
CSV detections + G1/G2 + ML, RF/FMC/TFM NPZ, device-neutral laws,
Twin/device settings and exchange manifest.<br><br>
<span class="small">Engineering Digital Twin demonstrator — under progressive validation
against physical hardware and acquisition data. Device-neutral laws are not yet
vendor-qualified instrument cards.</span>
</div></div></body></html>"""
    Path(output_html).write_text(html, encoding="utf-8")


def write_demo_home(pa1, pa2, output_html):
    """Bilingual landing page. C1 and C2 remain strictly separate."""
    html = f"""<!doctype html>
<html><head><meta charset="utf-8">
<title>BYTE NDT — LSB941 — C1 / C2</title>
<style>
body{{background:#08090b;color:#eee;font-family:Arial,sans-serif;margin:24px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
.card{{background:#14171b;border:1px solid #3d4650;border-radius:12px;padding:18px}}
a.btn{{display:inline-block;margin:6px 5px 6px 0;padding:11px 15px;
background:#123b55;border:1px solid #3e87ad;border-radius:8px;color:#8edcff;
text-decoration:none;font-weight:bold}}
.note{{background:#111820;border-left:4px solid #58c8ff;padding:12px;margin:14px 0}}
@media(max-width:900px){{.grid{{grid-template-columns:1fr}}}}
</style></head><body>
<h1>BYTE NDT — LSB941 — ULTRASONIC DIGITAL TWIN</h1>
<a class="btn" href="{Path(COMMUNICATION_HOME_HTML).name}">ACCUEIL COMMUNICATION / COMMUNICATION HOME</a>
<a class="btn" href="{Path(USER_GUIDE_HTML).name}">MODE D'EMPLOI / USER GUIDE</a>
<div class="note">
<b>FR :</b> Les deux gorges sont traitees separement. Chaque examen commence
par un scan automatique; ensuite Scanner / Sectorial / Skew deviennent des
outils d analyse et de variation.<br>
<b>EN:</b> The two grooves are handled separately. Each examination starts
with an automatic scan; Scanner / Sectorial / Skew are then used for analysis
and parameter variation.
</div>

<div class="grid">
<div class="card">
<h2>PARTIE 1 / PART 1 — PA1 → C1</h2>
<b>PA1 EXTRADOS → C1 INTRADOS</b><br><br>
<a class="btn" href="{Path(pa1['active_html']).name}">SCAN ACTIF / ACTIVE SCAN C1</a>
<a class="btn" href="{Path(pa1['scan_html']).name}">RF / S-A-B-C C1</a>
<a class="btn" href="{Path(pa1['tfm_html']).name}">3D FMC/TFM C1</a>
<a class="btn" href="{Path(pa1['analysis_index_html']).name}">CANEVAS EDM / EDM ANALYSIS C1</a>
<a class="btn" href="{Path(REPORT_PA1_HTML).name}">RAPPORT / REPORT C1</a>
</div>

<div class="card">
<h2>PARTIE 2 / PART 2 — PA2 → C2</h2>
<b>PA2 INTRADOS → C2 EXTRADOS</b><br><br>
<a class="btn" href="{Path(pa2['active_html']).name}">SCAN ACTIF / ACTIVE SCAN C2</a>
<a class="btn" href="{Path(pa2['scan_html']).name}">RF / S-A-B-C C2</a>
<a class="btn" href="{Path(pa2['tfm_html']).name}">3D FMC/TFM C2</a>
<a class="btn" href="{Path(pa2['analysis_index_html']).name}">CANEVAS EDM / EDM ANALYSIS C2</a>
<a class="btn" href="{Path(REPORT_PA2_HTML).name}">RAPPORT / REPORT C2</a>
</div>
</div>

<div class="note">
<b>FR — Exports :</b> detections, G1/G2, features ML, RF/FMC, audit, parametres
du Twin et lois device-neutral.<br>
<b>EN — Exports:</b> detections, G1/G2 health, ML features, RF/FMC, audit,
Twin parameters and device-neutral laws.<br><br>
Les lois device-neutral sont des exports d ingenierie portables, pas encore
des cartes directement chargeables sur un appareil tant que la geometrie
exacte du sabot et la convention timing constructeur ne sont pas figees.
</div>
</body></html>"""
    Path(output_html).write_text(html, encoding="utf-8")


def device_neutral_law_table(shots):
    """Portable law table; deliberately not vendor/hardware-ready."""
    q = shots.copy()
    q["rexolite_incident_deg"] = rexolite_incident_angle_deg(
        pd.to_numeric(q["theta_deg"], errors="coerce").to_numpy(float)
    )
    keep = [
        "exam", "pa_index", "scan_percent",
        "pa_x_mm", "pa_y_mm", "pa_z_mm",
        "theta_deg", "skew_deg", "rexolite_incident_deg",
        "ray_x", "ray_y", "ray_z",
    ]
    for c in [
        "aperture_u_x", "aperture_u_y", "aperture_u_z",
        "aperture_v_x", "aperture_v_y", "aperture_v_z",
    ]:
        if c in q.columns:
            keep.append(c)
    return q[[c for c in keep if c in q.columns]].copy()


def write_b002_exports(shots, pa1, pa2):
    """Separate outputs for documentation, future ML and external equipment."""
    pa1["detections"].to_csv(DETECTIONS_PA1_CSV, index=False)
    pa2["detections"].to_csv(DETECTIONS_PA2_CSV, index=False)
    pa1["health"].to_csv(HEALTH_PA1_CSV, index=False)
    pa2["health"].to_csv(HEALTH_PA2_CSV, index=False)

    ml_cols = [
        "exam", "edm_id", "edm_name", "target_side", "edm_length_mm",
        "scan_percent", "theta_deg", "skew_deg", "path_range_mm", "tof_us",
        "perpendicular_miss_mm", "amplitude_FSH_percent",
        "kirchhoff_FSH_percent", "gtd_FSH_percent",
        "gtd_edge_FSH_percent", "born_FSH_percent",
        "A_G1_FSH_percent", "A_G2_FSH_percent",
        "IND_G1_dB", "IND_G2_dB", "G1_G2_dB",
        "evaluation_50FSH", "final_C_NC",
    ]

    for result, path in [(pa1, ML_PA1_CSV), (pa2, ML_PA2_CSV)]:
        d = result["detections"]
        d[[c for c in ml_cols if c in d.columns]].to_csv(path, index=False)

    law = device_neutral_law_table(shots)
    law[law["exam"] == "PA1_C1"].to_csv(DEVICE_LAWS_PA1_CSV, index=False)
    law[law["exam"] == "PA2_C2"].to_csv(DEVICE_LAWS_PA2_CSV, index=False)

    ml_schema = {
        "build_id": BUILD_ID,
        "purpose": (
            "Baseline feature schema for future machine-learning and "
            "parameter-variation studies. No ML model is trained here."
        ),
        "separate_exams": ["PA1_C1", "PA2_C2"],
        "analysis_variables": {
            "scanner_position_percent": [0.0, 100.0],
            "theta_steel_shear_deg": [THETA_MIN, THETA_MAX, THETA_STEP],
            "skew_deg": [SKEW_MIN, SKEW_MAX, SKEW_STEP],
            "wedge_material": WEDGE_MATERIAL,
            "wedge_velocity_mm_us": C_WEDGE_L_MM_US,
            "steel_shear_velocity_mm_us": C_T_MM_US,
            "frequency_MHz": F_MHZ,
        },
        "features": ml_cols,
        "future_variations": [
            "probe position/orientation",
            "theta",
            "skew",
            "gain/calibration",
            "G1/G2 geometry-reference stability",
            "indication geometry/orientation",
            "coupling common-mode and differential trends",
        ],
        "scientific_boundary": (
            "Digital-Twin baseline. Hardware-qualified labels and "
            "vendor-specific device laws require physical validation."
        ),
    }
    ML_VARIATION_SCHEMA_JSON.write_text(
        json.dumps(ml_schema, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    manifest = {
        "build_id": BUILD_ID,
        "C1_PA1": {
            "active_scan": str(ACTIVE_PA1_HTML),
            "rf_sabc": str(SCAN_PA1_HTML),
            "tfm": str(TFM_PA1_HTML),
            "report": str(REPORT_PA1_HTML),
            "detections_csv": str(DETECTIONS_PA1_CSV),
            "health_csv": str(HEALTH_PA1_CSV),
            "ml_features_csv": str(ML_PA1_CSV),
            "device_neutral_laws_csv": str(DEVICE_LAWS_PA1_CSV),
            "fmc_npz": str(FMC_PA1_NPZ),
            "edm_analysis_index": str(EDM_ANALYSIS_PA1_INDEX),
            "edm_metrology_csv": str(EDM_METROLOGY_PA1_CSV),
        },
        "C2_PA2": {
            "active_scan": str(ACTIVE_PA2_HTML),
            "rf_sabc": str(SCAN_PA2_HTML),
            "tfm": str(TFM_PA2_HTML),
            "report": str(REPORT_PA2_HTML),
            "detections_csv": str(DETECTIONS_PA2_CSV),
            "health_csv": str(HEALTH_PA2_CSV),
            "ml_features_csv": str(ML_PA2_CSV),
            "device_neutral_laws_csv": str(DEVICE_LAWS_PA2_CSV),
            "fmc_npz": str(FMC_PA2_NPZ),
            "edm_analysis_index": str(EDM_ANALYSIS_PA2_INDEX),
            "edm_metrology_csv": str(EDM_METROLOGY_PA2_CSV),
        },
        "shared": {
            "rf_npz": str(RF_NPZ),
            "device_settings_json": str(DEVICE_JSON),
            "audit_json": str(AUDIT_JSON),
            "ml_variation_schema_json": str(ML_VARIATION_SCHEMA_JSON),
            "landing_page": str(DEMO_HOME_HTML),
            "communication_home": str(COMMUNICATION_HOME_HTML),
            "user_guide": str(USER_GUIDE_HTML),
        },
        "device_export_status": "ENGINEERING_PORTABLE_NOT_VENDOR_HARDWARE_READY",
    }
    EXCHANGE_MANIFEST_JSON.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )


# ============================================================================
# MAIN - PA1 THEN PA2, ONE RUN
# ============================================================================
def main():
    lines = []

    def log(s=""):
        print(s)
        lines.append(str(s))

    log("=" * 80)
    log("BYTE NDT - LSB941 - CIVA-LIKE US DEMONSTRATOR")
    log(f"BUILD_ID = {BUILD_ID}")
    log("PA1 EXTRADOS -> C1 INTRADOS, THEN PA2 INTRADOS -> C2 EXTRADOS")
    log("=" * 80)
    log()

    required = [
        SHOTS_CSV,
        DELAY_NPZ,
        R04D_CANDIDATES_CSV,
        R04D_TRACKS_CSV,
        R04D_JSON,
        COVERAGE_JSON,
        C1_CURVE,
        C2_CURVE,
        INTRADOS_SURFACE,
        EXTRADOS_SURFACE,
        EDM_TABLE,
    ]

    missing = [
        str(x)
        for x in required
        if not x.exists()
    ]

    if missing:
        raise FileNotFoundError(
            "Required validated/R04D inputs missing:\n"
            + "\n".join(missing)
        )

    shots = pd.read_csv(
        SHOTS_CSV
    )

    candidates = pd.read_csv(
        R04D_CANDIDATES_CSV
    )

    track_summary = pd.read_csv(
        R04D_TRACKS_CSV
    )

    r04d_json = json.loads(
        R04D_JSON.read_text(
            encoding="utf-8"
        )
    )

    coverage_json = json.loads(
        COVERAGE_JSON.read_text(
            encoding="utf-8"
        )
    )

    edm = read_edm_table(
        EDM_TABLE
    )

    c1 = read_xyz(
        C1_CURVE
    )

    c2 = read_xyz(
        C2_CURVE
    )

    intrados = read_xyz(
        INTRADOS_SURFACE
    )

    extrados = read_xyz(
        EXTRADOS_SURFACE
    )

    delay_npz = np.load(
        DELAY_NPZ
    )

    log(
        f"R04D status = "
        f"{r04d_json.get('status')}"
    )
    log(
        f"Coverage status = "
        f"{coverage_json.get('status')}"
    )
    log(
        "Existing successful geometric scan / delay laws / full-groove coverage "
        "are consumed; they are NOT recomputed."
    )
    log()

    # ------------------------------------------------------------------
    # 1) PA1 is on opposite EXTRADOS -> C1 INTRADOS only
    # ------------------------------------------------------------------
    pa1 = run_exam(
        exam="PA1_C1",
        target_side="C1",
        shots=shots,
        candidates=candidates,
        track_summary=track_summary,
        r04d_json=r04d_json,
        edm=edm,
        curve=c1,
        controlled_surface=intrados,
        delay_npz=delay_npz,
        scan_html=SCAN_PA1_HTML,
        tfm_html=TFM_PA1_HTML,
        fmc_npz=FMC_PA1_NPZ,
        analysis_dir=EDM_ANALYSIS_PA1_DIR,
        analysis_index_html=EDM_ANALYSIS_PA1_INDEX,
        metrology_csv=EDM_METROLOGY_PA1_CSV,
        log=log
    )

    # ------------------------------------------------------------------
    # 2) PA2 is on opposite INTRADOS -> C2 EXTRADOS only
    # ------------------------------------------------------------------
    pa2 = run_exam(
        exam="PA2_C2",
        target_side="C2",
        shots=shots,
        candidates=candidates,
        track_summary=track_summary,
        r04d_json=r04d_json,
        edm=edm,
        curve=c2,
        controlled_surface=extrados,
        delay_npz=delay_npz,
        scan_html=SCAN_PA2_HTML,
        tfm_html=TFM_PA2_HTML,
        fmc_npz=FMC_PA2_NPZ,
        analysis_dir=EDM_ANALYSIS_PA2_DIR,
        analysis_index_html=EDM_ANALYSIS_PA2_INDEX,
        metrology_csv=EDM_METROLOGY_PA2_CSV,
        log=log
    )

    detections = pd.concat(
        [
            pa1["detections"],
            pa2["detections"]
        ],
        ignore_index=True
    )

    health = pd.concat(
        [
            pa1["health"],
            pa2["health"]
        ],
        ignore_index=True
    )

    detections.to_csv(
        DETECTIONS_CSV,
        index=False
    )

    health.to_csv(
        HEALTH_CSV,
        index=False
    )

    ml_cols = [
        "exam",
        "edm_id",
        "edm_name",
        "target_side",
        "edm_length_mm",
        "scan_percent",
        "theta_deg",
        "skew_deg",
        "path_range_mm",
        "tof_us",
        "perpendicular_miss_mm",
        "amplitude_FSH_percent",
        "kirchhoff_FSH_percent",
        "gtd_FSH_percent",
        "gtd_edge_FSH_percent",
        "born_FSH_percent",
        "A_G1_FSH_percent",
        "A_G2_FSH_percent",
        "IND_G1_dB",
        "IND_G2_dB",
        "G1_G2_dB",
        "evaluation_50FSH",
        "final_C_NC",
    ]

    detections[
        [c for c in ml_cols if c in detections.columns]
    ].to_csv(
        ML_CSV,
        index=False
    )

    np.savez_compressed(
        RF_NPZ,
        time_us=RF_T_US.astype(np.float32),
        PA1_scan_percent=pa1["scan_grid"].astype(np.float32),
        PA1_bscan=pa1["bscan"].astype(np.float32),
        PA2_scan_percent=pa2["scan_grid"].astype(np.float32),
        PA2_bscan=pa2["bscan"].astype(np.float32),
    )

    device = {
        "build_id": BUILD_ID,
        "hardware_ready": False,
        "probe": {
            "array": "8x8",
            "elements": 64,
            "frequency_MHz": F_MHZ,
            "pitch_x_mm": 0.60,
            "pitch_y_mm": 0.60,
            "element_x_mm": 0.58,
            "element_y_mm": 0.58,
        },
        "wave": {
            "mode": "SHEAR",
            "steel_velocity_mm_us": C_T_MM_US,
            "nominal_refracted_steel_shear_deg":
                WEDGE_NOMINAL_STEEL_SHEAR_DEG,
        },
        "wedge": {
            "material": WEDGE_MATERIAL,
            "status": WEDGE_MATERIAL_STATUS,
            "longitudinal_velocity_mm_us": C_WEDGE_L_MM_US,
            "published_velocity_basis": "93000 in/s",
            "nominal_rexolite_incident_deg_for_45deg_steel_shear":
                WEDGE_NOMINAL_INCIDENT_DEG,
            "sector_rexolite_incident_deg": {
                "for_steel_shear_40deg":
                    float(rexolite_incident_angle_deg(THETA_MIN)),
                "for_steel_shear_70deg":
                    float(rexolite_incident_angle_deg(THETA_MAX)),
            },
            "snell_pairing_enabled_in_twin": True,
        },
        "scan": {
            "theta_min_deg": THETA_MIN,
            "theta_max_deg": THETA_MAX,
            "theta_step_deg": THETA_STEP,
            "skew_min_deg": SKEW_MIN,
            "skew_max_deg": SKEW_MAX,
            "skew_step_deg": SKEW_STEP,
        },
        "inspection_mapping": {
            "PA1_C1": "PA1 on EXTRADOS -> inspect C1 INTRADOS only",
            "PA2_C2": "PA2 on INTRADOS -> inspect C2 EXTRADOS only",
        },
        "calibration": {
            "reference": "3 mm target EDM -> 50% FSH per exam",
            "evaluation_threshold_FSH_percent": EVALUATION_THRESHOLD_FSH,
        },
        "delay_laws": str(DELAY_NPZ),
        "missing_before_hardware_export": [
            "exact physical wedge angle/thickness/profile",
            "exact array reference in wedge",
            "physical entry/interface geometry",
            "vendor/card timing convention",
        ],
    }

    DEVICE_JSON.write_text(
        json.dumps(
            device,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    audit = {
        "build_id": BUILD_ID,
        "execution_order": [
            "PA1_C1",
            "PA2_C2"
        ],
        "R04D_input_status": r04d_json.get("status"),
        "coverage_input_status": coverage_json.get("status"),
        "PA1_C1": {
            "inspection_health": pa1["health_summary"],
            "strongest_target": pa1["strongest"],
            "sizing": {
                "max_xyz_mm": [
                    float(x)
                    for x in pa1["sizing"]["max_xyz_mm"]
                ],
                "minus6": pa1["sizing"]["minus6"],
                "minus12": pa1["sizing"]["minus12"],
            }
        },
        "PA2_C2": {
            "inspection_health": pa2["health_summary"],
            "strongest_target": pa2["strongest"],
            "sizing": {
                "max_xyz_mm": [
                    float(x)
                    for x in pa2["sizing"]["max_xyz_mm"]
                ],
                "minus6": pa2["sizing"]["minus6"],
                "minus12": pa2["sizing"]["minus12"],
            }
        },
        "physics": {
            "EDM": (
                "coherent Kirchhoff-like planar face "
                "+ GTD-like tips + distributed GTD edge "
                "+ weak Born-like diffuse term"
            ),
            "geometry_echoes": (
                "R04D closed physical specular candidates; "
                "no artificial G2"
            ),
            "FMC_TFM": (
                "64x64 steel-side equivalent coherent FMC "
                "+ 3D delay-and-sum TFM"
            ),
        },
        "final_C_NC": (
            "PENDING until G1/G2 geometry-reference status "
            "is qualified"
        ),
        "scientific_boundary": (
            "Physics-based Digital Twin demonstrator. "
            "Not yet hardware-qualified; wedge/vendor conversion "
            "and experimental G1/G2 validation remain gates."
        )
    }

    AUDIT_JSON.write_text(
        json.dumps(
            audit,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    write_exam_report(pa1, REPORT_PA1_HTML)
    write_exam_report(pa2, REPORT_PA2_HTML)

    write_b002_exports(shots, pa1, pa2)
    write_demo_home(pa1, pa2, DEMO_HOME_HTML)
    write_user_guide(USER_GUIDE_HTML)
    write_communication_home(pa1, pa2, COMMUNICATION_HOME_HTML)

    if REPORT_HTML.exists():
        try:
            REPORT_HTML.unlink()
        except Exception:
            pass
    log("REPORT = DISABLED UNTIL PA1/C1 + PA2/C2 SCAN VALIDATION")

    LOG_OUT.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    log("=" * 80)
    log("CIVA-LIKE DEMONSTRATOR RUN COMPLETE")
    log("=" * 80)
    log("PA1 EXTRADOS -> C1 INTRADOS = DONE")
    log("PA2 INTRADOS -> C2 EXTRADOS = DONE")
    log("TARGET EDM ONLY = DONE")
    log("A / S / B / C SCANS = DONE")
    log("G1/G2 = PHYSICAL R04D + RF TRACKING / NO ARTIFICIAL G2")
    log("FMC / 3D TFM = DONE")
    log("MAX XYZ / -6 dB / -12 dB = DONE")
    log("FINAL C/NC = PENDING G1/G2 QUALIFICATION")
    log(f"PA1 ACTIVE SCAN = {ACTIVE_PA1_HTML}")
    log(f"PA1 SCAN RESULTS = {SCAN_PA1_HTML}")
    log(f"PA1 TFM = {TFM_PA1_HTML}")
    log(f"PA1 REPORT = {REPORT_PA1_HTML}")
    log(f"PA2 ACTIVE SCAN = {ACTIVE_PA2_HTML}")
    log(f"PA2 SCAN RESULTS = {SCAN_PA2_HTML}")
    log(f"PA2 TFM = {TFM_PA2_HTML}")
    log(f"PA2 REPORT = {REPORT_PA2_HTML}")
    log("GLOBAL REPORT = DISABLED; TWO SIDE-SPECIFIC REPORTS GENERATED")
    log(f"DETECTIONS = {DETECTIONS_CSV}")
    log(f"ML = {ML_CSV}")
    log(f"DEMO HOME = {DEMO_HOME_HTML}")
    log(f"COMMUNICATION HOME = {COMMUNICATION_HOME_HTML}")
    log(f"USER GUIDE = {USER_GUIDE_HTML}")
    log(f"PA1 DEVICE-NEUTRAL LAWS = {DEVICE_LAWS_PA1_CSV}")
    log(f"PA2 DEVICE-NEUTRAL LAWS = {DEVICE_LAWS_PA2_CSV}")
    log(f"ML VARIATION SCHEMA = {ML_VARIATION_SCHEMA_JSON}")
    log(f"EXCHANGE MANIFEST = {EXCHANGE_MANIFEST_JSON}")
    log(f"PA1 EDM ANALYSIS = {EDM_ANALYSIS_PA1_INDEX}")
    log(f"PA2 EDM ANALYSIS = {EDM_ANALYSIS_PA2_INDEX}")
    log(f"PA1 METROLOGY CSV = {EDM_METROLOGY_PA1_CSV}")
    log(f"PA2 METROLOGY CSV = {EDM_METROLOGY_PA2_CSV}")

    LOG_OUT.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    try:
        os.startfile(COMMUNICATION_HOME_HTML)
    except Exception:
        pass


if __name__ == "__main__":
    try:
        main()
    except Exception:
        txt = traceback.format_exc()
        print(txt)

        try:
            LOG_OUT.write_text(
                txt,
                encoding="utf-8"
            )
        except Exception:
            pass

        print()
        print("STATUS = STOP")
        print("Voir:", LOG_OUT)
        sys.exit(1)
