import os
import sys
sys.path.insert(0, "scripts")
from figlib_v2 import cmd, calibrate_projection, compose_with_margin_labels

os.makedirs("figures", exist_ok=True)
W, H, DPI = 1600, 1200, 300

KEY_LABELS = {138: "Ser138", 151: "Tyr151", 155: "Lys155", 185: "Phe185", 217: "Tyr217"}

pse_path = "plip_results/dt1_pics/DIHYDROTANSHINONE_I_COMPLEX_PROTEIN_DT1_X_900.pse"
resnums = [138, 185]  # Ser138, Phe185 -- the residues PLIP itself detects as interacting in 9PFL.
# Tyr151 is a contact by the independent 4 A distance scan (3.45 A, Table 5) but PLIP's own
# geometric criteria do not select it as a formal interaction here (it draws no stick for it),
# the same PLIP-vs-scan difference already documented for 9PFM in Table S1; it is intentionally
# left unlabelled in this PLIP-sourced figure rather than mislabelled with a dangling leader line.
outpng = "figures/fig_PLIP_9PFL_DHTI_interactions_v2.png"

cmd.reinitialize()
cmd.load(pse_path)
cmd.bg_color("white")
cmd.set("ray_opaque_background", 1)
cmd.set("orthoscopic", 1)
cmd.set("ray_shadows", 0)
cmd.set("antialias", 2)

protein_obj = "dihydrotanshinone_I_complex_Protein"

# Override PLIP's own auto-fit camera (which sizes to ALL of its detected
# binding-site residues, a set whose spatial spread differs per structure)
# with an explicit zoom on ligand + labelled residues, same buffer everywhere,
# so molecular content appears at a consistent scale across the three panels.
ZOOM_BUFFER = 6.0
zoom_sel = f"(Ligand_DT1) or ({protein_obj} and chain A and resi {'+'.join(str(r) for r in resnums)})"
cmd.zoom(zoom_sel, buffer=ZOOM_BUFFER)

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
    title="Figure -- PLIP interaction diagram: DHT-I in 9PFL",
    subtitle=(
        "Orange = ligand, blue = protein residues; dashed = H-bonds/pi-stacking. "
        "Only Ser138 and Phe185 are labelled: PLIP's own criteria do not flag Tyr151 as "
        "interacting here, though the independent 4 A scan does (3.45 A, Table 5)."
    ),
    font_size=28,
)
compose_with_margin_labels(
    raw, outpng.replace(".png", "_docx.png"), labels, W, H,
    font_size=28,
)

print("wrote", outpng)
print("wrote", outpng.replace(".png", "_docx.png"))
