# Independent reproduction of the docking results

All nine docking runs reported in the manuscript were re-executed on a
different operating system and a different compiled binary, from
byte-identical input files, to test whether the reported affinities and
poses are reproducible.

## Setup

Original run: AutoDock Vina 1.2.7 (Windows, `vina.exe`).
Reproduction: AutoDock Vina 1.2.7 (Linux x86_64, `vina_1.2.7_linux_x86_64`).

Identical in both: receptor and ligand PDBQT files (verified by md5),
grid centre and 24 x 24 x 24 Angstrom box, `--exhaustiveness 32`,
`--num_modes 9`, `--seed 42`. Neither run set `--cpu`; Vina 1.2.7 was
confirmed deterministic with respect to thread count (1, 4 and 8 CPUs
returned identical affinities to three decimal places).

## Top-pose affinity (kcal/mol)

| System | Ligand | Original | Reproduction | Difference |
|---|---|---|---|---|
| 9PFL | dihydrotanshinone I | -8.938 | -8.952 | -0.014 |
| 9PFL | panaxynol | -7.190 | -7.321 | -0.131 |
| 9PFL | co-crystallised inhibitor | -13.610 | -13.600 | +0.010 |
| 9PFM | dihydrotanshinone I | -9.559 | -9.542 | +0.017 |
| 9PFM | panaxynol | -7.320 | -7.556 | -0.236 |
| 9PFM | co-crystallised inhibitor | -8.848 | -8.866 | -0.018 |
| 8CVN | dihydrotanshinone I | -10.500 | -10.520 | -0.020 |
| 8CVN | panaxynol | -6.535 | -7.072 | -0.537 |
| 8CVN | co-crystallised inhibitor | -8.815 | -8.964 | -0.149 |

## Top-pose heavy-atom RMSD between the two runs (Angstrom)

| System | dihydrotanshinone I | panaxynol | co-crystallised inhibitor |
|---|---|---|---|
| 9PFL | 0.021 | 1.193 | 0.050 |
| 9PFM | 0.035 | 7.773 | 0.051 |
| 8CVN | 0.035 | 7.007 | 0.364 |

## Interpretation

Dihydrotanshinone I, the compound the study is about, reproduces to
within 0.02 kcal/mol and 0.04 Angstrom in all three receptors. The three
redocking validations reproduce to within 0.15 kcal/mol and 0.37
Angstrom. These are the results the manuscript's conclusions rest on.

Panaxynol, included only as a weaker-binding comparator, has eleven
rotatable bonds and a correspondingly rugged search landscape. Its
affinity reproduces within 0.54 kcal/mol, but its top-ranked pose does
not reproduce in 9PFM or 8CVN, where the two runs select binding modes
about 7 Angstrom apart with substantially different contact sets. The
panaxynol contacts reported in the manuscript should therefore be read
as one low-energy arrangement rather than a converged prediction. This
limitation is stated in the manuscript. The affinity ordering, which is
the only panaxynol claim the paper makes, holds in both runs.

## Contents

`<system>_<ligand>.log` and `<system>_<ligand>.pdbqt` for each of the
nine runs, as produced by the reproduction.
