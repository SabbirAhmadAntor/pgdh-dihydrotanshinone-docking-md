import math

def load(path, ligand=False):
    out = []
    for line in open(path, encoding='utf-8', errors='replace'):
        line = line.rstrip('\r\n')
        if not line.startswith(('ATOM', 'HETATM')):
            continue
        t = line[77:79].strip() or line[12:16].strip()
        if t in ('HD', 'H'):            # skip hydrogens
            continue
        out.append((line[17:20].strip(), line[22:26].strip(),
                    float(line[30:38]), float(line[38:46]), float(line[46:54])))
    return out

RES = [('Ser138','SER',138), ('Tyr151','TYR',151), ('Lys155','LYS',155),
       ('Phe185','PHE',185), ('Tyr217','TYR',217)]

print(f"{'Structure':<10}" + "".join(f"{r[0]:>10}" for r in RES))
for s in ('9PFL','9PFM','8CVN'):
    rec = load(f'in/{s}/receptor.pdbqt')
    lig = load(f'in/{s}/dhti.pdbqt')
    row = []
    for label, rn, num in RES:
        atoms = [a for a in rec if a[1] == str(num)]
        if not atoms:
            row.append('NO RES'); continue
        found = atoms[0][0]
        if found != rn:
            row.append(f'!{found}'); continue
        d = min(math.dist(a[2:], b[2:]) for a in atoms for b in lig)
        row.append(f'{d:.2f}' if d <= 4.0 else f'({d:.2f})')
    print(f"{s:<10}" + "".join(f"{v:>10}" for v in row))
print("\nParentheses = beyond the 4 Angstrom cutoff, i.e. a dash in Table 5.")
print("!XXX = residue number holds a different residue; stop and tell Claude.")
