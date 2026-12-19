import sys

protein_pdbqt = sys.argv[1]
cofactor_pdbqt = sys.argv[2]
out_pdbqt = sys.argv[3]
cofactor_resname = sys.argv[4]
cofactor_resnum = int(sys.argv[5])

def parse_pdbqt_atom(line):
    return {
        "name": line[12:16],
        "altloc": line[16],
        "x": float(line[30:38]),
        "y": float(line[38:46]),
        "z": float(line[46:54]),
        "occ": float(line[54:60]),
        "temp": float(line[60:66]),
        "charge": float(line[66:76]),
        "atype": line[76:78].strip(),
    }

def fmt_atom(serial, name, resname, chain, resnum, x, y, z, occ, temp, charge, atype, record="HETATM"):
    name_field = name if len(name) == 4 else f" {name.strip():<3}"
    return (
        f"{record:<6}{serial:>5} {name_field:<4}{'':1}{resname:<3} {chain:1}{resnum:>4}    "
        f"{x:8.3f}{y:8.3f}{z:8.3f}{occ:6.2f}{temp:6.2f}{'':>4}{charge:6.3f} {atype:<2}\n"
    )

protein_lines = open(protein_pdbqt).readlines()
cof_lines = open(cofactor_pdbqt).readlines()
cof_atom_lines = [l for l in cof_lines if l.startswith("ATOM") or l.startswith("HETATM")]

out = []
serial = 0
for l in protein_lines:
    if l.startswith("ATOM") or l.startswith("HETATM"):
        serial += 1
    out.append(l.rstrip("\n") + "\n")

out.append("TER\n")
for l in cof_atom_lines:
    a = parse_pdbqt_atom(l)
    serial += 1
    out.append(fmt_atom(serial, a["name"], cofactor_resname, "A", cofactor_resnum,
                         a["x"], a["y"], a["z"], a["occ"], a["temp"], a["charge"], a["atype"]))
out.append("TER\n")
out.append("END\n")

with open(out_pdbqt, "w") as f:
    f.writelines(out)

natoms = sum(1 for l in out if l.startswith("ATOM") or l.startswith("HETATM"))
print("wrote", out_pdbqt, "total atom lines:", natoms)
