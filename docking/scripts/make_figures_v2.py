import os
import sys
sys.path.insert(0, "scripts")
from figlib_v2 import (
    cmd, common_style, fix_camera, calibrate_projection,
    compose_with_margin_labels,
)

os.makedirs("figures", exist_ok=True)

KEY_LABELS = {138: "Ser138", 151: "Tyr151", 155: "Lys155", 185: "Phe185", 217: "Tyr217"}
W, H, DPI = 1800, 1400, 300


def draw_contact_dash(name, sel1, sel2):
    """Draw the dashed contact line positionally (closest atom pair); the
    numeric label PyMOL would generate is always hidden -- displayed
    distances come from the results table, not a fresh measurement."""
    import numpy as np
    m1 = cmd.get_model(sel1)
    m2 = cmd.get_model(sel2)
    best = None
    for a1 in m1.atom:
        for a2 in m2.atom:
            d = np.linalg.norm(np.array(a1.coord) - np.array(a2.coord))
            if best is None or d < best[0]:
                best = (d, a1.id, a2.id)
    _, id1, id2 = best
    cmd.distance(name, f"id {id1} and ({sel1})", f"id {id2} and ({sel2})")
    cmd.hide("labels", name)


def residue_ca_pos(chain, resi, scope=""):
    scope_prefix = f"({scope}) and " if scope else ""
    return cmd.get_atom_coords(f"{scope_prefix}chain {chain} and resi {resi} and name CA and polymer")


# ===========================================================================
# Figure 1: 9PFL empty pocket -- NAD + all 5 flagged residues, no ligand
# ===========================================================================
cmd.reinitialize()
common_style()
cmd.load("receptor/protein_A_prep.pdb", "prot")
cmd.load("receptor/nad_A_withH.pdb", "nad")
cmd.hide("everything")

core_sel = "nad or (prot and resi 138+151+155+185+217)"
fix_camera(core_sel, buffer=4)
project = calibrate_projection(W, H)

cmd.hide("everything")
cmd.show("cartoon", "prot")
cmd.color("grey65", "prot")
cmd.show("sticks", "nad")
cmd.set("stick_radius", 0.22, "nad")
cmd.util.cbay("nad")

resnums = [138, 151, 155, 185, 217]
cmd.show("sticks", f"prot and resi {'+'.join(map(str, resnums))} and polymer and not (name C+N+O)")
cmd.set("stick_radius", 0.26, f"prot and resi {'+'.join(map(str, resnums))}")
cmd.color("green", f"prot and resi {'+'.join(map(str, resnums))} and polymer and elem C")

cmd.ray(W, H)
raw = "figures/fig1_9PFL_pocket_v2_raw.png"
cmd.png(raw, width=W, height=H, dpi=DPI)

labels = []
for resi in resnums:
    pos = residue_ca_pos("A", resi)
    px, py = project(pos)
    labels.append({"pixel": (px, py), "text": KEY_LABELS[resi]})

compose_with_margin_labels(
    raw, "figures/fig1_9PFL_pocket_v2.png", labels, W, H,
    title="Figure 1 -- 9PFL: empty inhibitor pocket",
    subtitle="Protein cartoon, NAD cofactor (yellow sticks), flagged catalytic/pocket residues (green sticks).",
)
compose_with_margin_labels(
    raw, "figures/fig1_9PFL_pocket_v2_docx.png", labels, W, H,
)


# ===========================================================================
# Figures 3-5: DHT-I top pose, contacted residues only, exact table distances
# ===========================================================================
dht_structs = [
    (3, "9PFL", "poses/dihydrotanshinone_I_complex.pdb",
     [(138, 2.89), (151, 3.45), (185, 3.01)],
     "figures/fig3_9PFL_DHTI_pose_v2.png", "-8.94 kcal/mol"),
    (4, "9PFM", "poses/9PFM/dihydrotanshinone_I_complex.pdb",
     [(138, 2.83), (151, 3.60), (185, 3.12)],
     "figures/fig4_9PFM_DHTI_pose_v2.png", "-9.56 kcal/mol"),
    (5, "8CVN", "poses/8CVN/dihydrotanshinone_I_complex.pdb",
     [(185, 3.16), (217, 3.52)],
     "figures/fig5_8CVN_DHTI_pose_v2.png", "-10.5 kcal/mol"),
]

for fig_num, name, path, contacts, outpng, affinity in dht_structs:
    cmd.reinitialize()
    common_style()
    cmd.load(path, "cplx")
    cmd.hide("everything")

    contact_resnums = [r for r, _ in contacts]
    core_sel = "cplx and chain X or (" + " or ".join(
        f"(cplx and chain A and resi {r} and polymer)" for r in contact_resnums
    ) + ")"
    fix_camera(core_sel, buffer=4)
    project = calibrate_projection(W, H)

    cmd.hide("everything")
    cmd.show("cartoon", "cplx and polymer")
    cmd.color("grey65", "cplx and polymer")

    cmd.show("sticks", "cplx and chain X")
    cmd.set("stick_radius", 0.30, "cplx and chain X")
    cmd.color("magenta", "cplx and chain X and elem C")

    resi_str = "+".join(str(r) for r in contact_resnums)
    cmd.show("sticks", f"cplx and chain A and resi {resi_str} and polymer and not (name C+N+O)")
    cmd.set("stick_radius", 0.26, f"cplx and chain A and resi {resi_str}")
    cmd.color("green", f"cplx and chain A and resi {resi_str} and polymer and elem C")

    for r, _ in contacts:
        draw_contact_dash(f"d_{name}_{r}", "cplx and chain X", f"cplx and chain A and resi {r} and polymer")

    cmd.ray(W, H)
    raw = outpng.replace(".png", "_raw.png")
    cmd.png(raw, width=W, height=H, dpi=DPI)

    labels = []
    for r, dist in contacts:
        pos = residue_ca_pos("A", r, scope="cplx")
        px, py = project(pos)
        labels.append({"pixel": (px, py), "text": f"{KEY_LABELS[r]} ({dist:.2f} A)"})

    compose_with_margin_labels(
        raw, outpng, labels, W, H,
        title=f"Figure {fig_num} -- Dihydrotanshinone I top pose in {name}",
        subtitle=f"Best affinity {affinity}. Distances shown are the table values (contacts only; not re-measured here).",
    )
    compose_with_margin_labels(
        raw, outpng.replace(".png", "_docx.png"), labels, W, H,
    )


# ===========================================================================
# Figure 6: cross-conformation overlay
# ===========================================================================
cmd.reinitialize()
common_style()
cmd.load("poses/dihydrotanshinone_I_complex.pdb", "s_9PFL")
cmd.load("poses/9PFM/dihydrotanshinone_I_complex.pdb", "s_9PFM")
cmd.load("poses/8CVN/dihydrotanshinone_I_complex.pdb", "s_8CVN")
cmd.hide("everything")

cmd.super("s_9PFM and polymer", "s_9PFL and polymer")
cmd.super("s_8CVN and polymer", "s_9PFL and polymer")

lig_sel = "s_9PFL and chain X or s_9PFM and chain X or s_8CVN and chain X"
core_sel = lig_sel + " or (s_9PFL and chain A and resi 138+151+155+185+217 and polymer)"
fix_camera(core_sel, buffer=5)
project = calibrate_projection(W, H)

cmd.hide("everything")
cmd.show("cartoon", "s_9PFL and polymer")
cmd.color("grey75", "s_9PFL and polymer")
cmd.set("cartoon_transparency", 0.55)

colors = {"s_9PFL": "orange", "s_9PFM": "forest", "s_8CVN": "purple"}
for obj, col in colors.items():
    cmd.show("sticks", f"{obj} and chain X")
    cmd.set("stick_radius", 0.28, f"{obj} and chain X")
    cmd.color(col, f"{obj} and chain X and elem C")

resnums = [138, 151, 155, 185, 217]
resi_str = "+".join(map(str, resnums))
cmd.show("sticks", f"s_9PFL and chain A and resi {resi_str} and polymer and not (name C+N+O)")
cmd.set("stick_radius", 0.22, f"s_9PFL and chain A and resi {resi_str}")
cmd.color("green", f"s_9PFL and chain A and resi {resi_str} and polymer and elem C")

cmd.ray(W, H)
raw = "figures/fig6_cross_conformation_overlay_v2_raw.png"
cmd.png(raw, width=W, height=H, dpi=DPI)

labels = []
for resi in resnums:
    pos = residue_ca_pos("A", resi, scope="s_9PFL")
    px, py = project(pos)
    labels.append({"pixel": (px, py), "text": KEY_LABELS[resi]})

compose_with_margin_labels(
    raw, "figures/fig6_cross_conformation_overlay_v2.png", labels, W, H,
    title="Figure 6 -- Cross-conformation overlay of DHT-I top poses",
    subtitle="Backbones superposed on 255 common C-alpha atoms (9PFL as reference); each pose in its own color.",
    legend=[("orange", "9PFL"), ("forestgreen", "9PFM"), ("purple", "8CVN")],
)
compose_with_margin_labels(
    raw, "figures/fig6_cross_conformation_overlay_v2_docx.png", labels, W, H,
    legend=[("orange", "9PFL"), ("forestgreen", "9PFM"), ("purple", "8CVN")],
)

print("ALL V2 FIGURES DONE")
