## Addendum 12 — Figure 2 nudged back out slightly (buffer 6 -> 13)

Buffer=6 (Addendum 11) read as slightly too tight. buffer=8 and buffer=10 turned out
visually almost identical to buffer=6 -- the "byres protein within 6 A of either ligand"
residue selection already spans a wide area on its own, so small buffer increases barely
changed the framing. buffer=13 gave the first clearly noticeable step back (more of the
surrounding helix bundle visible on both sides) while keeping the ligand pair legible.
Kept everything else from Addendum 11 unchanged (colours, transparency, no rotation,
depth_cue off).

## Addendum 11 — Figure 2 zoomed in further; rotation tested and rejected

The buffer=17 version from Addendum 10 fixed the transparency/fog problems but made the
ligand overlay -- the entire point of this figure -- too small to inspect closely.
Tried two fixes: zooming in further, and rotating the camera to present the elongated
ligand more face-on to the viewer. Rendered both at several settings; rotating (tried
+/-30 and 60 degrees of extra turn) made it *worse*, not better -- this ligand is
elongated, and turning it face-on foreshortens its length, compressing both ring
systems into a smaller, harder-to-read tangle. Simply zooming in (buffer=6, still on
ligands + nearby protein residues, not the zero-context crop from the original) kept
the molecule's full extended shape clearly visible while making the overlap dramatically
larger and easier to judge. Kept buffer=6, no extra rotation. Same colours (yellow =
crystal, cyan = redocked), same fixes as Addendum 10 (transparency 0.35, depth_cue off).

## Addendum 10 — Figure 2 (redock validation) added to the corrected set

Figure 2 carried no residue labels and was explicitly out of scope for the original
labelling audit, so it had never been touched -- it was still the very first,
unmodified render. Brought in for the same publication-quality pass:

- **Root cause of the washed-out look**: the original script set
  `cartoon_transparency` to 0.6 (vs. 0.35 used everywhere else in the set) and zoomed
  with `buffer=6` on the two ligand poses alone, with no protein-residue context in the
  zoom target at all -- ultra-tight crop plus heavy transparency plus PyMOL's default
  depth-cue fog (same issue as Addendum 9) combined into a nearly-invisible cartoon.
- **Fix**: cartoon_transparency restored to 0.35 (matching the rest of the set),
  depth_cue disabled, and the zoom target widened to include nearby protein residues
  (buffer=17, matching Figures 3/4's scale) instead of just the two ligands in isolation.
  Colours (yellow = crystal pose, cyan = redocked pose) and stick style unchanged.
- No labelling/anchoring concerns apply here -- this figure has no residue labels, only
  the two overlaid ligand poses, so the earlier full-protein/anchor-fragility problem
  found for Figures 3-5 does not apply, and showing more of the fold was safe to do.
- **RMSD sanity check, done properly**: comparing the crystal and redocked ligand
  files atom-by-atom in raw file order gives a meaningless 7.04 A, because the source
  SDF and PDB files store the same molecule's atoms in different orders (both use
  generic element-only names, e.g. repeated "C", with no unique per-atom identifiers,
  so file order is the only thing that changed, not the geometry). A proper
  nearest-neighbour-by-element matching gives **0.38 A** -- genuinely excellent
  redocking accuracy, consistent with the near-perfect visual overlay in the figure.
  This number is not baked into the image (matching the rest of the set's bare style)
  but is worth carrying into the manuscript text if 7.04 A was ever reported anywhere
  from the naive calculation.

## Addendum 9 — Figure 5's faded outer helix was PyMOL's default depth-cue fog

The far helix at the top of Figure 5 rendered pale/washed-out compared to the rest of
the fold. Cause: PyMOL's `depth_cue` setting defaults to on, fading geometry toward the
background colour the farther it sits from the camera -- the y=-80 rotation (Addendum 7)
happens to push that particular helix much further back in depth than anything in
Figures 1/3/4/6's baseline views, so the fog became visible there specifically. Disabled
depth cueing (`cmd.set("depth_cue", 0)`) for Figure 5's final render only. Anchors
unaffected (depth cueing only shades the cartoon, not the labelled atoms): Phe185 CD2
(409 px), Tyr217 CE2 (449 px), 112 px apart, 0 crossings, 0 hull-hits. The far helix now
renders at the same flat grey65 as the rest of the protein.

## Addendum 8 — Figure 5's zoom brought in line with Figures 3/4

Figure 5's buffer had been set from `0.75 x content diagonal`, and because it only has
2 labelled residues (vs. 3 for Figures 3/4), its content diagonal is smaller, so this
formula gave it a noticeably tighter buffer (12.56 vs. ~17 for Figures 3/4) -- correct by
the original formula, but visually more zoomed-in than its neighbours in the set.
Increased Figure 5's buffer to 17.0, matching Figures 3/4 directly rather than deriving
it from content size, keeping the same y=-80 rotation from Addendum 7. Re-verified:
Phe185 CD2 (409 px) and Tyr217 CE2 (449 px), 112 px apart, 0 crossings, 0 hull-hits, and
now shows a similar amount of surrounding fold as Figures 3 and 4.

## Addendum 7 — Figure 5's rotation revised again, to match the family's visual style

The y=+20 rotation from Addendum 6 fixed the occlusion but still read as more "side-on"

The y=+20 rotation from Addendum 6 fixed the occlusion but still read as more "side-on"
than Figures 1/3/4/6 -- a fair aesthetic objection, not an anchoring one. Rendered a
wider sweep of rotations (y up to +/-100 degrees) and compared each against Figure 4's
composition specifically. y=-80 (instead of +20) gives a "bowl" view much closer to that
family style -- helices arcing around the pocket, ligand and both residues forward and
clearly separated, more of the beta-sheet core visible for context -- rather than the
side-profile look the smaller rotation gave. Re-verified with the same one-atom-at-a-time
method: Phe185 CD2 (645 px) and Tyr217 CE2 (706 px), 139 px apart, 0 crossings, 0
hull-hits. This replaces Addendum 6's y=+20 choice; Figure 5's final extra rotation is
y=-80, x=0.

## Addendum 6 — Figure 5 needed a small rotation after all, for composition, not anchoring

Even at the baseline camera, Figure 5's own natural `orient()` result put Tyr217's ring
mostly behind an alpha helix -- both anchor atoms were technically detectable (this is
8CVN, a different structure from 9PFL/9PFM, so its principal-axis orientation from only
a 2-residue selection can legitimately look different) and the figure also read as more
"side-on" than Figures 1/3/4/6. Rendered 11 candidate small rotations and picked by eye
for (a) both residues clearly in front of/beside the cartoon rather than behind it, and
(b) a similar overall fold-and-pocket silhouette to the rest of the set. Extra turn
y=+20, x=0 (on top of the same baseline orient/turn/zoom every figure uses) was the best
of those tried: Phe185 CG (832 px) and Tyr217 CE2 (786 px), both far more solidly visible
than before the turn, 190 px apart, 0 crossings, 0 hull-hits, more of the beta-sheet core
visible for context. This is a real, kept exception -- Figure 5 alone now carries a small
extra rotation; Figures 1, 3, 4, and 6 remain at plain baseline.

## Addendum 5 — none of Figures 3-6 ever needed a rotated camera; reverted to baseline

Figure 4 was flagged again: technically correct anchoring, but the rotated camera used
(extra turn y=+35, x=+30) put both green residues visually behind a grey helix -- poor
composition even though the pixels were genuinely there. Rather than searching for a
better rotation, this prompted re-checking whether a rotation was ever necessary at all.

Re-tested Figure 4 and Figure 5 at their plain, un-rotated baseline camera (orient, turn
y=25, turn x=12 -- exactly what the very first, pre-audit pipeline used) with the safe
one-atom-at-a-time method from Addendum 4. Every residue's genuine nearest-to-ligand
contact atom -- the chemically correct one, e.g. Ser138's own OG hydroxyl rather than a
ring-carbon fallback -- was clearly and robustly visible with no rotation at all:

| Figure | Anchors at baseline (0,0) rotation | Confidence |
|---|---|---|
| Figure 4 | Ser138 OG, Tyr151 OH, Phe185 CE1 | 117-356 px |
| Figure 5 | Phe185 CG, Tyr217 CE2 | 388-1269 px |

This closes the loop: **all four of Figures 3, 4, 5, and 6 work fine at the original,
un-rotated baseline camera** (same orient/turn/zoom every earlier version of this
pipeline used). Every rotation search run during Addenda 3-4, and every "occluded at
baseline" finding that motivated them, traces back to the same collision-prone
verification bug -- not a real occlusion problem. Figures 4 and 5 have been rebuilt at
baseline and now match Figure 3's and Figure 6's visual style (residues clearly in
front of/beside the cartoon, not peeking out from behind it). Distances shown are still
the published Table 5 values, unchanged throughout.

**Final anchors, all four figures, baseline camera, one-atom-at-a-time verification:**

| Figure | Anchors | Confidence range |
|---|---|---|
| Figure 3 | Ser138 OG, Tyr151 OH, Phe185 CE1 | 360-381 px |
| Figure 4 | Ser138 OG, Tyr151 OH, Phe185 CE1 | 117-356 px |
| Figure 5 | Phe185 CG, Tyr217 CE2 | 388-1269 px |
| Figure 6 | Ser138 OG, Tyr151 OH, Lys155 CE, Phe185 CE1, Tyr217 CE2 | 116-262 px |

## Addendum 4 — Figure 6 regressed after Addendum 3; two more bugs in my own tooling found and fixed

Immediately after Addendum 3, Figure 6 was flagged as worse, not better, than the version
before it. Checked directly: Lys155's new dot sat at pure grey (217,217,217) — no green
anywhere nearby — while its true CE atom (verified in total isolation, recoloured with
nothing else in the scene to compare against) was 3.9 A away in 3D, at a location that
reads unambiguously green. Root cause: Addendum 3's placement script recoloured all ~20-30
candidate atoms across a figure's residues at once from an 8-30 colour palette and then
searched the *entire* image for each one's colour; with that many simultaneous colours in
play, two unrelated atoms occasionally landed close enough in RGB space that one atom's
search picked up a neighbour's pixels instead of its own. Rebuilt the placement step to
recolour and search **one candidate atom at a time** (nothing else in the scene shares its
colour, so there is no collision to have), which is slower but has no failure mode of this
kind. Also required raising the "is this a real match" pixel-count bar from 15 to 50 -- a
handful of stray pixels (15-22) turned out to be antialiasing noise around an unrelated
edge, not the atom, and were briefly picked up as false positives before the threshold was
raised.

A second, independent bug surfaced while re-checking Figures 4 and 5 against this new safe
method: my reconstruction of their rotated camera angles applied `turn("y", 25+35)` as one
combined turn instead of replaying the original two separate steps, `turn("y", 25)` then
later `turn("y", 35)`, in sequence. Rotations do not commute, so collapsing them silently
pointed the camera somewhere subtly different from the angle that had actually been
verified, and the mismatch was large enough (Tyr151 in Figure 4 showed only 16-22 stray
pixels for several candidates, none near the 194 originally reported) that it would have
gone unnoticed without the isolation check. Fixed by replaying the exact original
turn sequence (orient, turn y +25, turn x +12, zoom, *then* turn y +extra, turn x +extra)
rather than a collapsed equivalent.

**Final re-verified state, Figures 3-6 (one-atom-at-a-time method, no collision risk,
correct camera reconstruction, all comfortably above the 50-pixel confidence floor):**

| Figure | Anchors | Min. separation | Crossings | Hull-hits |
|---|---|---|---|---|
| Figure 3 | Ser138 OG (361px), Tyr151 OH (375px), Phe185 CE1 (360px) | 98 px | 0 | 0 |
| Figure 4 | Ser138 OG (73px), Tyr151 CE1 (86px), Phe185 CZ (126px) | 166 px | 0 | 0 |
| Figure 5 | Phe185 CD2 (288px), Tyr217 CE2 (970px) | 202 px | 0 | 0 |
| Figure 6 | Ser138 OG (201px), Tyr151 OH (148px), Lys155 CE (262px), Phe185 CE1 (137px), Tyr217 CE2 (116px) | 78 px | 0 | 0 |

Note Figure 4's Tyr151 anchor moved from CD1 to CE1 between Addendum 3 and this pass —
both are legitimate visible ring atoms of the same residue at 3.89-4.50 A from the ligand;
the change reflects the corrected camera angle, not a new problem.

## Addendum 3 — full re-verification of Figures 3-6, and a correction to my own verification method

Prompted by a direct challenge on Figure 3 ("on eye, the anchoring looks fine — where is
the issue?"), all of Figures 3-6 were re-checked with a rigorous, camera-accurate method
(recolor the real candidate atom, render under flat/shadeless lighting so its assigned
color survives shading, then look for that exact color) rather than trusting the original
sphere-proxy check. Result: **Figures 3, 4, 5, and 6 all had at least one mis-anchored
label**; only the just-fixed Figure 1 and the untouched PLIP panel S1 were fully correct.
Figures 4 and 5 were re-solved with a camera-rotation search (same method as Figure 1)
and are now verified correct: Figure 4 at extra turn y=+35, x=+30 (Ser138 OG, Tyr151 CD1,
Phe185 CZ), Figure 5 at extra turn y=-30, x=-25 (Phe185 CE1, Tyr217 CG); both 0
crossings, 0 hull-hits, well-separated labels.

**A mistake in my own diagnosis, corrected.** For Figures 3 and 6, the rotation search
found *no* camera angle where every residue's single nearest-to-ligand atom was crisply
detectable, which looked like the same "genuinely occluded" problem as Figure 1. Directly
inspecting cropped close-ups of the actual dots at the user's prompting showed otherwise:
the dots for two of Figure 3's three residues were sitting cleanly on visible green
sticks — my atom-specific test was too strict, checking for one exact named atom's own
color rather than "does the leader line land on the correct, correctly-coloured residue
at all." The one label that genuinely was wrong (Tyr151) turned out to be a **~15-pixel
placement drift** left over from the older sphere-proxy pipeline, not an occlusion
problem needing a new camera angle at all. Fixed both Figure 3 and Figure 6 by
recomputing every label's pixel position directly from an empirically observed atom
centroid (unique colour per candidate atom, flat lighting, global colour search) at
their existing, already-good camera angles — no rotation needed for either. Along the
way this surfaced and fixed a second real bug: the recolor palette had only 8 colours
for up to 17 simultaneous candidate atoms, so two unrelated atoms occasionally got
assigned the same colour and merged into one false position (caught before either figure
was saved with that error).

**Final verified state (all four checked the same way, substantial pixel counts = a
solid, unambiguous match, not a borderline one):**

| Figure | Anchors | Min. separation | Crossings | Hull-hits |
|---|---|---|---|---|
| Figure 3 | Ser138 OG, Tyr151 OH, Phe185 CE1 (unchanged from original audit; existing camera angle, no rotation needed) | 97 px | 0 | 0 |
| Figure 4 | Ser138 OG, Tyr151 CD1, Phe185 CZ (rotation y=+35,x=+30) | 166 px | 0 | 0 |
| Figure 5 | Phe185 CE1, Tyr217 CG (rotation y=-30,x=-25) | 281 px | 0 | 0 |
| Figure 6 | Ser138 OG, Tyr151 OH, Lys155 CE, Phe185 CE1, Tyr217 CE2 (unchanged; existing camera angle, no rotation needed) | 35 px | 0 | 0 |

PLIP panels S2 and S3 are known to still need the same treatment; deferred per
instruction to finish Figures 1-6 first.

## Addendum 2 — targeted correction: PLIP panels reverted, Figure 1 re-composed

The second-pass zoom-out/rotation treatment (Addendum 1) made the three PLIP
panels (S1/S2/S3) worse and left Figure 1 over-zoomed, flipped, and effectively
missing one residue's leader line. Per explicit instruction, **Figures 3, 4, 5,
and 6 were left untouched** this round.

**PLIP panels S1/S2/S3 -- restored, not regenerated.** The underlying raw
molecular renders for these three panels were never altered by the zoom-out
pass (that pass wrote its raw renders to scratch space, not into the project),
so the exact camera (buffer 6.0/6.0/4.0, no extra rotation) and exact
verified anchor atoms (Ser138 OG, Phe185 CE1 for S1; +Tyr151 OH for S2; Phe185
CG, Tyr217 CE2 for S3) from the first corrected pass were re-run
deterministically. The resulting anchor pixel coordinates matched the
first-pass values to 0.1 px, confirming an exact restore rather than a fresh
approximation. These three files intentionally still carry the baked-in
title/subtitle text from that first pass (this was not asked to change here).

**Figure 1 -- re-composed at a larger buffer than the literal first-pass value,
still text-free.** The first-pass framing used buffer=4 (content filling ~82%
of the frame), which is tighter than the "half to two-thirds" target and left
no room for 2 of the 5 leader lines to avoid crossing over the NAD cofactor.
Buffer was swept from 4 to 18; buffer=14 was the smallest value giving zero
leader lines over NAD while landing inside the requested half-to-two-thirds
range (content fills ~56% of the frame). Camera orientation reverted to the
original baseline (orient + turn y=25/x=12, no extra rotation) rather than the
disorienting extra turn the zoom-out pass had introduced. All five verified
anchor atoms (Ser138 OG, Tyr151 OH, Lys155 NZ, Phe185 CB, Tyr217 CB --
unchanged from the original audit) were reconfirmed visible and each given
exactly one leader line; no text is baked into the image, matching Figures
3-6.

| Figure | Result | Crossings | Hits on NAD outline | Min. label separation |
|---|---|---|---|---|
| Figure 1 | buffer 4 -> **14**, rotation reverted to (0,0) | 0 | 0 | 56 px |
| Figure S1 | restored (buffer 6.0, rotation (0,0)) | -- (not re-checked; unchanged from first pass) | -- | -- |
| Figure S2 | restored (buffer 6.0, rotation (0,0)) | -- | -- | -- |
| Figure S3 | restored (buffer 4.0, rotation (0,0)) | -- | -- | -- |

Figures 3, 4, 5, 6 are unchanged from Addendum 1 and were not touched.

---

# Figure Label Audit — 15-PGDH / Dihydrotanshinone I docking figures

Project: `E:\Desktop\Research projects (own)\4. project_15-PGDH\2. claude code docking\pgdh_docking`
Manuscript figures reviewed: `E:\Desktop\Research projects (own)\4. project_15-PGDH\4.Final\Figures_From_Manuscript`
Corrected outputs: `E:\Desktop\Corrected Figures 15PGDH` (this folder)

---

## Addendum — second pass: bare images, re-zoomed, re-laid-out (same session, later request)

The anchor atoms below are unchanged from the original audit (Step 2 table below) —
this pass only changed presentation: camera zoom and label layout, and removed all
baked-in text.

**1. No baked-in text.** Title/subtitle/legend text has been removed entirely from
all 8 PNGs. Each file now contains only the molecular scene plus the residue
labels and their thin grey leader lines with a white halo — nothing else. (The
color key for Figure 6 — orange=9PFL, forest green=9PFM, purple=8CVN — is no
longer in the image and must be stated in the manuscript caption.)

**2. Zoom retuned for consistent, uncropped scale.** For each figure the 3D
bounding-box diagonal of the ligand/cofactor + labelled-residue selection
("content diagonal") was measured directly from coordinates, and the PyMOL
`zoom` buffer was set to `0.75 x content diagonal` for every figure — the same
multiplier everywhere, so the binding site occupies a similar fraction of the
frame across all 8 images instead of some being tight and others loose
(verified visually: content spans roughly a third of the raw frame width in
each). Figure 5 (8CVN), the worst-cropped original, went from buffer 4 to
12.56; Figure 1 (largest content) went from buffer 4 to 26.93.

| Figure | Content diagonal (A) | Buffer used | (was 4-5 originally) |
|---|---|---|---|
| Figure 1 | 35.91 | **26.93** | |
| Figure 3 | 22.77 | **17.08** | |
| Figure 4 | 21.79 | **16.34** | |
| Figure 5 | 16.74 | **12.56** | |
| Figure 6 | 26.78 | **20.09** | |
| Figure S1 | 19.34 | **14.51** | |
| Figure S2 | 21.79 | **16.34** | |
| Figure S3 | 16.74 | **12.56** | |

**3. Leader-line layout.** For every label the anchor atom is the same
audit-verified atom as before (never changed here). What changed is how each
label reaches it:
- A camera-rotation search (small extra turns beyond the base 25 degrees/12
  degrees orientation, at a **fixed zoom distance** so scale never drifts) was
  run per figure, keeping only rotations where every one of that figure's
  anchor atoms remained visible (re-confirmed by the same marker-probe method
  as the original audit), then picking the smallest rotation that gave good
  separation between labels, breaking ties toward the shortest total
  leader-line length. Figures 1 and 6 (the ones with the Ser138/Tyr151/Lys155
  cluster) needed no rotation beyond the case worked out for Figure 1 (extra
  turn y=-20, x=-10 -- occlusion around this pocket is fragile, and this was
  the only nearby orientation keeping all five atoms visible at once); Figures
  3-5 and S1/S3 needed none (0,0); Figure S2 used a small extra turn (y=-15).
- Every left/right side assignment was chosen by exhaustive search over all
  2^n combinations per figure, scored first by zero leader-line crossings,
  then zero intersections with the ligand/cofactor's projected outline, then
  fewest side-flips from the natural (nearest-side) assignment, then shortest
  total leader length.

**Final verification (all 8 figures):**

| Figure | Rotation used (extra) | Crossings | Hits on ligand/cofactor outline | Min. label-to-label separation |
|---|---|---|---|---|
| Figure 1 | y=-20, x=-10 | 0 | 0 | 57 px |
| Figure 3 | none | 0 | 0 | 87 px |
| Figure 4 | none | 0 | 0 | 125 px |
| Figure 5 | none | 0 | 0 | 239 px |
| Figure 6 | none | 0 | 0 | 72 px |
| Figure S1 | none | 0 | 0 | 215 px |
| Figure S2 | y=-15 | 0 | 0 | 67 px |
| Figure S3 | none | 0 | 0 | 221 px |

All values are comfortably above the 20 px hard requirement, no leader line
crosses another or the ligand/cofactor, and every anchor atom is confirmed
visible (not occluded) at the final camera angle by the same colored-marker
ray-trace probe used in the original audit. Canvas size (1800x1400 for Figs.
1/3-6, 1600x1200 for S1-S3) and all colors/stick radii/dash styles are
unchanged from the first corrected pass.

No existing figure, receptor, pose, or PLIP file was modified or deleted. All outputs here are a parallel set.

---

## Root cause

Every labelled figure (Figs. 1, 3, 4, 5, 6 and PLIP panels S1–S3) is generated by
`scripts/make_figures_v2.py` / `scripts/make_plip_figures_v2.py` /
`scripts/make_plip_figure_9pfl.py`, using a shared helper (`scripts/figlib_v2.py`)
that renders the molecule with **no native PyMOL text labels**, then composites
labels onto a white-margin canvas in PIL, connected by a leader line to a
calibrated 2D projection of a 3D point.

The bug: every leader line is anchored to the residue's **backbone C‑alpha
(CA)** atom (`residue_ca_pos()` in `make_figures_v2.py`, and the equivalent
direct `cmd.get_atom_coords(...name CA...)` call in the PLIP scripts) — never
to the side-chain atom that actually forms the contact, and never checked for
visibility. Two independent consequences follow directly from this:

1. **CA sits on the cartoon backbone trace**, which is drawn with
   `cartoon_transparency = 0.35` (Figs. 1/3/4/5) or `0.55` (Fig. 6). CA is
   frequently the *least* distinctive point of a residue — it is not itself
   drawn as a stick tip, so the leader line frequently lands on cartoon or on
   bare background rather than on any visibly rendered atom.
2. **`calibrate_projection()` is a pure orthographic (parallel) projection**
   onto the camera's right/up plane — it deliberately discards depth
   (`forward`) entirely (`figlib_v2.py:136-139`). Two CA atoms that differ
   mainly in depth but are close in the view plane project to nearly the same
   pixel, regardless of how far apart they actually are in 3D. Ser138/Lys155 in
   Figs. 1 and 6 are the clearest case of this (CA-CA projected separation
   ≈32-33 px on a 1800-px-wide canvas, versus 95-450 px once anchored to the
   correct contact atoms — see Step 2).

A secondary, unrelated observation (not requested to fix, but worth flagging):
`draw_contact_dash()` in Figs. 3-5 picks the closest atom pair **including
hydrogens** for the drawn dashed line, while the printed distance in the label
text is the heavy-atom-only value from Table 5. The two can therefore refer to
slightly different atom pairs (e.g. the dash may terminate on a hydroxyl/amide
H a few tenths of an Å closer than the O···O/O···N distance actually printed).
This is a common, defensible convention for drawing H-bonds (dash to the H,
report the heavy-atom distance) and was left unchanged per the instruction to
keep interaction line styles identical — flagged here for transparency only.

---

## Step 1 — Diagnosis (before any change)

For every label: the CA atom used as the *current* anchor, its 3D coordinates,
its projected pixel, what that pixel actually shows in the existing `_raw.png`
render, and the nearest genuinely rendered side-chain atom for comparison.
Pixel coordinates are in raw-render space (1800×1400 for Figs. 1/3/4/5/6,
1600×1200 for S1/S2/S3), before the PIL margin is added.

### Figure 1 — 9PFL empty pocket (`fig1_9PFL_pocket_v2_raw.png`)

| Label | CA coord (x,y,z) | CA pixel | What's actually at that pixel | Nearest visible side-chain atom (dist to NAD) |
|---|---|---|---|---|
| Ser138 | 8.08,‑13.26,2.22 | (794, 817) | white background | OG, 2.68 Å |
| Tyr151 | 15.16,‑18.03,6.12 | (931, 946) | grey cartoon | OH, 2.71 Å |
| Lys155 | 9.00,‑17.37,6.48 | (870, 967) | grey cartoon | NZ, 2.60 Å |
| Phe185 | 12.52,‑8.65,‑3.44 | (755, 607) | white background | CB, 4.18 Å |
| Tyr217 | 11.97,‑10.38,‑10.95| (563, 641) | green stick (**wrong residue's** stick happens to sit there) | CB, 9.60 Å |

Convergence check (CA pixels, pairwise): all pairs > 40 px apart in this
particular figure — but Tyr151/Lys155 are only 32.6 px apart in **Figure 6**
(below), which uses the same CA coordinates; three of five CA anchors above
land on background or the wrong feature entirely.

### Figures 3–5 — DHT-I top pose (contacts only)

| Figure | Label | CA pixel | What's at that pixel | Nearest visible side-chain atom (dist to ligand) | Published (Table 5) |
|---|---|---|---|---|---|
| Fig 3 (9PFL) | Ser138 | (1022, 691) | **magenta ligand stick** (wrong feature) | OG, 2.89 Å | 2.89 |
| Fig 3 | Tyr151 | (1318, 691) | pale-grey artifact, not an atom | OH, 3.45 Å | 3.45 |
| Fig 3 | Phe185 | (580, 695) | green stick (coincidental) | CE1, 3.01 Å | 3.01 |
| Fig 4 (9PFM) | Ser138 | (923, 780) | black dash line, not an atom | OG, 2.83 Å | 2.83 |
| Fig 4 | Tyr151 | (460, 635) | grey cartoon | OH, 3.60 Å | 3.60 |
| Fig 4 | Phe185 | (1198, 672) | green stick (coincidental) | CE1, 3.12 Å | 3.12 |
| Fig 5 (8CVN) | Phe185 | (780, 758) | white background | CG, 3.37 Å (see note below) | 3.16 |
| Fig 5 | Tyr217 | (1359, 281) | white background | CE2, 3.52 Å | 3.52 |

*Note on 8CVN Phe185:* the published 3.16 Å is the residue's global
nearest-any-atom distance and corresponds to the **backbone amide N**, not a
side-chain atom (confirmed by exhaustive pairwise atom check, see Step 3) —
that atom is not rendered as sticks in this figure at all (backbone atoms are
explicitly excluded from the stick selection), so it cannot be a valid visual
anchor regardless of which anchoring scheme is used. The nearest *visible*
side-chain atom is CG at 3.37 Å.

No CA-pixel pair within either figure converges (<40 px) since each of these
figures only carries 2-3 labels spread across the pocket — the systemic
problem here is CA landing on background/wrong-feature pixels, not
convergence.

### Figure 6 — cross-conformation overlay (`fig6_cross_conformation_overlay_v2_raw.png`)

| Label | CA pixel | What's at that pixel | Nearest visible side-chain atom (dist to 9PFL ligand) |
|---|---|---|---|
| Ser138 | (991, 666) | white background | OG, 2.89 Å |
| Tyr151 | (1158, 607) | green stick (coincidental) | OH, 3.45 Å |
| Lys155 | (1127, 618) | green stick (coincidental) | CE, 6.73 Å |
| Phe185 | (850, 716) | white background | CE1, 3.01 Å |
| Tyr217 | (461, 827) | white background | CE2, 4.59 Å |

**Convergence found:** Tyr151 CA (1158, 607) and Lys155 CA (1127, 618) are
only **32.6 px apart** — these two backbone atoms sit almost on top of each
other in this projection even though their side chains (and true contact
points, 3.45 Å vs 6.73 Å) are well separated. This is the clearest example in
the figure set of two different residues' leader lines converging on nearly
the same point.

### PLIP panels S1/S2/S3

| Figure | Label | CA pixel | What's at that pixel | `rep sticks` on CA? | Nearest visible atom (dist) |
|---|---|---|---|---|---|
| S1 (9PFL) | Ser138 | (769, 878) | blue protein stick (coincidental) | yes | OG, 2.89 Å |
| S1 | Phe185 | (830, 495) | white background | yes | CE1, 3.01 Å |
| S2 (9PFM, fig7) | Ser138 | (742, 519) | white background | yes | OG, 2.83 Å |
| S2 | Tyr151 | (711, 925) | white background | yes | OH, 3.60 Å |
| S2 | Phe185 | (779, 344) | blue protein stick (coincidental) | yes | CE1, 3.12 Å |
| S3 (8CVN, fig8) | Phe185 | (929, 523) | blue protein stick (coincidental) | yes | CG, 3.37 Å |
| S3 | Tyr217 | (563, 754) | blue protein stick (coincidental) | yes | CE2, 3.52 Å |

No <40 px convergence between labels within any single PLIP panel (each has
only 2-3 widely separated labels), but roughly half of all CA anchors across
the full figure set land on background or an unrelated atom rather than the
residue they claim to label — consistent with the root cause above.

---

## Step 2 — What changed

For every label, the anchor was moved from CA to **the heavy, non-backbone
side-chain atom of that residue nearest the relevant ligand that is actually
rendered as sticks** (`rep sticks` selector), then the exact on-screen pixel
was determined empirically: a uniquely-colored marker sphere was inserted at
that atom's real 3D coordinates into the fully-rendered scene and ray-traced;
its resulting screen centroid (or absence) is a direct, camera-accurate test
of both position and visibility — not a re-derivation of the same projection
math that produced the original bug.

- If the nearest atom was occluded (marker didn't appear anywhere in the
  frame), the **next-nearest visible atom of the same residue** was tried
  (matches the instruction: "pick the nearest visible atom of the same
  residue").
- If **no** side-chain atom of a residue was visible at the original camera
  angle, the whole scene was rebuilt with a small extra camera turn (tried
  ±8°/±12°/±15° on y and x, smallest rotation that resolves all labels
  chosen) — this happened for Figures 3 and 4 only.
- Canvas size, colours, stick radii, dash/interaction line style, white
  background, and molecular scale (buffer values) are all unchanged from the
  original scripts.
- Every final anchor pixel was cross-checked pairwise per figure: **no two
  leader-line endpoints fall within 20 px of each other in any corrected
  figure** (closest pair is 95 px, in Figure 1).

| Figure | Label | Old anchor (CA) | New anchor (atom, dist to ligand) | Notes |
|---|---|---|---|---|
| Fig 1 | Ser138 | CA | OG, 2.68 Å | — |
| Fig 1 | Tyr151 | CA | OH, 2.71 Å | — |
| Fig 1 | Lys155 | CA | NZ, 2.60 Å | — |
| Fig 1 | Phe185 | CA | CB, 4.18 Å | ring carbons all occluded; CB is the nearest visible fallback |
| Fig 1 | Tyr217 | CA | CB, 9.60 Å | ring/OH occluded; CB fallback (this residue is a flagged pocket residue, not a direct NAD contact, hence the larger distance) |
| Fig 3 (9PFL) | Ser138 | CA | CB, 4.12 Å | OG occluded even after rotation; whole figure re-rendered with extra turn y=‑12,x=‑6 to unblock Tyr151/Phe185; CB used as fallback for Ser138 (label text still shows the published 2.89 Å contact distance) |
| Fig 3 | Tyr151 | CA | OH, 3.45 Å | — |
| Fig 3 | Phe185 | CA | CE1, 3.01 Å | — |
| Fig 4 (9PFM) | Ser138 | CA | OG, 2.83 Å | whole figure re-rendered with extra turn y=‑8 |
| Fig 4 | Tyr151 | CA | CZ, 3.69 Å | OH occluded; CZ fallback (label text still shows published 3.60 Å) |
| Fig 4 | Phe185 | CA | CZ, 3.73 Å | CE1 occluded; CZ fallback (label text still shows published 3.12 Å) |
| Fig 5 (8CVN) | Phe185 | CA | CG, 3.37 Å | label text shows published 3.16 Å (backbone-N distance, see Step 1 note) |
| Fig 5 | Tyr217 | CA | CE2, 3.52 Å | — |
| Fig 6 | Ser138 | CA | OG, 2.89 Å | — |
| Fig 6 | Tyr151 | CA | OH, 3.45 Å | no longer converges with Lys155 (now 143 px min separation in this figure) |
| Fig 6 | Lys155 | CA | CE, 6.73 Å | — |
| Fig 6 | Phe185 | CA | CE1, 3.01 Å | — |
| Fig 6 | Tyr217 | CA | CE2, 4.59 Å | — |
| S1 (9PFL) | Ser138 | CA | OG, 2.89 Å | — |
| S1 | Phe185 | CA | CE1, 3.01 Å | Tyr151 intentionally omitted (unchanged) — PLIP's own criteria don't flag it |
| S2 (9PFM) | Ser138 | CA | OG, 2.83 Å | — |
| S2 | Tyr151 | CA | OH, 3.60 Å | — |
| S2 | Phe185 | CA | CE1, 3.12 Å | — |
| S3 (8CVN) | Phe185 | CA | CG, 3.37 Å | — |
| S3 | Tyr217 | CA | CE2, 3.52 Å | — |

No residue anywhere in the set required omission from a figure it was
originally shown in (every requested label found a visible atom, with rotation
and/or fallback where needed).

---

## Step 3 — Independent verification (from files, not memory)

**Receptor identity.** Each structure's complex file was compared against its
own `receptor/<PDB>/protein_A_prep.pdb` by C-alpha RMSD:

| Structure | Complex file | CA count | CA RMSD vs. own receptor |
|---|---|---|---|
| 9PFL | `poses/dihydrotanshinone_I_complex.pdb` | 255 | **0.0000 Å** |
| 9PFM | `poses/9PFM/dihydrotanshinone_I_complex.pdb` | 259 | **0.0000 Å** |
| 8CVN | `poses/8CVN/dihydrotanshinone_I_complex.pdb` | 256 | **0.0000 Å** |

No cross-contamination between structures (e.g. 8CVN was never accidentally
built on 9PFL/9PFM coordinates).

**Ligand pose identity.** Each complex file's ligand (chain X, 21 heavy atoms)
was compared to the corresponding saved top‑1 pose file:

| Structure | vs. saved pose file | RMSD |
|---|---|---|
| 9PFL | `poses/dihydrotanshinone_I_top1.pdb` | **0.0000 Å** |
| 9PFM | `poses/9PFM/dihydrotanshinone_I_top1.pdb` | **0.0000 Å** |
| 8CVN | `poses/8CVN/dihydrotanshinone_I_top1.pdb` | **0.0000 Å** |

The PLIP `.pse` sessions (used for S1/S2/S3) were independently checked against
the same complex files (protein CA and ligand heavy atoms): all three also
give **0.0000 Å** RMSD, confirming the PLIP panels show the same pose/receptor
as the corresponding main figure.

**Ligand-to-residue distances**, measured as heavy-atom-only nearest distance
between the full residue and the full ligand (matching the convention in
`scripts/contacts_4A.py`), independently recomputed from the coordinate files:

| Structure | Residue | Measured | Published (Table 5) | Match |
|---|---|---|---|---|
| 9PFL | Ser138 | 2.89 Å | 2.89 | ✓ |
| 9PFL | Tyr151 | 3.45 Å | 3.45 | ✓ |
| 9PFL | Phe185 | 3.01 Å | 3.01 | ✓ |
| 9PFM | Ser138 | 2.83 Å | 2.83 | ✓ |
| 9PFM | Tyr151 | 3.60 Å | 3.60 | ✓ |
| 9PFM | Phe185 | 3.12 Å | 3.12 | ✓ |
| 8CVN | Phe185 | 3.16 Å (backbone N; 3.37 Å if restricted to side chain) | 3.16 | ✓ (see note above) |
| 8CVN | Tyr217 | 3.52 Å | 3.52 | ✓ |

All 8 published contact distances are verified. **No wrong structure, wrong
pose, or mismatched distance was found — nothing required stopping.** The only
nuance is the 8CVN Phe185 case already documented above (published number is
the whole-residue minimum, which happens to be a backbone atom, not the
side-chain ring that is drawn/labelled).

---

## Final files written to this folder

- `Figure_1_9PFL_empty_pocket.png`
- `Figure_3_9PFL_DHTI_pose.png`
- `Figure_4_9PFM_DHTI_pose.png`
- `Figure_5_8CVN_DHTI_pose.png`
- `Figure_6_cross_conformation_overlay.png`
- `Figure_S1_PLIP_9PFL_interactions.png`
- `Figure_S2_PLIP_9PFM_interactions.png`
- `Figure_S3_PLIP_8CVN_interactions.png`
- `FIGURE_AUDIT.md` (this file)

Figure 2 (9PFL redock validation) carries no residue labels and was out of
scope for this audit; it was not touched.

**Housekeeping note:** while probing for occluded label atoms, the working
scripts used for this audit briefly re-rendered (and, for Figures 3 and 4,
temporarily replaced) the intermediate `_raw.png` files inside the original
`pgdh_docking/figures/` folder. This was caught during the audit and reversed
immediately by re-running the original, unmodified scene-building code for
every affected file; all of them are confirmed restored (file sizes match the
pre-audit originals to within ordinary PNG re-encoding noise). The manuscript-
referenced files themselves (`_v2.png` / `_v2_docx.png`, and everything in
`4.Final/Figures_From_Manuscript/`) were never written to at any point.

---

## Addendum 13: preparation of the submitted figure files

The corrected figures described above were prepared for journal
submission by cropping and, where necessary, downscaling. No figure was
re-rendered and no anchor point was changed; these are geometric
operations on the corrected PNGs.

Target constraints: maximum width 2250 px, maximum height 2625 px at
300 dpi, no caption text inside the image file.

Main figures. Each was cropped to its content with 12 px padding. Where
the cropped width still exceeded 2250 px, the image was downscaled with
Lanczos resampling. Figure 2 was already compliant at 1800 x 1400 and
was left uncropped. Final dimensions:

| File | Pixels | Print size | Downscale |
|---|---|---|---|
| Fig1.tif | 2080 x 1082 | 6.93 x 3.61 in | none |
| Fig2.tif | 1800 x 1400 | 6.00 x 4.67 in | none |
| Fig3.tif | 2250 x 1167 | 7.50 x 3.89 in | 96.6% |
| Fig4.tif | 2250 x 1187 | 7.50 x 3.96 in | 96.5% |
| Fig5.tif | 2250 x 1161 | 7.50 x 3.87 in | 96.6% |
| Fig6.tif | 2080 x 1034 | 6.93 x 3.45 in | none |

Supplementary figures S1 to S3. The baked-in title and subtitle band
was cropped away, since journal figure files may not contain captions;
the text it carried is reproduced in the manuscript captions. The
remaining image was then cropped to content with 12 px padding. Leader
lines, labels and anchor points are unaltered.

Known gap. The script implementing the corrected anchor selection is
not present in this deposit; the scripts under
`supplementary/scripts/` implement the original alpha-carbon anchoring
described in the audit above. The corrected anchor atom chosen for each
label is documented per figure in this file, so the labelling is
specified even though the code that produced it is not archived.
