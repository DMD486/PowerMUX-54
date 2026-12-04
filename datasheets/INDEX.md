# Datasheets

The datasheets aren't copied into this repository (they belong to their manufacturers). Each link below opens the part's
LCSC page, which has the datasheet PDF; the footprint checks below were made against those PDFs on 2026-11-09.

| Ref | Part | Datasheet |
|---|---|---|
| U1, U2 | TI LM5050MKX-1/NOPB ideal-diode controller | [LCSC C473393](https://www.lcsc.com/product-detail/C473393.html) (TI document SNVS629) |
| Q1, Q2 | Infineon BSC070N10NS3G 100 V MOSFET | [LCSC C501502](https://www.lcsc.com/product-detail/C501502.html) |
| U3, U5 | onsemi LM393DR2G comparator | [LCSC C7955](https://www.lcsc.com/product-detail/C7955.html) |
| U4 | Everlight EL817S1(C)(TU)-F optocoupler | [LCSC C2912100](https://www.lcsc.com/product-detail/C2912100.html) (LCSC has no PDF on file; use Everlight's EL817 datasheet) |
| U6 | CJ431 2.495 V reference | [LCSC C3113](https://www.lcsc.com/product-detail/C3113.html) |
| Q3, Q4 | BSS123 100 V MOSFET | [LCSC C7420338](https://www.lcsc.com/product-detail/C7420338.html) |
| D1–D3 | SMAJ58A TVS | [LCSC C19077554](https://www.lcsc.com/product-detail/C19077554.html) |
| D4, D5 | MDD SS210 Schottky | [LCSC C14996](https://www.lcsc.com/product-detail/C14996.html) |
| D9, D11–D15 | 1N4148W | [LCSC C81598](https://www.lcsc.com/product-detail/C81598.html) |
| D6–D8 | KT-0805G green LED | [LCSC C2297](https://www.lcsc.com/product-detail/C2297.html) |
| D10 | KT-0603R red LED | [LCSC C2286](https://www.lcsc.com/product-detail/C2286.html) |
| SW1 | XKB TS-1187A-B-A-B tactile switch | [LCSC C318884](https://www.lcsc.com/product-detail/C318884.html) |
| C1–C3, C5, C6, C8, C10, C13, C14 | Samsung CL21B104KCFNNNE, 100 nF 100 V X7R 0805 | [LCSC C28233](https://www.lcsc.com/product-detail/C28233.html) |
| (100 nF substitute) | Yageo CC0805KKX7R0BB104, 100 nF 100 V X7R 0805 | [LCSC C106243](https://www.lcsc.com/product-detail/C106243.html) |
| C7, C9, C11, C12 | Samsung CL21B105KBFNNNE, 1 µF 50 V 0805 | [LCSC C28323](https://www.lcsc.com/product-detail/C28323.html) |
| 0805 resistors | UniOhm 0805W8F series | [LCSC C17633](https://www.lcsc.com/product-detail/C17633.html) |
| 1206 resistors | UniOhm 1206W4F series | [LCSC C17902](https://www.lcsc.com/product-detail/C17902.html) |
| J1, J2, J5 | XKB DC-005-5A-2.0 barrel jack, 5.5 × 2.0/2.1 mm | [LCSC C381116](https://www.lcsc.com/product-detail/C381116.html) |
| J4 | Cixi Kefa KF301-5.0-2P screw terminal | [LCSC C474881](https://www.lcsc.com/product-detail/C474881.html) |
| J3 | LICQ DC5521-G-0.75SQ-0.5M-DX output pigtail | [LCSC C42395229](https://www.lcsc.com/product-detail/C42395229.html) |
| C4 (optional, not fitted) | jieerrui MA100V22M6X10, 22 µF 100 V hybrid polymer | [LCSC C55109799](https://www.lcsc.com/product-detail/C55109799.html) |
| (fallback for Q3/Q4) | MMBT5551 | [LCSC C2145](https://www.lcsc.com/product-detail/C2145.html) |

## Footprint checks (2026-11-09)

- **U4 EL817S1:** the board's SMDIP-4 W9.53 pads (2.0 × 1.78 mm, 7.53–11.53 mm across) cover Everlight's recommended
  S1 land (1.68 × 1.71 mm, 7.71–11.06 mm across, page 9). The pin order is 1 anode, 2 cathode, 3 emitter, 4 collector.
- **U6 CJ431, SOT-23:** pin 1 is REFERENCE, 2 CATHODE and 3 ANODE (page 1, CJ431 rather than CD431). The board ties
  pins 1 and 2 to REF and pin 3 to GND, which is correct.
- **J1, J2, J5 DC-005-5A-2.0 and J4 KF301-5.0-2P:** the footprints in `pcb/ucg_parts.pretty/` were drawn from these
  parts' drawings (slot sizes and pin positions). The built rev F boards' jacks and terminal fitted their holes.
