"""
Shared helpers for the _v2 figure regeneration.

Core idea: render molecular scenes with NO pymol text labels at all. Instead,
figure out the exact pixel position each labeled residue projects to by doing
a cheap calibration render (three uniquely-colored marker spheres placed at
known 3D offsets along the camera's own right/up axes), fitting the resulting
affine pixel<->model mapping from that, then compositing labels onto an
enlarged white canvas in PIL with leader lines, halo text, and simple
collision-avoidant vertical stacking in the left/right margins.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pymol
from pymol import cmd

pymol.pymol_argv = ['pymol', '-qc']
pymol.finish_launching(['pymol', '-qc'])

FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"
FONT_REG = "C:/Windows/Fonts/arial.ttf"

SCRATCH_CALIB = "figures/_scratch_calib.png"


def common_style():
    cmd.bg_color("white")
    cmd.set("ray_opaque_background", 1)
    cmd.set("ray_shadows", 0)
    cmd.set("antialias", 2)
    cmd.set("orthoscopic", 1)
    cmd.set("cartoon_fancy_helices", 1)
    cmd.set("cartoon_transparency", 0.35)
    cmd.set("valence", 1)
    cmd.set("dash_gap", 0.3)
    cmd.set("dash_radius", 0.07)
    cmd.set("dash_color", "black")


def fix_camera(core_sel, turn_y=25, turn_x=12, buffer=4):
    cmd.orient(core_sel)
    if turn_y:
        cmd.turn("y", turn_y)
    if turn_x:
        cmd.turn("x", turn_x)
    cmd.zoom(core_sel, buffer=buffer)


def _view_basis():
    v = cmd.get_view()
    right = np.array(v[0:3])
    up = np.array(v[3:6])
    forward = np.array(v[6:9])
    origin = np.array(v[12:15])
    return origin, right, up, forward


def calibrate_projection(W, H, calib_dist=8.0, _min_dist=0.5):
    """Empirically determine the model->pixel affine mapping for the CURRENT
    camera (must be called after fix_camera, before showing/hiding anything
    else that would change the view). Returns a project(pos3d) -> (px, py)
    callable. Uses a throwaway render with three colored marker spheres so we
    never have to guess PyMOL's exact projection math. Retries with a smaller
    offset if a marker lands outside the (possibly tightly zoomed) frame."""
    origin, right, up, forward = _view_basis()
    saved_view = cmd.get_view()

    def try_once(dist):
        pts = {"o": origin, "r": origin + right * dist, "u": origin + up * dist}
        colors = {"o": (1.0, 0.0, 0.0), "r": (0.0, 1.0, 0.0), "u": (0.0, 0.0, 1.0)}

        for name, pos in pts.items():
            cmd.pseudoatom(f"calib_{name}", pos=list(pos))
            cmd.set_color(f"calib_{name}_col", list(colors[name]))
            cmd.color(f"calib_{name}_col", f"calib_{name}")
            cmd.show("spheres", f"calib_{name}")
            cmd.set("sphere_scale", 2.0, f"calib_{name}")

        cmd.set_view(saved_view)
        cmd.bg_color("black")
        cmd.hide("everything", "not (calib_o or calib_r or calib_u)")

        # flat/shadeless lighting so the WHOLE sphere is pure color, not just
        # whatever facet happens to catch the default directional highlight
        saved_light = {
            "ambient": cmd.get("ambient"), "direct": cmd.get("direct"),
            "reflect": cmd.get("reflect"), "specular": cmd.get("specular"),
            "shininess": cmd.get("shininess"),
        }
        cmd.set("ambient", 1.0)
        cmd.set("direct", 0.0)
        cmd.set("reflect", 0.0)
        cmd.set("specular", 0.0)
        cmd.set("shininess", 0)

        cmd.ray(W, H)
        cmd.png(SCRATCH_CALIB, width=W, height=H, dpi=300)
        cmd.set_view(saved_view)

        for k, v in saved_light.items():
            cmd.set(k, v)

        img = np.array(Image.open(SCRATCH_CALIB).convert("RGB")).astype(int)

        def find(rgb):
            target = np.array([int(round(c * 255)) for c in rgb])
            mask = np.all(np.abs(img - target) < 40, axis=-1)
            ys, xs = np.nonzero(mask)
            if len(xs) == 0:
                return None
            return np.array([xs.mean(), ys.mean()])

        result = {k: find(v) for k, v in colors.items()}
        for name in pts:
            cmd.delete(f"calib_{name}")
        cmd.bg_color("white")
        return result

    dist = calib_dist
    result = try_once(dist)
    while any(v is None for v in result.values()) and dist > _min_dist:
        dist = dist / 2.0
        result = try_once(dist)
    if any(v is None for v in result.values()):
        raise RuntimeError("calibration markers never landed inside the frame even at minimum offset")

    p_o, p_r, p_u = result["o"], result["r"], result["u"]
    # NOTE: caller must re-establish its own visibility state (e.g. cmd.hide
    # "everything" then show what it wants) immediately after this returns --
    # we do not attempt to restore prior show/hide state here.

    ex = (p_r - p_o) / dist
    ey = (p_u - p_o) / dist

    def project(pos3d):
        d = np.array(pos3d) - origin
        rx, ry = np.dot(d, right), np.dot(d, up)
        return tuple(p_o + ex * rx + ey * ry)

    return project


def wrap_text(text, font, max_width, draw):
    words = text.split(" ")
    lines, cur = [], ""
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


def halo_text(draw, xy, text, font, fill="black", halo="white", halo_w=3, anchor=None):
    x, y = xy
    for dx in range(-halo_w, halo_w + 1):
        for dy in range(-halo_w, halo_w + 1):
            if dx == 0 and dy == 0:
                continue
            draw.text((x + dx, y + dy), text, font=font, fill=halo, anchor=anchor)
    draw.text((x, y), text, font=font, fill=fill, anchor=anchor)


def compose_with_margin_labels(
    raw_png_path, out_png_path, labels, W, H,
    margin_left=430, margin_right=430, top_banner=0,
    title=None, subtitle=None, legend=None,
    font_size=32, small_font_size=22,
):
    """labels: list of dicts {pixel:(x,y) in raw image coords, text:str}.
    Places each label in the left or right margin (whichever side its pixel
    sits on), stacked vertically with guaranteed minimum spacing, connected
    to its true position with a thin leader line."""
    img = Image.open(raw_png_path).convert("RGB")
    canvas_w = margin_left + W + margin_right
    canvas_h = top_banner + H
    canvas = Image.new("RGB", (canvas_w, canvas_h), "white")
    canvas.paste(img, (margin_left, top_banner))
    draw = ImageDraw.Draw(canvas)

    title_font = ImageFont.truetype(FONT_BOLD, 34)
    body_font = ImageFont.truetype(FONT_REG, 26)
    label_font = ImageFont.truetype(FONT_BOLD, font_size)
    small_font = ImageFont.truetype(FONT_REG, small_font_size)

    y_cursor = 12
    if title:
        draw.text((20, y_cursor), title, fill="black", font=title_font)
        y_cursor += 40
    if subtitle:
        for line in wrap_text(subtitle, body_font, canvas_w - 40, draw):
            draw.text((20, y_cursor), line, fill="black", font=body_font)
            y_cursor += 32
    if legend:
        x = 20
        for color, text in legend:
            draw.rectangle([x, y_cursor + 4, x + 34, y_cursor + 24], fill=color, outline="black")
            draw.text((x + 42, y_cursor), text, fill="black", font=small_font)
            x += 42 + draw.textlength(text, font=small_font) + 40

    cx, cy = W / 2, H / 2
    left_items, right_items = [], []
    for lbl in labels:
        px, py = lbl["pixel"]
        target = (margin_left + px, top_banner + py)
        if px <= cx:
            left_items.append({**lbl, "target": target})
        else:
            right_items.append({**lbl, "target": target})

    text_h = font_size + 16

    def place_column(items, side):
        if not items:
            return
        items.sort(key=lambda l: l["target"][1])
        n = len(items)
        mean_y = float(np.mean([l["target"][1] for l in items]))
        top_bound = top_banner + 10
        bottom_bound = canvas_h - 10
        total_h = n * text_h
        start_y = mean_y - total_h / 2
        start_y = max(top_bound, min(bottom_bound - total_h, start_y))
        y = start_y
        for item in items:
            item["label_y"] = y + text_h / 2
            y += text_h
        if side == "left":
            for item in items:
                item["label_x"] = margin_left - 20
        else:
            for item in items:
                item["label_x"] = margin_left + W + 20

    place_column(left_items, "left")
    place_column(right_items, "right")

    for item in left_items + right_items:
        tx, ty = item["target"]
        lx, ly = item["label_x"], item["label_y"]
        draw.line([(lx, ly), (tx, ty)], fill=(90, 90, 90), width=2)
        draw.ellipse([tx - 4, ty - 4, tx + 4, ty + 4], fill=(60, 60, 60))
        anchor = "rm" if item["label_x"] < margin_left else "lm"
        halo_text(draw, (lx, ly), item["text"], label_font, fill="black", halo="white", halo_w=4, anchor=anchor)

    canvas.save(out_png_path)
    print("wrote", out_png_path)
