# Pilot Docking: Natural Compounds vs. Human 15-PGDH (9PFL)

## Environment
- Python 3.11 venv at `venv/` with: RDKit 2026.3.4, Meeko 0.7.1, NumPy 2.4.6, requests,
  SciPy, Biopython, gemmi (mmCIF handling), openbabel-wheel 3.1.1.23 (Open Babel 3.1.0
  bindings for Windows), lxml, plip 3.0.0.
- `vina` (the PyPI package with Python bindings) only ships manylinux/macOS wheels and
  has no Windows wheel; building from source needs Boost, which isn't set up here and
  there's no conda on this machine. Fallback: downloaded the official prebuilt
  **AutoDock Vina 1.2.7** Windows CLI binaries (`vina.exe`, `vina_split.exe`) from the
  GitHub releases page and drove docking through the CLI instead of the Python API.
  Confirmed working (`vina.exe --version` -> `AutoDock Vina v1.2.7`).
- `plip` failed to build with plain `pip install plip` (it insists on installing its
  own `openbabel` sdist, which fails without SWIG/a compiler). Installed with
  `pip install plip --no-build-isolation --no-deps` instead, reusing the existing
  `openbabel-wheel` install, then `pip install lxml` for its report writer.
  The installed openbabel-wheel build has no InChI plugin, which made PLIP crash
  computing an (unused) InChIKey; patched one `try/except` around that single line
  in `plip/structure/preparation.py` (cosmetic identifier only, does not affect any
  interaction geometry/detection).
- ADFRsuite was not needed since Meeko's receptor prep worked directly.

## Receptor: 9PFL
- `https://files.rcsb.org/download/9PFL.pdb` returns 404 (RCSB does not generate a
  legacy PDB file for this entry). Downloaded `9PFL.cif` instead and converted with
  `gemmi`.
- 9PFL is a homodimer (chains A/B), each protomer with its own NAD and its own bound
  inhibitor (ligand code `A1CH2`, formula C21H21F2N5O3, MW 429.4 — confirmed against
  the RCSB chemical component dictionary). Minimum distance from chain B to the chain-A
  inhibitor is 8.5 A, so chain B does not contribute to the pocket — chain A alone
  (protein + its NAD) was used as the receptor.
- Components separated: `receptor/protein_A.pdb` (standard residues only),
  `receptor/nad_A.pdb` (cofactor), `receptor/crystal_ligand_A.pdb` (inhibitor).
  Waters, iodide (phasing ions), glycerol and ethylene glycol (cryoprotectants) were
  all dropped.
- Receptor prep: `mk_prepare_receptor.exe --read_pdb --default_altloc A` on the
  protein (Meeko has no built-in NAD template, so NAD alternate locations weren't an
  issue there but the protein had 5 altloc residues, resolved by defaulting to altloc A).
  This added hydrogens, assigned Gasteiger charges, and wrote
  `receptor/protein_A_prep.pdbqt` as a rigid receptor.
  NAD was rebuilt with correct bond orders/protonation via RDKit
  (`AssignBondOrdersFromTemplate` against the PubChem/PDB SMILES, then `AddHs`), converted
  to PDBQT with Meeko, and merged as rigid HETATM records into
  `receptor/receptor.pdbqt` (protein + NAD, no waters/ions/cryoprotectants).

## Search box
Centroid of the co-crystallized inhibitor (chain A, heavy atoms):
`(12.511, -13.414, -3.014)`, cube 24 x 24 x 24 A — see `config/box.txt`.

## Validation: redocking the crystal inhibitor
Top pose vs. crystal pose, heavy-atom RMSD: **0.379 A** (well under the 2 A bar).
Top redock affinity: -13.61 kcal/mol. The redocked pose reproduces the real binding
mode: H-bonds to Ser138 and Tyr151, pi-stacking with Phe185 and Tyr217, a halogen bond
from one of its fluorines to Ile190 backbone — i.e. it independently recovers 4 of the
5 flagged catalytic/pocket residues. Setup considered trustworthy.

## Ligands (PubChem)
| Compound | PubChem CID | Formula found | MW found | Expected | Match |
|---|---|---|---|---|---|
| Dihydrotanshinone I | 11425923 | C18H14O3 | 278.3 | C18H14O3 / 278.3 | Yes |
| Panaxynol (falcarinol) | 5281149 | C17H24O | 244.37 | C17H24O / 244.4 | Yes |

Both prepared: 3D coordinates from PubChem, hydrogens added/relaxed with RDKit (MMFF),
converted to PDBQT with Meeko.

## Docking (Vina, exhaustiveness 32, 9 poses, same 24 A box)

| Ligand | Best affinity (kcal/mol) | Contacts within 4 A (top pose) | Ser138 | Tyr151 | Lys155 | Phe185 | Tyr217 |
|---|---|---|---|---|---|---|---|
| Dihydrotanshinone I | -8.938 | Gln148, Ala140, Ile194, **Ser138**, **Phe185**, Ile190, Leu139, Met213, **Tyr151**, Ile210, Val145, Ser193, Asn95, Pro183 | Y (2.89 A) | Y (3.45 A) | N | Y (3.01 A) | N |
| Panaxynol (falcarinol) | -7.19 | **Tyr151**, Val145, Gln148, **Phe185**, Leu139, **Ser138**, Ile210, Gly184, Met143, Ile190, Leu191, Ile194, **Tyr217**, Met213, Pro183 | Y (3.52 A) | Y (2.90 A) | N | Y (3.37 A) | Y (3.73 A) |
| *Reference: crystal inhibitor redock* | *-13.61* | *Tyr151, Ser138, Ile194, Ile190, Gln148, Leu139, Tyr217, Phe185, Leu191, Val145, Thr246, Gly184, Asn95, Met213, Pro183* | *Y* | *Y* | *N* | *Y* | *Y* |

Contact lists cross-checked two ways: PLIP (hydrogen bonds / hydrophobic / pi-stacking,
after patching around the missing InChI plugin) and an independent atom-pairwise 4 A
distance scan (`scripts/contacts_4A.py`). Both agree on every flagged residue above.
Lys155 is not contacted by any of the three ligands (including the native inhibitor) —
in this structure Lys155 sits against the NAD nicotinamide/ribose (confirmed by PLIP:
Lys155-NAD H-bond, 1.90 A) rather than into the space the small-molecule inhibitor
occupies, so its absence from the inhibitor contact list is expected, not a red flag.

**Redock RMSD (validation): 0.379 A**

## Verdict
- **Dihydrotanshinone I**: Docks favorably into the inhibitor pocket — good affinity
  (-8.94 kcal/mol) and it reproduces 3 of 5 key contacts (Ser138, Tyr151, Phe185),
  overlapping the same hydrophobic/H-bonding sub-pocket the real inhibitor uses.
- **Panaxynol (falcarinol)**: Docks into the pocket with a shallower affinity (-7.19
  kcal/mol, weaker than dihydrotanshinone I) but broader key-residue coverage (Ser138,
  Tyr151, Phe185, Tyr217 — 4 of 5), consistent with its long lipophilic chain running
  down the same hydrophobic channel the native inhibitor's tail occupies.

## Files
All inputs, intermediates, logs, and top poses are kept in this folder:
`receptor/`, `ligands/`, `poses/` (docked PDBQTs + top-pose PDBs + PLIP complex PDBs),
`plip_results/` (PLIP txt/xml reports), `logs/` (Vina run logs), `config/box.txt`,
`scripts/` (every processing step, rerunnable), `bin/` (Vina Windows executables).
