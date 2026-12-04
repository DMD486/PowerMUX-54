# PCB layout: PowerMUX 54 Solid State ATS, rev F

![top](render_top.png)

![bottom](render_bottom.png)

## What's here

| File | What it is |
|---|---|
| `powermux54.kicad_pcb` | KiCad 10 board, **fully routed**. DRC is clean: 0 violations, 0 unconnected items. |
| `fab/powermux54_gerbers.zip` | Gerbers and drill files for JLCPCB. Upload this as the PCB. The same files are unzipped in `fab/gerbers/`. |
| `fab/powermux54_CPL.csv` | Placement (CPL) file in JLC's columns, for the 73 parts in `../BOM_JLCPCB_SMT.csv` (69 SMT, plus J1, J2, J4 and J5, which JLC hand-solders). Through-hole parts are placed at the centre of their pins, and JLC's rotation corrections are built in; see the main README's ordering section. |
| `build_board.py` | Generates the unrouted board: placement, nets, outline, holes, power pours and silkscreen. |
| `route_prep.py` | Hand-routes everything that carries power or needs a set path, adds temporary keep-outs and exports a Specctra DSN for the autorouter. |
| `route_import.py` | Imports the autorouted session, removes the temporary keep-outs and refills the pours. |
| `route_finish.py` | Adds GND stitching vias and makes sure every ground island is joined. |
| `logo_update.py` | Applied the 2026-12-04 logo change to the routed board: the 8.0 mm OSHW logo on the front, the PowerMUX logo on the back, and removal of the two GND stitching vias under it. `build_board.py` and `route_finish.py` include the same change for a rebuild. |
| `back_silk.py` | The bottom-side legend (LEDs, alarm contact, licence and the project URL). Running it replaces the legend on the board and checks that no letter is within 0.12 mm of a hole or 0.3 mm of a pad. `build_board.py` uses it too. |
| `export_jlc.py` | Writes `fab/` and refreshes the three renders. |
| `make_logo_footprints.py` | Converts `../PowerMUX-logo.jpg` and `../oshw-logo.webp` into silkscreen-only footprints (`PowerMUX_Logo`, `OSHW_Logo`) in `ucg_parts.pretty/`. Run it with normal Python (needs Pillow) whenever a logo changes. |
| `ucg_parts.pretty/` | Custom footprints drawn from the datasheets: `DC-005-5A-2.0_XKB` (barrel jack), `KF301-5.0-2P` (screw terminal) and `Pigtail_2x_18AWG_StrainRelief` (output solder pads). |
| `render_top.png`, `render_iso.png`, `render_bottom.png` | KiCad 3D renders. The jacks, terminal and test button have no 3D models, so they show as pads only. |
| `drc.json` | Latest KiCad DRC report. |

## Board

- **Size:** 72 × 58.5 mm, 2 layers, 1.6 mm, 1 oz copper, 3 mm corner radius.
- **Mounting:** 4 × M3 (3.2 mm) holes, 3.5 mm in from each corner.
- **Tallest parts:** the DC jacks at 11.0 mm and the KF301 terminal at 10.0 mm. Nothing else is taller than about 2 mm.

| Edge | What's there |
|---|---|
| **Rear** (y = 0) | J1 IN A and J2 IN B. Both jacks overhang the edge by 1.5 mm so their noses sit in the case's rear wall. |
| **Front** (y = 58.5) | J3 pigtail pads with strain-relief holes (front-left), J5 output jack (overhangs 1.5 mm into the front wall), J4 alarm terminal (front-right), and the LED row (A OK, B OK, OUT, red ALM), 3.2 mm from the edge (LED bodies at least 2.5 mm from it). |
| **Left, near the front** | SW1 TEST, under the case's paperclip hole. |
| **Test pads** | TP1 VOUT, TP2 RAIL, TP3 REF, TP4 GND: 1.5 mm copper pads, labelled, for bring-up measurements. |

**Power path**
- **Inputs:** each jack feeds its own top-layer input pour (VIN_A, VIN_B) to the MOSFET sources.
- **Drain pour:** the two MOSFETs face each other across one top-layer VOUT pour, about 41 × 8 mm. It's the MOSFETs' heatsink and also carries D3, C3, C13 and the optional C4.
- **To the outputs:** a solid 11 mm-wide VOUT strip on the **bottom** layer runs from under the drain pour down to J5 and J3. It's joined to the drain pour by 19 vias (0.4 mm drill), and to a small top-layer VOUT pour around J3 by 12 more. Signals cross the strip on the top layer only.
- **LM5050s:** each gate drive is a short dedicated trace. Channel B's gate goes through two vias because Q2 is turned 180° and its gate pin is at the top. The IN and OUT sense pins have their own thin traces.
- **Ground:** both layers are GND fill wherever there is no power copper. All but one SMD ground pad has a fan-out via beside it. C7's ground pad sits in solid top fill without one. On top of those, there are about 60 extra stitching vias. The output current returns through the bottom GND on the left side and the top GND fill.
- **Q3 drain (R8/R9):** R8 and R9 sit apart, with their Q3D pads on a shared spreader pour: small on top, about 1.3 cm² on the bottom, joined by 4 vias. Their other ends tie into the drain pour with 1 mm-wide stubs, so heat leaves both ends of each resistor.
- **Isolation:** a keep-out around J4 and the optocoupler's output side keeps the alarm contact 3 mm from everything else. No vias are allowed inside it.
- **Clearances:** power pours keep 0.6 mm from other nets. 54 V traces (HV net class) are 0.4 mm wide with 0.3 mm clearance, under solder mask; IPC-2221 (B4, coated outer layers) asks for 0.13 mm up to 150 V.
- **Board edge:** copper keeps at least 0.5 mm from the edge (JLC's minimum is 0.2 mm). Every SMD part body is at least 2.5 mm from the edge, JLC's assembly rule; the closest are the green LEDs at 2.6 mm, D10 at 2.8 mm, R5, R23 and R24 at about 2.9 mm, and D1, D2, D4 and D5 at about 3.4 mm. The three DC jacks overhang the edge on purpose; JLC solders them by hand after the SMT stage.

**Silkscreen**
- Every component except the four LEDs has a designator at 0.8 mm text height. `build_board.py` places them automatically, clear of pads, other silkscreen and every part body. There's no room for the LEDs' designators, so they're hidden; the A OK, B OK, OUT and ALM labels identify D6, D7, D8 and D10.
- The PowerMUX 54 logo is 34 × 4.8 mm, between the MOSFETs, and again on the back along the rear edge (G3, mirrored to read from the back). The open-source-hardware logo is 8.0 × 8.4 mm, at the rear left; it can't grow further because a routed via at (24.0, 9.3) would cut its lettering. Stitching vias stay off all three logos.
- The smallest logo strokes are about 0.15 mm, JLC's silkscreen minimum, so the tagline "REDUNDANT POWER" and the "open source hardware" text may print slightly soft.
- **Bottom legend** (`back_silk.py`, in the style of the PowerMUX 5C's): the title and revision, what each LED means, how the alarm contact works, the licence (CERN-OHL-W v2) and `github.com/DMD486/PowerMUX-54`. It's left-justified as read from the back. The back has 160 vias, and a via hole through a stroke breaks the letter, so it's in two blocks where the vias leave room: title and LEDs near the rear, alarm and licence at the lower left (seen from the back). The text is 0.8 mm (1.0 mm headings, 1.4 mm title), the same height as the designators. There's no JLC order-number placeholder any more.

**Unpopulated part**
- **C4:** optional 22 µF capacitor on a 6.3 mm SMD footprint. It's flagged DNP, so it's left out of the BOM and placement files.

**Part orientation:** the main README's [Having the board made](../README.md#having-the-board-made) section has a table of which way every polarised part faces.

## Rebuilding the board

The board comes from scripts, so a placement change is made in `build_board.py` and the whole chain is re-run. **Re-running `build_board.py` discards all routing.** Use KiCad's Python (`%LOCALAPPDATA%\Programs\KiCad\10.0\bin\python.exe`) for the first three scripts and the last KiCad step:

1. `python.exe build_board.py`
2. `python.exe route_prep.py powermux54.dsn`
3. Autoroute with [Freerouting](https://github.com/freerouting/freerouting) 1.9 (Java 17):
   `java -jar freerouting-1.9.0.jar -de powermux54.dsn -do powermux54.ses -mp 60 -dct 0`
4. `python.exe route_import.py powermux54.ses`
5. `python.exe route_finish.py`
   Then `python.exe back_silk.py`: the legend's positions are chosen to clear the routed vias, so a new routing can put a via under a letter. Fix any line it reports.
6. `kicad-cli pcb drc --format json -o drc.json powermux54.kicad_pcb`. It should show 0 violations and 0 unconnected items.
7. `python export_jlc.py` (any Python 3)

Freerouting's results vary a little from run to run, so check the DRC every time.

## DRC (kicad-cli pcb drc, errors and warnings)

- **0 violations:** no clearance, courtyard, hole, silkscreen, short or dangling-track problems.
- **0 unconnected items.**

## Before ordering

- **Done:** the U4 (EL817S1) and U6 (CJ431) footprints are checked against their datasheets; see `../datasheets/INDEX.md`.
- **Check JLC's placement preview** against the orientation table in the main README.
- **Checked on the first rev F boards:** the DC-005 jacks and the KF301 terminal fit their slots and holes.
- **JLC order number:** choose "Remove Mark" (free). The board has no placeholder for it.
