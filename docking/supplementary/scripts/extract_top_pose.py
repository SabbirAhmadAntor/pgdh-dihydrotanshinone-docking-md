import sys

pdbqt_path = sys.argv[1]
out_path = sys.argv[2]

lines = open(pdbqt_path).readlines()
out = []
in_model1 = False
started = False
for line in lines:
    if line.startswith("MODEL"):
        model_num = int(line.split()[1])
        in_model1 = (model_num == 1)
        started = True
        continue
    if line.startswith("ENDMDL"):
        if in_model1:
            break
        continue
    if started and not in_model1:
        continue
    if line.startswith("ATOM") or line.startswith("HETATM"):
        out.append(line)

with open(out_path, "w") as f:
    f.writelines(out)
    f.write("END\n")
print("wrote", out_path, "atoms:", len(out))
