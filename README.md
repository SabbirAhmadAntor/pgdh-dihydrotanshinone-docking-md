# Docking and Molecular Dynamics of the Natural Diterpenoid Dihydrotanshinone I in Human 15-PGDH Across Three Inhibitor-Bound Receptor Structures

This repository holds the inputs, scripts and analysis outputs for the study above. It is a mirror of the Zenodo deposit "Supporting data: docking and molecular dynamics of dihydrotanshinone I in human 15-PGDH".

## Summary

The study tests the natural product dihydrotanshinone I as a candidate inhibitor of human 15-hydroxyprostaglandin dehydrogenase (15-PGDH).

- The compound was docked with AutoDock Vina into three experimentally determined 15-PGDH structures: the X-ray cocrystals 9PFL and 9PFM and the cryo-electron microscopy structure 8CVN.
- The docking protocol was validated for each receptor by redocking that receptor's own crystallographic inhibitor.
- Each docked complex was then simulated with GROMACS in three replicate 100 ns trajectories, giving nine production trajectories in total.
- Panaxynol is included as a mechanistically distinct comparator.
- All nine docking runs were also repeated on a different operating system with a different compiled binary, from byte-identical inputs, to check that the results reproduce.

## Preprint and archived version

- Preprint: https://doi.org/10.21203/rs.3.rs-10719902/v1
- Zenodo: https://doi.org/10.5281/zenodo.21945974

The Zenodo deposit is the archived version of record. This GitHub repository mirrors it for browsing.

## What is in this repository

```
docking/                    Docking
  receptor/                 Downloaded mmCIF files and prepared PDBQT receptors
                            (protein plus its own cofactor, rigid)
  ligands/                  Prepared ligand and reference-inhibitor PDBQT and SDF files
  config/                   Search box definition for each receptor
  poses/                    Docked output for every ligand in every receptor, all nine
                            modes, plus the extracted top pose
  logs/                     AutoDock Vina run logs
  plip_results/             PLIP interaction reports
  seed_robustness/          Fifteen independent-seed runs per receptor
  rescoring_and_verification/
                            Score-only rescoring of the top poses under Vina and Vinardo,
                            and the scripts that verify the reported contact distances
                            and redocking RMSDs
  reproduction/             Independent reproduction of all nine docking runs
                            (see REPRODUCTION.md)
  scripts/                  Processing scripts
  figures/                  Pose figures
  final_figures/            The seven main-text figures as submitted (300 dpi TIFF)
  supplementary/            Supplementary methods, tables, inputs and scripts
  FIGURE_AUDIT.md           Audit of figure label anchoring and the corrections applied

02_md_analysis/             Molecular dynamics
  starting_structures/      The three docked complexes the simulations started from
  inputs/                   Prepared receptor, ligand and cofactor coordinates per system
  parameters/               Ligand parameterization inputs and outputs, and the cofactor
                            parameter files as used
  tleap/                    The scripts that built each system
  mdp/                      GROMACS run inputs for all seven stages
  analysis/                 Analysis scripts and per-trajectory outputs
  docs/                     Preparation and validation notes

ZENODO_README.md            The deposit's original README, unchanged
```

`ZENODO_README.md` gives the full description of the systems, force field, simulation protocol and verification. Its paths refer to the Zenodo archives `01_docking.zip` and `02_md_analysis.zip`. In this repository their contents are in `docking/` and `02_md_analysis/`.

The following parts of the Zenodo deposit are not included here:

- The production trajectories (see Data availability).
- The two zip archives, whose contents are extracted here.
- The AutoDock Vina binaries that were in `docking/bin/`.

## How to run

### Software

| Step | Software |
|---|---|
| Structure preparation | Python with RDKit, Meeko, gemmi, Biopython |
| Docking | AutoDock Vina 1.2.7 |
| Interaction analysis | PLIP 3.0.0 |
| Parameterization | AmberTools 24.8 (antechamber, parmchk2, tleap) |
| Format conversion | acpype |
| Simulation | GROMACS 2026.3 |
| Analysis | GROMACS 2026.0, NumPy, SciPy, Matplotlib, RDKit |

### Docking

All docking used AutoDock Vina 1.2.7. The Vina binaries are not redistributed here. You can get version 1.2.7 from the official AutoDock Vina releases page: https://github.com/forlilab/AutoDock-Vina/releases/tag/v1.2.7

Settings:

- `--exhaustiveness 32`
- `--num_modes 9`
- `--seed 42`
- A 24 x 24 x 24 Angstrom box centered on each structure's own crystallographic inhibitor.

The box centers are in `docking/config/` and `docking/supplementary/inputs/`. The prepared receptors and ligands are in `docking/receptor/`, `docking/ligands/` and `docking/supplementary/inputs/`. `docking/reproduction/REPRODUCTION.md` compares the original runs with an independent rerun.

### Molecular dynamics analysis

The analysis scripts in `02_md_analysis/analysis/scripts/` need the production trajectories from Zenodo. The shell scripts contain absolute paths from the original machine (for example `/home/antor/...`) and a conda environment name, so edit those paths before running.

Run the pipeline in stage order, then run the crossfit and figure scripts:

1. `phase1_pbc.sh`
2. `phase2_stability.sh`
3. `phase3_ligand_stability.sh`
4. `phase4_contacts.sh`
5. `phase5_protein.sh`
6. `phase5b_extra.sh`

To rebuild a system from scratch, use the starting structures, `parameters/`, `tleap/` and `mdp/`.

Conventions to keep in mind when comparing numbers with the article:

- **Contact occupancy** is the percentage of frames in which the minimum heavy-atom distance between the whole residue and the whole ligand is at or below 4 Angstrom.
- **Ligand RMSD** is calculated on ligand heavy atoms after least-squares fitting on the protein backbone.
- **Retention** uses a separate and deliberately permissive criterion: a minimum ligand-protein heavy-atom distance at or below 4.5 Angstrom.
- **Residue numbering in 9PFL** is offset by -1 in the GROMACS files relative to the article. Ser138, Tyr151, Lys155, Phe185 and Tyr217 in the article are residues 137, 150, 154, 184 and 216 in the 9PFL topology files. Numbering matches directly in 9PFM and 8CVN.

## Data availability

This repository contains all docking inputs and outputs, the MD starting structures, parameters, build scripts, run inputs, analysis scripts and per-trajectory analysis outputs.

The nine 100 ns production trajectories are archived only on Zenodo: https://doi.org/10.5281/zenodo.21945974. They are in the archive `03_trajectories.zip` (about 11.4 GB), which is too large for GitHub. For each run the archive has four files: `.xtc`, `.tpr`, `.edr` and `.log`.

Equilibration trajectories, checkpoint files and intermediate stage outputs were not deposited. They can be regenerated from the starting structures, tleap scripts and run inputs.

## License

Creative Commons Attribution 4.0 International (CC BY 4.0), matching the license of the Zenodo record. See `LICENSE`.

## How to cite

Please cite the preprint:

> Antor, S. A., Soash, M. A. S., Mahmud, M. A., Niloy, R. K., Bakul, M. M. H., & Biswas, G. C. (2026). Docking and Molecular Dynamics of the Natural Diterpenoid Dihydrotanshinone I in Human 15-PGDH Across Three Inhibitor-Bound Receptor Structures [Preprint]. Research Square. https://doi.org/10.21203/rs.3.rs-10719902/v1

and the archived data:

> Antor, S. A., Soash, M. A. S., Mahmud, M. A., Niloy, R. K., Bakul, M. M. H., & Biswas, G. C. (2026). Supporting data: docking and molecular dynamics of dihydrotanshinone I in human 15-PGDH [Data set]. Zenodo. https://doi.org/10.5281/zenodo.21945974
