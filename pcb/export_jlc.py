"""Export JLCPCB fabrication + assembly files and the board renders from powermux54.kicad_pcb.

Writes pcb/fab/:
  gerbers/                  Gerbers + Excellon drill files (zip this folder, or use powermux54_gerbers.zip)
  powermux54_gerbers.zip    upload this as the PCB
  powermux54_CPL.csv        placement file in JLC's columns, for the parts in BOM_JLCPCB_SMT.csv
and refreshes pcb/render_top.png, pcb/render_iso.png and pcb/render_bottom.png.

Run with any Python 3 (it only calls kicad-cli):  python export_jlc.py
"""
import csv
import math
import os
import shutil
import subprocess
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "powermux54.kicad_pcb")
FAB = os.path.join(HERE, "fab")
GER = os.path.join(FAB, "gerbers")
BOM = os.path.join(HERE, "..", "BOM_JLCPCB_SMT.csv")
CLI = os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Programs\KiCad\10.0\bin\kicad-cli.exe")


def run(*args):
    r = subprocess.run([CLI, *args], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"kicad-cli {' '.join(args[:3])} failed:\n{r.stdout}\n{r.stderr}")


shutil.rmtree(GER, ignore_errors=True)
os.makedirs(GER)

# Gerbers: the layers JLC needs for a 2-layer board (Protel extensions, which JLC recognises)
run("pcb", "export", "gerbers", "--output", GER + os.sep,
    "--layers", "F.Cu,B.Cu,F.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts",
    "--subtract-soldermask", PCB)
# Drill: Excellon, mm, separate plated / non-plated files
run("pcb", "export", "drill", "--output", GER + os.sep, "--format", "excellon", "--excellon-units", "mm",
    "--excellon-separate-th", "--drill-origin", "absolute", PCB)

zpath = os.path.join(FAB, "powermux54_gerbers.zip")
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    for name in sorted(os.listdir(GER)):
        z.write(os.path.join(GER, name), name)

# Placement: KiCad position file -> JLC CPL columns, only the parts JLC assembles
pos = os.path.join(FAB, "positions_kicad.csv")
run("pcb", "export", "pos", "--output", pos, "--format", "csv", "--units", "mm", "--side", "front", PCB)
lcsc = {}
with open(BOM, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        for d in row["Designator"].split(","):
            lcsc[d.strip()] = row["LCSC Part #"].strip()
smt = set(lcsc)
# JLC places each part by the centre of its pads. The through-hole footprints have their origin elsewhere (the jack
# at its nose, the terminal at pin 1), so shift those to the centre of their pads. Offsets are in footprint
# coordinates (mm, y down).
PAD_CENTRE = {"DC-005-5A-2.0_XKB": (-2.35, 10.65), "KF301-5.0-2P": (2.5, 0.0)}
# JLC's footprints for these parts have a different zero rotation from KiCad's. Degrees counter-clockwise, added to
# KiCad's rotation; found by matching JLC's pin-1 marks to the board in its placement preview (2026-11-09/10).
JLC_ROTATION = {
    "C501502": 270,  # BSC070N10NS3G, Q1 Q2
    "C473393": 270,  # LM5050, U1 U2
    "C7955": 270,  # LM393, U3 U5
    "C381116": 270,  # DC-005 jack, J1 J2
    "C7420338": 180,  # BSS123, Q3 Q4
    "C3113": 180,  # CJ431, U6
    "C474881": 180,  # KF301, J4: JLC's footprint has the wire entries on the other side of pin 1 (found 2026-11-10)
}
rows = []
with open(pos, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if row["Ref"] in smt:
            x, y, rot = float(row["PosX"]), float(row["PosY"]), float(row["Rot"])
            dx, dy = PAD_CENTRE.get(row["Package"], (0.0, 0.0))
            a = math.radians(rot)
            x += dx * math.cos(a) + dy * math.sin(a)
            y -= -dx * math.sin(a) + dy * math.cos(a)  # position file Y points up, footprint Y points down
            rot += JLC_ROTATION.get(lcsc[row["Ref"]], 0)
            rows.append([row["Ref"], f'{x:.4f}mm', f'{y:.4f}mm', "Top", f'{rot % 360:.0f}'])
os.remove(pos)
cpl = os.path.join(FAB, "powermux54_CPL.csv")
with open(cpl, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    w.writerows(sorted(rows, key=lambda r: (r[0].rstrip("0123456789"), int(r[0].lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")))))
missing = sorted(smt - {r[0] for r in rows})
print(f"gerbers + drill: {len(os.listdir(GER))} files -> {zpath}")
print(f"CPL: {len(rows)} parts -> {cpl}" + (f"  (in BOM but not on board: {missing})" if missing else ""))

# Renders
run("pcb", "render", "--side", "top", "--width", "1600", "--height", "1300", "--quality", "high",
    "-o", os.path.join(HERE, "render_top.png"), PCB)
run("pcb", "render", "--rotate", "-40,0,25", "--perspective", "--width", "1600", "--height", "1200", "--quality", "high",
    "-o", os.path.join(HERE, "render_iso.png"), PCB)
run("pcb", "render", "--side", "bottom", "--width", "1600", "--height", "1300", "--quality", "high",
    "-o", os.path.join(HERE, "render_bottom.png"), PCB)
print("renders: render_top.png, render_iso.png, render_bottom.png")
