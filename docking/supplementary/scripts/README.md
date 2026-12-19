# Scripts included in this package

These are copies of the exact scripts used to produce the receptors, ligands,
docking runs, interaction analyses, figures, and manuscript in the parent
`pgdh_docking/` project. They are grouped below by pipeline stage, in the order
that stage runs. Several scripts have a `_generic` counterpart: the
non-generic version was written first for 9PFL, then generalised into the
`_generic` version so the same step could be re-run for 9PFM and 8CVN without
duplicating code.

## 1. Receptor preparation
- `extract_components.py` / `extract_components_generic.py` — split a
  downloaded mmCIF structure into protein-only, cofactor, and co-crystallized
  ligand PDB files (generic version takes the PDB ID, chain, cofactor and
  ligand residue names as arguments so it works for any of the three
  structures).
- `prep_nad.py` / `prep_cofactor_generic.py` — rebuild the cofactor's bond
  orders and protonation state from its RCSB SMILES using RDKit, and add
  hydrogens.
- `nad_to_pdbqt.py` / `cofactor_to_pdbqt_generic.py` — convert the prepared
  cofactor to PDBQT with Meeko.
- `merge_receptor.py` / `merge_receptor_generic.py` — merge the Meeko-prepared
  protein PDBQT and the cofactor PDBQT into one rigid receptor PDBQT file.

## 2. Ligand preparation
- `fetch_pubchem.py` — retrieve a compound from PubChem by name and confirm
  its formula and molecular weight.
- `prep_ligand_3d.py` — add hydrogens and relax the 3D geometry with the MMFF
  force field in RDKit.
- `prep_crystal_ligand.py` / `prep_crystal_ligand_generic.py` — rebuild a
  co-crystallized inhibitor's bond orders from its RCSB SMILES and compute its
  centroid, used to define the docking box.
- `ligand_to_pdbqt.py` — convert a prepared ligand (candidate compound or
  co-crystallized inhibitor) to PDBQT with Meeko.

## 3. Docking
Docking itself was run directly from the command line with `bin/vina.exe`
(not a Python script); the exact commands and parameters are in
`../supplementary_methods.md`.

## 4. Post-docking analysis
- `extract_top_pose.py` — pull the single top-ranked (mode 1) pose out of a
  multi-model Vina output PDBQT.
- `rmsd.py` — compute heavy-atom RMSD between two poses that share the same
  atom order (used for the redocking validation and the seed-robustness
  check).
- `contacts_4A.py` — independent atom-pairwise scan: list every receptor
  residue with an atom within 4 Angstrom of a ligand pose.
- `build_plip_complex.py` / `build_plip_complex_generic.py` — merge a
  receptor, its cofactor, and one ligand pose into a single PDB file suitable
  for PLIP.
- `align_residue_numbering.py` — pairwise global sequence alignment
  (Biopython) confirming that the five flagged residues share identical
  canonical numbering across 9PFL, 9PFM, and 8CVN.
- `cross_conformation_rmsd.py` / `centroid_check.py` — superpose the three
  receptor backbones (Kabsch fit) and compute pairwise heavy-atom RMSD and
  centroid distance between the transformed dihydrotanshinone I poses.
- `seed_robustness_analysis.py` — summarise the 15-seeds-per-structure
  robustness check: affinity statistics, dominant-cluster detection, and the
  flagged-residue contact check on the consensus pose.
- `fill_table_s3_rmsd.py` — companion script that imports the unchanged
  `read_pdbqt_model_atoms()` and `rmsd()` functions from
  `seed_robustness_analysis.py` and prints the per-seed RMSD-to-consensus
  value for all 15 seeds in each structure (the parent script already
  computes this internally but only prints the aggregate maximum). Used to
  fill in Table S3 in `supplementary_tables.md`.

## 5. Figures
- `make_figures.py`, `make_figures_v2.py`, `figlib_v2.py`,
  `finalize_figures.py`, `make_plip_figures_v2.py` — generate the PyMOL-based
  figures (pocket views, docked poses, cross-conformation overlay, and
  labelled PLIP interaction diagrams). `_v2` versions are the improved,
  final-quality renderings with margin-based labels described in the
  manuscript; the plain versions were the first-pass renderings.

## 6. Document assembly
- `dump_docx.py`, `dump_docx_tables.py` — read back the paragraphs and tables
  of a .docx file, used to check drafts.
- `build_final_docx.py` — insert figures into the original methods/results
  draft.
- `build_manuscript.py` — build the complete manuscript .docx from scratch
  (title page, methods, results, tables, figures, references).
- `build_manual_docking_docs.py` — build the parameters reference and the
  manual-docking guide .docx files.
- `make_manual_bat_files.py` — generate the nine Windows .bat scripts used in
  the manual-docking package.

## Note on execution
These scripts assume the working directory is the parent `pgdh_docking/`
project folder (they reference other files with relative paths such as
`receptor/...`, `ligands/...`, `poses/...`) and the project's Python virtual
environment. They are included here for transparency and reproducibility, not
as a self-running pipeline in this location.
