================================================================
MD PRODUCTION VALIDATION — STANDARD OPERATING PROCEDURE
================================================================
Reusable checklist for validating a completed GROMACS production
run (md.xtc / md.edr / md.tpr). Run this after every production
MD stage, for every system (9PFL_DHTI, 8CVN_DHTI, 9PFM_DHTI, etc.)

Run all commands from inside the system's gromacs/ working
directory, e.g.:
  cd ~/Downloads/md_15pgdh/<SYSTEM>/gromacs

================================================================
STEP 1: THERMODYNAMIC STABILITY CHECKS
================================================================
Check Temperature, Pressure, and Potential Energy over the whole
trajectory. Confirm each is stable with minimal drift.

--- Temperature ---
gmx energy -f md.edr -o temperature.xvg
  # At the prompt, type: 15
  # Then press Enter (or type 0) to finish selection
  # Expect: average ~300 K (or your target ref_t), drift near 0

--- Pressure ---
gmx energy -f md.edr -o pressure.xvg
  # At the prompt, type: 17
  # Then press Enter (or type 0) to finish
  # Expect: average near 1 bar (or your target ref_p).
  # NOTE: Pressure RMSD will be large (100+ bar) even in a
  # perfectly healthy run — this is normal, instantaneous
  # pressure is inherently noisy. Only the AVERAGE matters.

--- Potential Energy ---
gmx energy -f md.edr -o potential.xvg
  # At the prompt, type: 11
  # Then press Enter (or type 0) to finish
  # Expect: stable average, drift should be a tiny fraction
  # of a percent of the average value (e.g. <0.1%)

================================================================
STEP 2: BACKBONE STRUCTURAL STABILITY (RMSD)
================================================================
gmx rms -s md.tpr -f md.xtc -o rmsd_backbone.xvg
  # Select group for least squares fit  -> 4  (Backbone)
  # Select group for RMSD calculation   -> 4  (Backbone)

Check average/max RMSD:
grep -v "^[#@]" rmsd_backbone.xvg | awk '{sum+=$2; if($2>max) max=$2; count++} END {print "Average RMSD:", sum/count, "nm"; print "Max RMSD:", max, "nm"}'

Check trajectory shape (start vs end — should plateau, not climb):
head -20 rmsd_backbone.xvg
tail -20 rmsd_backbone.xvg

Interpretation guide (folded globular protein, well-behaved run):
  ~0.1–0.3 nm             : excellent, very stable
  ~0.3–0.5 nm             : normal, flexible loops/termini settling
  >0.5–1 nm, still rising : possible instability — investigate

================================================================
STEP 3: PBC CORRECTION (REQUIRED BEFORE LIGAND/COFACTOR ANALYSIS)
================================================================
IMPORTANT: Do this BEFORE calculating ligand or cofactor RMSD.
Raw md.xtc coordinates can show a small molecule "jump" tens of
Angstroms when it wraps across a periodic boundary. This creates
huge false RMSD spikes (seen previously: avg ~1.1 nm, max ~9.9 nm,
with repeated jumps to a near-constant ~6.9-7.0 nm) even when the
ligand never actually moved in real space.

Tried first (NOT sufficient on its own for small-molecule RMSD):
  gmx trjconv -s md.tpr -f md.xtc -o md_noPBC.xtc -pbc mol -center
    # Centering group -> 1 (Protein)
    # Output group     -> 0 (System)
  This makes molecules whole and centers on the protein, but does
  NOT reliably prevent a small ligand from being wrapped into a
  different periodic image independent of the protein — confirmed
  by re-running ligand RMSD and getting IDENTICAL bad numbers.

CORRECT FIX — use -pbc nojump instead:
gmx trjconv -s md.tpr -f md.xtc -o md_nojump.xtc -pbc nojump
  # If prompted for a group -> 0 (System)

This tracks each atom's continuous displacement frame-to-frame
and prevents periodic-image jumps from appearing at all. This is
the version to use for ALL ligand/cofactor RMSD, distance, and
contact analysis going forward.

================================================================
STEP 4: LIGAND / COFACTOR STABILITY (RMSD)
================================================================
Run against the PBC-corrected trajectory (md_nojump.xtc), NOT
the raw md.xtc.

For ligand (DTI):
gmx rms -s md.tpr -f md_nojump.xtc -o rmsd_ligand.xvg
  # Select group for least squares fit -> 4  (Backbone)
  # Select group for RMSD calculation  -> 14 (DTI)

For cofactor (NAD), same idea:
gmx rms -s md.tpr -f md_nojump.xtc -o rmsd_cofactor.xvg
  # Select group for least squares fit -> 4  (Backbone)
  # Select group for RMSD calculation  -> 13 (NAD)

Check average/max RMSD:
grep -v "^[#@]" rmsd_ligand.xvg | awk '{sum+=$2; if($2>max) max=$2; count++} END {print "Average Ligand RMSD:", sum/count, "nm"; print "Max Ligand RMSD:", max, "nm"}'

grep -v "^[#@]" rmsd_cofactor.xvg | awk '{sum+=$2; if($2>max) max=$2; count++} END {print "Average Cofactor RMSD:", sum/count, "nm"; print "Max Cofactor RMSD:", max, "nm"}'

Check for any suspicious remaining jumps (should be none if
-pbc nojump was used correctly):
grep -v "^[#@]" rmsd_ligand.xvg | awk '$2 > 0.5 {print $0}'

Interpretation guide (small molecule bound in a pocket):
  ~0.1–0.3 nm  : stayed snugly bound, minimal repositioning
  ~0.3–0.5 nm  : normal conformational flexibility in pocket
  >0.5 nm and sustained (not a single spike) : possible partial
    unbinding or major pose shift — visualize in PyMOL/VMD

================================================================
STEP 5: PER-RESIDUE FLEXIBILITY (RMSF)
================================================================
gmx rmsf -s md.tpr -f md.xtc -o rmsf.xvg -res
  # Select group -> 3 (C-alpha)

View raw values:
grep -v "^[#@]" rmsf.xvg | head -20

Average / max / which residue is most flexible:
grep -v "^[#@]" rmsf.xvg | awk '{sum+=$2; if($2>max){max=$2; maxres=$1}; count++} END {print "Average RMSF:", sum/count, "nm"; print "Max RMSF:", max, "nm at residue", maxres}'

List any notably flexible residues (edit threshold as needed):
grep -v "^[#@]" rmsf.xvg | awk '$2 > 0.2 {print "Residue", $1, "RMSF:", $2, "nm"}'

Top 10 most flexible residues, ranked (useful to spot real
multi-residue flexible loops vs isolated single-residue blips):
grep -v "^[#@]" rmsf.xvg | sort -k2 -rn | head -10

Interpretation guide:
  Rigid core (helices/sheets)      : ~0.05–0.15 nm typical
  Loops/turns/termini              : ~0.15–0.4 nm, often normal
  A cluster of 3+ ADJACENT elevated
    residues in a structured region : likely a real flexible loop
  A single isolated high residue    : usually not significant
  Last residue number == total residue
    count in system (check grompp
    log "Protein residues" line)    : this is the C-terminus,
                                       expected to be more mobile

================================================================
QUICK REFERENCE — FULL COMMAND SEQUENCE (COPY-PASTE BLOCK)
================================================================
# --- Thermodynamic checks ---
gmx energy -f md.edr -o temperature.xvg   # then: 15, Enter
gmx energy -f md.edr -o pressure.xvg      # then: 17, Enter
gmx energy -f md.edr -o potential.xvg     # then: 11, Enter

# --- Backbone RMSD ---
gmx rms -s md.tpr -f md.xtc -o rmsd_backbone.xvg   # 4, 4

# --- PBC correction (do this before any ligand/cofactor work) ---
gmx trjconv -s md.tpr -f md.xtc -o md_nojump.xtc -pbc nojump   # 0 if prompted

# --- Ligand & cofactor RMSD (on corrected trajectory) ---
gmx rms -s md.tpr -f md_nojump.xtc -o rmsd_ligand.xvg     # 4, 14
gmx rms -s md.tpr -f md_nojump.xtc -o rmsd_cofactor.xvg   # 4, 13

# --- RMSF ---
gmx rmsf -s md.tpr -f md.xtc -o rmsf.xvg -res   # 3

================================================================
NOTES / LESSONS LEARNED
================================================================
- Group numbers (4=Backbone, 13=NAD, 14=DTI, 3=C-alpha, etc.)
  can shift between systems if topology/index composition
  differs. ALWAYS check the printed group list before typing a
  number — don't blindly reuse numbers across systems.
- gmx rms and gmx rmsf do NOT print summary statistics to the
  terminal like gmx energy does — always pull stats from the
  .xvg output file afterward using the awk one-liners above.
- Always do PBC correction (-pbc nojump) BEFORE ligand/cofactor
  RMSD — skipping this step previously produced a false average
  of ~1.1 nm (max ~9.9 nm) for a ligand that was actually stable
  at ~0.10 nm the entire time.
- "Back Off! I just backed up X to #X.1#" messages mean GROMACS
  found an existing file with that name and renamed the OLD one
  — the NEW file is what was just written. If you re-check stats
  and get identical numbers after a supposed fix, double check
  you're not accidentally reading a stale backup or the wrong
  file — verify with `ls -lh` and re-run the actual analysis
  command against the correct fresh output.
================================================================
