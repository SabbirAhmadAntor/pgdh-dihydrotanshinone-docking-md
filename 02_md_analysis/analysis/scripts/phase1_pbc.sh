#!/bin/bash
set -e
SYSTEM=$1
source /home/antor/miniconda3/etc/profile.d/conda.sh
conda activate gromacs
cd /home/antor/Downloads/md_15pgdh/$SYSTEM/gromacs
OUT=~/md_15pgdh_analysis/$SYSTEM/01_pbc
mkdir -p $OUT

echo "[$SYSTEM] Step 1: pbc mol + center"
printf "1\n0\n" | gmx trjconv -s md.tpr -f md.xtc -o $OUT/md_mol_center.xtc -pbc mol -center > $OUT/log_step1.txt 2>&1

echo "[$SYSTEM] Step 2: nojump on top of centered trajectory"
printf "0\n" | gmx trjconv -s md.tpr -f $OUT/md_mol_center.xtc -o $OUT/md_nojump.xtc -pbc nojump > $OUT/log_step2.txt 2>&1

echo "[$SYSTEM] Ligand COM: raw vs corrected, for jump verification"
printf "14\n" | gmx traj -s md.tpr -f md.xtc -n index.ndx -com -ox $OUT/ligand_com_raw.xvg > $OUT/log_com_raw.txt 2>&1
printf "14\n" | gmx traj -s md.tpr -f $OUT/md_nojump.xtc -n index.ndx -com -ox $OUT/ligand_com_corrected.xvg > $OUT/log_com_corrected.txt 2>&1

echo "[$SYSTEM] Phase 1 done"
