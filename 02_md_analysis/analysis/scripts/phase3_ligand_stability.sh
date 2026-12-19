#!/bin/bash
set -e
SYSTEM=$1
source /home/antor/miniconda3/etc/profile.d/conda.sh
conda activate gromacs
cd /home/antor/Downloads/md_15pgdh/$SYSTEM/gromacs
OUT=~/md_15pgdh_analysis/$SYSTEM/03_ligand
NDX_LIG=$OUT/ligand_groups.ndx
TRAJ=~/md_15pgdh_analysis/$SYSTEM/01_pbc/md_nojump.xtc

# combine system index.ndx and ligand_groups.ndx into one ndx for convenience
cat index.ndx $NDX_LIG > $OUT/combined.ndx

echo "[$SYSTEM] 1. Ligand heavy-atom RMSD, fit on protein Backbone, calc on DTI heavy atoms"
printf "4\n22\n" | gmx rms -s md.tpr -f $TRAJ -n $OUT/combined.ndx -o $OUT/ligand_rmsd_pocketframe.xvg > $OUT/log_rmsd_pocket.txt 2>&1

echo "[$SYSTEM] 2. Backbone-fitted trajectory for COM displacement measurement"
printf "4\n0\n" | gmx trjconv -s md.tpr -f $TRAJ -n index.ndx -fit rot+trans -o $OUT/md_fit_backbone.xtc > $OUT/log_fit.txt 2>&1

echo "[$SYSTEM] 3. Ligand COM on backbone-fitted trajectory"
printf "22\n" | gmx traj -s md.tpr -f $OUT/md_fit_backbone.xtc -n $OUT/combined.ndx -com -ox $OUT/ligand_com_pocketframe.xvg > $OUT/log_com_pocket.txt 2>&1

echo "[$SYSTEM] 4. Ligand-protein minimum heavy-atom distance"
printf "2\n22\n" | gmx mindist -s md.tpr -f $TRAJ -n $OUT/combined.ndx -od $OUT/ligand_protein_mindist.xvg > $OUT/log_mindist.txt 2>&1

echo "[$SYSTEM] Phase 3 done"
