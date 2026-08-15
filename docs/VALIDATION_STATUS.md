# Validation status — B006

## Frozen demonstrator scope

- PA1 on extrados → C1 intrados only → EDM1–EDM5.
- PA2 on intrados → C2 extrados only → EDM6–EDM11.
- Matrix PA: 8×8, 64 elements, 5 MHz, pitch 0.60 mm.
- Steel shear wave: 3.23 mm/µs.
- Sectorial: 40°–70°, step 2°.
- Skew: −10°–+10°, step 2°.
- Rexolite 1422 longitudinal velocity is a working wedge-material hypothesis.
- TFM grid step: 0.50 mm.
- Steel shear wavelength at 5 MHz: 0.646 mm; λ/2: 0.323 mm.

## What is demonstrated

- scan/replay
- coherent RF response
- G1/G2 geometry-reference tracking
- RF / A / S / B / C views
- synthetic 64×64 FMC
- 3D TFM
- per-EDM analysis canvas
- −6 dB / −12 dB sizing
- nominal EDM vs reconstructed TFM overlay
- volumetric −6 dB / −12 dB response envelopes
- local G1/G2 context attached to each EDM sizing result
- engineering/ML/device-neutral exports

## Scientific boundaries

**PASS in software is not physical qualification PASS.**

The following remain to be validated against real hardware/acquisition:

1. physical identity and stability of G1/G2;
2. exact real probe bandwidth/electro-acoustic response;
3. exact Rexolite wedge geometry, velocity at operating conditions and entry reference;
4. vendor timing and delay-law convention;
5. RF/FMC acquisition sequence and multiplexing;
6. measured PSF / zero-to-zero behavior;
7. sizing bias and uncertainty versus known EDM dimensions;
8. device-ready implementation and procedure qualification.

## TFM metrology

The reconstructed TFM is an amplitude distribution. −6 dB and −12 dB sizes are thresholded response dimensions.

The −6/−12 dB **volumes are response volumes, not physical flaw volumes**.

λ/2 is a useful physical resolution/diffraction scale reference, but is not a universal hard sizing uncertainty. Resolution depends on aperture, bandwidth, angle coverage, depth, SNR, PSF and reconstruction conditions.
