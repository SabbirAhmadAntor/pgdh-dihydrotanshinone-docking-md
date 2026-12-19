# 15-PGDH / Dihydrotanshinone I -- MD Simulation Package

Built and validated on this machine (GROMACS 2026.0, conda-forge). Three
systems: **9PFL_DHTI**, **9PFM_DHTI** (both NAD+, X-ray), **8CVN_DHTI**
(NADH, cryo-EM). All input files were prepared on another machine (see
`PREP_NOTES.md`) and parameterized/built/validated here.

## 1. Folder layout

```
md_15pgdh/
  9PFL_DHTI/  9PFM_DHTI/  8CVN_DHTI/   <- ORIGINAL prep inputs, unmodified
                                          (protein.pdb, cofactor.pdb, ligand.sdf,
                                          ligand.pdb, complex.pdb)
  PREP_NOTES.md                        <- prep provenance notes (see Sec. 6: both
                                          flagged errors were already corrected
                                          in this file when this session started)

  _build/
    ligand_params/                     <- DTI (dihydrotanshinone I) GAFF2 params
      DTI_source.sdf, DTI.mol2, DTI.frcmod, DTI.lib
      antechamber.log, sqm.out         <- QM/BCC charge-fit output
    cofactor_params/                   <- NAD+/NADH params (published set, see Sec. 4)
      NAD.lib, NAI.lib, frcmod.NAD, frcmod.NAI
    9PFL_DHTI/  9PFM_DHTI/  8CVN_DHTI/
      amber/     <- prmtop, inpcrd, tleap scripts+logs (FALLBACK -- keep these)
      gromacs/   <- <SYSTEM>.top, <SYSTEM>.gro, posre_<SYSTEM>.itp, index.ndx
                    (PRODUCTION-READY GROMACS inputs)
      validation/ <- local CPU validation: grompp logs for every stage (all 3
                    systems), plus full EM + 10 ps stability test for 9PFL only

  run_inputs/
    mdp/    em.mdp  nvt.mdp  npt1.mdp  npt2.mdp  npt3.mdp  npt4.mdp  md.mdp
    slurm/  submit_template.sh
```

All files destined for the cluster (`.mdp`, `.sh`, helper scripts) were
written with, and confirmed to have, Unix LF line endings only.

## 2. Force fields and charge states used

| Component | Force field | Charge scheme | Net charge |
|---|---|---|---|
| Protein | ff14SB | — | (system-dependent, see Sec. 5) |
| Water | TIP3P | — | 0 |
| Ions | Joung-Cheatham monovalent (ff14SB default) | — | Na+ +1, Cl- -1 |
| Ligand (DHT-I, resname `DTI`) | GAFF2 | AM1-BCC (antechamber/sqm) | **0** |
| Cofactor NAD+ (9PFL, 9PFM) | Published AMBER set (see Sec. 4) | RESP (from that publication) | **-1** |
| Cofactor NADH (8CVN, resname `NAI`) | Published AMBER set (see Sec. 4) | RESP (from that publication) | **-2** |

**Both corrections requested at the start of this task were already present
in `PREP_NOTES.md`** when this session began (9PFL correctly described as an
inhibitor-bound X-ray cocrystal, not apo-like; NAD/NADH correctly noted at
physiological net charge -1/-2, not the PDB chemical-component formal-charge-0
convention). No further edits to that file were needed; this was verified,
not assumed.

## 3. GROMACS version this was validated against

**Stated plainly: every .mdp file in `run_inputs/mdp/` was validated against
GROMACS 2026.0** (conda-forge build; `gmx --version` on this machine reports
`GROMACS version: 2026.0-conda_forge`, GPU support: OpenCL). All 7 stages
(em, nvt, npt1-4, md) were compiled with `gmx grompp` for all three systems
with **zero WARNINGs** on this version. No other GROMACS version was tested.

**GPU flags were never tested here.** Local validation (Sec. 12) was CPU-only
(no GPU present on this machine); the `-nb gpu -pme gpu -bonded gpu
-update gpu` flags in the SLURM template are written for GROMACS 2026 syntax
but have not been run against real GPU hardware or against the cluster's
specific GROMACS build. `-bonded gpu` and `-update gpu` in particular are
newer offload modes that require the GROMACS build to have full GPU-resident
("direct GPU communication") support -- not guaranteed on every cluster
build/version, even if the base `gmx` binary is GPU-capable. If a GPU run
fails to launch or falls back to CPU unexpectedly, try dropping `-bonded gpu`
and `-update gpu` first (keep `-nb gpu -pme gpu`) before assuming the .mdp
files themselves are at fault.

**If the cluster's GROMACS is not 2026.0, specifically check:**

| .mdp option used here | Risk if cluster version differs |
|---|---|
| `-r` (restraint reference, in every grompp call using `-DPOSRES`) | **Mandatory since GROMACS 2018.** Omitting it is a hard grompp error on 2018+, but older versions may not accept/need it at all -- check the target version's grompp `-h` output. |
| `refcoord-scaling = com` (npt1-npt4) | Needed whenever position restraints + pressure coupling are combined, on any version that supports the option (long-standing, low version risk in itself) -- flagged here because it is easy to forget, not because it is new. Its absence produced a real correctness warning during validation here (Sec. 5), not a cosmetic one. |
| `pcoupl = C-rescale` (npt1-npt3) | **Added in GROMACS 2021.** Older clusters must substitute `Berendsen` for these three equilibration-only stages (never for `npt4`/production -- see below). |
| `pcoupl = Parrinello-Rahman` (npt4, production) | Long-standing, low version risk. Note it is deliberately *not* combined with any active position restraints (npt4 has no `-DPOSRES`) -- GROMACS otherwise emits a "can lead to instabilities" note when Parrinello-Rahman and restraints are combined. |
| `cutoff-scheme = Verlet` | Mandatory on GROMACS 2020+ (the older "group" scheme was removed); available and recommended since 4.6. Low risk either direction, listed for completeness. |
| (removed) `ns_type` | Was in an earlier draft of these files; GROMACS 2026 silently ignores it as obsolete. Removed entirely rather than left in, since older GROMACS may still expect/use it and a stale value could matter there -- if targeting a pre-2018-ish GROMACS, check whether `ns_type = grid` needs to be re-added. |

If in doubt, run `gmx grompp` once per stage on the cluster before submitting
the full job (exactly as done here in Sec. 12) -- it is fast and will surface
any of the above as an explicit error or warning rather than a silent
behaviour change.

## 4. Cofactor parameters -- method used (Step 4 requirement)

**Route taken: published AMBER parameter set**, not a GAFF2 fallback.

Source: `dat/contrib/NADH_and_NAD+/` shipped with AmberTools 24.8 (Ross
Walker, RESP charges adapted from the CHARMM parameters of Pavelites et al.,
*J. Comput. Chem.* 1997, 18, 221; ported to AMBER FF94/FF99 by Walker et al.,
*J. Phys. Chem. B* 2002, 106, 11658). This ships two `.lib`/`frcmod` pairs
(oxidized "NDP" unit, reduced "NAD" unit) using generic sequential atom names
(`P1`, `O1`, `C1`, ...), **not** our PDB's standard chemical-component names
(`PA`, `O1A`, `C5B`, ...).

The two naming schemes were mapped **rigorously, not by inspection**: bond
connectivity was extracted from both the `.lib` file's own connectivity table
and from our `cofactor.pdb` coordinates (distance-based bond perception), and
matched via graph isomorphism (networkx `GraphMatcher`, element-typed nodes).
This gave a unique mapping for every heavy atom except the two chemically
equivalent non-bridging phosphate oxygens per phosphate group (identical
AMBER type and charge either way, so the ambiguity is inconsequential). The
renamed libraries (`NAD.lib`, `NAI.lib` in `_build/cofactor_params/`) were
then verified to cover all 44 heavy-atom names actually present in every
system's `cofactor.pdb` (9PFL, 9PFM, 8CVN), with zero misses.

Net charge, verified by summing the library's own partial charges (not
assumed): **NAD+ = -1.000102, NADH = -2.000000**, matching the physiological
target from `PREP_NOTES.md` almost exactly (residual ~1e-4 e is normal
RESP-fit rounding, not a bug).

## 5. Per-system build summary (Step 5/6 requirement)

| System | Cofactor | Pre-neutralization charge | Post charge (0.15 M NaCl) | Na+ / Cl- | Waters | Final atom count |
|---|---|---|---|---|---|---|
| 9PFL_DHTI | NAD+ (-1) | -6.001103 | -0.001103 | 32 / 26 | 9515 | **32,448** |
| 9PFM_DHTI | NAD+ (-1) | -7.001103 | -0.001103 | 36 / 29 | 10627 | **36,016** |
| 8CVN_DHTI | NADH (-2) | -7.001001 | -0.001001 | 35 / 28 | 10198 | **34,694** |

All three pre-neutralization charges are internally consistent with the
cofactor charge used (subtracting the cofactor's own -1/-2 leaves the
protein's own ionizable-residue charge, which is the expected physiological
baseline for each construct) -- confirmed, not assumed; per the task
instructions this was checked before proceeding.

TIP3P water box: cubic, >=10 A padding via `tleap solvatebox ... 10.0`.

**AMBER -> GROMACS conversion (acpype), verified side by side:**

| System | AMBER natom | GROMACS natom | AMBER total charge | GROMACS total charge |
|---|---|---|---|---|
| 9PFL_DHTI | 32448 | 32448 | -0.0011031625 | 1.15e-14 (~0) |
| 9PFM_DHTI | 36016 | 36016 | -0.0011031630 | 1.19e-14 (~0) |
| 8CVN_DHTI | 34694 | 34694 | -0.0010011564 | 1.10e-14 (~0) |

Atom counts match exactly in all three systems. Charges do **not** match to
the last digit: acpype explicitly rebalances/redistributes the tiny RESP/BCC
rounding residual (~0.001 e, spread over 30000+ atoms, ~3e-8 e/atom) so the
GROMACS topology is exactly neutral. This is a deliberate, documented acpype
behaviour, not data loss, and is far below any physically meaningful
threshold -- noted here for full transparency, as requested.

The original AMBER `prmtop`/`inpcrd` are kept in each system's `amber/`
folder as the fallback, per instructions.

**Ion-ordering fix (found during validation, not anticipated in the original
plan):** tleap's `addIonsRand` inserts Na+/Cl- in interleaved order
(alternating, not grouped by type). GROMACS's `.top` `[ molecules ]` block
requires same-type molecules to be listed contiguously. acpype's conversion
preserved tleap's interleaved order in the `.gro`, which silently mismatches
the block-contiguous order implied by `[ molecules ]` -- `gmx grompp` flagged
this via atom-name-mismatch warnings. Fixed by reordering the (already
contiguous, ion-only) block of each `.gro` file so all Na+ precede all Cl-,
matching the topology's declared order. Since same-type ions are physically
indistinguishable, this is a pure bookkeeping fix with zero physical effect;
`.gro.bak_unordered_ions` backups of the pre-fix files are kept alongside.

## 6. Ligand (DHT-I) parameterization -- risk assessment (Step 3 requirement)

GAFF2 + AM1-BCC via antechamber/sqm from `ligand.sdf` (C18H14O3, 35 atoms,
net charge 0; SQM geometry converged). Parameterized **once**, from the 9PFL
docked pose, and reused identically (same atom names, types, charges) for all
three systems -- the molecule and its likely charge distribution are the
same in all three; only starting coordinates differ per docked pose. This is
standard practice and avoids introducing artificial charge-derivation noise
between receptors when comparing binding.

**Quinone/aromatic typing (the main flagged scientific risk):** the two
quinone carbonyls (C14=O1, C15=O2) are typed as standard sp2 `c`/`o`, with
**exact, non-guessed** GAFF2 bond/angle parameters. The quinone ring carbons
conjugated to them (C12, C13) are typed `cc`/`cd` (GAFF2's non-aromatic
conjugated-ring pair) rather than `ca` (aromatic) -- this is chemically
correct: a quinone ring bearing two exocyclic C=O groups is not aromatic,
and the *separately* fused benzo ring (10 carbons, all `ca`) is correctly
recognized as aromatic.

**Every parameter `parmchk2` had to guess (non-zero penalty score), reported
in full:**

| Torsion | Penalty | Note |
|---|---|---|
| `ca-ca-cc-cd` | 223 | ring-fusion torsion (aromatic ring <-> quinone ring) |
| `ca-ca-cc-os` | 232 | ring-fusion torsion (near furan-oxygen attachment) |
| `ca-cc-os-c5` | 292 | furan-ring torsion at the fusion point |
| `cd-cc-os-c5` | 319 (highest in file) | furan-ring torsion at the fusion point |
| ~15 further dihedrals | 0 (trivial) | saturated dihydrofuran ring torsions, negligible risk |
| 3 improper torsions | 6 each | generic aromatic/carbonyl planarity defaults, ubiquitous and low-risk |

No `ATTN`-level (unassignable) parameters were reported anywhere.

**Risk assessment:** the four higher-penalty dihedrals are all torsions
*within a fused polycyclic ring system* -- their actual conformational
freedom is constrained by ring closure geometry regardless of the exact
torsional barrier height, so a borrowed/approximate barrier has limited
practical effect on equilibrium geometry or sampling. This is a normal
outcome for any non-standard fused-ring natural product parameterized with
GAFF2 and is not, in itself, a sign of a bad parameterization -- but it is
reported here in full so it can be judged independently rather than taken on
faith.

## 7. Cofactor parameter risk flag -- C7N=O7N amide bond (found during local validation)

`gmx grompp` flagged the nicotinamide ring's amide carbonyl bond (C7N=O7N,
present identically in NAD+ and NADH) as vibrating fast for a 2 fs timestep
under h-bonds-only constraints (estimated period ~19 fs, only marginally
above the conservative "period > 10x timestep" guideline).

Investigated in full: this bond's force constant (860 kcal/mol/Angstrom^2,
from the published `frcmod.NAD`/`frcmod.NAI`, **not** a GAFF2 value) is
~1.5x stiffer than the ~570-590 kcal/mol/Angstrom^2 typical of AMBER-family
amide/ketone carbonyls (including DTI's own quinone carbonyls, parameterized
independently above) -- by k~v^2 this implies a stretch frequency around
2050 cm^-1, well outside the normal amide I range (1630-1700 cm^-1). This
appears to be a genuine characteristic of the original 1997 CHARMM-derived
NICH parameterization (plausibly fit to raw/lightly-scaled QM Hessian data
for spectroscopic accuracy rather than empirically softened for classical MD
stability); it is **not** an artifact introduced by this pipeline -- the
value was verified to pass through tleap -> acpype -> GROMACS unaltered
(AMBER 860 kcal/mol/A^2 <-> GROMACS 7.1965e5 kJ/mol/nm^2 cross-checks exactly
via the standard AMBER/GROMACS bonded-term convention factor of 2).

**Empirical stability check performed on all three systems** (9PFL first;
9PFM and 8CVN subsequently extended to match): in every system, the EM
max-residual-force atom throughout minimisation was consistently this same
amide carbon (C7N; atom index 3953 in 9PFL, 4004 in 9PFM, 3970 in 8CVN) --
direct corroboration, reproduced independently three times, that this bond
carries above-average strain regardless of which receptor/pose it's in. A
10 ps unrestrained, freshly-thermalized test at dt=2 fs completed cleanly in
all three (no LINCS failures, no NaN/blow-up):

| System | Temperature (K) | C7N=O7N bond length (nm, eqm 0.1230) |
|---|---|---|
| 9PFL_DHTI | 298.2 +/- 11.4 | 0.12295 +/- 0.00218 |
| 9PFM_DHTI | 298.4 +/- 12.8 | 0.12297 +/- 0.00158 |
| 8CVN_DHTI | 298.4 +/- 11.5 | 0.12278 +/- 0.00156 |

All three sit right at the bond's equilibrium length with normal thermal
fluctuation and no drift -- the same healthy pattern independent of cofactor
oxidation state (NAD+ in 9PFL/9PFM vs NADH in 8CVN) or receptor structure.

**Recommendation: kept dt=2 fs / constraints=h-bonds as specified**, on the
strength of this empirical evidence, but this should be treated as a
monitored limitation, not a closed question -- a 10 ps window cannot rule out
rare failure over 100 ns. **When running production, watch total-energy
drift and this specific bond length (atoms named C7N/O7N in every system) in
the first few ns.** If instability appears, the fallback is
`constraints = all-bonds` (constrains all bonds, not just X-H) at the cost of
removing some heavy-atom bond flexibility system-wide.

## 8. Position restraints

Position restraints (NVT and the 4-stage NPT release) apply to **protein +
ligand (DTI) heavy atoms only** -- the cofactor is deliberately excluded, per
the task specification. This required custom restraint generation: acpype's
own auto-generated `posre_<SYSTEM>.itp` covers the *entire* solute (protein +
cofactor + ligand), which is broader than requested, so it was regenerated
from element/residue information via ParmEd (not name heuristics) to cover
exactly protein+ligand heavy atoms, and the topology's `#ifdef POSRES`
include (which acpype does not wire in automatically) was added by hand.

Restraint force constants are parameterized via the standard GROMACS
`POSRES_FC` cpp-macro pattern, not hardcoded, so a single `posre_<SYSTEM>.itp`
per system serves the full 4-stage gradual release:

| Stage | mdp | Duration | POSRES_FC (kJ/mol/nm^2) | Barostat |
|---|---|---|---|---|
| NVT | `nvt.mdp` | 100 ps | 1000 | (NVT, no barostat) |
| NPT 1 | `npt1.mdp` | 250 ps | 1000 | C-rescale |
| NPT 2 | `npt2.mdp` | 250 ps | 500 | C-rescale |
| NPT 3 | `npt3.mdp` | 250 ps | 200 | C-rescale |
| NPT 4 | `npt4.mdp` | 250 ps | 0 (no `-DPOSRES` at all) | Parrinello-Rahman |
| Production | `md.mdp` | 100 ns | (no restraints) | Parrinello-Rahman |

## 9. Exact command order to run at the cluster

Per system (repeat for `9PFL_DHTI`, `9PFM_DHTI`, `8CVN_DHTI`), from
`_build/<SYSTEM>/gromacs/`:

```bash
TOP=<SYSTEM>.top
GRO=<SYSTEM>.gro
NDX=index.ndx          # already built; see Sec. 10 if regenerating from scratch
MDP=<path to run_inputs/mdp>

# 1. Energy minimisation (no restraints, no index needed)
gmx grompp -f $MDP/em.mdp -c $GRO -p $TOP -o em.tpr -maxwarn 1
gmx mdrun  -deffnm em <GPU flags>

# 2. NVT (100 ps, restrained) -- note -r is mandatory (GROMACS >=2018)
gmx grompp -f $MDP/nvt.mdp -c em.gro -r em.gro -p $TOP -n $NDX -o nvt.tpr -maxwarn 1
gmx mdrun  -deffnm nvt <GPU flags>

# 3. NPT, 4-stage gradual restraint release (250 ps each, 1 ns total)
gmx grompp -f $MDP/npt1.mdp -c nvt.gro -r nvt.gro -t nvt.cpt -p $TOP -n $NDX -o npt1.tpr -maxwarn 1
gmx mdrun  -deffnm npt1 <GPU flags>
gmx grompp -f $MDP/npt2.mdp -c npt1.gro -r npt1.gro -t npt1.cpt -p $TOP -n $NDX -o npt2.tpr -maxwarn 1
gmx mdrun  -deffnm npt2 <GPU flags>
gmx grompp -f $MDP/npt3.mdp -c npt2.gro -r npt2.gro -t npt2.cpt -p $TOP -n $NDX -o npt3.tpr -maxwarn 1
gmx mdrun  -deffnm npt3 <GPU flags>
gmx grompp -f $MDP/npt4.mdp -c npt3.gro -t npt3.cpt -p $TOP -n $NDX -o npt4.tpr -maxwarn 1   # no -r: no POSRES in npt4
gmx mdrun  -deffnm npt4 <GPU flags>

# 4. Production (100 ns)
gmx grompp -f $MDP/md.mdp -c npt4.gro -t npt4.cpt -p $TOP -n $NDX -o md.tpr -maxwarn 1
gmx mdrun  -deffnm md <GPU flags>
```

`<GPU flags>` = `-nb gpu -pme gpu -bonded gpu -update gpu -ntomp <cpus per task>`
(see `run_inputs/slurm/submit_template.sh`, which wraps exactly this
sequence). All of the above were validated to `grompp` cleanly (0 warnings)
for all three systems on this machine; only 9PFL was additionally minimised
and run for a short stability test (Step 8 scope was "9PFL only" for actual
integration).

## 9a. Running independent replicas

**The sequence in Sec. 9 as written is for one replica.** Running it three
times unmodified does **not** give three independent trajectories: every
stage writes fixed filenames (`em.tpr`, `nvt.gro`, ...) into a single
directory, so three unmodified copies of that sequence pointed at the same
place will overwrite each other's output (sequential submission) or race on
the same files (concurrent submission). This is fixed in
`submit_template.sh`, not by editing Sec. 9's file layout.

**Where replicas actually diverge:** EM (steepest descent, no velocities) is
deterministic and identical across replicas of the same system by
construction -- that's expected, not a bug. Divergence starts at **NVT**,
where `gen_vel = yes` assigns each atom's initial velocity from a Maxwell
distribution keyed by `gen_seed`. Every stage after NVT uses
`continuation = yes` / `gen_vel = no` and inherits velocities via `-t
<stage>.cpt` from the stage before it, so one different NVT seed is
sufficient to make the entire rest of the chain -- all four NPT stages and
the full 100 ns production run -- an independently-evolving trajectory.

`nvt.mdp` as delivered has `gen_seed = -1`, which tells `grompp` to draw a
fresh pseudo-random seed itself on every invocation -- verified here by
running `grompp` three times back to back and confirming three different
auto-generated seeds each time (1073436654, -360467, 1593835518). That alone
is enough to avoid identical replicas *if* each replica gets its own
`grompp` call into its own directory. `submit_template.sh` goes one step
further and uses **explicit, reproducible seeds** instead of relying on that
implicit randomness: `seed = 100000 + REPLICA` (replica 1 -> 100001, replica
2 -> 100002, replica 3 -> 100003, ...), generated into a `nvt_replica.mdp`
copy at submission time. This is worth having on top of the auto-random
default because it is citable in a methods section, is not dependent on
whatever entropy source a different GROMACS build/platform happens to use,
and removes any possibility of a user accidentally reusing one `nvt.tpr`
across "replicas" (which would silently produce identical trajectories).

**Verified locally** (`grompp` only, no `mdrun` -- three separate seeds
produce three separate `.tpr` files whose baked-in initial velocities were
confirmed to differ atom-by-atom, e.g. atom 0's velocity for replicas 1/2/3:
`(-0.281, -0.037, 0.030)` / `(0.898, 0.156, -0.373)` / `(0.228, 0.125,
0.461)` nm/ps -- genuinely different, not a formatting artifact).

**Directory layout per replica** (created automatically by the template, not
something to set up by hand):

```
_build/<SYSTEM>/
  gromacs/                  <- shared, READ-ONLY inputs (top/gro/posre/index)
                                never written to by any replica
  runs/
    replica1/  em.*  nvt.*  nvt_replica.mdp  npt1-4.*  md.*
    replica2/  (same file names, fully independent)
    replica3/  (same file names, fully independent)
```

**To launch 3 replicas of all 3 systems** (9 submissions total), fill in the
template's placeholders once (Sec. 11) and then loop over both `SYSTEM` and
`REPLICA` rather than hand-editing the file nine times, e.g.:

```bash
for SYSTEM in 9PFL_DHTI 9PFM_DHTI 8CVN_DHTI; do
  for REPLICA in 1 2 3; do
    sed -e "s/<SYSTEM>/${SYSTEM}/g" -e "s/<REPLICA>/${REPLICA}/g" \
      run_inputs/slurm/submit_template.sh > submit_${SYSTEM}_rep${REPLICA}.sh
    sbatch submit_${SYSTEM}_rep${REPLICA}.sh
  done
done
```

(Shown for completeness -- not run here, since this machine has no cluster
access and nothing should be queued from it.)

## 10. Index file

Each system's `gromacs/index.ndx` already contains two custom groups used by
every `tc-grps` line in the .mdp files: `Protein_Cofactor_Ligand` and
`Water_and_ions` (needed because the default `gmx make_ndx` "Protein" group
does not include the non-standard NAD/NAI/DTI residues, and separate
temperature-coupling of solute vs. solvent is standard practice). If ever
regenerating from scratch:

```bash
printf '1 | 13 | 14\n17 | 15 | 16\nname 20 Protein_Cofactor_Ligand\nname 21 Water_and_ions\nq\n' \
  | gmx make_ndx -f <SYSTEM>.gro -o index.ndx
```

(Group numbers 1/13/14/15/16/17 = Protein/NAD-or-NAI/DTI/Na+/Cl-/Water in
`gmx make_ndx`'s default listing for these systems -- confirmed identical
across all three before use; re-check with a plain `gmx make_ndx` listing if
rebuilding from a re-converted topology, since group numbering is not
guaranteed stable across GROMACS versions.)

## 11. Pre-flight checklist -- obtain from the lab / cluster admin before submitting

Six things must come from the cluster, not from this package. Get all six
**before** editing the SLURM template -- several of them (GROMACS version,
GPU syntax) determine whether Section 3's compatibility notes apply.

| # | What to obtain | Goes into placeholder | Notes |
|---|---|---|---|
| 1 | Partition/queue name (e.g. `gpu`, `gpu-a100`, `shortq`) | `<PARTITION>` (submit_template.sh line 13) | Ask specifically for the GPU partition if the cluster has more than one queue. |
| 2 | Account/project code | `<ACCOUNT>` (line 14) | Sometimes called "allocation" or "project ID" depending on the scheduler. |
| 3 | Walltime limit for the chosen partition | `<WALLTIME>` (line 19) | **Check this before assuming one script = one job.** 100 ns will very likely exceed a single walltime block on shared GPU partitions -- see the checkpoint/requeue note below. |
| 4 | Exact `module load` command for GROMACS (or conda/singularity equivalent) | `<GROMACS_MODULE>` (line 32) | Ask for the *GPU-enabled* module specifically -- some clusters have separate CPU-only and GPU-enabled GROMACS modules with similar names. |
| 5 | **GROMACS version behind that module** | -- (informs whether Sec. 3's table applies) | Run `module load <name> && gmx --version` once interactively if possible, before the first real submission. If it is not 2026.0, work through the Sec. 3 compatibility table item by item first. |
| 6 | The scheduler's GPU request syntax | `<NGPUS>` / `--gres=gpu:<NGPUS>` line (line 18) | This template assumes SLURM `--gres=gpu:N`. Some SLURM clusters instead use `--gpus=N`, `--gpus-per-task=N`, or a constraint-based syntax (`--constraint=gpu`) -- confirm which one the target cluster actually requires; using the wrong one typically fails at submission, not at runtime, so it is a cheap thing to get wrong and easy to check in advance. |

Everything else that needs filling in (paths, thread counts, system name,
email) is mechanical rather than lab-dependent:

- `<NCPUS>` -- CPUs per task (matched to the GPU allocation's usual CPU ratio).
- `<EMAIL>` -- for `--mail-user`.
- `<ABSOLUTE_PATH_TO>` -- one occurrence (`PKG`, the path to wherever this
  `md_15pgdh/` package ends up living on the cluster filesystem); `MDPDIR`
  and `INPUTDIR` are derived from it automatically.
- `<SYSTEM>` -- one of `9PFL_DHTI` / `9PFM_DHTI` / `8CVN_DHTI`.
- `<REPLICA>` -- replica number (1, 2, 3, ...). The template runs one
  system, one replica, per submission -- see Sec. 9a for why, and for the
  submission loop covering all systems x all replicas.

**Walltime/checkpoint note:** 100 ns at 2 fs is 50,000,000 steps; on most
single-GPU allocations this will exceed a single walltime block. The template
runs the full em->nvt->npt->production chain in one script for clarity --
split the production step into a separate checkpoint-and-requeue job if the
cluster enforces short walltimes (the commented `-cpi md.cpt` resume line at
the bottom of the template shows the resume syntax).

## 12. Local CPU validation results (Step 8)

All 3 systems, all 7 stages: `gmx grompp` succeeded with **0 WARNINGs**
(informational NOTEs only: Verlet rlist redetermination, COM-motion-with-
restraints [GROMACS: "usually negligible"], and the C7N/O7N note discussed in
Sec. 7). Full logs are in each system's `_build/<SYSTEM>/validation/`.

EM + 10 ps unrestrained stability test (not intended as production data;
originally scoped to 9PFL only, subsequently extended to all three systems):

| System | EM steps to converge | Minimised Potential Energy (kJ/mol) | Max-force atom |
|---|---|---|---|
| 9PFL_DHTI | 850 | -4.70207e+05 | 3953 (C7N) |
| 9PFM_DHTI | 1319 | -5.35245e+05 | 4004 (C7N) |
| 8CVN_DHTI | 975 | -5.05580e+05 | 3970 (C7N) |

All three converged to Fmax < 1000 kJ/mol/nm with no grompp warnings. All
three passed the 10 ps unrestrained stability test with no integration
failures; temperature and C7N=O7N bond-length results are in the table in
Sec. 7.
