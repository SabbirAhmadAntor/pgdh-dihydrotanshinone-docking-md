import os
import numpy as np
import pymol
from pymol import cmd

pymol.pymol_argv = ['pymol', '-qc']
pymol.finish_launching(['pymol', '-qc'])

os.makedirs("figures", exist_ok=True)

KEY_LABELS = {138: "Ser138", 151: "Tyr151", 155: "Lys155", 185: "Phe185", 217: "Tyr217"}

W, H, DPI = 1800, 1400, 300


def common_style():
    cmd.bg_color("white")
    cmd.set("ray_opaque_background", 1)
    cmd.set("ray_shadows", 0)
    cmd.set("antialias", 2)
    cmd.set("orthoscopic", 1)
    cmd.set("cartoon_fancy_helices", 1)
    cmd.set("cartoon_transparency", 0.35)
    cmd.set("stick_radius", 0.18)
    cmd.set("valence", 1)
    cmd.set("label_size", 18)
    cmd.set("label_color", "black")
    cmd.set("label_font_id", 7)
    cmd.set("label_outline_color", "white")
    cmd.set("dash_gap", 0.3)
    cmd.set("dash_radius", 0.06)
    cmd.set("dash_color", "black")


def fix_camera(core_sel, turn_y=25, turn_x=12, buffer=6):
    cmd.orient(core_sel)
    if turn_y:
        cmd.turn("y", turn_y)
    if turn_x:
        cmd.turn("x", turn_x)
    cmd.zoom(core_sel, buffer=buffer)


def camera_basis():
    v = cmd.get_view()
    right = np.array(v[0:3])
    up = np.array(v[3:6])
    forward = np.array(v[6:9])
    return right, up, forward


def show_key_residues(chain, resnums, scope=""):
    scope_prefix = f"({scope}) and " if scope else ""
    resi_str = "+".join(str(r) for r in resnums)
    cmd.show("sticks", f"{scope_prefix}chain {chain} and resi {resi_str} and polymer and not (name C+N+O)")
    cmd.color("slate", f"{scope_prefix}chain {chain} and resi {resi_str} and polymer and elem C")


def fan_labels(chain, resnums, ring_radius=10.0, min_gap_deg=80, scope="", distances=None):
    """Place one label per residue on a common ring in the *current* screen
    plane (using the already-fixed camera basis), each near its residue's true
    azimuthal direction but with a guaranteed minimum angular separation -- so
    labels never collide even when the underlying sidechains are only a couple
    of Angstroms apart (e.g. a catalytic triad)."""
    scope_prefix = f"({scope}) and " if scope else ""
    right, up, forward = camera_basis()
    cas = {}
    for resi in resnums:
        ca_sel = f"{scope_prefix}chain {chain} and resi {resi} and name CA and polymer"
        cas[resi] = np.array(cmd.get_atom_coords(ca_sel))
    center = np.mean(list(cas.values()), axis=0)

    angles = {}
    for resi in resnums:
        d = cas[resi] - center
        angles[resi] = np.degrees(np.arctan2(np.dot(d, up), np.dot(d, right)))

    order = sorted(resnums, key=lambda r: angles[r])
    n = len(order)

    def even_circle_fallback():
        step = 360.0 / n
        base = angles[order[0]]
        return {r: base + i * step for i, r in enumerate(order)}

    if (n - 1) * min_gap_deg >= 360:
        # not enough room on the circle for the requested gap at all -> even spacing
        adj = even_circle_fallback()
    else:
        adj = {order[0]: angles[order[0]]}
        for i in range(1, n):
            prev, cur = order[i - 1], order[i]
            a = angles[cur]
            if a < adj[prev] + min_gap_deg:
                a = adj[prev] + min_gap_deg
            adj[cur] = a
        # if wrap-around gap (last -> first + 360) is too small, the cascade left
        # everything crammed into part of the circle -- use guaranteed even spacing instead
        wrap_gap = (adj[order[0]] + 360) - adj[order[-1]]
        if wrap_gap < min_gap_deg:
            adj = even_circle_fallback()

    label_objs = []
    for resi in resnums:
        depth = np.dot(cas[resi] - center, forward)
        a = np.radians(adj[resi])
        pos = center + ring_radius * (np.cos(a) * right + np.sin(a) * up) + depth * forward
        pname = f"lbl_{chain}_{resi}"
        text = KEY_LABELS[resi]
        if distances and resi in distances:
            text += f" ({distances[resi]:.1f} A)"
        cmd.pseudoatom(pname, pos=list(pos), label=text)
        cmd.hide("everything", pname)
        cmd.show("labels", pname)
        label_objs.append(pname)
    return label_objs


def closest_atom_distance(name, sel1, sel2):
    m1 = cmd.get_model(sel1)
    m2 = cmd.get_model(sel2)
    if not m1.atom or not m2.atom:
        return None
    best = None
    for a1 in m1.atom:
        for a2 in m2.atom:
            d = np.linalg.norm(np.array(a1.coord) - np.array(a2.coord))
            if best is None or d < best[0]:
                best = (d, a1.id, a2.id)
    d, id1, id2 = best
    cmd.distance(name, f"id {id1} and ({sel1})", f"id {id2} and ({sel2})")
    cmd.hide("labels", name)  # distance value is folded into the residue label instead
    return d


# ---------------------------------------------------------------------------
# Figure 1: 9PFL empty pocket, protein + NAD + labelled key residues
# ---------------------------------------------------------------------------
cmd.reinitialize()
common_style()
cmd.load("receptor/protein_A_prep.pdb", "prot")
cmd.load("receptor/nad_A_withH.pdb", "nad")
cmd.hide("everything")
cmd.show("cartoon", "prot")
cmd.color("grey70", "prot")
cmd.show("sticks", "nad")
cmd.util.cbay("nad")

fix_camera("nad or (prot and resi 138+151+155+185+217)", buffer=17)
show_key_residues("A", [138, 151, 155, 185, 217])
labels = fan_labels("A", [138, 151, 155, 185, 217], ring_radius=10.0)

cmd.ray(W, H)
cmd.png("figures/fig1_9PFL_pocket_raw.png", width=W, height=H, dpi=DPI)
print("wrote figures/fig1_9PFL_pocket_raw.png")

# ---------------------------------------------------------------------------
# Figure 2: redocking validation overlay (crystal vs redocked pose)
# ---------------------------------------------------------------------------
cmd.reinitialize()
common_style()
cmd.load("receptor/protein_A_prep.pdb", "prot")
cmd.load("ligands/crystal_ligand_prepared.sdf", "crystal_lig")
cmd.load("poses/crystal_ligand_top1.pdb", "redock_lig")
cmd.hide("everything")
cmd.show("cartoon", "prot")
cmd.color("grey80", "prot")
cmd.set("cartoon_transparency", 0.6)
cmd.show("sticks", "crystal_lig")
cmd.color("yellow", "crystal_lig and elem C")
cmd.show("sticks", "redock_lig")
cmd.color("cyan", "redock_lig and elem C")
cmd.orient("crystal_lig or redock_lig")
cmd.zoom("crystal_lig or redock_lig", buffer=6)
cmd.ray(W, H)
cmd.png("figures/fig2_9PFL_redock_validation_raw.png", width=W, height=H, dpi=DPI)
print("wrote figures/fig2_9PFL_redock_validation_raw.png")


# ---------------------------------------------------------------------------
# Figures 3-5: DHT-I top pose in 9PFL, 9PFM, 8CVN with dashed contacts
# (cofactor omitted here to keep focus on ligand + pocket residues)
# ---------------------------------------------------------------------------
dht_structs = [
    ("9PFL", "poses/dihydrotanshinone_I_complex.pdb", [138, 151, 185], "figures/fig3_9PFL_DHTI_pose_raw.png"),
    ("9PFM", "poses/9PFM/dihydrotanshinone_I_complex.pdb", [138, 151, 185], "figures/fig4_9PFM_DHTI_pose_raw.png"),
    ("8CVN", "poses/8CVN/dihydrotanshinone_I_complex.pdb", [185, 217], "figures/fig5_8CVN_DHTI_pose_raw.png"),
]

for name, path, contacted, outpng in dht_structs:
    cmd.reinitialize()
    common_style()
    cmd.load(path, "cplx")
    cmd.hide("everything")
    cmd.show("cartoon", "cplx and polymer")
    cmd.color("grey70", "cplx and polymer")
    cmd.show("sticks", "cplx and chain X")
    cmd.color("magenta", "cplx and chain X and elem C")

    fix_camera("cplx and chain X", buffer=17)
    show_key_residues("A", [138, 151, 155, 185, 217], scope="cplx")
    distances = {}
    for resi in contacted:
        d = closest_atom_distance(
            f"d_{name}_{resi}",
            "cplx and chain X",
            f"cplx and chain A and resi {resi} and polymer",
        )
        distances[resi] = d
    labels = fan_labels("A", [138, 151, 155, 185, 217], scope="cplx", ring_radius=10.0, distances=distances)
    cmd.ray(W, H)
    cmd.png(outpng, width=W, height=H, dpi=DPI)
    print("wrote", outpng)


# ---------------------------------------------------------------------------
# Figure 6: cross-conformation overlay of DHT-I top poses
# ---------------------------------------------------------------------------
cmd.reinitialize()
common_style()
cmd.load("poses/dihydrotanshinone_I_complex.pdb", "s_9PFL")
cmd.load("poses/9PFM/dihydrotanshinone_I_complex.pdb", "s_9PFM")
cmd.load("poses/8CVN/dihydrotanshinone_I_complex.pdb", "s_8CVN")

cmd.super("s_9PFM and polymer", "s_9PFL and polymer")
cmd.super("s_8CVN and polymer", "s_9PFL and polymer")

cmd.hide("everything")
cmd.show("cartoon", "s_9PFL and polymer")
cmd.color("grey80", "s_9PFL and polymer")
cmd.set("cartoon_transparency", 0.6)

colors = {"s_9PFL": "orange", "s_9PFM": "forest", "s_8CVN": "purple"}
for obj, col in colors.items():
    cmd.show("sticks", f"{obj} and chain X")
    cmd.color(col, f"{obj} and chain X and elem C")

lig_sel = "s_9PFL and chain X or s_9PFM and chain X or s_8CVN and chain X"
fix_camera(lig_sel, buffer=18)
show_key_residues("A", [138, 151, 155, 185, 217], scope="s_9PFL")
labels = fan_labels("A", [138, 151, 155, 185, 217], scope="s_9PFL", ring_radius=10.0)

cmd.ray(W, H)
cmd.png("figures/fig6_cross_conformation_overlay_raw.png", width=W, height=H, dpi=DPI)
print("wrote figures/fig6_cross_conformation_overlay_raw.png")

print("ALL FIGURES DONE")
