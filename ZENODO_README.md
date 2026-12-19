# Supporting data: docking and molecular dynamics of dihydrotanshinone I in human 15-PGDH

This record holds the complete computational record for the accompanying article:
input structures, force-field parameters, run inputs, build and analysis scripts,
analysis outputs, and the nine production molecular dynamics trajectories.

Everything needed to recompute the numbers reported in the article is here.

## Contents

    01_docking.zip        30 MB   Docking: inputs, prepared receptors, docked
                                  poses, interaction analysis, seed-robustness
                                  runs, rescoring and verification.

    02_md_analysis.zip    48 MB   Molecular dynamics: starting structures,
                                  force-field parameters, tleap build scripts,
                                  GROMACS run inputs, analysis scripts and
                                  per-trajectory analysis outputs.

    trajectories          11 GB   The nine 100 ns production trajectories, with
                                  the topology, energy and log file for each.
                                  36 files, left uncompressed so that a single
                                  trajectory can be retrieved without
                                  downloading the whole set.

## Systems

Three receptor structures, each simulated in three replicas of 100 ns, giving
nine production trajectories.

| System | Method  | Resolution | Cofactor | Charge | Replicas |
|--------|---------|-----------|----------|--------|----------|
| 9PFL   | X-ray   | 1.65 A    | NAD+     | -1     | 3        |
| 9PFM   | X-ray   | 1.88 A    | NAD+     | -1     | 3        |
| 8CVN   | cryo-EM | 2.40 A    | NADH     | -2     | 3        |

The ligand is dihydrotanshinone I, C18H14O3, given the arbitrary residue code
DTI. It has no PDB chemical component identifier because it is not
co-crystallised in any of these structures; it is present only as the docked
pose. Panaxynol (falcarinol) is included as a mechanistically distinct
comparator.

9PFL and 8CVN are deposited as two-chain assemblies and 9PFM as a single chain.
A single protomer with its own cofactor was used throughout, for both docking
and simulation.

Note on residue numbering: in 9PFL the GROMACS residue numbers are offset by -1
relative to the numbering used in the article, because the deposited construct
is numbered from 2 while the prepared topology is numbered from 1. Ser138,
Tyr151, Lys155, Phe185 and Tyr217 in the article are residues 137, 150, 154, 184
and 216 in the 9PFL topology files. The numbering matches directly in 9PFM and
8CVN.

## 01_docking.zip

    receptor/       Downloaded mmCIF files and the prepared PDBQT receptors
                    (protein plus its own cofactor, rigid).
    ligands/        Prepared ligand and reference-inhibitor PDBQT and SDF files.
    config/         Search box definition for each receptor.
    poses/          Docked output for every ligand in every receptor, all nine
                    modes, plus the extracted top pose.
    logs/           AutoDock Vina run logs.
    plip_results/   PLIP interaction reports.
    seed_robustness/  Fifteen independent-seed runs per receptor.
    scripts/        Every processing step, rerunnable.
    figures/        Pose figures.
    rescoring_and_verification/
                    Score-only rescoring of the top-ranked poses under both the
                    Vina and Vinardo scoring functions (18 logs), and the two
                    scripts used to verify the reported contact distances and
                    redocking RMSDs independently of the original pipeline.

Docking used AutoDock Vina 1.2.7 with an exhaustiveness of 32, nine modes and a
24 Angstrom cubic box centred on each structure's own crystallographic inhibitor.

## 02_md_analysis.zip

    starting_structures/  The three docked complexes the simulations started from.
    inputs/               Prepared receptor, ligand and cofactor coordinates per
                          system, with a bond-order reference for the cofactor.
    parameters/           Ligand parameterisation inputs and outputs, and the
                          cofactor parameter files as used.
    tleap/                The scripts that built each system.
    mdp/                  GROMACS run inputs for all seven stages.
    analysis/             Analysis scripts and per-trajectory outputs.
    docs/                 Preparation and validation notes.

## trajectories

Uploaded as 36 individual files rather than a single archive, so that a single
trajectory can be retrieved without downloading the complete set. Four files for
each of the nine runs.

Named `<system>_DHTI[_<replica>]_md.<ext>`. The file without a replica number is
replica 1, so the three 9PFL runs are `9PFL_DHTI_md.xtc`, `9PFL_DHTI_2_md.xtc`
and `9PFL_DHTI_3_md.xtc`, and likewise for 9PFM and 8CVN.

    md.xtc    production trajectory, 10,001 frames over 100 ns, 10 ps spacing
    md.tpr    topology and run parameters; required to read the trajectory
    md.edr    energy file, the source of the reported temperature, pressure and
              density statistics
    md.log    the run record, including any warnings

## Software

    Structure preparation   Python with RDKit, Meeko, gemmi, Biopython
    Docking                 AutoDock Vina 1.2.7
    Interaction analysis    PLIP 3.0.0
    Parameterisation        AmberTools 24.8 (antechamber, parmchk2, tleap)
    Format conversion       acpype
    Simulation              GROMACS 2026.3
    Analysis                GROMACS 2026.0, NumPy, SciPy, Matplotlib, RDKit

## Force field

    Protein     ff14SB
    Water       TIP3P
    Ligand      GAFF2 with AM1-BCC charges
    Cofactor    Published AMBER NAD+/NADH parameter set distributed with
                AmberTools; charges from restrained electrostatic potential
                fitting, bonded parameters adapted from CHARMM. Developed for
                the ff94 and ff99 force fields and used here with ff14SB.
    Ions        Joung-Cheatham monovalent parameters for TIP3P, placed at
                random positions

The cofactor parameter set uses generic sequential atom names. These were
reconciled with the chemical-component names of the deposited structures by
graph isomorphism on element-typed connectivity, giving a unique assignment for
every heavy atom other than the chemically equivalent non-bridging phosphate
oxygens.

Hydrogens were added by tleap at standard ionisation states for neutral pH: all
histidines as the neutral epsilon tautomer, aspartate and glutamate
deprotonated, lysine and arginine protonated, cysteines free with no disulfide.
No residue-specific pKa calculation was performed.

## Simulation protocol

Energy minimisation, then 100 ps NVT at 300 K with position restraints of
1000 kJ/mol/nm^2, then four 250 ps NPT stages with restraints stepping 1000,
500, 200 and none, then 100 ns of unrestrained production. The restrained NPT
stages used the stochastic cell-rescaling barostat; the unrestrained stage and
production used Parrinello-Rahman. Timestep 2 fs with bonds to hydrogen
constrained. Coordinates written every 10 ps. Full parameters are in mdp/.

The three replicas of each system were generated from a single solvated build by
assigning fresh initial velocities at the NVT stage. They therefore share the
same ion placement and solvent configuration and differ only in initial
velocities; the AMBER topology and coordinate files of the three replicas of a
system are byte-identical.

## Reproducing the analysis

The MD analysis scripts expect the production trajectories in place. The
pipeline runs in stage order: phase1_pbc.sh, phase2_stability.sh,
phase3_ligand_stability.sh, phase4_contacts.sh, phase5_protein.sh,
phase5b_extra.sh, then the crossfit and figure scripts.

Three conventions matter when comparing numbers against the article.

Contact occupancy is the percentage of frames in which the minimum heavy-atom
distance between the whole residue and the whole ligand is at or below
4 Angstrom. The same definition was applied to the docked poses, so the docking
and trajectory contact values are directly comparable.

Ligand RMSD is calculated on ligand heavy atoms after least-squares fitting on
the protein backbone. Fitting on the ligand itself instead measures internal
geometry, which is a different quantity and is reported separately.

Retention was scored by a separate and deliberately permissive criterion: the
minimum heavy-atom distance between the ligand and any protein atom at or below
4.5 Angstrom. That tests only that the ligand stayed in contact with the
protein.

Occupancy values are reproducible to approximately 0.3 percentage points between
independently written analysis pipelines, because the 4 Angstrom cutoff is a
hard threshold and a substantial fraction of frames lie close to it.

## Verification already performed

The reported numbers were recomputed independently of the pipeline that
produced them, and the scripts used are included in
01_docking.zip/rescoring_and_verification/.

Docking affinities were reproduced to within 0.01 kcal/mol on a different
operating system with a separately obtained binary of the same Vina version.
The redocking RMSDs were reproduced exactly using a symmetry-aware in-place
calculation against the bond-order-assigned crystallographic reference. The
flagged-residue contact distances were reproduced exactly by a script parsing
the receptor and pose coordinate files directly.

On the simulation side, trajectory integrity, run parameters, contact
occupancies and their sensitivity to the equilibration discard window were all
recomputed from the raw trajectories.

## Not included

Equilibration trajectories, checkpoint files and intermediate stage outputs are
excluded for size. They are regenerated from the deposited starting structures,
tleap scripts and run inputs.

## Additions since the first version of this record

Both archives were updated after the figures were prepared for journal
submission and after an independent reproduction of the docking. The
underlying data are unchanged; nothing reported in the article was
recomputed.

### 01_docking.zip

    reproduction/       All nine docking runs re-executed on a different
                        operating system and a different compiled binary,
                        from byte-identical inputs and the same seed.
                        REPRODUCTION.md gives the full comparison. In
                        summary, dihydrotanshinone I reproduces to within
                        0.02 kcal/mol and 0.04 Angstrom in all three
                        receptors, and the three redocking validations to
                        within 0.15 kcal/mol. The panaxynol comparator
                        reproduces in affinity but not in top-ranked pose
                        in two of the three receptors; this is stated as a
                        limitation in the article.

    final_figures/      The seven main-text figure files as submitted,
                        as 300 dpi TIFFs.

    FIGURE_AUDIT.md     Record of an audit of the figure label anchoring,
                        the corrections applied, and the crop and downscale
                        step that produced the submitted files.

### 02_md_analysis.zip

    analysis/scripts/make_plos_figure.py
                        Produces the main-text MD figure at journal figure
                        dimensions. Derived from make_composite_figure.py,
                        which remains unchanged in the same directory.

    analysis/scripts/FIGURE_REGENERATION.md
                        What changed in the three MD figure scripts and why.
                        Layout only; every plotted value is identical.

The S4 and S5 figure scripts and the three figure images in analysis/
were replaced with the regenerated versions.
