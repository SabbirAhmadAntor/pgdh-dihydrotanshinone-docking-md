from rdkit import Chem
from meeko import MoleculePreparation, PDBQTWriterLegacy

mol = Chem.MolFromMolFile("receptor/nad_A_prepared.sdf", removeHs=False)
mol = Chem.AddHs(mol, addCoords=True)

preparator = MoleculePreparation(charge_model="gasteiger")
setups = preparator.prepare(mol)
setup = setups[0]

pdbqt_string, is_ok, err = PDBQTWriterLegacy.write_string(setup)
if not is_ok:
    print("ERROR:", err)
else:
    with open("receptor/nad_A_full.pdbqt", "w") as f:
        f.write(pdbqt_string)
    print("wrote receptor/nad_A_full.pdbqt")
    print(pdbqt_string[:500])
