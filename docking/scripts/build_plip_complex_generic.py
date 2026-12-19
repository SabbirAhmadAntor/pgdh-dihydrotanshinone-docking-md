import sys

protein_pdb = sys.argv[1]
cofactor_pdb = sys.argv[2]
cofactor_resname = sys.argv[3]
cofactor_resnum = int(sys.argv[4])
ligand_pdb = sys.argv[5]
out_pdb = sys.argv[6]
lig_resname = sys.argv[7] if len(sys.argv) > 7 else "LIG"

def atom_lines(path):
    return [l for l in open(path) if l.startswith("ATOM") or l.startswith("HETATM")]

def fmt_atom(record, serial, name, resname, chain, resnum, rest_from_col31):
    return f"{record:<6}{serial:>5} {name}{'':1}{resname:<3} {chain:1}{resnum:>4}    {rest_from_col31}"

prot_lines = atom_lines(protein_pdb)
cof_lines = atom_lines(cofactor_pdb)
lig_lines = atom_lines(ligand_pdb)

out = []
serial = 0

for l in prot_lines:
    serial += 1
    name = l[12:16]
    resname = l[17:20].strip()
    resnum = int(l[22:26])
    out.append(fmt_atom("ATOM", serial, name, resname, "A", resnum, l[30:]))
out.append("TER\n")

for l in cof_lines:
    serial += 1
    name = l[12:16]
    out.append(fmt_atom("HETATM", serial, name, cofactor_resname, "A", cofactor_resnum, l[30:]))
out.append("TER\n")

for l in lig_lines:
    serial += 1
    name = l[12:16]
    out.append(fmt_atom("HETATM", serial, name, lig_resname, "X", 900, l[30:]))
out.append("TER\n")
out.append("END\n")

with open(out_pdb, "w") as f:
    f.writelines(out)
print("wrote", out_pdb, "total atoms:", serial)
