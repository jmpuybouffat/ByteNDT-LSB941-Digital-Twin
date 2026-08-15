# Partner messages — LSB941 B006 — FR/EN

## Fabien Dedieu — launch / application

### FR
Nous avons maintenant un démonstrateur intermédiaire complet du concept Byte NDT. Il ne montre plus seulement une simulation : il déroule une inspection, produit RF/FMC/TFM, analyse chaque EDM, suit les géométries de référence G1/G2, documente la métrologie et prépare des données exportables.

L’étape suivante est précisément celle qui concerne le lancement : transformer ce moteur d’ingénierie en une expérience en ligne simple, rapide et compréhensible. La version Streamlit publique utilisera des résultats pré-calculés pour montrer la puissance du Twin sans exposer toute la complexité du moteur.

### EN
We now have a complete intermediate demonstrator of the Byte NDT concept. It no longer shows only a simulation: it runs an inspection, produces RF/FMC/TFM, analyzes each EDM, tracks G1/G2 geometry references, documents metrology and prepares exportable data.

The next step is the launch step: turning this engineering engine into a simple, fast and understandable online experience. The public Streamlit version will use precomputed results to demonstrate the power of the Twin without exposing the full engine complexity.

---

## Shaun / Lecoeur — acquisition validation

### EN
We have reached a new stage in the Byte NDT demonstrator. The Twin now performs the PA1/C1 and PA2/C2 scans, handles sectorial and skew laws, tracks G1/G2 geometry-reference echoes, generates RF/FMC/TFM data, and produces a complete indication-by-indication analysis canvas including sizing, metrology and volumetric TFM response.

The missing step is now very clear: confronting this digital chain with real acquisition data and reproducing the actual instrument sequence. We can now show precisely which acquisition data, multiplexing information, timing conventions and law/card formats are required and where they enter the Twin.

---

## Probe/wedge suppliers — Imasonic / Sonaxis / Doppler

### EN
The Digital Twin is now sufficiently structured for us to replace working hypotheses with physical probe and wedge data. We are looking for the exact matrix definition, element dimensions, pitch/gap, bandwidth, reference point, mechanical CAD, wedge material/velocity, physical geometry and entry-point convention.

The objective is not only to visualize a beam: it is to make the Twin parameters traceable to the hardware definition and prepare a later instrument implementation.

---

## Instrument partner — Mantis / Marlier

### EN
The Twin now exports device-neutral firing-law and inspection data. The next engineering question is the translation from this neutral representation to the actual instrument convention: timing origin, wedge delays, law/card format, FMC sequence, channel/multiplexing constraints and RF export.

This is the crucial bridge from Digital Twin engineering to an executable inspection procedure.

---

## Field expert — Tumelo

### EN
The demonstrator now follows a technician-oriented workflow: scan → geometry references G1/G2 → detection → EDM analysis canvas → TFM sizing → report/export.

We would particularly value feedback on whether the G1/G2 local shot-condition information helps interpret indication changes and what should be simplified or added for field use.
