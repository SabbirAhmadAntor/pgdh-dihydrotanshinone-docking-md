# Supplementary data package

Docking and molecular dynamics of dihydrotanshinone I in human 15-PGDH
across three inhibitor-bound receptor structures.

This package contains the input structures, force-field parameters, run
inputs, build scripts, analysis scripts and analysis outputs for the nine
molecular dynamics trajectories reported in the manuscript. The trajectory
files themselves are not included here because of their size; see
"Trajectory availability" below.

## Systems

Three receptor structures were used, each simulated in three independent
replicas of 100 ns, giving nine production trajectories.

| System | Method  | Cofactor | Cofactor net charge | Replicas |
|--------|---------|----------|---------------------|----------|
| 9PFL   | X-ray   | NAD+     | -1                  | 3        |
| 9PFM   | X-ray   | NAD+     | -1                  | 3        |
| 8CVN   | cryo-EM | NADH     | -2                  | 3        |

The ligand is dihydrotanshinone I, C18H14O3, given the arbitrary residue
code DTI. It has no PDB chemical component identifier because it is not
co-crystallised in any of these structures; it is present only as the
docked pose. Each source structure contains its own co-crystallised
inhibitor, which is not dihydrotanshinone I and was excluded from the
prepared receptor.

Note on residue numbering: in 9PFL the GROMACS residue numbers are offset
by -1 relative to the numbering used in the manuscript, because the
deposited construct is numbered from 2 while the prepared topology is
numbered from 1. Ser138, Tyr151, Lys155, Phe185 and Tyr217 in the
manuscript are therefore residues 137, 150, 154, 184 and 216 in the 9PFL
topology files. The numbering matches directly in 9PFM and 8CVN.

## Directory contents

    starting_structures/   The three docked complexes the simulations
                           started from, as complex.pdb per system.

    inputs/                Per system: the prepared receptor
                           (protein.pdb), the docked ligand
                           (ligand.pdb, ligand.sdf), the cofactor
                           (cofactor.pdb) with a bond-order reference
                           (cofactor_bondorders_reference.sdf), and the
                           assembled complex (complex.pdb).

    parameters/            Ligand parameterisation inputs and outputs
                           (DTI.frcmod, DTI.lib, DTI.mol2,
                           DTI_source.sdf, sqm.in, sqm.out,
                           antechamber.log, leap.log, build_dti_lib.in)
                           and the cofactor parameter files as used
                           (frcmod.NAD, frcmod.NAI, NAD.lib, NAI.lib).

    tleap/                 The tleap scripts that built each system,
                           one build_final.in and one dry_solvate.in per
                           system.

    mdp/                   GROMACS run inputs for all seven stages:
                           em, nvt, npt1 to npt4, md.

    analysis/              scripts/ holds every analysis script.
                           cross_system_comparison/ holds the
                           cross-system figures and the newly contacted
                           residue list. Per-run directories hold the
                           stage outputs (01_pbc, 02_stability,
                           03_ligand, 04_contacts, 05_protein,
                           06_crossfit, data, plots) with the trajectory
                           files removed. Summary figures and aggregate
                           statistics are at the top level.

    docs/                  Preparation and validation notes:
                           PREP_NOTES.md, README.md,
                           _prepare_md_inputs_report.txt,
                           validation_readme.txt, run.txt.

## Software

    Structure preparation   Python with RDKit, Meeko, gemmi, Biopython
    Docking                 AutoDock Vina 1.2.7
    Parameterisation        AmberTools 24.8 (antechamber, parmchk2, tleap)
    Format conversion       acpype
    Simulation              GROMACS 2026.3
    Analysis                GROMACS 2026.0, NumPy, SciPy, Matplotlib

## Force field

    Protein                 ff14SB
    Water                   TIP3P
    Ligand                  GAFF2 with AM1-BCC charges
    Cofactor                Published AMBER NAD+/NADH parameter set
                            distributed with AmberTools, charges from
                            restrained electrostatic potential fitting,
                            bonded parameters adapted from CHARMM
    Ions                    Joung-Cheatham monovalent parameters for
                            TIP3P, placed at random positions

Two points of provenance are recorded rather than left implicit. The
cofactor parameter set uses generic sequential atom names; these were
reconciled with the chemical-component names of the deposited structures
by graph isomorphism on element-typed connectivity, giving a unique
assignment for every heavy atom other than the chemically equivalent
non-bridging phosphate oxygens. That set was developed for the ff94 and
ff99 force fields and is used here with ff14SB.

## Simulation protocol

Energy minimisation, then 100 ps NVT at 300 K with position restraints of
1000 kJ/mol/nm^2, then four 250 ps NPT stages with restraints stepping
1000, 500, 200 and none, then 100 ns of unrestrained production. The
restrained NPT stages used the stochastic cell-rescaling barostat; the
unrestrained stage and production used Parrinello-Rahman. Timestep 2 fs
with bonds to hydrogen constrained. Coordinates written every 10 ps,
giving 10,001 frames per trajectory. Full parameters are in mdp/.

The three replicas of each system were generated from a single solvated
build by assigning fresh initial velocities at the NVT stage. They
therefore share the same ion placement and solvent configuration and
differ only in initial velocities. The AMBER topology and coordinate
files of the three replicas of a system are byte-identical.

## Reproducing the analysis

The analysis scripts in analysis/scripts/ expect the production
trajectories. With those in place, the pipeline runs in stage order:
phase1_pbc.sh, phase2_stability.sh, phase3_ligand_stability.sh,
phase4_contacts.sh, phase5_protein.sh, phase5b_extra.sh, then the
crossfit and figure scripts.

Two conventions matter when comparing numbers against the manuscript.
Contact occupancy is the percentage of frames in which the minimum
heavy-atom distance between the whole residue and the whole ligand is at
or below 4 Angstrom. Ligand RMSD is calculated on ligand heavy atoms
after least-squares fitting on the protein backbone; fitting on the
ligand itself instead measures internal geometry, which is a different
quantity and is reported separately.

Occupancy values are reproducible to approximately 0.3 percentage points
between independently written analysis pipelines, because the 4 Angstrom
cutoff is a hard threshold and a substantial fraction of frames lie close
to it.

## Not included

Production trajectories, checkpoint files, energy files and run-input
binaries are excluded for size. The per-frame Cartesian coordinate dumps
used as intermediates by the cross-fitting step are also excluded; they
are regenerated by the deposited scripts from the trajectories.

## Trajectory availability

The nine production trajectories, together with the topology and run
input files needed to read them, are archived separately. See the Data
Availability statement in the manuscript for the repository record.
