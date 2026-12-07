# PowerMUX 54: dual-input 54 V redundant power board

![Assembled PowerMUX 54 board](photos/board_angle.jpg)

**PowerMUX 54** is a small open-hardware board (72 × 58.5 mm) that powers one **54 V** network device from **two** power
bricks at once. If either brick fails, is unplugged or loses mains power, the other one carries the load with no
interruption. The device never reboots. LEDs, a flashing alarm light and an isolated alarm contact tell you which brick is
down.

It is rated for **5 A continuous**, which covers the common 54 V adapter sizes, and it uses ordinary **5.5 × 2.1 mm
barrel jacks**:

| Adapter | Output | Example devices |
|---|---|---|
| 60 W | 54 V / 1.1 A | UniFi Cloud Gateway Fiber |
| 210 W | 54 V / 3.9 A | UniFi Switch Flex 2.5G PoE |

It works with any device that takes 54 V DC on a 5.5 × 2.1 mm plug (11.5 mm barrel), centre positive, and draws up to
5 A. Product names here only describe compatibility; this project is not affiliated with any of those companies, and
nothing on the board or the case carries a third-party brand.

It is the 54 V sister of the **[PowerMUX 5C](https://github.com/DMD486/PowerMUX-5C)**, which does the same job for 5 V
USB-C devices. See [PowerMUX 54 and PowerMUX 5C](#powermux-54-and-powermux-5c) for how they differ and how they work
together.

> **Project status: built.** Rev F boards have been built and assembled by JLCPCB (photos below). The files here are
> rev F with an updated silkscreen: the 5 A rating, a printed legend and the PowerMUX logo on the back, and a larger open-source-hardware
> logo on the front. The only copper change is two ground stitching vias removed from under the new back logo (see
> [Revision history](#revision-history)). The 3D-printed case has been printed twice; it has four fixes in all, the latest
> not yet printed. Run the bring-up test below on each board you build.

**Contents:** [Photos](#photos) · [Why use it](#why-use-it) · [54 and 5C](#powermux-54-and-powermux-5c) ·
[What the LEDs mean](#what-the-leds-and-the-alarm-contact-mean) · [How it works](#how-it-works) ·
[Bricks, jacks and the output](#bricks-jacks-and-the-output-read-this-before-ordering) ·
[Having it made](#having-the-board-made) · [Cost](#cost-by-volume) · [Case](#3d-printed-case) ·
[Modifying it](#modifying-the-design) · [Files](#files) · [Revisions](#revision-history) · [Reference](#technical-reference) ·
[Licence](#licence)

## Photos

Rev F boards as built by JLCPCB. The output pigtail (J3) isn't fitted yet in these photos.

| | |
|---|---|
| ![Assembled board, top view](photos/board_top.jpg) | ![Assembled board, angled view](photos/board_angle.jpg) |
| ![Assembled board, top view, closer](photos/board_top_close.jpg) | ![Back of the built board](photos/board_back.jpg) |

The photographed boards were made before the silkscreen update. The current files look the same on top except for the
larger open-source-hardware logo, and the back now carries the PowerMUX logo and a legend explaining the board:

| Current top | Current back |
|---|---|
| ![Current top, rendered](pcb/render_top.png) | ![Current back with the logo and the LED, alarm and licence legend, rendered](pcb/render_bottom.png) |

## Why use it

A single power brick is the most common single point of failure for a router, gateway or PoE switch. With PowerMUX 54:

- **No downtime when a brick dies.** Each input has its own *ideal diode*: a TI LM5050-1 controller driving a 100 V
  MOSFET as a near-perfect one-way switch. The healthy brick carries on without a gap, and a dead or shorted brick can
  never pull the output down. For a PoE switch, every device it powers stays up too.
- **UPS plus mains.** Plug one brick into a UPS and the other straight into the wall, or into two different circuits.
  Either can drop out and the device stays up.
- **Almost no power loss.** The board drops about 0.16 V at the full 5 A, mostly in the jack contacts. The MOSFETs
  dissipate at most 0.3 W each; a Schottky diode would lose about 0.6 V and 3 W at that current.
- **It catches a sagging brick, not just a dead one.** Each input has a precise **49 V** detector, so a brick that is
  failing and drooping is flagged before it drops out completely.
- **You can see and monitor what failed.** Green LEDs show each input's state, a red LED flashes when either input is down,
  and an **isolated alarm contact** can be wired to a UPS network card, an alarm panel or any GPIO input. Everything
  clears by itself when the brick comes back.
- **Fully assembled by JLCPCB.** Every SMD part plus the three barrel jacks and the alarm terminal are fitted by JLC, which
  hand-solders the through-hole parts. The only thing left for you is the optional output pigtail.
- **Cheap.** About $8 per board for 10 boards and under $6 at 25 (actual JLC quotes), falling to about $5 at 100 (see
  [Cost](#cost-by-volume)).
- **Two ways to connect the device.** A fitted output jack (J5) for a short male-to-male cable, and solder pads with
  strain relief (J3) for a fixed pigtail.
- **Small.** 72 × 58.5 mm; the optional 3D-printed case is 77.0 × 62.9 × 24.6 mm.
- **Open and scripted.** KiCad 10 board, the scripts that generate it, Gerbers, BOM, placement file, a parametric
  OpenSCAD case and a fit check, all under the CERN-OHL-W open-hardware licence.

## PowerMUX 54 and PowerMUX 5C

The two boards are one family: the same idea, the same diagnostics and the same case design, built for two different
supply voltages.

| | **PowerMUX 54** (this project) | [**PowerMUX 5C**](https://github.com/DMD486/PowerMUX-5C) |
|---|---|---|
| Supply | **54 V DC**, up to 5 A (270 W) | **5 V USB-C**, up to 5 A (25 W) |
| Typical devices | 54 V gateways, routers and PoE switches (e.g. UniFi Cloud Gateway Fiber, Switch Flex 2.5G PoE) | 5 V USB-C gear (e.g. UniFi Cloud Gateway Max) |
| Connectors | 5.5 × 2.1 mm barrel jacks: IN A, IN B, OUT (J5), plus solder pads for an output pigtail (J3) | Three USB-C receptacles: IN A, IN B, OUT |
| Ideal-diode controller / MOSFET | TI LM5050-1 / Infineon BSC070N10NS3G (100 V, 7 mΩ) | MX74700T / Infineon BSC0906NS (30 V, 4.5 mΩ) |
| Input "OK" threshold | 49.0 V falling, 49.8 V rising | 4.38 V falling, 4.62 V rising |
| Diagnostics supply | A ~7.5 V logic rail made from the 54 V output | Runs straight from the 5 V output |
| Alarm contact | Optocoupler, 5 kV isolation, 35 V / 50 mA, screw terminal | Optocoupler, 3.75 kV isolation, 80 V / 50 mA, push-in terminal |
| Assembly | SMD plus four through-hole parts that JLC hand-solders | All SMD, nothing hand-soldered |
| Board / case | 72 × 58.5 mm / 77.0 × 62.9 × 24.6 mm | 60 × 50 mm / 65.0 × 54.4 × 16.6 mm |
| Cost at 10 boards | about $8 each | about $6.50 each |

**What they share:** the same four LEDs (A, B, Out and a flashing red alarm) with the same meanings, the same TEST button
that simulates losing input A, the same fail-safe alarm contact (**closed = OK, open = alarm**, and it opens if the board
loses power), the same self-clearing behaviour, and the same case construction (screws through the lid into heat-set
inserts, light pipes, engraved A B O A labels and a T for TEST). Once you know one board, you know the other.

**How they complement each other:** a small network often has both kinds of device: a 54 V gateway or PoE switch and a
5 V USB-C device beside it. Use a PowerMUX 54 on the 54 V gear and a PowerMUX 5C on the USB-C gear, with one brick of each
on the UPS and the other on mains, and every device in the rack rides through a brick failure or a power cut. Because both
alarm contacts mean the same thing, one monitor input can watch both boards: wire the two contacts **in series** (J4.1 of
one board to J4.2 of the other) and the loop is closed only while both boards are healthy. Each closed contact adds its
optocoupler's saturation voltage (a few tenths of a volt), which dry-contact inputs tolerate; check it with your monitor.

## What the LEDs and the alarm contact mean

There are four LEDs along the front edge, next to the outputs. The board labels them **A OK**, **B OK**, **OUT** and
**ALM**; the case lid labels them **A**, **B**, **O** and **A** (alarm).

| LED | Colour | Meaning |
|---|---|---|
| **A OK** (D6) | Green | Input A is present and at least 49 V |
| **B OK** (D7) | Green | Input B is present and at least 49 V |
| **OUT** (D8) | Green | The output is powered (either input is feeding it) |
| **ALM** (D10) | Red, flashing | At least one input is missing or below 49 V |

| Situation | Green A | Green B | Green OUT | **Red ALM** | **Alarm contact (J4)** |
|---|---|---|---|---|---|
| Both bricks ≥ 49 V (normal) | on | on | on | **off** | **closed** |
| Brick A missing, dead, unpowered or below 49 V | **off** | on | on | **flashing** | **open** |
| Brick B missing, dead, unpowered or below 49 V | on | **off** | on | **flashing** | **open** |
| The brick recovers above ~49.8 V (e.g. mains returns) | on | on | on | **off**, by itself | **closed**, by itself |
| TEST button (SW1) held down | **off** | on | on | **flashing** | **open** |
| Both bricks down (the device is off too) | off | off | off | off | **open** |
| A brick plugged into the J5 output jack, none in the inputs | off | off | on | **flashing** | **open** |

- **Thresholds:** an input is flagged at **49.0 V falling** and clears at **49.8 V rising**. The 0.8 V gap (hysteresis)
  stops the LEDs flickering. With part tolerances, the trip point falls between 47.9 and 50.2 V. A healthy 54 V brick sits
  well above it.
- **Glitch filter:** a 5 ms filter ignores spikes and brief glitches; real dropouts are still caught.
- **Red LED timing:** it starts flashing about 1 s after a fault, then flashes for 0.14 s about 1.3 times a second, and
  stops within about 50 ms of recovery.
- **TEST button:** pressing it (with a paperclip, through the case lid) makes input A read as failed while power keeps
  flowing normally, so you can check the LEDs and your alarm wiring at any time.
- **What it can't detect:** a failed MOSFET on the board. If one fails open, power still flows through its built-in diode,
  warmer and with a larger drop. If one fails shorted and its brick then dies, the dead input is back-fed and still reads
  as present.

The back of the board carries the same summary as a printed legend.

### The alarm contact (J4)

J4 is the output transistor of an optocoupler (Everlight EL817), isolated from the 54 V circuit (5 kV).

- **Closed = OK. Open = alarm.** It is fail-safe: it also opens if the board loses all power.
- **Polarity:** J4.1 = collector (+), J4.2 = emitter (−). Connect J4.1 to your monitor's sensing input and J4.2 to its
  common. Set the monitor to alarm when the input goes **open**.
- **Ratings:** 35 V and 50 mA maximum. The optocoupler's LED runs at about 2 mA, so the contact can sink at least about
  3 mA. That suits UPS network-card dry-contact inputs, alarm panels and GPIO with a pull-up. Monitors that push more than
  about 3 mA through the contact aren't supported.
- **The terminal** is a 5 mm-pitch screw terminal (KF301-5.0-2P). The wire goes in from the front edge; the screws are
  reached through two holes in the case lid.
- **Self-clearing:** a very short dropout can be missed by a monitor that only checks its input every few seconds. An
  optional hold-on time is described in [Modifying the design](#modifying-the-design).

## How it works

![schematic](schematic.png)

**Power path.** Each input jack (J1 = IN A, J2 = IN B, on the rear edge) feeds its own ideal-diode circuit: a **TI
LM5050-1** controller driving an **Infineon BSC070N10NS3G** 100 V, 7 mΩ N-channel MOSFET. The two MOSFET drains join on
the output (VOUT), which goes to the J5 output jack and the J3 pigtail pads on the front edge.

- While current flows forward, the controller drives the MOSFET fully on, so it acts like a wire with a 25 mV drop. If
  current tries to flow backward (into a dead or shorted brick), it turns the MOSFET off in about 0.5 µs.
- **Which brick carries the load:** whichever is a few millivolts higher at the board carries the whole load. When it
  dies, the other takes over without a gap; for the moment its MOSFET's gate takes to charge, the MOSFET's built-in diode
  carries the current.
- **Both bricks must be sized for the full load.** The board doesn't share current between them; either one must be
  able to carry it all.
- **Controller supply:** both LM5050s are powered from VOUT through 100 Ω / 100 nF filters, so the controller of a missing
  brick still actively holds its MOSFET off.
- **Protection:** an SMAJ58A TVS diode on each input and on the output clamps plug-in and switch-off spikes, and SS210
  Schottky diodes protect the controllers' sense pins from negative spikes. There are no fuses; the bricks' own
  overcurrent protection covers faults. A reversed brick forward-biases its TVS and Schottky, sees a short and shuts itself
  down.
- **No bulk capacitor.** Both bricks and the powered device have large capacitors of their own, and switchover needs no
  stored energy because the backup brick is already live. The output has three 100 nF / 100 V ceramics, and C4 is an
  unpopulated footprint for an optional 22 µF capacitor.

**Diagnostics.** Everything runs from the output, so the surviving brick keeps the monitoring alive. The whole circuit
draws about 7 mA.

1. **Logic rail:** a BSS123 MOSFET wired as a source follower makes a ~7.5 V rail from the 54 V output, with two
   resistors in its drain sharing the heat.
2. **Reference:** U6 (CJ431, ±0.5 %) makes a precise 2.495 V reference.
3. **Detectors:** U5 (LM393 dual comparator) compares a divided-down copy of each input against the reference. Each
   comparator output is high when its input is OK and low when it is below 49 V.
4. **Green LEDs:** each green input LED is fed from the rail through a resistor. When its detector goes low, a small diode
   pulls the LED's anode down to about 0.7 V and the LED goes out. The OUT LED is simply on whenever the output is powered.
5. **Fault line:** two more diodes form a wired OR: if either detector goes low, the shared fault line goes low.
6. **Flasher:** half of U3 (a second LM393) is wired as an oscillator that is held stopped while the fault line is high.
   On a fault it runs and switches the red LED through a second BSS123.
7. **Alarm driver:** the other half of U3 drives the optocoupler (U4, EL817). While both inputs are healthy the
   optocoupler's LED is on and J4 is closed; on a fault, or with no power at all, it goes off and J4 opens.

The [technical reference](#technical-reference) below has every component value, the full pin-level netlist and the
design calculations.

## Bricks, jacks and the output (read this before ordering)

### Recommended voltage range

| What you need | DC voltage on each input |
|---|---|
| **All functions** (failover, LEDs, alarm LED and alarm contact) | **51 to 58 V** |
| **Failover only** (ignore the input LEDs, alarm LED and alarm contact) | **12 to 58 V** |

Use two supplies of the same voltage, and stay within 5 A. The output is not regulated: the device gets the input voltage,
less a small drop. The failover-only range comes from the datasheets and has not been bench-tested.

- **Bricks:** 54 V DC, centre positive, on a 5.5 × 2.1 mm plug (11.5 mm barrel). They should hold **at least about 51 V
  under load**, so the 49 V detector never trips falsely, and stay **at or below 58 V**, the TVS diodes' working voltage.
  Use two bricks of the same size, each able to carry the device's full load. Check the polarity of a new brick once with
  a meter.
- **Output, either way:**
  - **J5** is a fitted 5.5 × 2.1 mm output jack, for a short male-to-male DC cable to the device.
  - **J3** is a pair of solder pads with strain-relief holes for a fixed pigtail (LCSC C42395229: 5.5 × 2.1 mm male,
    18 AWG, 0.5 m, red = +). Thread each wire through its hole, then solder red to the square (+) pad and black to the
    round pad. Its barrel length isn't specified, so check one seats fully in your device before fitting them all.
  - Both are on the same output, so either can be used.
- **A brick plugged into J5 by mistake:** J5 is the same size as the inputs, so a brick's plug fits it. Nothing is damaged
  and nothing back-feeds into the inputs, but the redundancy is bypassed: with only a J5 brick the device runs straight
  from it and the alarm (correctly) reports that neither input is in use. With bricks on the inputs as well, all three
  feed the output, which isn't a designed operating mode. The case labels J5 **OUT** and the inputs **IN A** and **IN B**.
- **Cable drop:** about 0.12 V for 0.5 m of 18 AWG at 5 A, so the device sees at least ~53.5 V from a 54 V brick.

## Having the board made

The repository has everything JLCPCB needs to make **fully assembled** boards. Other assembly houses can use the same
Gerbers; the BOM and placement file are in JLC's format and the LCSC part numbers are JLC-specific.

### Files to upload

| Upload | File |
|---|---|
| Gerber | [`pcb/fab/powermux54_gerbers.zip`](pcb/fab/powermux54_gerbers.zip) |
| BOM | [`BOM_JLCPCB_SMT.csv`](BOM_JLCPCB_SMT.csv) |
| CPL (placement) | [`pcb/fab/powermux54_CPL.csv`](pcb/fab/powermux54_CPL.csv) |

### Step by step at JLCPCB

1. Go to JLCPCB's online quote and upload the Gerber zip. It reads the size (72 × 58.5 mm) and the 2 layers.
2. **PCB options:** FR-4, 2 layers, 1.6 mm, 1 oz copper, **lead-free HASL**. **Mark on PCB: Remove Mark** (free; the board
   has no order-number placeholder). Leave everything else at the defaults; vias are tented and there are no castellations
   or gold fingers.
3. **PCB Assembly:** turn it on. **Economic**, **top side**, choose your quantity, and set **Confirm Parts Placement**
   to yes. Nitrogen reflow is optional; the built boards used it.
4. Upload the **BOM** and **CPL** files when asked. All 28 BOM lines should match a part in stock. The BOM includes the
   two input jacks, the output jack and the alarm terminal (J1, J2, J4, J5), which JLC hand-solders after the SMT stage
   (about $3.50 labour plus a small charge per joint, and about a day longer). J3 (the pigtail) and C4 (optional) aren't in
   the files, so JLC leaves them off; that's intended. Expect **three loading fees** (LM5050, BSC070N10NS3G and EL817).
5. **Check the placement preview: check every polarised part before paying.** The placement file already includes JLC's
   rotation corrections and places the through-hole parts at their pin centres, so every part should already match.
   Check anyway, using the table below (board top side up, rear edge with the inputs at the top):

   | Part | Which way it faces |
   |---|---|
   | J1, J2 (DC-005, rear) | Plug opening faces the rear edge and overhangs it by 1.5 mm; the centre pin's tab faces into the board. |
   | J5 (DC-005, front) | Plug opening faces the front edge and overhangs it by 1.5 mm. |
   | J4 (KF301 terminal) | Wire entries face the front edge (in JLC's 2D drawing, the two U-shapes); pin 1 (+) is the right-hand screw. |
   | U1 (LM5050, SOT-23-6) | Pin 1 (VS) is the bottom-left pin; GATE (pin 5) is the middle top pin, facing Q1. |
   | U2 (LM5050, SOT-23-6) | Pin 1 (VS) is the bottom-right pin; GATE (pin 5) is the middle left pin. |
   | U3, U5 (LM393, SOIC-8) | Pin 1 is top-left (silkscreen triangle). |
   | U4 (EL817, SOP-4) | Pin 1 (LED anode) is top-right, toward R18; the isolated output pins face J4. |
   | U6 (CJ431), Q3, Q4 (SOT-23) | Pins 1 and 2 on the left; the single pin (pin 3) on the right. |
   | Q1 (BSC070, TDSON-8) | Pins 1–4 face the left edge; the drain tab faces the PowerMUX logo. |
   | Q2 (BSC070, TDSON-8) | Pins 1–4 face the right edge; the drain tab faces the logo. |
   | D1, D4 (SMA) | Cathode band on the left, toward the left edge. |
   | D2, D5 (SMA) | Cathode band on the right, toward the right edge. |
   | D3 (SMA) | Standing vertically; band at the bottom, toward the logo. |
   | D9, D11–D15 (1N4148W) | Cathode band on the left. |
   | D6, D7, D8 (green LEDs) | Cathode on the left. |
   | D10 (red LED) | Cathode on the **right**. |

   If JLC's engineers re-process the order (after a BOM change, a part swap or a quantity change), they re-apply the
   uploaded CPL and discard any rotations made by hand in their viewer, so check the preview again after any change.
6. **Product description** (asked at checkout, for customs): Sensor\Controller\Precision Instrument → "Circuit Control",
   HS code 853890.
7. **Output pigtail:** if you want J3 pigtails, add LCSC C42395229 (one per board) to the same checkout; a right-angle
   version is C42395249.
8. **Edge rails:** every SMD part is at least 2.5 mm from every edge, so no rails are needed. The three jacks overhang the
   front and rear edges on purpose. If JLC's engineers ask for rails anyway, ask for them on the **left and right edges
   only**.

### Bring-up test (per board)

1. **Before power:** look the board over; measure VOUT–GND and each input–GND (no short). J4 should read open.
2. **Brick A only:** green A and OUT on, green B off; red starts flashing after ~1 s; J4 open; VOUT is about 0.05 V below
   input A. J2's centre pin reads about 5 V or less, which shows there's no back-feed (the small voltage is the
   controller's leakage into the detector divider).
3. **Brick B only:** the mirror image of step 2.
4. **Both bricks:** all three green on, red off, **J4 closed**. At the test pads, against the GND pad: RAIL reads
   7–9 V, REF 2.47–2.52 V, and VOUT the brick voltage minus about 0.05 V.
5. **Press and hold TEST:** green A goes off, red flashes and J4 opens. Release it: everything clears. Check that your
   monitor saw the alarm and the all-clear.
6. **Threshold check (optional, adjustable bench supply on input A):** lower it: green A goes off at 48–50 V; raise it:
   back on at 48.7–51 V.
7. **With the device running:** unplug A, plug it back in, then unplug B. The device must not reboot, and for a PoE switch
   its PoE devices must stay up. The alarm must follow and clear on its own.
8. **Full-load soak (for a 210 W build):** run near the full PoE budget for an hour. Q1/Q2 and J1/J2 should stay under
   ~20 °C above room temperature, and the device's plug at 53.5 V or more.

## Cost by volume

Fully assembled boards from JLCPCB, in US dollars, before shipping and import duties. The **10- and 25-board columns are
JLC's complete quotes** for this design (2026-11-10; the 25-board order is the one that was built). The bare-PCB prices
for every column are from JLC's online quote on 2026-12-04 (2-layer, 72 × 58.5 mm, 1.6 mm, lead-free HASL, standard
build time) and match the full quotes. The other columns use the parts-and-soldering cost per board from those quotes.

| | 5 boards | 10 boards | 25 boards | 50 boards | 100 boards | 1,000 boards |
|---|---|---|---|---|---|---|
| Bare PCBs | $5.20 | $6.30 | $15.80 | $25.00 | $40.70 | $324.45 |
| Fixed assembly costs (setup, stencil, three loading fees, hand-soldering labour, placement check) | $23.12 | $23.12 | $23.12 | $23.12 | $23.12 | $23.12 |
| Parts and soldering ($5.01 a board up to 10, $4.33 from 25) | $25.05 | $50.10 | $108.32 | $216.50 | $433.00 | $4,330.00 |
| **Total** | **$53.37** | **$79.52** | **$147.24** | **$264.62** | **$496.82** | **$4,677.57** |
| **Per board** | **$10.67** | **$7.95** | **$5.89** | **$5.29** | **$4.97** | **$4.68** |

- **Parts dominate** above about 20 boards: about $3.80 per board of components plus the soldering. LCSC's quantity
  price breaks bring the parts down further at 100 and 1,000, so treat those columns as upper limits.
- **Fixed costs per order** (setup $8.24, stencil $1.55, three loading fees $9.27, hand-soldering labour about $3.61,
  placement confirmation $0.45) are why small orders cost more per board.
- **The actual 10-board quote** was $82.51, about $3 more than the table, because it was made with a substitute 100 nF
  capacitor that carried a fourth loading fee.
- **Not included:** the optional output pigtail ($0.53 per board from LCSC) and shipping. 25 assembled boards weigh about
  2.3 kg; JLC estimated about $25 by UPS to the US for a small order. Import duties depend on your country.
- **Very large orders:** JLC may ask for Standard rather than Economic assembly above a few hundred boards (higher setup
  fee, small effect per board). Always check JLC's quote, as prices change; part prices have jumped overnight before.
- **Case:** about 40 g of PETG for the base, lid and four light pipes (roughly $0.90 of filament), plus four M3 × 20 cap
  screws and four M3 heat-set inserts.

## 3D-printed case

| | |
|---|---|
The printed case:

| | |
|---|---|
| ![Printed case, front: output openings and alarm terminal](photos/case_front.jpg) | ![Printed case, rear: inputs A and B](photos/case_rear.jpg) |
| ![Printed case open: lid and board in the base](photos/case_open.jpg) | |

Renders of the current design:

| | |
|---|---|
| ![Case renders: closed from the front and the rear, lid lifted, base from above](case/case_render.png) | ![Case lid, top and underside](case/lid_render.png) |

[`case/`](case/) has a parametric OpenSCAD case (base, lid and four light pipes), ready-to-print STLs and a fit check
that tests the case against the real KiCad board model. It is 77.0 × 62.9 × 24.6 mm, prints without supports on a
standard 0.4 mm nozzle (it fits a 180 × 180 mm bed such as a Bambu Lab A1 mini) and uses four M3 × 20 cap screws into
M3 heat-set inserts (4 mm long, for a 4.0 mm hole), which clamp both the board and the lid. The labels are engraved, so a
single-colour printer is enough. It is adapted from the printed and fitted PowerMUX 5C case; the main difference is that
the jack openings are slots open to the top of the wall, closed by keys on the lid, because the jacks overhang the board
edge. See [`case/README.md`](case/README.md) for printing and assembly.

## Modifying the design

Everything is meant to be changed:

- **Board:** [`pcb/`](pcb/) has the KiCad 10 board and the Python scripts that generate, route and export it. Open
  `pcb/powermux54.kicad_pcb` in KiCad to edit by hand, or change placement in `build_board.py` and re-run the chain
  described in [`pcb/README.md`](pcb/README.md) (build → hand-routed power paths → Freerouting → stitching → silkscreen
  check → DRC → JLC export).
- **Schematic:** `schematic.svg` / `schematic.png` are drawn by `tools_gen_schematic.py`; the pin-level netlist below is
  the authoritative connection list.
- **Case:** every dimension is a parameter at the top of `case/powermux54_case.scad`; run `case/fit_check.py` after a
  change.
- **Easy tweaks:**
  - **Detection threshold:** the input dividers R22–R24 and R27–R29 (100 kΩ over 5.1 kΩ + 200 Ω) set the 49 V trip
    point; R25/R30 (1 MΩ) set the hysteresis.
  - **LED brightness:** R3/R4 (green input LEDs, 6.8 kΩ), R5 (OUT, 47 kΩ) and R19 + R20 (red, 2 × 4.7 kΩ). Lower values
    are brighter; nothing else depends on them.
  - **Flash rate:** R16, R17 and C9.
  - **Optional bulk capacitor:** fit a 22 µF 100 V hybrid polymer capacitor (jieerrui MA100V22M6X10, LCSC C55109799) at
    C4, + pad toward the bottom, if you ever want local bulk capacitance.
  - **Alarm hold-on time (not in the design):** to make sure a slowly polling monitor catches very short dropouts, the
    alarm could trip instantly but take about 5–10 s to clear: a diode, a resistor and a larger capacitor on FAULT_OK,
    roughly 3 cents of parts.

### Substitutes

- **100 nF capacitors:** if JLC's price for the Samsung CL21B104KCFNNNE (C28233) jumps (it rose tenfold for a day on
  2026-11-10), the Yageo CC0805KKX7R0BB104 (C106243) has the same rating, at the cost of one loading fee. It can be
  swapped in JLC's BOM table without re-uploading.
- **Q3/Q4:** the BSS123 (C7420338) is a Promotional Extended part with no loading fee. If that ever changes, the MMBT5551
  (C2145, a Basic part) can replace it with a few resistor changes (R10/R11 100 kΩ / 22 kΩ, R12 10 kΩ) and a new 47 kΩ base
  resistor for Q4, which needs a board change. The MOSFET is preferred because it needs no gate current.
- Basic resistors and capacitors can be swapped for any equivalent part of the same value, size and voltage rating.

## Files

| File | What it is |
|---|---|
| `README.md` | This document |
| `index.html` | The project web page (GitHub Pages) |
| `schematic.svg` / `schematic.png` | Schematic drawing |
| `tools_gen_schematic.py` | Script that regenerates `schematic.svg` |
| `CURRENT_RATING.md` | The current-rating calculation: every limit in the power path and its margin at 5 A |
| `BOM_JLCPCB_SMT.csv` | Bill of materials in JLCPCB's upload format (28 lines): every SMD part plus J1, J2, J4 and J5, which JLC hand-solders |
| `BOM_THT_hand_solder.csv` | What you fit yourself: the output pigtail (J3), plus the optional, unpopulated C4 |
| `pcb/` | KiCad 10 board, generation and routing scripts, custom footprints, DRC report and renders. See [`pcb/README.md`](pcb/README.md) |
| `pcb/fab/` | Gerber/drill zip and placement (CPL) file for JLCPCB, written by `pcb/export_jlc.py` |
| `case/` | OpenSCAD case, printable STLs, fit check and renders. See [`case/README.md`](case/README.md) |
| `photos/` | Photos of the built rev F boards (metadata removed) |
| `datasheets/INDEX.md` | Links to every part's datasheet and the footprint checks made against them |
| `PowerMUX-logo.jpg`, `oshw-logo.webp` | Board logo and the open-source-hardware logo (both on the silkscreen) |
| `LICENSE` | CERN Open Hardware Licence v2, weakly reciprocal |

## Revision history

| Rev | Changes |
|---|---|
| **F** (current files, silkscreen update of 2026-12-04) | **Rating:** 5 A instead of 3.9 A, on the front ("54V 5A max") and in the back legend; see [`CURRENT_RATING.md`](CURRENT_RATING.md). The built boards say 3.9 A and are otherwise the same. **Back:** a printed legend explaining each LED, the alarm contact and the licence, and the PowerMUX logo along the rear edge, replacing JLC's order-number placeholder. **Front:** the open-source-hardware logo grows from 6.8 to 8.0 mm wide. Two ground stitching vias under the new back logo are removed; nothing else in the copper changed, and the BOM and placement file are unchanged. |
| **F** (as built) | Named PowerMUX 54. 72 × 58.5 mm (27 % smaller than rev E), inputs on the rear edge and outputs on the front, 11 mm-tall jacks so the case is 24.6 mm tall. J3 pigtail pads plus a fitted J5 output jack. Hand-routed power paths with an 11 mm bottom-layer output strip. No bulk capacitor (three 100 nF ceramics, optional C4). Test pads for VOUT, RAIL, REF and GND. Every part except the LEDs has a readable designator. All through-hole parts hand-soldered by JLC. |
| A–E | Development versions: rev C moved to two LM5050-1 ideal diodes; rev D added the flashing red LED and the isolated alarm contact; rev E added the precise 49 V detectors, the TEST button and self-clearing alarms. |

`pcb/back_silk.py` and `pcb/logo_update.py` made the silkscreen update on the routed board. `pcb/build_board.py` and
`pcb/route_finish.py` include the same changes, for anyone who rebuilds and re-routes the board.

## Technical reference

### Diagnostics in detail

**Logic rail (≈ 7.4–8.1 V).**
- Q3 (BSS123, 100 V) is a source follower from VOUT, with its gate set by 1 MΩ / 220 kΩ (R10/R11). The surviving brick
  keeps it running.
- R8 ∥ R9 (2 × 10 kΩ, 1206) in Q3's drain take about half of the voltage drop, so Q3 stays cool.
- Load is about 6.2 mA typical and 8.0 mA maximum. Q3 dissipates ≤ 0.11 W (rated 680 mW), and each 10 kΩ resistor
  ≤ 0.16 W (rated 250 mW). Q3 keeps at least about 6 V of headroom at maximum load.

**Reference.** U6 (CJ431, ±0.5 %) is a 2.495 V shunt reference biased by R21 (3.3 kΩ, 1.5–1.7 mA).
- It feeds both detectors and the alarm comparator.
- No capacitor on this node: TL431-type references can oscillate with certain capacitor values.

**Detectors (U5, LM393).** Each input has its own divider: 100 kΩ over 5.1 kΩ + 200 Ω (R22–R24, R27–R29).
- The divider puts 2.72 V on the comparator's + input at 54 V. The reference sits on the − input.
- R25/R30 (1 MΩ) feed back from each output to give the 0.8 V hysteresis.
- C11/C12 (1 µF) with the divider's 5 kΩ make the 5 ms glitch filter.
- Each divider draws 0.5 mA (26 mW in its 100 kΩ). It also acts as the input's bleed: an unplugged input floats up
  through the LM5050's ~50 µA IN-pin leakage to only about 5 V, far below the 49 V threshold.
- **Outputs:** open-collector with 47 kΩ pull-ups (R26/R31). High = input OK. Low = input bad.

**Green input LEDs (D6/D7).**
- Each LED is fed from the rail through 6.8 kΩ (~0.8 mA).
- When its detector output goes low, D11/D12 pull the LED's anode down to ~0.7 V, below the LED's turn-on voltage, so it
  goes off.
- The 1N4148W stops a *healthy* channel's LED from being dragged down by the shared fault line.

**Fault line (FAULT_OK).** R32 (47 kΩ) pulls it up. D13/D14 pull it low if *either* detector output is low (wired OR).
- **High (both OK):** FAULT_OK lifts the timing capacitor (CT, C9) to ~6.7 V through D15. That holds the flasher (U3A)
  stopped, with its output low, so the red LED is off.
- **Low (fault):** D15 releases CT and the flasher runs.
- **Simulated flasher timing:** 140 ms on, 610 ms off, nearly independent of the rail voltage.

**Comparator input range.** CT and FAULT_OK sit above the LM393's input range (Vcc − 1.5 V) while the board is healthy.
That's acceptable: TI and onsemi specify a correct output as long as the other input stays within range, and NODE_F and
REF both do.

**Alarm driver (U3B).**
- Compares FAULT_OK on its − input against REF (2.495 V) on its + input.
- **Healthy:** FAULT_OK ≈ 7 V, so the output is low, the optocoupler's LED is on (about 2 mA via R18, 3.3 kΩ) and **J4 is
  closed**.
- **Fault:** FAULT_OK ≈ 0.7 V, so the output is off and **J4 is open**.

**Red LED.** U3A drives Q4 (BSS123), which draws D10's current from VOUT through R19 + R20 (2 × 4.7 kΩ, 1206).
- D10 is a KT-0603R, the brightest red LED in JLC's Basic library (300 mcd at its 20 mA rating).
- It runs at **5.5 mA peak (28 % of rating)** and about 1 mA average.

**SW1 TEST.**
- Shorts input A's detector input (SENA) to ground. Input A then reads as failed for as long as the button is held, while
  power keeps flowing normally.
- Releasing it clears everything within ~5 ms of detection plus the red LED's stop time.
- The button is rated 12 V / 50 mA; SENA is ≤ 3 V.

### Netlist (pin-level)

Use this to enter the schematic in EasyEDA or KiCad. It lists only the pins the circuit uses.

| Part | Pin-out |
|---|---|
| LM5050-1 (SOT-23-6, TI DDC) | 1 VS, 2 GND, 3 OFF, 4 IN, 5 GATE, 6 OUT |
| BSC070N10NS3G (PG-TDSON-8) | 1–3 S, 4 G, 5–8 + tab D |
| BSS123 (SOT-23) | 1 G, 2 S, 3 D |
| LM393 (SOIC-8) | 1 OUTA, 2 IN−A, 3 IN+A, 4 GND, 5 IN+B, 6 IN−B, 7 OUTB, 8 VCC |
| EL817 (SOP-4) | 1 anode, 2 cathode, 3 emitter, 4 collector |
| DC-005 jack | 1 centre (+), 2 sleeve (−), 3 detect (no connection; soldered for strength) |
| CJ431 (SOT-23) | 1 REF, 2 CATHODE, 3 ANODE; REF tied to cathode |

| Net | Connections |
|---|---|
| **VIN_A** | J1.1, C1.1, D1.K, D4.K, R22.1, Q1.S, U1.4 |
| **VIN_B** | J2.1, C2.1, D2.K, D5.K, R27.1, Q2.S, U2.4 |
| GATE1 / GATE2 | Q1.G–U1.5 / Q2.G–U2.5 |
| VS1 / VS2 | R6.2, C5.1, U1.1 / R7.2, C6.1, U2.1 |
| **VOUT** | Q1.D, Q2.D, U1.6, U2.6, R6.1, R7.1, C3.1, C13.1, C14.1, C4.+ (DNP), D3.K, J3.1, J5.1, R5.1, R8.1, R9.1, R10.1, R19.1, TP1 |
| Q3D | R8.2, R9.2, Q3.D |
| G3 | R10.2, R11.1, Q3.G |
| **RAIL** | Q3.S, C7.1, C8.1, C10.1, U3.8, U5.8, R3.1, R4.1, R12.1, R13.1, R18.1, R21.1, R26.1, R31.1, R32.1, TP2 |
| REF | R21.2, U6.K, U6.REF, U5.2, U5.6, U3.5, TP3 |
| SENA | R22.2, R23.1, R25.2, C11.1, SW1.a, U5.3 |
| R23R24 | R23.2, R24.1 |
| SENB | R27.2, R28.1, R30.2, C12.1, U5.5 |
| R28R29 | R28.2, R29.1 |
| DETA | U5.1, R26.2, R25.1, D11.K, D13.K |
| DETB | U5.7, R31.2, R30.1, D12.K, D14.K |
| LEDA / LEDB | R3.2, D6.A, D11.A / R4.2, D7.A, D12.A |
| LED_OUT | R5.2, D8.A |
| FAULT_OK | R32.2, D13.A, D14.A, D15.A, U3.6 |
| NODE_F | U3.3, R13.2, R14.1, R15.2 |
| OUTA | U3.1, R12.2, R15.1, R16.1, D9.A, Q4.G |
| CT | U3.2, R16.2, R17.2, C9.1, D15.K |
| D9K | D9.K, R17.1 |
| OUTB | U3.7, U4.2 |
| OPTO_A | R18.2, U4.1 |
| LEDR1 / LEDR2 / LEDR_K | R19.2–R20.1, R20.2–D10.A, D10.K–Q4.D |
| ALM_C / ALM_E | U4.4–J4.1, U4.3–J4.2 (isolated; **not** connected to GND) |
| **GND** | J1.2, J2.2, J3.2, J5.2, C1.2, C2.2, C3.2, C13.2, C14.2, C4.−, C5.2, C6.2, C7.2, C8.2, C9.2, C10.2, C11.2, C12.2, D1.A, D2.A, D3.A, D4.A, D5.A, D6.K, D7.K, D8.K, R11.2, TP4, R14.2, R24.2, R29.2, U1.2, U1.3, U2.2, U2.3, U3.4, U5.4, U6.A, Q4.S, SW1.b |
| no connect | J1.3, J2.3, J5.3 |

### Design calculations: power path (at 5 A)

| Item | Drop | Heat |
|---|---|---|
| Input jack contacts (DC-005, pin and sleeve, ~10–30 mΩ each) | 0.10–0.30 V | 0.5–1.5 W |
| MOSFET (7 mΩ; ~12 mΩ when hot) | 0.04–0.06 V | 0.18–0.30 W |
| Copper (5 mm pours and the 11 mm bottom strip) | ≈ 0.02 V | ≈ 0.1 W |
| **Board total** | **≈ 0.16 V typical, ≤ 0.38 V worst** | **≈ 0.8 W typical, ≤ 1.9 W worst, plus ~0.35 W for the diagnostics** |

The 5 A rating is the DC-005-5A jacks' current rating (they are listed at 5 A, 24 V, −20 to +70 °C), so at 5 A they
run at their full rating. The copper and MOSFETs are good for about 10 A. Every limit and its margin is in
[`CURRENT_RATING.md`](CURRENT_RATING.md).

- **MOSFETs:** below ~3 A the LM5050 holds the drop at ~22 mV. At 5 A the drop is I × R: 0.30 W hot, about +18 °C with
  ≥ 2 cm² of drain copper.
- **Switchover:** the backup MOSFET's built-in diode carries the load for ~0.6 ms while its gate charges (≈ 2 mJ).
- **LM5050-1 ratings:** operating range 5–75 V, absolute maximum 100 V. Because the gate rides 12 V above IN, IN spikes
  must stay under about 88 V; the SMAJ58A diodes (64–71 V breakdown) keep cable spikes well below that. D4/D5 clamp the IN
  pins' negative spikes, since IN only tolerates −0.3 V.
- **Idle-controller heat:** an idle LM5050 dissipates ≈ 0.19 W (+34 °C), and only while its brick is missing.

### Bill of materials

Prices and stock from JLCPCB's parts library on 2026-11-08. **Basic** parts have no loading fee; **Promotional Extended**
parts have none in Economic assembly; **Extended** parts cost a loading fee of about $3 per unique part.

| Ref | Part | LCSC # | JLC type | Unit $ |
|---|---|---|---|---|
| U1, U2 | TI LM5050MKX-1/NOPB | C473393 | Extended | 0.85 |
| Q1, Q2 | Infineon BSC070N10NS3G | C501502 | Extended | 0.59 |
| U4 | Everlight EL817S1(C)(TU)-F optocoupler | C2912100 | Extended | 0.046 |
| U3, U5 | onsemi LM393DR2G | C7955 | **Basic** | 0.060 |
| U6 | CJ431 2.495 V reference | C3113 | **Basic** | 0.039 |
| Q3, Q4 | BSS123 (100 V) | C7420338 | Promo Extended | 0.022 |
| D1–D3 | SMAJ58A | C19077554 | Promo Extended | 0.052 |
| D4, D5 | SS210 | C14996 | **Basic** | 0.032 |
| D9, D11–D15 | 1N4148W | C81598 | **Basic** | 0.012 |
| D6–D8 | KT-0805G green | C2297 | **Basic** | 0.016 |
| D10 | KT-0603R red | C2286 | **Basic** | 0.008 |
| SW1 | TS-1187A-B-A-B tactile switch | C318884 | **Basic** | 0.021 |
| C1–C3, C5, C6, C8, C10, C13, C14 | 100 nF 100 V X7R 0805 (Samsung CL21B104KCFNNNE) | C28233 | **Basic** | 0.016 |
| C7, C9, C11, C12 | 1 µF 50 V 0805 | C28323 | **Basic** | 0.028 |
| R3, R4 | 6.8 kΩ | C17772 | **Basic** | 0.003 |
| R5, R12, R26, R31, R32 | 47 kΩ | C17713 | **Basic** | 0.007 |
| R6, R7 | 100 Ω | C17408 | **Basic** | 0.004 |
| R8, R9 | 10 kΩ 1206 | C17902 | **Basic** | 0.008 |
| R10, R16, R25, R30 | 1 MΩ | C17514 | **Basic** | 0.004 |
| R11 | 220 kΩ | C17556 | **Basic** | 0.003 |
| R13–R15, R22, R27 | 100 kΩ | C149504 | **Basic** | 0.006 |
| R17 | 150 kΩ | C17470 | **Basic** | 0.005 |
| R19, R20 | 4.7 kΩ 1206 | C17936 | **Basic** | 0.008 |
| R18, R21 | 3.3 kΩ | C26010 | **Basic** | 0.004 |
| R23, R28 | 5.1 kΩ | C27834 | **Basic** | 0.006 |
| R24, R29 | 200 Ω | C17540 | **Basic** | 0.007 |
| J1, J2, J5 | XKB DC-005-5A-2.0 jack, through-hole | C381116 | Extended, hand-soldered by JLC (no loading fee on 2026-11-10) | 0.26 |
| J4 | KF301-5.0-2P screw terminal, through-hole | C474881 | Extended, hand-soldered by JLC (no loading fee on 2026-11-10) | 0.10 |
| J3 | Output pigtail LICQ DC5521-G-0.75SQ-0.5M-DX (5.5 × 2.1 mm male, 18 AWG, 0.5 m), soldered to pads | C42395229 | LCSC order, not assembled | 0.53 |
| C4 | jieerrui MA100V22M6X10, 22 µF 100 V hybrid polymer | C55109799 | **not fitted** (optional) | 0.28 |

All resistors are 0805 1 % (150 V rated) unless noted. JLC's quotes charged **three loading fees** (LM5050, BSC070 and
EL817); the jacks, terminal, BSS123 and SMAJ58A carried none.

### PCB layout rules

1. **Stack-up:** 2 layers, 1 oz copper, 1.6 mm thick. Both layers are GND fill wherever there's no power copper, stitched
   with vias. The bottom layer carries an 11 mm-wide VOUT strip from the MOSFET drains to the outputs, and the Q3 drain
   heat spreader. The 5 A return flows in the bottom GND on the left side and in the top GND fill, so don't cut those
   with traces under the power path.
2. **Power copper:** at 5 A on 1 oz outer copper, 2 mm ≈ 17 °C rise, 3 mm ≈ 9 °C, 5 mm ≈ 4 °C. Every power path is a
   pour at least 5 mm wide where the board allows, and the shared drain pour (≥ 2 cm²) is the MOSFETs' heatsink.
3. **LM5050 placement:** right beside its MOSFET. IN (pin 4) and OUT (pin 6) run as their **own thin traces** to the
   MOSFET source and drain pads (they are sense lines). Short GATE traces. C5/C6 at VS, D4/D5 at IN.
4. **Clearances:** power pours keep 0.6 mm from other nets; 54 V traces keep 0.3 mm, under solder mask (IPC-2221 B4 asks
   0.13 mm up to 150 V).
5. **J4 isolation:** at least 3 mm from J4's and the optocoupler output's traces and pads to all other copper; no vias
   inside that area.
6. **Mechanical:** inputs on the rear edge; outputs, alarm terminal and LEDs on the front edge; 4 × M3 holes 3.5 mm in
   from the corners. Every SMD part body at least 2.5 mm from the edges (JLC's assembly rule).

### References

- TI LM5050-1 datasheet (SNVS629): pin-out, 5–75 V operation and 100 V absolute maximum, VS powered from VOUT, the IN
  Schottky and OUT TVS, leakage with IN floating, θJA.
- onsemi LM393 datasheet: the input common-mode note.
- CJ431 / TL431 datasheets: cathode-current minimum and capacitive-load stability.
- Infineon BSC070N10NS3G and Everlight EL817 datasheets.
- Datasheet links for every part: [`datasheets/INDEX.md`](datasheets/INDEX.md).

## Licence

The hardware design (board, schematic, case and all files in this repository) is released under the
**CERN Open Hardware Licence Version 2 – Weakly Reciprocal** ([`LICENSE`](LICENSE)). You may use, study, modify, make and
sell boards based on it; if you distribute a modified version of the design itself, share those changes under the same
licence.

This design is provided as-is, without warranty. It works at 54 V and has not been certified to any safety standard. Run
the bring-up test on each board before relying on it.
