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

echo "[$SYSTEM] Full-protein residue contact-occupancy scan (4A heavy-atom cutoff)"
gmx select -s md.tpr -f $TRAJ -n $NDX \
  -select "group \"Protein-H\" and same residue as within 0.4 of group \"DTI_heavy\"" \
  -seltype res_com -of $OUT/residue_contact_occupancy.xvg > $OUT/log_select.txt 2>&1

echo "[$SYSTEM] DSSP secondary structure"
gmx dssp -s md.tpr -f $TRAJ -n $NDX -sel Protein -o $OUT/dssp.dat -num $OUT/dssp_counts.xvg > $OUT/log_dssp.txt 2>&1

echo "[$SYSTEM] Phase 5b done"
