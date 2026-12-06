"""Draw a dimensioned preview of the PowerMUX 54 case (mirrors the parameters in powermux54_case.scad).

Not a substitute for an OpenSCAD render; it lets the design be reviewed without OpenSCAD installed. Positions are KiCad
board coordinates, drawn as seen from the side each panel names.
Usage: python preview_case.py case_preview.png
"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

out = sys.argv[1]
pcb_w, pcb_d, pcb_t = 72, 58.5, 1.6
holes = [(3.5, 3.5), (68.5, 3.5), (3.5, 55.0), (68.5, 55.0)]
wall = floor_t = lid_t = 2.0
side_gap, end_gap, standoff_h, above = 0.5, 0.2, 5.5, 13.5
pcb_z = floor_t + standoff_h
top_z = pcb_z + pcb_t
lid_z = top_z + above
ox0, ox1 = -side_gap - wall, pcb_w + side_gap + wall
oy0, oy1 = -end_gap - wall, pcb_d + end_gap + wall
H = lid_z + lid_t
rear_jacks, front_jack = [13.5, 58.5], 25.5
jack_h, jack_slot_w, jack_slot_top = 11.0, 11.5, 12.0
alarm_x, term_win_z = (54.5, 64.5), (0.4, 6.4)
pigtail_x, pig_hole_d = 12.5, 5.5
leds = [(33.6, 55.3, "#16a34a"), (38.4, 55.3, "#16a34a"), (43.2, 55.3, "#16a34a"), (48.0, 55.3, "#dc2626")]
led_labels = [(33.6, 51.7, "A"), (38.4, 51.7, "B"), (43.2, 51.7, "O"), (48.0, 51.7, "A")]
sw = (12.0, 44.2)
alarm_screws = [(57.0, 54.4), (62.0, 54.4)]
EDGE = "#334155"


def shell(ax):
    ax.add_patch(FancyBboxPatch((ox0, 0), ox1 - ox0, H, boxstyle="round,pad=0,rounding_size=1.2", fc="#e2e8f0", ec=EDGE))
    ax.plot([ox0 + 1, ox1 - 1], [lid_z, lid_z], color=EDGE, lw=0.7, ls="--")
    ax.plot([ox0 + 1, ox1 - 1], [top_z, top_z], color="#16a34a", lw=0.6, ls=":")


def jack(ax, x, label):
    """Jack slot (open to the top of the wall, closed above the jack by a key on the lid) and the jack's face."""
    ax.add_patch(Rectangle((x - jack_slot_w / 2, top_z - 0.3), jack_slot_w, jack_slot_top + 0.3, fc="white", ec=EDGE))
    ax.add_patch(Rectangle((x - jack_slot_w / 2 + 0.2, top_z + jack_slot_top), jack_slot_w - 0.4, lid_z - top_z - jack_slot_top,
                           fc="#f1f5f9", ec=EDGE, ls="--"))
    ax.add_patch(Rectangle((x - 4.5, top_z), 9.0, jack_h, fc="#374151", ec="none"))
    ax.add_patch(Circle((x, top_z + 6.5), 3.1, fc="#111827", ec="#6b7280"))
    ax.add_patch(Circle((x, top_z + 6.5), 1.0, fc="#cbd5e1", ec="none"))
    ax.text(x, 2.6, label, ha="center", va="center", fontsize=8, fontweight="bold", color="#475569")


fig = plt.figure(figsize=(15, 11), dpi=110)
fig.suptitle("PowerMUX 54 Solid State ATS: 3D-printed case (rev F board), adapted from the PowerMUX 5C case",
             fontsize=15, fontweight="bold", x=0.02, ha="left")

# rear wall, seen from behind
ax = fig.add_subplot(2, 2, 1)
ax.set_title("Rear wall, seen from behind: inputs (dashed: the lid's keys)", fontsize=11)
shell(ax)
jack(ax, rear_jacks[0], "IN A")
jack(ax, rear_jacks[1], "IN B")
ax.annotate("", xy=(ox0, -2.5), xytext=(ox1, -2.5), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text((ox0 + ox1) / 2, -5.5, f"{ox1 - ox0:.1f} mm wide", ha="center", fontsize=9)
ax.annotate("", xy=(ox1 + 2.5, 0), xytext=(ox1 + 2.5, H), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text(ox1 + 3.5, H / 2, f"{H:.1f} mm", ha="right", va="center", fontsize=9)
ax.set_xlim(ox1 + 14, ox0 - 3); ax.set_ylim(-8, H + 4); ax.set_aspect("equal"); ax.axis("off")   # seen from behind: mirrored

# front wall, seen from in front
ax = fig.add_subplot(2, 2, 2)
ax.set_title("Front wall, seen from in front: outputs and alarm", fontsize=11)
shell(ax)
jack(ax, front_jack, "OUT")
ax.add_patch(Circle((pigtail_x, H / 2), pig_hole_d / 2, fc="white", ec=EDGE))      # cable hole, centred on the case height
ax.add_patch(Circle((pigtail_x, H / 2), 2.4, fc="#111827", ec="none"))
ax.text(pigtail_x, 2.6, "OUT", ha="center", va="center", fontsize=8, fontweight="bold", color="#475569")
ax.add_patch(Rectangle((alarm_x[0] - 0.4, top_z + term_win_z[0]), alarm_x[1] - alarm_x[0] + 0.8, term_win_z[1] - term_win_z[0],
                       fc="white", ec=EDGE))
for p in (57.0, 62.0):
    ax.add_patch(Rectangle((p - 1.6, top_z + 1.0), 3.2, 4.2, fc="#0f766e", ec="none"))
ax.text(sum(alarm_x) / 2, 2.6, "ALARM", ha="center", va="center", fontsize=8, fontweight="bold", color="#475569")
ax.set_xlim(ox0 - 14, ox1 + 3); ax.set_ylim(-8, H + 4); ax.set_aspect("equal"); ax.axis("off")

# lid plan, as seen standing at the front
ax = fig.add_subplot(2, 2, 3)
ax.set_title("Lid, top view (front edge at the bottom)", fontsize=11)
ax.add_patch(FancyBboxPatch((ox0, oy0), ox1 - ox0, oy1 - oy0, boxstyle="round,pad=0,rounding_size=3", fc="#f8fafc", ec=EDGE))
for hx, hy in holes:
    ax.add_patch(Circle((hx, hy), 3.1, fc="white", ec=EDGE)); ax.add_patch(Circle((hx, hy), 1.7, fc="#94a3b8", ec="none"))
for x, y, c in leds:
    ax.add_patch(Circle((x, y), 1.65, fc=c, ec=EDGE))
for x, y, name in led_labels:
    ax.text(x, y, name, ha="center", va="center", fontsize=6.5, fontweight="bold")
ax.add_patch(Circle(sw, 2.75, fc="white", ec=EDGE, ls="--")); ax.add_patch(Circle(sw, 1.3, fc="#111827", ec="none"))
ax.text(sw[0], sw[1] - 3.6, "T", ha="center", va="center", fontsize=7.5, fontweight="bold")
for x, y in alarm_screws:
    ax.add_patch(Circle((x, y), 2.25, fc="white", ec=EDGE))
ax.text(59.5, 50.4, "alarm screws", ha="center", fontsize=6.5, color="#64748b")
ax.text(pcb_w / 2, 24, "PowerMUX 54", ha="center", va="center", fontsize=17, fontweight="bold", color="#64748b")
ax.text(pcb_w / 2, oy0 - 3, "REAR: inputs", ha="center", fontsize=8, color="#475569")
ax.text(pcb_w / 2, oy1 + 4.5, "FRONT: outputs + alarm", ha="center", fontsize=8, color="#475569")
ax.annotate("", xy=(ox1 + 3, oy0), xytext=(ox1 + 3, oy1), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text(ox1 + 4, (oy0 + oy1) / 2, f"{oy1 - oy0:.1f} mm", va="center", fontsize=9, rotation=90)
ax.set_xlim(ox0 - 3, ox1 + 9); ax.set_ylim(oy1 + 7, oy0 - 6); ax.set_aspect("equal"); ax.axis("off")

# side section
ax = fig.add_subplot(2, 2, 4)
ax.set_title("Side section: heights", fontsize=11)
ax.add_patch(Rectangle((oy0, 0), oy1 - oy0, floor_t, fc="#cbd5e1", ec=EDGE))
ax.add_patch(Rectangle((oy0, 0), wall, lid_z, fc="#e2e8f0", ec=EDGE))
ax.add_patch(Rectangle((oy1 - wall, 0), wall, lid_z, fc="#e2e8f0", ec=EDGE))
ax.add_patch(Rectangle((oy0, lid_z), oy1 - oy0, lid_t, fc="#f1f5f9", ec=EDGE))
ax.add_patch(Rectangle((0, pcb_z), pcb_d, pcb_t, fc="#166534", ec="none"))
ax.add_patch(Rectangle((-1.5, top_z), 14, jack_h, fc="#374151", ec="none"))
ax.add_patch(Rectangle((pcb_d + 1.5 - 14, top_z), 14, jack_h, fc="#374151", ec="none"))
ax.add_patch(Rectangle((50.4, top_z), 7.6, 10.0, fc="#0f766e", ec="none", alpha=0.6))
ax.text(5.5, top_z + 5.5, "DC jack 11.0", ha="center", va="center", fontsize=7, color="white")
ax.text(pcb_d - 5.5, top_z + 5.5, "J5 11.0", ha="center", va="center", fontsize=7, color="white")
ax.text(29, lid_z - 1.6, f"lid underside {above} mm above the board", ha="center", fontsize=8)
ax.text(29, pcb_z - 1.6, "4x M3x20 through lid pillars + board", ha="center", fontsize=7, color="#475569")
ax.text(29, pcb_z - 3.4, "board on 5.5 mm standoffs, M3 heat-set inserts", ha="center", fontsize=7)
ax.annotate("", xy=(oy0 - 3, 0), xytext=(oy0 - 3, H), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text(oy0 - 4, H / 2, f"{H:.1f}", ha="right", va="center", fontsize=9)
ax.text(oy0 + 1, H + 1.5, "rear", fontsize=8); ax.text(oy1 - 5, H + 1.5, "front", fontsize=8)
ax.set_xlim(oy0 - 10, oy1 + 3); ax.set_ylim(-4, H + 5); ax.set_aspect("equal"); ax.axis("off")

plt.tight_layout(rect=(0, 0, 1, 0.95))
plt.savefig(out, facecolor="white")
print("wrote", out, f"outside {ox1 - ox0:.1f} x {oy1 - oy0:.1f} x {H:.1f} mm")
