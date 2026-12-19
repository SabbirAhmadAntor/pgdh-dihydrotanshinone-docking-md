import sys
from rdkit import Chem
from meeko import MoleculePreparation, PDBQTWriterLegacy

sdf_path = sys.argv[1]
out_path = sys.argv[2]

mol = Chem.MolFromMolFile(sdf_path, removeHs=False)
mol = Chem.AddHs(mol, addCoords=True)

preparator = MoleculePreparation(charge_model="gasteiger")
setups = preparator.prepare(mol)
setup = setups[0]

pdbqt_string, is_ok, err = PDBQTWriterLegacy.write_string(setup)
if not is_ok:
    print("ERROR:", err)
    sys.exit(1)

with open(out_path, "w") as f:
    f.write(pdbqt_string)
print("wrote", out_path)
