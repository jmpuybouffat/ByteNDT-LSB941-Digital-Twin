# Streamlit publication — operating procedure

## Principle

Do **not** execute the full engineering B006 engine in the public cloud.

The public Streamlit app serves a lightweight, precomputed and sanitized result bundle. This makes the demonstrator fast, stable and independent of the private LSB941 geometry repository.

## 1 — Generate B006 locally

```powershell
python "$env:USERPROFILE\Downloads\LSB941_US_DEMO_PART1_ACTIVE_SCAN_B006.py"
```

Wait until the full local demonstrator has completed.

## 2 — Put this repository folder on the Windows PC

Example:

```text
D:\ARCHIVES_PROJETS\PROJET_BYTENDT_AI\ByteNDT_LSB941_Demo_B006
```

## 3 — Prepare the public result bundle

From the repository root:

```powershell
python tools\prepare_public_bundle.py
```

Check that `public_demo\manifest.json` exists and that the per-EDM HTML pages were copied.

## 4 — Test Streamlit locally

```powershell
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Review PA1/C1, PA2/C2 and every EDM canvas before publication.

## 5 — Commit to GitHub

Commit:
- source/docs,
- Streamlit app,
- sanitized `public_demo/*.html`,
- small CSV/JSON exports.

Do **not** commit:
- private geometry repository,
- raw industrial files,
- large NPZ RF/FMC/TFM exports,
- credentials or tokens.

## 6 — Streamlit Community Cloud

Create an app from the GitHub repository and use:

```text
streamlit_app.py
```

as the entry point.

## 7 — Final public validation

Open the deployed application in a private/incognito browser and verify:
- no authentication redirect;
- no local Windows paths;
- all C1/C2 navigation;
- all EDM canvases;
- bilingual text;
- reasonable loading time;
- no confidential input data.
