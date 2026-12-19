#!/bin/bash
set -e
SYSTEM=$1
source /home/antor/miniconda3/etc/profile.d/conda.sh
conda activate gromacs
cd /home/antor/Downloads/md_15pgdh/$SYSTEM/gromacs
OUT=~/md_15pgdh_analysis/$SYSTEM/05_protein
mkdir -p $OUT
NDX=~/md_15pgdh_analysis/$SYSTEM/04_contacts/master.ndx
TRAJ=~/md_15pgdh_analysis/$SYSTEM/01_pbc/md_nojump.xtc

echo "[$SYSTEM] 1. Protein backbone RMSD (fit=calc=Backbone)"
printf "4\n4\n" | gmx rms -s md.tpr -f $TRAJ -n $NDX -o $OUT/backbone_rmsd.xvg > $OUT/log_rmsd.txt 2>&1

echo "[$SYSTEM] 2. Per-residue RMSF (C-alpha, fit+calc both on C-alpha per gmx rmsf convention)"
printf "3\n" | gmx rmsf -s md.tpr -f $TRAJ -n $NDX -res -fit -o $OUT/rmsf_peratom.xvg -oq $OUT/rmsf_bfac.pdb > $OUT/log_rmsf.txt 2>&1

echo "[$SYSTEM] 3. Radius of gyration (Protein)"
printf "1\n" | gmx gyrate -s md.tpr -f $TRAJ -n $NDX -o $OUT/gyrate.xvg > $OUT/log_gyrate.txt 2>&1

echo "[$SYSTEM] Phase 5 done"
