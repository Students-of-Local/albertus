---
name: albertus-bio
description: >
  Verified biology, biochemistry, macromolecular, and human anatomy modeling: PDB/mmCIF
  structural grounding, enzyme kinetics and metabolic pathway conservation, cellular
  organelle and anatomical 3D modeling, and multi-angle visual verification.
---

# Albertus-Bio - Verified Biology, Biochemistry & Anatomy Modeling

## 1. Structural & Data Grounding First

Never invent protein folds, receptor binding pockets, gene pathways, or anatomical proportions from memory when primary data is available:
- **Macromolecules (proteins, enzymes, nucleic acids):** Ground coordinates and domains to `RCSB PDB` / `mmCIF` / `UniProt` identifiers; verify secondary structure (alpha helices, beta sheets, catalytic residues, cofactors, ligand contacts).
- **Anatomy & Organelles:** Ground spatial relations and scale to open reference atlases (`BodyParts3D`, `Z-Anatomy`, `BioIcons`, `Human-Atlas`, `OpenStax` / `LibreTexts`).
- **Biochemistry & Metabolism:** Verify stoichiometry, ATP/NADH/FADH2/proton balance, compartment localization (cytosol vs mitochondrial matrix vs intermembrane space), and thermodynamic directionality (`Delta G`) on every pathway diagram.

## 2. Diagram & 3D Model Verification Loop

1. Separate structural facts from schematic simplifications explicitly in captions.
2. Render multi-angle views (anterior, lateral, cross-section, or active-site zoom) in Blender Cycles / Three.js / SVG.
3. Visually inspect every rendered image for overlapping labels, inverted chirality (`L`-amino acids, `D`-sugars, right-handed B-DNA), clipped meshes, or unphysical geometry, and iterate until clean.
4. Cite exact primary sources (`DOI`, `PDB ID`, `PubMed` / textbook section); never fabricate a citation or claim.
5. Left and right belong to the subject, not the viewer. In an anterior view the subject's left is on your right.
6. Name the view or plane on the plate before adding labels.
7. Give a scale bar or write "not to scale".
