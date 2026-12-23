---
name: albertus-chem
description: >
  Verified organic and inorganic chemistry modeling for AI agents: symbolic SMILES/InChI,
  valence, octet, formal charge, atom/charge conservation, CIP R/S and E/Z stereochemistry
  checks, exact 2D curved electron-pair and fishhook arrow-pushing SVG/PDF diagrams, and
  3D CPK ball-and-stick / space-filling renders in Blender Cycles or Three.js.
---

# Albertus-Chem - Zero-Error Chemistry Modeling & Arrow Pushing

Drawing libraries render whatever coordinates you pass; they do NOT check chemistry. Always verify every species and mechanistic step symbolically before drawing.

## 1. Mandatory Pre-Render Verification Gate

Run `scripts/verify_chem_step.py` (and RDKit when installed) on every species and elementary step:
- **Valence & octet check:** Zero pentavalent carbons (`C <= 4` bonds), exact formal charges (`FC = V - N - B/2`), explicit lone pairs and unpaired radical electrons.
- **Conservation check:** Exact atom-count balance and net charge balance across every elementary arrow-pushing step (including counterions and leaving groups).
- **Stereochemistry & selectivity check:**
  - Compute CIP `(R)/(S)` and `(E)/(Z)` labels directly from 3D/SMILES connectivity (`rdkit.Chem.AssignStereochemistry`).
  - Verify `SN2` Walden inversion, `E2` anti-periplanar beta-H geometry, `SN1`/`E1` carbocation rearrangement (1,2-hydride/methyl shift) and racemization, syn vs anti alkene addition, and Markovnikov vs anti-Markovnikov regioselectivity.

## 2. Exact 2D Arrow-Pushing Rules (SVG / ReportLab PDF)

- **Curved full-headed arrow:** Strictly 2-electron movement from an electron source (lone pair or covalent/pi bond) to an electron sink (electrophilic atom or new bond). Never originate an arrow from a `+` charge or electron-poor nucleus.
- **Curved half-headed fishhook arrow:** Strictly 1-electron radical cleavage/coupling.
- **Wedges & dashes:** Solid wedge toward viewer, hashed wedge away; never draw two wedges/dashes on the same tetrahedral vertex in an impossible projection.
- **Pixel verification:** Render PDF pages at `144 DPI` (`pymupdf`) and visually inspect every frame for clipped labels, colliding arrows, or broken alignment before shipping.

## 3. Exact 3D Ball-and-Stick & Space-Filling Models (Blender / Three.js)

- Generate 3D coordinates with `RDKit AllChem.EmbedMolecule(mol, AllChem.ETKDGv3())` followed by `AllChem.MMFFOptimizeMolecule(mol)` (so chairs, boats, dihedral angles, and chiral centers are physically real, never flat hand-coded polygons).
- Use standard **CPK colors** (C charcoal `#333333`, H white `#F2F2F2`, O red `#D92626`, N blue `#2B59C3`, S yellow `#E6C229`, P orange `#F17105`, F/Cl green `#2E933C`, Br dark red `#8C1C13`, I purple `#6A2C70`), realistic covalent bond radii, and offset parallel cylinders for double/triple bonds.
- Render multi-angle Cycles or Three.js views, visually inspect the output PNG, and refine lighting/framing/labels until publication grade.
- For a decorative picture, use `hildegard-art` from `hildegard`.
