# -*- coding: utf-8 -*-
from pathlib import Path
import json
import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public_demo"
MANIFEST = PUBLIC / "manifest.json"

st.set_page_config(
    page_title="Byte NDT — LSB941 Digital Twin",
    page_icon="🧭",
    layout="wide",
)

def load_manifest():
    if not MANIFEST.exists():
        return None
    return json.loads(MANIFEST.read_text(encoding="utf-8"))

def show_html(relative_path, height=930):
    path = PUBLIC / relative_path
    if not path.exists():
        st.error(f"Missing public page: {relative_path}")
        return
    html = path.read_text(encoding="utf-8", errors="replace")
    components.html(html, height=height, scrolling=True)

def download_exports(manifest, lang):
    exports = manifest.get("exports", [])
    if not exports:
        st.info(
            "Aucun export public disponible."
            if lang == "FR"
            else "No public engineering exports available."
        )
        return
    st.subheader("Exports d’ingénierie" if lang == "FR" else "Engineering exports")
    for name in exports:
        p = PUBLIC / name
        if p.exists():
            st.download_button(
                label=("Télécharger " if lang == "FR" else "Download ") + name,
                data=p.read_bytes(),
                file_name=name,
                mime="application/octet-stream",
                key="dl_" + name,
            )

manifest = load_manifest()

lang = st.sidebar.radio("Langue / Language", ["FR", "EN"], horizontal=True)

if lang == "FR":
    title = "Byte NDT — LSB941 — Digital Twin ultrasonore"
    subtitle = (
        "De la conception de l’inspection à une TFM traçable, "
        "avec géométries G1/G2, métrologie et exports."
    )
    status = (
        "Démonstrateur d’ingénierie Digital Twin en validation progressive "
        "par rapport au matériel physique et aux données d’acquisition."
    )
else:
    title = "Byte NDT — LSB941 — Ultrasonic Digital Twin"
    subtitle = (
        "From inspection design to traceable TFM, "
        "with G1/G2 geometry references, metrology and exports."
    )
    status = (
        "Engineering Digital Twin demonstrator under progressive validation "
        "against physical hardware and acquisition data."
    )

st.title(title)
st.caption(subtitle)
st.info(status)

if manifest is None:
    st.warning(
        "Le bundle public n’est pas encore présent. Exécuter "
        "`python tools\\prepare_public_bundle.py` sur le PC d’ingénierie après B006."
        if lang == "FR"
        else
        "The public bundle is not present yet. Run "
        "`python tools\\prepare_public_bundle.py` on the engineering PC after B006."
    )
    st.stop()

nav = (
    ["Présentation", "PA1 → C1", "PA2 → C2", "Analyse EDM", "Mode d’emploi", "Exports"]
    if lang == "FR"
    else
    ["Overview", "PA1 → C1", "PA2 → C2", "EDM analysis", "User guide", "Exports"]
)
choice = st.sidebar.radio("Navigation", nav)

pages = manifest["pages"]

if choice in {"Présentation", "Overview"}:
    st.markdown(
        "**L’image TFM n’est plus un résultat isolé : elle devient une conséquence "
        "traçable de l’inspection conçue par le Digital Twin.**"
        if lang == "FR"
        else
        "**The TFM image is no longer an isolated result: it becomes a traceable "
        "consequence of the inspection designed by the Digital Twin.**"
    )
    show_html(pages["communication"], height=1050)

elif choice == "PA1 → C1":
    labels = (
        ["Scan actif", "Résultats RF / S-A-B-C", "TFM 3D", "Index EDM", "Rapport"]
        if lang == "FR"
        else
        ["Active scan", "RF / S-A-B-C results", "3D TFM", "EDM index", "Report"]
    )
    keymap = ["active_scan", "scan_results", "tfm_3d", "edm_index", "report"]
    selected = st.selectbox("Vue / View", labels)
    show_html(pages["PA1_C1"][keymap[labels.index(selected)]], height=1050)

elif choice == "PA2 → C2":
    labels = (
        ["Scan actif", "Résultats RF / S-A-B-C", "TFM 3D", "Index EDM", "Rapport"]
        if lang == "FR"
        else
        ["Active scan", "RF / S-A-B-C results", "3D TFM", "EDM index", "Report"]
    )
    keymap = ["active_scan", "scan_results", "tfm_3d", "edm_index", "report"]
    selected = st.selectbox("Vue / View", labels)
    show_html(pages["PA2_C2"][keymap[labels.index(selected)]], height=1050)

elif choice in {"Analyse EDM", "EDM analysis"}:
    exam = st.radio("Examen / Exam", ["PA1 → C1", "PA2 → C2"], horizontal=True)
    exam_key = "PA1_C1" if exam.startswith("PA1") else "PA2_C2"
    edm_pages = pages[exam_key].get("edm_pages", [])
    if not edm_pages:
        st.warning(
            "Aucun canevas EDM public trouvé."
            if lang == "FR"
            else "No public EDM canvas found."
        )
    else:
        labels = [Path(p).stem.replace("BYTE_NDT_", "") for p in edm_pages]
        selected = st.selectbox("EDM", labels)
        show_html(edm_pages[labels.index(selected)], height=1250)

elif choice in {"Mode d’emploi", "User guide"}:
    show_html(pages["guide"], height=1100)

else:
    download_exports(manifest, lang)

st.divider()
st.caption(
    "Byte NDT — B006. G1/G2 physical identity, hardware timing and instrument-ready "
    "law implementation remain subject to experimental/vendor validation."
)
