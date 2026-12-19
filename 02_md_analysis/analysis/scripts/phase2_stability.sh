#!/bin/bash
# Reconstructed from ANALYSIS_REPORT.md §11 command reference + xvg header/legend
# provenance-checking on 9PFL_DHTI's existing outputs (energies.xvg terms,
# c7n_o7n_dist.xvg atom pair, ligand_internal_rmsd.xvg fit/calc group,
# quinone_coords.xvg group) — not present as a saved .sh in the original
# session, rebuilt here bit-for-bit from those provenance comments so the
# same convention carries over to the new replicas.
set -e
SYSTEM=$1
source /home/antor/miniconda3/etc/profile.d/conda.sh
conda activate gromacs
cd /home/antor/Downloads/md_15pgdh/$SYSTEM/gromacs
OUT=~/md_15pgdh_analysis/$SYSTEM/02_stability
LIGOUT=~/md_15pgdh_analysis/$SYSTEM/03_ligand
mkdir -p $OUT $LIGOUT

# base system prefix (strip _2 / _3 replica suffix) to pick the right C7N/O7N atom pair
BASE=$(echo $SYSTEM | sed -E 's/_[0-9]+$//')
case $BASE in
  9PFL_DHTI) C7N=3953; O7N=3954 ;;
  9PFM_DHTI) C7N=4004; O7N=4005 ;;
  8CVN_DHTI) C7N=3970; O7N=3971 ;;
  *) echo "unknown system $SYSTEM"; exit 1 ;;
esac

echo "[$SYSTEM] 1. gmx energy: Potential, Total Energy, Temperature, Pressure, Volume, Density"
printf "11\n13\n15\n17\n22\n23\n0\n" | gmx energy -f md.edr -o $OUT/energies.xvg -b 0 > $OUT/log_energy.txt 2>&1

echo "[$SYSTEM] 2. C7N=O7N bond length, full production, raw md.xtc (bonded intramolecular, PBC-safe)"
gmx distance -s md.tpr -f md.xtc -select "atomnr $C7N $O7N" -oall $OUT/c7n_o7n_dist.xvg > $OUT/log_c7n_o7n.txt 2>&1

echo "[$SYSTEM] 3. Ligand internal heavy-atom RMSD (DTI_heavy fit+calc on itself, PBC-corrected traj)"
printf "0\n0\n" | gmx rms -s md.tpr -f ~/md_15pgdh_analysis/$SYSTEM/01_pbc/md_nojump.xtc -n $LIGOUT/ligand_groups.ndx -o $LIGOUT/ligand_internal_rmsd.xvg > $LIGOUT/log_internal_rmsd.txt 2>&1

echo "[$SYSTEM] 4. Quinone ring (8 atoms) coordinates per frame, for planarity calc"
printf "1\n" | gmx traj -s md.tpr -f ~/md_15pgdh_analysis/$SYSTEM/01_pbc/md_nojump.xtc -n $LIGOUT/ligand_groups.ndx -ox $LIGOUT/quinone_coords.xvg > $LIGOUT/log_quinone_coords.txt 2>&1

echo "[$SYSTEM] Phase 2 done"
