# 3D-printed case: PowerMUX 54 Solid State ATS (rev F board)

![render](case_render.png)

![lid](lid_render.png)

![preview](case_preview.png)

`powermux54_case.scad` is a parametric OpenSCAD model with three printable parts (base, lid, light pipe). Its dimensions
come from the KiCad board and the connector drawings.

**Status: printed twice; four fixes in all.** On the first print the lid stood 0.5 mm proud of the walls once the
heat-set inserts were fitted, so the lid's four clamp pillars are now 0.7 mm shorter (`pillar_trim`; 0.5 mm still left the second print slightly proud). The screw-head
recesses are 0.5 mm wider (6.7 mm), so a screw that goes in slightly off-axis still seats. The base's insert holes now go
1.4 mm deeper, so the easier-to-find M3 × 20 screws fit. On the second print the M3 × 20 tips pushed through the 0.6 mm
floor under each hole and dented the case bottom, so the board now sits 1.5 mm higher (5.5 mm standoffs) and the floor
under each hole is 1.2 mm: the tips stop 1.8 mm short of it. That version hasn't been printed yet. The model is adapted from the [PowerMUX 5C](https://github.com/DMD486/PowerMUX-5C) case, which has been
printed and fitted (see its [`case/`](https://github.com/DMD486/PowerMUX-5C/tree/main/case)). It keeps that case's construction: screws through the lid into
heat-set inserts, a locating lip, push-in light pipes and engraved labels sized for a 0.4 mm nozzle. It includes the
5C's fixes from its first print. `fit_check.py` places the real KiCad board model inside the rendered parts and finds
no collisions (see "Fit check" below). The printable STLs are in `stl/`, and all three are watertight.

## What's different from the 5C case

| | PowerMUX 5C | PowerMUX 54 |
|---|---|---|
| Board | 60 × 50 mm | 72 × 58.5 mm |
| Tallest parts | 4.5 mm push-in terminal | 11.0 mm DC jacks, 10.0 mm KF301 terminal |
| Connector openings | Closed windows for the USB-C receptacles, which sit inside the walls | **Slots open to the top of the wall** for the three DC jacks, because each jack's nose overhangs the board edge by 1.5 mm. With closed windows the board couldn't be lowered into the base. A **key on the lid** fills each slot from 1 mm above the jack up to the lid. |
| Output | USB-C | DC jack J5, plus a **5.5 mm round hole** for the J3 pigtail cable, centred on the case's height and entirely in the base wall (the lid forms no part of it). Set `pigtail = false` if J3 isn't used. |
| Alarm terminal | Push-in: two release-button holes in the lid | Screw terminal: two 4.5 mm screwdriver holes in the lid over its screws, and a window in the front wall for the wire entries |
| Lid lip | All round | Left out along the front over the LED row and the terminal screws, which sit close to the front wall. The side and rear lips still locate the lid, and the keys locate it too. |
| Screws | M3 × 12 | **M3 × 20** (M3 × 18 also fits) |
| Lid title | PowerMUX 5C | **PowerMUX 54** |

## Files

| File | What it is |
|---|---|
| `powermux54_case.scad` | The model. Set `part` to `base`, `lid`, `pipe` (printable) or `assembly` (exploded view in OpenSCAD's GUI). |
| `stl/powermux54_base.stl`, `stl/powermux54_lid.stl`, `stl/powermux54_pipe.stl` | Printable parts, already in print orientation. Print the pipe four times. |
| `case_render.png`, `lid_render.png` | Shaded renders with the KiCad board inside: closed from the front and the rear, lid lifted, base from above, and the lid's top and underside. The tall black cylinder near the rear is the optional C4, which KiCad's model includes. |
| `render_case.py` | Makes those two renders in software (numpy depth buffer, no OpenGL needed; OpenSCAD's own PNG export needs an OpenGL framebuffer). Run `fit_check.py` first, then `python render_case.py`. |
| `fit/lid_top_labels.png` | The lid cut at the engraving depth, seen standing at the front: checks that the labels read the right way. Made from `fit/lid_labels.scad`. |
| `case_preview.png`, `preview_case.py` | The dimensioned 2D drawing above (`python preview_case.py case_preview.png`). |
| `fit_check.py` | Renders the parts in place and checks them against the board model and against each other (lid and light pipes against the base). Writes `fit/` (assembly views and working STLs). |
| `render_views.py` | Quick shaded views of any STL (from the 5C case; it doesn't hide far faces, so `fit/assembly.png` can look see-through): `python render_views.py out.png part.stl ...` |
| `board/powermux54_board.stl` | The assembled board, exported from KiCad (`kicad-cli pcb export stl --subst-models`). |

## Layout

| Face | Openings | Labels |
|---|---|---|
| **Rear** | Two 11.5 mm-wide slots for the input jacks, open to the top. Each is closed by the lid's key 12 mm above the board, leaving an 11.5 × 12.3 mm opening round the jack face. That clears a plug overmold up to about 11 mm across. The jack noses sit 0.7 mm inside the wall's outer face. | IN A, IN B |
| **Front** | The same jack slot for J5. A 5.5 mm round hole for the pigtail (J3) cable, centred 12.3 mm up (half the case height), with 7.6 mm of base wall above it. A 6 mm-high window in front of the KF301's wire entries. | OUT, OUT, ALARM |
| **Lid** | Light pipes over the four LEDs, a recessed TEST hole (press with a paperclip), and two 4.5 mm holes over the alarm terminal's screws | PowerMUX 54, one letter behind each LED (A = input A, B = input B, O = output, A = alarm), and T behind the TEST hole. They read correctly when standing at the front. |

Seen from the front, the pigtail OUT is on the left, then the J5 OUT, then ALARM on the right. Seen from behind, IN B is
on the left and IN A on the right. As in the 5C model, positions are KiCad board coordinates and `bx()` mirrors x, because
KiCad's y axis points the other way to OpenSCAD's. Without that, the case would be a mirror image of the board.

## Dimensions

| Feature | Value |
|---|---|
| Outside size | **77.0 × 62.9 × 24.6 mm** (W × D × H) |
| Walls, floor, lid | 2.0 mm |
| Board | On 5.5 mm standoffs. The jacks, terminal and pigtail are through-hole: **trim their leads to 4.5 mm or less** under the board. |
| Clearance over the board | 13.5 mm (`above`). The DC jacks (11.0 mm) run under the lid's 2 mm locating lip at the rear and front, with 0.5 mm clear. The KF301 terminal is 10.0 mm. The optional C4 (about 10 mm) also fits. |
| Fixing | **4 × M3×20 cap screws** go through the lid, down lid pillars, through the board's mounting holes and into M3 heat-set inserts in the standoffs. The inserts can be up to 4.8 mm long, e.g. M3 × 4. The insert holes are blind, stopping 1.2 mm above the bottom (`insert_floor`), so the underside stays flat. One set of screws holds both the board and the lid. The heads seat 23.0 mm above the case bottom, so an M3 × 20's tip ends 3.0 mm above the bottom: through the insert and **1.8 mm short of the hole's floor**. That margin covers a screw at the long end of its tolerance (±0.4 mm), a deeper head recess or a thinner floor from the print. M3 × 18 also works (tip 5.0 mm up, 2.5 mm into the insert); M3 × 16 is too short. History: before 2026-12-05 the floor filled the holes back in up to 2.0 mm, so an M3 × 20 hit bottom before its head seated; then, with the holes at 0.6 mm and the board 1.5 mm lower, the tips pushed through the floor and dented the case bottom. The lid pillars end 0.7 mm short of the board (`pillar_trim`): with the inserts fitted, full-length pillars held the lid 0.5 mm proud of the walls, and at 0.5 mm the second print's lid still rested on the pillars rather than the walls. The head recesses in the lid's top are 6.7 mm across and 1.6 mm deep (`head_d`, `head_h`): the heads measure 5.5–5.6 mm, and the extra room lets a screw that goes in slightly off-axis still seat. |
| Bottom | Completely flat, for printing. Stick-on rubber feet can go anywhere on it. |
| Labels | Engraved 0.8 mm deep. LED letters 3.0 mm, T 3.2 mm, wall labels 3.4 mm, title 6.0 mm. These are the 5C's sizes (its title was 4.6 mm), which print legibly on a standard 0.4 mm nozzle. |

## Fit check

`python fit_check.py` (2026-12-04): **pass, no collisions.** Smallest gaps between the case and the board or its parts,
away from the four screw posts where the board is meant to be clamped:

| Part | Smallest gap | Where |
|---|---|---|
| Base | 0.20 mm | Board edge to the front and rear walls (the designed end gap) |
| Lid | 0.50 mm | The locating lip over the DC jacks (designed) |
| Light pipes | 0.51 mm | Above the LEDs (`led_top` is 1.1 mm, as on the 5C, which uses the same LEDs) |

The lid and the light pipes don't overlap the base anywhere.

Limits of the check:
- **Missing 3D models:** KiCad has none for the DC-005 jacks, the KF301 terminal or (in KiCad 10) the TS-1187A switch, so those are datasheet-sized blocks (the same ones `pcb_dummy()` draws). The pigtail cable isn't modelled.
- **What it covers:** solid-to-solid clearance only. It can't say how a real plug's overmold or a wire fits through its opening.

## Assembly

1. **Inserts:** press the four M3 heat-set inserts into the standoffs.
2. **Pigtail (if fitted):** feed the cable's bare end through the 5.5 mm hole from outside the base, then solder it to J3, threading each wire through its strain-relief hole as the main README describes. The plug end won't pass through the hole, so do this before soldering.
3. **Board:** lower it straight down into the base, jack noses into the rear and front slots, taking up the cable slack through the hole as it goes.
4. **Light pipes:** push them into the lid from the top.
5. **Lid:** fit it so its keys drop into the slots, then fit the four M3 × 20 screws.

## Printing

| Part | Orientation | Notes |
|---|---|---|
| Base | Flat bottom on the bed (as exported) | No supports needed. |
| Lid | Upside down, top face on the bed (as exported) | No supports needed. The keys and pillars point up. The engraved text is on the bed side, so its edges come out crisp. |
| Light pipe ×4 | Head down (as exported) | Clear or natural PETG, 100 % infill. Each is 13.9 mm long. Print all four together with a brim. |

- **Printer:** a standard 0.4 mm nozzle and 0.2 mm layers or finer. The base and lid together need about 160 × 70 mm of bed, so they fit a 180 × 180 mm bed (Bambu Lab A1 mini) side by side.
- **Material:** PETG is recommended. PLA is fine for the heat: the board dissipates about 1.2 W at the full 5 A, up to
  about 2.2 W with worn jack contacts.

## Rebuilding the STLs

Rendered with an OpenSCAD 2026 nightly build using its Manifold engine (`--backend=manifold`), the same build as the 5C
case. OpenSCAD prints a harmless "Fontconfig" warning; the engraved text still renders.

```bash
openscad --backend=manifold -D 'part="base"' -o stl/powermux54_base.stl powermux54_case.scad
```

```bash
openscad --backend=manifold -D 'part="lid"' -o stl/powermux54_lid.stl powermux54_case.scad
```

```bash
openscad --backend=manifold -D 'part="pipe"' -o stl/powermux54_pipe.stl powermux54_case.scad
```

Then run `python fit_check.py`. It needs `pip install trimesh rtree matplotlib manifold3d`. If OpenSCAD is elsewhere, set
`OPENSCAD` to its `openscad.com`. If the board changes, re-export `board/powermux54_board.stl` first:

```bash
kicad-cli pcb export stl --subst-models -f -o case/board/powermux54_board.stl pcb/powermux54.kicad_pcb
```

## Check after the first print

- **Jack slots:** check that your bricks' plugs seat fully. If an overmold is bigger than about 11 mm across, raise `jack_slot_top` (the key gets shorter) or widen `jack_slot_w`.
- **Lid keys:** they have 0.2 mm clearance each side (`key_gap`). If they bind, increase it.
- **Pigtail hole:** 5.5 mm. Check your cable passes freely; adjust `pig_hole_d` if not.
- **Alarm screws:** the holes are over the KF301 pins. Move `alarm_screws` if a screwdriver misses.
- **Screw heads:** if a head still catches the edge of its recess, increase `head_d` (6.7 mm now).
- **Lid seating:** the lid should sit flat on the walls with the screws tight. If it still stands proud, increase `pillar_trim`; if the board is loose under the pillars, reduce it.
- **Lid lip:** if it's tight, increase the 0.25 mm offset in `lid()`, as on the 5C.
- **Opening positions:** these follow the KiCad placement. If a connector, LED or SW1 moves, update the coordinates at the top of the `.scad` file and re-export the board STL before running the fit check.
