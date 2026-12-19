import sys
import time
import requests

name = sys.argv[1]
outstem = sys.argv[2]

base = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"

def get(url, **kw):
    for attempt in range(5):
        r = requests.get(url, timeout=30, **kw)
        if r.status_code == 200:
            return r
        time.sleep(1.5)
    r.raise_for_status()

# 1. resolve name -> CID + properties
prop_url = f"{base}/compound/name/{name}/property/MolecularFormula,MolecularWeight,IUPACName,CanonicalSMILES,IsomericSMILES/JSON"
r = get(prop_url)
data = r.json()["PropertyTable"]["Properties"][0]
cid = data["CID"]
print("CID:", cid)
print("Formula:", data["MolecularFormula"])
print("MW:", data["MolecularWeight"])
print("IUPAC name:", data.get("IUPACName"))
print("Isomeric SMILES:", data.get("IsomericSMILES"))

with open(f"{outstem}_pubchem_info.txt", "w", encoding="utf-8") as f:
    for k, v in data.items():
        f.write(f"{k}: {v}\n")

# 2. try 3D SDF first, fallback to 2D
sdf3d_url = f"{base}/compound/cid/{cid}/SDF?record_type=3d"
r = requests.get(sdf3d_url, timeout=30)
if r.status_code == 200 and r.text.strip():
    with open(f"{outstem}_3d.sdf", "wb") as f:
        f.write(r.content)
    print("wrote 3D SDF from PubChem")
else:
    print("3D SDF not available (status", r.status_code, "), fetching 2D")
    sdf2d_url = f"{base}/compound/cid/{cid}/SDF"
    r2 = get(sdf2d_url)
    with open(f"{outstem}_2d.sdf", "wb") as f:
        f.write(r2.content)
    print("wrote 2D SDF from PubChem")
