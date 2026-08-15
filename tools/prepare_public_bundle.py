# -*- coding: utf-8 -*-
"""
Prepare a public, sanitized, lightweight bundle from the local B006 output.

Run on the Byte NDT Windows engineering PC AFTER B006 has completed:
    python tools\\prepare_public_bundle.py

The full RF/FMC/TFM NPZ data are intentionally excluded from the public bundle.
"""
from pathlib import Path
import json
import shutil
import re

PROJECT = Path(r"D:\ARCHIVES_PROJETS\PROJET_BYTENDT_AI")
SOURCE = (
    PROJECT
    / "01_SCRIPTS"
    / "09_RESULTS_REPORTS"
    / "LSB941_TWIN_V1"
    / "US_DEMONSTRATOR"
)
REPO = Path(__file__).resolve().parents[1]
DEST = REPO / "public_demo"

ROOT_TOKEN = r"D:\ARCHIVES_PROJETS\PROJET_BYTENDT_AI"
ROOT_TOKEN_ALT = ROOT_TOKEN.replace("\\", "/")

TOP_HTML = [
    "BYTE_NDT_LSB941_COMMUNICATION_DEMO.html",
    "BYTE_NDT_LSB941_US_DEMO_SELECT_C1_C2.html",
    "BYTE_NDT_LSB941_USER_GUIDE_FR_EN.html",
    "BYTE_NDT_LSB941_ACTIVE_SCAN_PA1_C1.html",
    "BYTE_NDT_LSB941_ACTIVE_SCAN_PA2_C2.html",
    "BYTE_NDT_LSB941_CIVA_SCAN_PA1_C1.html",
    "BYTE_NDT_LSB941_CIVA_SCAN_PA2_C2.html",
    "BYTE_NDT_LSB941_TFM_3D_PA1_C1.html",
    "BYTE_NDT_LSB941_TFM_3D_PA2_C2.html",
    "BYTE_NDT_LSB941_EDM_ANALYSIS_PA1_C1.html",
    "BYTE_NDT_LSB941_EDM_ANALYSIS_PA2_C2.html",
    "BYTE_NDT_LSB941_REPORT_PA1_C1.html",
    "BYTE_NDT_LSB941_REPORT_PA2_C2.html",
    "BYTE_NDT_LSB941_DEMONSTRATOR_REPORT.html",
]

SMALL_EXPORTS = [
    "BYTE_NDT_LSB941_DETECTIONS_PA1_C1.csv",
    "BYTE_NDT_LSB941_DETECTIONS_PA2_C2.csv",
    "BYTE_NDT_LSB941_HEALTH_PA1_C1.csv",
    "BYTE_NDT_LSB941_HEALTH_PA2_C2.csv",
    "BYTE_NDT_LSB941_ML_FEATURES_PA1_C1.csv",
    "BYTE_NDT_LSB941_ML_FEATURES_PA2_C2.csv",
    "BYTE_NDT_LSB941_EDM_METROLOGY_PA1_C1.csv",
    "BYTE_NDT_LSB941_EDM_METROLOGY_PA2_C2.csv",
    "BYTE_NDT_LSB941_DEVICE_NEUTRAL_LAWS_PA1_C1.csv",
    "BYTE_NDT_LSB941_DEVICE_NEUTRAL_LAWS_PA2_C2.csv",
    "BYTE_NDT_LSB941_DEVICE_SETTINGS.json",
    "BYTE_NDT_LSB941_ML_VARIATION_SCHEMA.json",
    "BYTE_NDT_LSB941_EXCHANGE_MANIFEST.json",
    "BYTE_NDT_LSB941_DEMONSTRATOR_AUDIT.json",
]

EDM_DIRS = ["EDM_ANALYSIS_PA1_C1", "EDM_ANALYSIS_PA2_C2"]

def sanitize_text(text: str) -> str:
    text = text.replace(ROOT_TOKEN, "[LOCAL_PROJECT_ROOT]")
    text = text.replace(ROOT_TOKEN_ALT, "[LOCAL_PROJECT_ROOT]")
    # Remove file:// local links if any survived.
    text = re.sub(r'file:///[A-Za-z]:/[^"\']+', '#local-path-removed', text)
    return text

def copy_sanitized(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() in {".html", ".htm", ".csv", ".json", ".txt"}:
        text = src.read_text(encoding="utf-8", errors="replace")
        dst.write_text(sanitize_text(text), encoding="utf-8")
    else:
        shutil.copy2(src, dst)

def main():
    if not SOURCE.exists():
        raise SystemExit(f"Source output folder not found:\n{SOURCE}")

    DEST.mkdir(parents=True, exist_ok=True)

    copied = []
    missing = []

    for name in TOP_HTML + SMALL_EXPORTS:
        src = SOURCE / name
        if src.exists():
            copy_sanitized(src, DEST / name)
            copied.append(name)
        else:
            missing.append(name)

    edm_pages = {"PA1_C1": [], "PA2_C2": []}
    for dname in EDM_DIRS:
        src_dir = SOURCE / dname
        dst_dir = DEST / dname
        if not src_dir.exists():
            missing.append(dname + "/")
            continue
        for src in sorted(src_dir.glob("*.html")):
            copy_sanitized(src, dst_dir / src.name)
            copied.append(f"{dname}/{src.name}")
            key = "PA1_C1" if "PA1" in dname else "PA2_C2"
            edm_pages[key].append(f"{dname}/{src.name}")

    # Build a Streamlit navigation manifest.
    manifest = {
        "build": "B006",
        "status": "ENGINEERING_DIGITAL_TWIN_DEMONSTRATOR_PROGRESSIVE_VALIDATION",
        "pages": {
            "communication": "BYTE_NDT_LSB941_COMMUNICATION_DEMO.html",
            "technical_home": "BYTE_NDT_LSB941_US_DEMO_SELECT_C1_C2.html",
            "guide": "BYTE_NDT_LSB941_USER_GUIDE_FR_EN.html",
            "PA1_C1": {
                "active_scan": "BYTE_NDT_LSB941_ACTIVE_SCAN_PA1_C1.html",
                "scan_results": "BYTE_NDT_LSB941_CIVA_SCAN_PA1_C1.html",
                "tfm_3d": "BYTE_NDT_LSB941_TFM_3D_PA1_C1.html",
                "edm_index": "BYTE_NDT_LSB941_EDM_ANALYSIS_PA1_C1.html",
                "report": "BYTE_NDT_LSB941_REPORT_PA1_C1.html",
                "edm_pages": edm_pages["PA1_C1"],
            },
            "PA2_C2": {
                "active_scan": "BYTE_NDT_LSB941_ACTIVE_SCAN_PA2_C2.html",
                "scan_results": "BYTE_NDT_LSB941_CIVA_SCAN_PA2_C2.html",
                "tfm_3d": "BYTE_NDT_LSB941_TFM_3D_PA2_C2.html",
                "edm_index": "BYTE_NDT_LSB941_EDM_ANALYSIS_PA2_C2.html",
                "report": "BYTE_NDT_LSB941_REPORT_PA2_C2.html",
                "edm_pages": edm_pages["PA2_C2"],
            },
        },
        "exports": [name for name in SMALL_EXPORTS if (DEST / name).exists()],
        "excluded_public_data": [
            "RF_SCAN.npz",
            "FMC_TFM_PA1_C1.npz",
            "FMC_TFM_PA2_C2.npz",
            "per-EDM TFM NPZ",
        ],
    }
    (DEST / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("BYTE NDT — PUBLIC BUNDLE")
    print("SOURCE =", SOURCE)
    print("DEST   =", DEST)
    print("COPIED =", len(copied))
    print("MISSING =", len(missing))
    if missing:
        print("\nMissing files (review only if expected):")
        for x in missing:
            print(" -", x)
    print("\nPASS — public_demo/ prepared.")
    print("Large NPZ numerical data were NOT copied.")

if __name__ == "__main__":
    main()
