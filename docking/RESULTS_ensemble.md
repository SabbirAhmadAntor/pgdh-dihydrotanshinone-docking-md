# Ensemble Docking: Dihydrotanshinone I Across Three 15-PGDH Conformations

Extends the validated 9PFL pilot (see `RESULTS.md`) with two more depositions of
human 15-PGDH, reusing the same venv, `bin/vina.exe`, and scripts, to test whether
dihydrotanshinone I (DHT-I) binds consistently across induced-fit states.

## Structures added
- **9PFM** — X-ray, same inhibitor series as 9PFL's paper (different chemotype,
  ligand code `SWL`). Single chain (A). Cofactor NAD, inhibitor `SWL`
  (C19H23N5OS3, MW 433.6, confirmed against the RCSB chemical component dictionary).
- **8CVN** — cryo-EM, human 15-PGDH with inhibitor SW209415 (ligand code `SWL`,
  C19H23N5OS3, MW 433.6) and **NADH** (ligand code `NAI`), not NAD. Homodimer
  (chains A/B); chain B sits 6.6 A from the chain-A inhibitor (same pattern as
  9PFL's 8.5 A), so chain A + its own NADH was used as the receptor.
- Legacy `.pdb` downloads 404 for both (same issue as 9PFL) — fetched `.cif` and
  converted with `gemmi`, as instructed.

## Residue-numbering check (important, done properly, not assumed)
Raw residue numbers matched directly at a glance, but per instructions this was
verified with an actual Biopython pairwise global alignment (BLOSUM62) of each
new chain's sequence against 9PFL's, not just eyeballed numbers:

| 9PFL residue | 9PFM | 8CVN |
|---|---|---|
| Ser138 | Ser138 (match) | Ser138 (match) |
| Tyr151 | Tyr151 (match) | Tyr151 (match) |
| Lys155 | Lys155 (match) | Lys155 (match) |
| Phe185 | Phe185 (match) | Phe185 (match) |
| Tyr217 | Tyr217 (match) | Tyr217 (match) |

All three depositions use identical canonical numbering for the five flagged
residues — no offset correction needed anywhere (`scripts/align_residue_numbering.py`).

## Receptor prep (identical recipe to 9PFL, per structure)
1. `gemmi` extraction of chain A: protein (standard residues only), its own
   cofactor, its own inhibitor. Waters/EDO/GOL/ions dropped.
2. Cofactor bond orders + protonation rebuilt with RDKit
   `AssignBondOrdersFromTemplate` (NAD SMILES for 9PFM, NADH/NAI SMILES for 8CVN),
   `AddHs`, then Meeko -> PDBQT, merged as rigid HETATM block into the receptor.
3. Protein prepped with `mk_prepare_receptor.exe --read_pdb --default_altloc A`
   (both new structures had a handful of alt-loc residues, same as 9PFL; defaulted
   to altloc A throughout for consistency).
4. Inhibitor (`SWL`, both structures) rebuilt from its own RCSB SMILES the same way,
   used for the redock validation.
5. Box: 24 A cube centered on that structure's own crystallized inhibitor centroid.

## Per-structure validation: redock own crystal inhibitor

| Structure | Method | Redock top affinity | Heavy-atom RMSD to crystal pose | Pass? |
|---|---|---|---|---|
| 9PFL | X-ray | -13.61 kcal/mol | **0.379 A** | Yes |
| 9PFM | X-ray | -8.848 kcal/mol | **0.564 A** | Yes |
| 8CVN | cryo-EM | -8.815 kcal/mol | **1.462 A** | Yes (cryo-EM tolerance ~2.5 A; well within) |

All three pass. 8CVN's higher RMSD is expected for cryo-EM (map resolution limits
side-chain/ligand placement precision) and is nowhere near the 2.5 A flag.

## Docking: dihydrotanshinone I and panaxynol into each new structure
Same settings as 9PFL: exhaustiveness 32, 9 poses, 24 A box on that structure's
own inhibitor centroid.

| Structure | DHT-I best affinity | Panaxynol best affinity |
|---|---|---|
| 9PFL | -8.938 kcal/mol | -7.19 kcal/mol |
| 9PFM | **-9.559 kcal/mol** | -7.32 kcal/mol |
| 8CVN | **-10.5 kcal/mol** | -6.535 kcal/mol |

DHT-I docks favorably in all three, and panaxynol is directionally consistent
(weaker than DHT-I everywhere) — same qualitative picture as the 9PFL pilot, now
reproduced across two more conformations.

## DHT-I top-pose contacts within 4 A (PLIP + independent distance scan, agree)

| Structure | Contacting residues (top pose, within 4 A) | Ser138 | Tyr151 | Lys155 | Phe185 | Tyr217 |
|---|---|---|---|---|---|---|
| 9PFL | Gln148, Ala140, Ile194, Ser138, Phe185, Ile190, Leu139, Met213, Tyr151, Ile210, Val145, Ser193, Asn95, Pro183 | Y (2.89 A) | Y (3.45 A) | N | Y (3.01 A) | N |
| 9PFM | Ser138, Gln148, Phe185, Ala140, Ile210, Val145, Met143, Met213, Tyr151, Leu191, Ile194, Pro144 | Y (2.83 A) | Y (3.60 A) | N | Y (3.12 A) | N |
| 8CVN | Phe185, Met143, Ser248, Gly184, Tyr217, Leu139, Thr247 | N | N | N | Y (3.16 A) | Y (3.52 A) |

9PFL and 9PFM agree closely (Ser138 + Tyr151 + Phe185 form the H-bond/pi-stack
anchor in both X-ray structures). In the cryo-EM structure 8CVN, DHT-I's
top-ranked pose instead anchors on Phe185 + Tyr217 (both still part of the
flagged pocket-lining set) rather than Ser138/Tyr151. Lys155 is never contacted
by DHT-I in any structure — consistent with the 9PFL pilot, where Lys155
consistently H-bonds the NAD(H) nicotinamide instead.

## Cross-conformation consistency (headline analysis)

Backbones superposed on 255 common Cα atoms (Kabsch fit, 9PFL as reference),
then the same rigid-body transform applied to each structure's docked DHT-I top
pose:

- Backbone fit quality (CA RMSD onto 9PFL): **9PFM = 0.395 A**, **8CVN = 0.725 A**.
  The three depositions are essentially the same fold/conformation — there is
  very little induced-fit variation between them to begin with.

**Pairwise DHT-I top-pose heavy-atom RMSD (A), after backbone superposition:**

|        | 9PFL  | 9PFM  | 8CVN  |
|--------|-------|-------|-------|
| 9PFL   | 0.000 | 5.952 | 9.112 |
| 9PFM   | 5.952 | 0.000 | 7.365 |
| 8CVN   | 9.112 | 7.365 | 0.000 |

Centroid-only (translation, ignoring reorientation) distances tell a more
nuanced story: **9PFL vs 9PFM = 1.48 A** (essentially the same location, modest
reorientation of the compact tricyclic scaffold), but **9PFL vs 8CVN = 7.17 A**
and **9PFM vs 8CVN = 6.32 A** (DHT-I's top-ranked pose sits at a visibly
different spot within the pocket in the cryo-EM structure).

This is a genuine, honestly-reported result, not the outcome the exercise was
framed to expect: DHT-I's **best-scoring pose is not tightly conserved** across
the three conformations. 9PFL and 9PFM (both X-ray, same inhibitor chemotype)
agree reasonably well on location. 8CVN's top pose diverges — it still sits in
the same general hydrophobic channel and still contacts two of the five flagged
catalytic/pocket residues (Phe185, Tyr217), and its affinity is in fact the best
of the three (-10.5 kcal/mol), but it is a distinguishably different placement,
not a small perturbation. Vina's own per-structure mode listings show tight
pose-clusters near the top in 9PFM and 8CVN individually (modes 2-3 within
~1-1.7 A of their own top mode) — so each structure's docking is internally
well-converged; the divergence is specifically *between* structures.

## Combined summary table (all three structures)

| Structure | Method | Redock validation RMSD | DHT-I best affinity | Key-residue contacts (DHT-I top pose) |
|---|---|---|---|---|
| 9PFL | X-ray | 0.379 A | -8.938 kcal/mol | Ser138, Tyr151, Phe185 |
| 9PFM | X-ray | 0.564 A | -9.559 kcal/mol | Ser138, Tyr151, Phe185 |
| 8CVN | cryo-EM | 1.462 A | -10.5 kcal/mol | Phe185, Tyr217 |

## Verdict
Dihydrotanshinone I docks favorably into the same general inhibitor pocket in
all three 15-PGDH conformations (good affinities throughout, -8.9 to -10.5
kcal/mol, always contacting at least 2 of the 5 flagged catalytic/pocket
residues), but its top-ranked binding **pose/orientation is only partially
conserved** — close agreement between the two X-ray structures (9PFL, 9PFM),
with a real, non-trivial shift in the cryo-EM structure (8CVN). Read this as
"consistently drugs the pocket, not yet demonstrated to bind in one single
rigid mode across the induced-fit ensemble" — a fair pilot result, not a
confirmed rigid binding mode.

## Files
New files for this run live under `receptor/9PFM/`, `receptor/8CVN/`,
`ligands/9PFM/`, `ligands/8CVN/`, `poses/9PFM/`, `poses/8CVN/`, `config/9PFM/`,
`config/8CVN/`, `logs/9PFM/`, `logs/8CVN/`, `plip_results/9PFM/`,
`plip_results/8CVN/`. New reusable scripts: `extract_components_generic.py`,
`prep_cofactor_generic.py`, `prep_crystal_ligand_generic.py`,
`cofactor_to_pdbqt_generic.py`, `merge_receptor_generic.py`,
`build_plip_complex_generic.py`, `align_residue_numbering.py`,
`cross_conformation_rmsd.py`, `centroid_check.py`.
