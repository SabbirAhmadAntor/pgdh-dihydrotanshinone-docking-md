import os
from PIL import Image, ImageDraw, ImageFont

FONT_PATH = "C:/Windows/Fonts/arial.ttf"
FONT_BOLD_PATH = "C:/Windows/Fonts/arialbd.ttf"

TITLE_FONT = ImageFont.truetype(FONT_BOLD_PATH, 34)
BODY_FONT = ImageFont.truetype(FONT_PATH, 28)
SMALL_FONT = ImageFont.truetype(FONT_PATH, 24)

BANNER_H = 110


def wrap_text(text, font, max_width, draw):
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def add_banner(src, dst, title, subtitle=None, legend=None):
    img = Image.open(src).convert("RGB")
    w, h = img.size
    dummy = ImageDraw.Draw(img)
    subtitle_lines = wrap_text(subtitle, BODY_FONT, w - 40, dummy) if subtitle else []
    extra = 55 + 38 * max(1, len(subtitle_lines)) + 15
    if legend:
        extra += 50
    canvas = Image.new("RGB", (w, h + extra), "white")
    canvas.paste(img, (0, extra))
    draw = ImageDraw.Draw(canvas)
    draw.text((20, 12), title, fill="black", font=TITLE_FONT)
    y = 55
    for line in subtitle_lines:
        draw.text((20, y), line, fill="black", font=BODY_FONT)
        y += 38
    if legend:
        x = 20
        for color, text in legend:
            draw.rectangle([x, y + 4, x + 34, y + 24], fill=color, outline="black")
            draw.text((x + 42, y), text, fill="black", font=SMALL_FONT)
            x += 42 + draw.textlength(text, font=SMALL_FONT) + 40
    canvas.save(dst)
    print("wrote", dst)


add_banner(
    "figures/fig1_9PFL_pocket_raw.png",
    "figures/fig1_9PFL_pocket.png",
    "Figure 1 -- 9PFL: empty inhibitor pocket",
    "Protein cartoon, NAD cofactor (yellow sticks), flagged catalytic/pocket residues (slate, labelled).",
)

add_banner(
    "figures/fig2_9PFL_redock_validation_raw.png",
    "figures/fig2_9PFL_redock_validation.png",
    "Figure 2 -- 9PFL redocking validation",
    "Crystal pose (yellow) vs. top redocked pose (cyan)  --  heavy-atom RMSD = 0.379 A",
)

add_banner(
    "figures/fig3_9PFL_DHTI_pose_raw.png",
    "figures/fig3_9PFL_DHTI_pose.png",
    "Figure 3 -- Dihydrotanshinone I top pose in 9PFL (X-ray)",
    "Best affinity -8.94 kcal/mol. Dashed lines = closest contact (<=4 A) to each flagged residue, with distance.",
)

add_banner(
    "figures/fig4_9PFM_DHTI_pose_raw.png",
    "figures/fig4_9PFM_DHTI_pose.png",
    "Figure 4 -- Dihydrotanshinone I top pose in 9PFM (X-ray)",
    "Best affinity -9.56 kcal/mol. Dashed lines = closest contact (<=4 A) to each flagged residue, with distance.",
)

add_banner(
    "figures/fig5_8CVN_DHTI_pose_raw.png",
    "figures/fig5_8CVN_DHTI_pose.png",
    "Figure 5 -- Dihydrotanshinone I top pose in 8CVN (cryo-EM)",
    "Best affinity -10.5 kcal/mol. Dashed lines = closest contact (<=4 A) to each flagged residue, with distance.",
)

add_banner(
    "figures/fig6_cross_conformation_overlay_raw.png",
    "figures/fig6_cross_conformation_overlay.png",
    "Figure 6 -- Cross-conformation overlay of DHT-I top poses",
    "Backbones superposed on 255 common C-alpha atoms (9PFL as reference); each pose in its own color.",
    legend=[("orange", "9PFL"), ("forestgreen", "9PFM"), ("purple", "8CVN")],
)

add_banner(
    "figures/fig7_PLIP_9PFM_DHTI_interactions_raw.png",
    "figures/fig7_PLIP_9PFM_DHTI_interactions.png",
    "Figure 7 -- PLIP interaction diagram: DHT-I in 9PFM",
    "Orange = ligand, blue = protein residues. Dashed = H-bonds/pi-stacking. (PLIP has no 2D schematic mode; LigPlot+ not installed.)",
)

add_banner(
    "figures/fig8_PLIP_8CVN_DHTI_interactions_raw.png",
    "figures/fig8_PLIP_8CVN_DHTI_interactions.png",
    "Figure 8 -- PLIP interaction diagram: DHT-I in 8CVN",
    "Orange = ligand, blue = protein residues. Dashed = H-bonds/pi-stacking. (PLIP has no 2D schematic mode; LigPlot+ not installed.)",
)

print("ALL BANNERED FIGURES DONE")
