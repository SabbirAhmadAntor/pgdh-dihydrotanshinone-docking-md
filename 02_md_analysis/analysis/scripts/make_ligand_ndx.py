import sys
system, c1_idx = sys.argv[1], int(sys.argv[2])
heavy = list(range(c1_idx, c1_idx+21))          # C1..C18,O1,O2,O3
quinone = [c1_idx+6, c1_idx+7, c1_idx+11, c1_idx+12, c1_idx+13, c1_idx+14, c1_idx+15, c1_idx+16]  # C7,C8,C12,C13,C14,O1,C15,O2
out = f"/home/antor/md_15pgdh_analysis/{system}/03_ligand/ligand_groups.ndx"
with open(out, "w") as f:
    f.write("[ DTI_heavy ]\n")
    f.write(" ".join(str(a) for a in heavy) + "\n")
    f.write("[ DTI_quinone ]\n")
    f.write(" ".join(str(a) for a in quinone) + "\n")
print("wrote", out)
