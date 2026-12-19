import os
import sys
sys.path.insert(0, "scripts")
from figlib_v2 import cmd, calibrate_projection, compose_with_margin_labels

os.makedirs("figures", exist_ok=True)
W, H, DPI = 1600, 1200, 300

KEY_LABELS = {138: "Ser138", 151: "Tyr151", 155: "Lys155", 185: "Phe185", 217: "Tyr217"}

plip_figs = [
    (7, "9PFM", "plip_results/9PFM/dt1/DIHYDROTANSHINONE_I_COMPLEX_PROTEIN_DT1_X_900.pse",
     [138, 151, 185], "figures/fig7_PLIP_9PFM_DHTI_interactions_v2.png", 6.0),
    # 8CVN has only 2 labelled/PLIP-detected residues (vs 8 each for 9PFL/9PFM), so its
    # ligand+residues selection is spatially more compact; buffer=6 measured 16.5% content
    # area vs ~26% for the other two panels. buffer=4.0 was swept in to match (~24.1%),
    # keeping the same molecular-content scale rather than the same raw buffer number.
    (8, "8CVN", "plip_results/8CVN/dt1_pics/DIHYDROTANSHINONE_I_COMPLEX_PROTEIN_DT1_X_900.pse",
     [185, 217], "figures/fig8_PLIP_8CVN_DHTI_interactions_v2.png", 4.0),
]

for fig_num, name, pse_path, resnums, outpng, zoom_buffer in plip_figs:
    cmd.reinitialize()
    cmd.load(pse_path)
    cmd.bg_color("white")
    cmd.set("ray_opaque_background", 1)
    cmd.set("orthoscopic", 1)
    cmd.set("ray_shadows", 0)
    cmd.set("antialias", 2)

    protein_obj = "dihydrotanshinone_I_complex_Protein"

    # Zoom override (see figs list above for per-panel buffer and why) so all three
    # PLIP panels show molecular content at a consistent scale instead of each
    # inheriting PLIP's own auto-fit view.
    zoom_sel = f"(Ligand_DT1) or ({protein_obj} and chain A and resi {'+'.join(str(r) for r in resnums)})"
    cmd.zoom(zoom_sel, buffer=zoom_buffer)

    project = calibrate_projection(W, H)

    # calibrate_projection hides everything except its own markers and never
    # restores the original scene -- reload the session fresh (cheap) so the
    # final render has the full PLIP visualization back, at the same view.
    saved_view = cmd.get_view()
    cmd.reinitialize()
    cmd.load(pse_path)
    cmd.set_view(saved_view)
    cmd.bg_color("white")
    cmd.set("ray_opaque_background", 1)
    cmd.set("orthoscopic", 1)
    cmd.set("ray_shadows", 0)
    cmd.set("antialias", 2)

    cmd.ray(W, H)
    raw = outpng.replace(".png", "_raw.png")
    cmd.png(raw, width=W, height=H, dpi=DPI)

    labels = []
    for resi in resnums:
        pos = cmd.get_atom_coords(f"{protein_obj} and chain A and resi {resi} and name CA and polymer")
        px, py = project(pos)
        labels.append({"pixel": (px, py), "text": KEY_LABELS[resi]})

    compose_with_margin_labels(
        raw, outpng, labels, W, H,
        title=f"Figure {fig_num} -- PLIP interaction diagram: DHT-I in {name}",
        subtitle=(
            "Orange = ligand, blue = protein residues; dashed = H-bonds/pi-stacking. "
            "This is PLIP's standard 3D interaction rendering (via its PyMOL integration), "
            "not a 2D schematic -- PLIP has no 2D mode, and see the note on LigPlot+ below."
        ),
        font_size=28,
    )
    compose_with_margin_labels(
        raw, outpng.replace(".png", "_docx.png"), labels, W, H,
        font_size=28,
    )

print("ALL PLIP V2 FIGURES DONE")
