import sys
import gemmi

cif_path = sys.argv[1]
chain_name = sys.argv[2]
cofactor_resname = sys.argv[3]
ligand_resname = sys.argv[4]
out_dir = sys.argv[5]

st = gemmi.read_structure(cif_path)
st.setup_entities()
model = st[0]

STANDARD_AA = {
    "ALA","ARG","ASN","ASP","CYS","GLN","GLU","GLY","HIS","ILE",
    "LEU","LYS","MET","PHE","PRO","SER","THR","TRP","TYR","VAL",
    "MSE","SEC","PYL"
}

def write_selected(out_path, chain_filter, res_filter):
    doc_st = gemmi.Structure()
    doc_st.name = st.name
    doc_st.cell = st.cell
    doc_st.spacegroup_hm = st.spacegroup_hm
    m2 = gemmi.Model(model.num)
    for chain in model:
        if chain_filter and chain.name not in chain_filter:
            continue
        c2 = gemmi.Chain(chain.name)
        for res in chain:
            if not res_filter(res):
                continue
            c2.add_residue(res)
        if len(c2) > 0:
            m2.add_chain(c2)
    doc_st.add_model(m2)
    doc_st.setup_entities()
    doc_st.write_pdb(out_path)
    print("wrote", out_path)

write_selected(
    f"{out_dir}/protein_{chain_name}.pdb",
    {chain_name},
    lambda r: r.name in STANDARD_AA,
)

write_selected(
    f"{out_dir}/cofactor_{chain_name}.pdb",
    {chain_name},
    lambda r: r.name == cofactor_resname,
)

write_selected(
    f"{out_dir}/crystal_ligand_{chain_name}.pdb",
    {chain_name},
    lambda r: r.name == ligand_resname,
)

print("Done.")
