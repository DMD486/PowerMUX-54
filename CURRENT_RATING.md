# PowerMUX 54 rev F: sustained current rating

Calculated 2026-12-04 for the board as built (rev F), without modification. The board is rated 5 A. The calculation uses datasheet maxima and the
routed copper in `pcb/powermux54.kicad_pcb`. It is a calculation, not a bench measurement.

## Result

| | Current |
|---|---|
| **Rating (silkscreen and docs)** | **5 A continuous** (270 W at 54 V) |
| Set by | the DC-005-5A jacks' 5 A current rating |
| Board copper and MOSFETs alone | about 10 A, so they don't limit the board |

**The limiting parts are the DC-005-5A barrel jacks** (J1, J2 and J5) and the output plug. At 5 A they run at 100 % of
their current rating. That leaves no margin for worn contacts or a poor plug. The usual continuous derating of 80 %
would give 4.0 A.

Things to keep in mind at 5 A:
- **Voltage:** the jacks are listed at 24 V maximum. At 54 V the insulation copes easily (500 V AC test), but pulling a
  plug under load arcs and wears the contacts.
- **Temperature:** the jacks are listed to 70 °C. With about 40 °C inside the case, worn contacts at 5 A (1.5 W per jack)
  can bring a jack near that limit.
- **Other connectors:** the output plug and the device's own jack carry the same current.

## Assumptions

- **Air inside the case:** 40 °C, which is 25 °C room temperature plus 15 °C case rise.
- **Copper:** 1 oz (35 µm) outer layers, 0.49 mΩ per square. Via plating 18 µm, JLC's minimum.
- **Worst case for the MOSFETs:** one MOSFET carries the whole load. This is normal when one brick is a little higher than
  the other, or only one is plugged in.
- **Jack contact resistance:** 30 mΩ per contact is the XKB drawing's maximum for a new jack. 10 mΩ is taken as typical.
  The current passes through two contacts per jack, the centre pin and the sleeve.

## Each limit

### 1. MOSFETs Q1/Q2 (BSC070N10NS3G)

- RDS(on) is 7 mΩ maximum at 25 °C with VGS = 10 V. The LM5050-1 drives the gate 12 V above the source.
- RDS(on) rises with temperature, to about 1.8× at 150 °C.
- RthJA is about 60 K/W. Infineon gives 50 K/W with 6 cm² of copper. Here the drain pour is about 3.3 cm² on top, joined
  by 19 vias to the 11 mm bottom VOUT strip.
- Above about 3 A the MOSFET is fully on. Below that, the LM5050 holds the drop at 22 mV.

| Load | MOSFET loss | Junction temperature (Tj) |
|---|---|---|
| 3.9 A | 0.12 W | 47 °C |
| 4 A | 0.13 W | 48 °C |
| 5 A | 0.21 W | 52 °C |
| 8 A | 0.59 W | 76 °C |
| 10 A | 1.05 W | 103 °C |

**Limit: about 11 A for Tj = 125 °C. This is not the bottleneck.**

### 2. Copper pours (IPC-2221, outer layer, 1 oz)

The power copper is at least 5 mm wide everywhere:

- the input pours J1/J2 → sources;
- the drain pour, 41 × 8 mm;
- the bottom VOUT strip, 11 mm;
- the GND fills.

| Narrowest width | 10 °C rise | 20 °C rise |
|---|---|---|
| 5 mm | 7.7 A | 10.4 A |
| 8 mm | 10.8 A | 14.7 A |
| 11 mm | 13.6 A | 18.5 A |

**Limit: about 7.7 A at a 10 °C rise. This is not the bottleneck.** The resistance of the whole path is about 4–5 mΩ, or
0.11 W at 5 A.

### 3. Vias joining the drain pour to the VOUT strip and J3/J5

Each via is 0.4 mm drill with 18 µm plating, about 0.9 A for a 10 °C rise.

- **19 vias:** about 17 A.
- **12 vias at J3:** about 10 A.
- **Resistance:** 0.06 mΩ.

**This is not the bottleneck.**

### 4. Barrel jacks J1, J2 and J5 (XKB DC-005-5A-2.0): the limit

- **Ratings:** 5 A, 24 V maximum, −20 to +70 °C, from LCSC's listing (checked 2026-12-04). XKB's drawing leaves its
  rating field blank. It gives a 500 V AC one-minute dielectric test and 100 MΩ insulation at 500 V DC, so the insulation
  copes with 54 V. The 24 V rating mainly covers arcing when a plug is pulled under load. At 54 V the jacks run above
  their listed voltage, so plug and unplug them with the load off where possible.
- **The 70 °C ceiling:** this matters most. With 40 °C inside the case, a jack can only rise 30 °C from its own heat.
- **Contacts:** brass centre pin, phosphor-bronze sleeve. Contact resistance is at most 30 mΩ when new, and it rises with
  wear, plug quality and oxidation.
- **Two contacts in series:**

| Load | Jack loss, typical (2 × 10 mΩ) | Jack loss, worst new (2 × 30 mΩ) |
|---|---|---|
| 3.9 A | 0.30 W | 0.91 W |
| 4 A | 0.32 W | 0.96 W |
| 5 A | 0.50 W | 1.50 W |

At 5 A a worn or poor plug turns 1.5 W into heat in a small plastic body. The plug's own contacts heat too. Contact
resistance rises as it heats, so the heating builds on itself, and the jack sits inside a printed case.

**At 5 A the jacks run at their full rating. At 4 A the loss would be 36 % lower.**

### 5. Output pigtail J3 (LICQ DC5521-G-0.75SQ-0.5M) and the device plug

- **Ratings:** LCSC lists no current or voltage rating.
- **Wire:** 0.75 mm² copper is good for 6 A in flexible cord (IEC 60335-1).
- **Loss:** 23 mΩ for 0.5 m out and back, which is 0.12 V and 0.57 W at 5 A.
- **The 5.5 × 2.1 mm plug at the end:** an unrated part of the same type as the jacks, so it carries the same 5 A ceiling
  and the same derating.

**The wire has margin. The plug is limited like the jacks.**

### 6. Other limits outside the board

- **The 54 V brick:** the design target is the 210 W / 3.9 A adapter, so the brick limits the board before the board's
  own rating does.
- **LM5050-1:** has no current limit, so there's nothing to trip.
- **D1–D3 (SMAJ58A) and D4/D5 (SS210):** carry no load current.

## Total at 5 A

| | Typical | Worst (new parts) |
|---|---|---|
| Drop from input jack to the device end of the pigtail | 0.37 V | 0.79 V |
| Heat on the board: input jack, MOSFET, copper, diagnostics (~0.35 W) | about 1.2 W | about 2.2 W |
| Heat in the pigtail and the device's plug | about 1.1 W | about 2.1 W |

## What would add margin

The copper and MOSFETs already support about 7–10 A. More margin at 5 A needs only better connectors, such as 8 A
barrel jacks (Tensility 54-00253 is rated 8 A at 48 V) or a screw terminal. That would be a board revision.
