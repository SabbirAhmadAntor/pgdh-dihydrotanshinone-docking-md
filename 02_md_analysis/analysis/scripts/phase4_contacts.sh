#!/bin/bash
set -e
SYSTEM=$1
source /home/antor/miniconda3/etc/profile.d/conda.sh
conda activate gromacs
cd /home/antor/Downloads/md_15pgdh/$SYSTEM/gromacs
OUT=~/md_15pgdh_analysis/$SYSTEM/04_contacts
NDX=$OUT/master.ndx
TRAJ=~/md_15pgdh_analysis/$SYSTEM/01_pbc/md_nojump.xtc

declare -A RESGROUP=( [Ser138]=25 [Tyr151]=27 [Lys155]=29 [Phe185]=31 [Tyr217]=33 )

for RES in Ser138 Tyr151 Lys155 Phe185 Tyr217; do
  echo "[$SYSTEM] mindist for $RES vs DTI_heavy"
  printf "${RESGROUP[$RES]}\n22\n" | gmx mindist -s md.tpr -f $TRAJ -n $NDX -od $OUT/mindist_${RES}.xvg > $OUT/log_mindist_${RES}.txt 2>&1
done

echo "[$SYSTEM] hbond-legacy for Ser138 (full residue incl. H) vs DTI (full ligand incl. H)"
printf "24\n14\n" | gmx hbond-legacy -s md.tpr -f $TRAJ -n $NDX -num $OUT/ser138_hbond_num.xvg -r 0.35 -a 30 > $OUT/log_hbond_ser138.txt 2>&1

echo "[$SYSTEM] Phase 4 done"
