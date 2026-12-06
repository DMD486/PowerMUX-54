// PowerMUX 54 Solid State ATS (rev F board): 3D-printed enclosure, base + lid + light pipes.
// Adapted from the printed and fitted PowerMUX 5C case (same construction: screws through the lid into heat-set inserts,
// a locating lip, light pipes, engraved labels). What differs: the board is bigger, the parts are taller (DC jacks
// 11 mm, KF301 terminal 10 mm), the three DC jacks overhang the board edge by 1.5 mm, and the alarm terminal is a screw
// terminal.
// Positions below are KiCad board coordinates from pcb/powermux54.kicad_pcb (x to the right seen from above, y from the
// rear edge to the front edge). KiCad's y axis points down the screen, so with OpenSCAD's z up the board's x runs the
// other way: bx() converts. Using the KiCad numbers directly would give a mirror-image case.
// Render one part at a time:  openscad --backend=manifold -D 'part="base"' -o stl/powermux54_base.stl powermux54_case.scad   (base | lid | pipe | assembly; fit_check.py uses the *_fit parts)

part = "assembly";
pigtail = true;            // true if the output pigtail is soldered to J3: opens its cable hole in the front wall

// ---------------- board
pcb_w = 72;  pcb_d = 58.5;  pcb_t = 1.6;
holes = [[3.5, 3.5], [68.5, 3.5], [3.5, 55.0], [68.5, 55.0]];

// ---------------- case
wall = 2.0;  floor_t = 2.0;  lid_t = 2.0;
side_gap = 0.5;            // left/right clearance
end_gap = 0.2;             // front/rear: the board sits between the end walls; the DC jacks' noses go into the walls
standoff_h = 5.5;          // floor top to PCB bottom (was 4: raised 1.5 mm on 2026-12-06 so the M3 x 20 tips stop well
                           // clear of the case bottom). The jacks, terminal and pigtail are through-hole: trim their
                           // leads to 4.5 mm or less under the board.
above = 13.5;              // PCB top to lid underside. Tallest parts: the DC jacks (11.0 mm), which reach the rear and
                           // front walls under the lid's 2 mm locating lip: lip bottom 11.5 mm, so 0.5 mm clear. The
                           // KF301 terminal is 10.0 mm.
                           // Screws: M3 x 20 (M3 x 18 is hard to find). The head seats 23.0 mm above the case bottom, so a
                           // 20 mm screw's tip ends 3.0 mm above the bottom, 1.8 mm short of the hole's floor (at 1.2).
                           // That leaves room for a long screw, a deep head recess or a short print. (With the board 1.5 mm
                           // lower, the first print's tips pushed through the 0.6 mm floor under each hole.) M3 x 18 also
                           // works (tip 5.0 mm up, 2.5 mm into the insert); M3 x 16 is too short.
insert_d = 4.0;  insert_h = 4.8; // M3 heat-set insert, up to 4.8 mm long (e.g. M3 x 4), pressed flush with the standoff top
insert_floor = 1.2;              // the insert hole is blind: it stops this far above the bottom, so the underside of the
                                 // case is still completely flat (was 0.6, which the screw tips could push out). (Before 2026-12-05 the floor filled the hole back in up
                                 // to 2.0 mm, so a 20 mm screw hit bottom 0.5 mm before its head seated.)
screw_clear = 3.4;

function bx(x) = pcb_w - x;    // KiCad x -> case x (see the note at the top)

pcb_z = floor_t + standoff_h;  top_z = pcb_z + pcb_t;  lid_z = top_z + above;
in_x0 = -side_gap;  in_x1 = pcb_w + side_gap;  in_y0 = -end_gap;  in_y1 = pcb_d + end_gap;
out_x0 = in_x0 - wall;  out_x1 = in_x1 + wall;  out_y0 = in_y0 - wall;  out_y1 = in_y1 + wall;

// openings (positions from the KiCad board; sizes from the XKB DC-005 and Kefa KF301 drawings)
rear_jacks = [13.5, 58.5];           // J1, J2 axis x. Body 9.0 W x 11.0 H x 14 L, nose 1.5 mm past the board edge.
front_jack = 25.5;                   // J5 axis x
jack_h = 11.0;
jack_slot_w = 11.5;                  // clears a plug overmold up to about 11 mm across, centred on the barrel (6.5 mm up)
jack_slot_top = 12.0;                // the slot is open to the top of the wall so the board can drop in past the
                                     // overhanging jack noses; a key on the lid fills it from here (1 mm above the jack)
                                     // up to the lid
alarm_x = [54.5, 64.5];              // J4 body extent (pins at x 57 and 62); wire entries face the front wall
term_win_z = [0.4, 6.4];             // the wire entries are about 0.7 to 5.9 mm above the board
pigtail_x = 12.5;                    // J3 pads at x 10 and 15
pig_hole_d = 5.5;                    // round cable hole, entirely in the base wall, centred on the case's full height
key_gap = 0.2;                       // clearance each side of the lid keys in their slots

// lid features
leds = [[33.6, 55.3], [38.4, 55.3], [43.2, 55.3], [48.0, 55.3]];                 // A OK, B OK, OUT, ALM
// labels: [x, y, text, size]: one letter centred just behind each hole (A input A, B input B, O output, A alarm).
// 3 mm text in Liberation Sans Bold has strokes of about 0.45 mm, wider than a 0.4 mm nozzle, so it prints legibly.
led_labels = [[33.6, 51.7, "A", 3.0], [38.4, 51.7, "B", 3.0], [43.2, 51.7, "O", 3.0], [48.0, 51.7, "A", 3.0]];
led_top = 1.1;                       // LED height (KiCad model of the 0805 LEDs; the light pipes stop 0.5 mm above it)
sw = [12.0, 44.2];  sw_top = 1.5;    // SW1 TEST (same TS-1187A as the 5C)
alarm_screws = [[57.0, 54.4], [62.0, 54.4]];   // KF301 screw heads, above the pins
lip_gaps = [[30.5, 51.0], [53.5, 65.5]];        // KiCad x ranges where the front lip is left out (LED row, J4 screws)
pillar_d = 7.0;            // lid clamp pillar (wall 1.8 mm round the screw)
pillar_trim = 0.7;         // pillars end this far short of the board: with the inserts fitted, full-length pillars held
                           // the lid 0.5 mm proud of the walls, and at 0.5 mm the second print still stood slightly
                           // proud, resting on the pillars rather than the walls (0.7 since 2026-12-06)
collar_d = 10.0;  collar_h = 2.5;   // tapered collar where each pillar meets the lid, ending well above the parts
head_d = 6.7;  head_h = 1.6;        // M3 cap-screw head recess in the lid's top face. The heads measure 5.5-5.6 mm;
                                    // 6.7 mm (was 6.2) lets a screw that goes in slightly off-axis still seat

$fn = 48;
FONT = "Liberation Sans:style=Bold";

module rounded_box(x0, y0, x1, y1, h, r = 3) {
    hull() for (x = [x0 + r, x1 - r], y = [y0 + r, y1 - r]) translate([x, y, 0]) cylinder(r = r, h = h);
}

// a slot through an end wall, from z0 above the board up through the top of the wall. y_wall: the wall's outer face.
module wall_slot(x, w, z0, y_wall) {
    translate([x - w / 2, y_wall - 1, top_z + z0]) cube([w, wall + 2, above + 5]);
}
// the lid key that fills a wall slot from z0 above the board up to the lid (in lid coordinates: lid underside at z 0)
module wall_key(x, w, z0, y_wall) {
    translate([x - w / 2 + key_gap, y_wall, -(above - z0)]) cube([w - 2 * key_gap, wall, above - z0 + 0.01]);
}

// text engraved 0.8 mm into an end wall, readable from outside: 3.4 mm tall, baseline 1.2 mm up, top below the openings
engrave = 0.8;
module rear_text(x, s)  { translate([x, out_y0 + engrave, 1.2]) rotate([90, 0, 0])   linear_extrude(1) text(s, size = 3.4, halign = "center", font = FONT); }
module front_text(x, s) { translate([x, out_y1 - engrave, 1.2]) rotate([90, 0, 180]) linear_extrude(1) text(s, size = 3.4, halign = "center", font = FONT); }

module base() {
  difference() {
   union() {
    difference() {
        rounded_box(out_x0, out_y0, out_x1, out_y1, lid_z);
        translate([0, 0, floor_t]) rounded_box(in_x0, in_y0, in_x1, in_y1, lid_z, r = 1);
        // rear wall: input jack slots
        for (x = rear_jacks) wall_slot(bx(x), jack_slot_w, -0.3, out_y0);
        // front wall: output jack slot, pigtail cable hole, alarm terminal wire window
        wall_slot(bx(front_jack), jack_slot_w, -0.3, in_y1);
        if (pigtail) translate([bx(pigtail_x), in_y1 - 1, (lid_z + lid_t) / 2]) rotate([-90, 0, 0]) cylinder(d = pig_hole_d, h = wall + 2);
        translate([bx(alarm_x[1]) - 0.4, in_y1 - 1, top_z + term_win_z[0]]) cube([alarm_x[1] - alarm_x[0] + 0.8, wall + 2, term_win_z[1] - term_win_z[0]]);
        // labels (under the openings)
        rear_text(bx(rear_jacks[0]), "IN A"); rear_text(bx(rear_jacks[1]), "IN B");
        front_text(bx(front_jack), "OUT");
        if (pigtail) front_text(bx(pigtail_x), "OUT");
        front_text(bx((alarm_x[0] + alarm_x[1]) / 2), "ALARM");
    }
    for (h = holes) translate([bx(h[0]), h[1], 0]) cylinder(d = 7.5, h = pcb_z);    // standoffs
   }
   // insert holes, cut after the floor is added so they really go down to insert_floor (they used to stop at the
   // floor's top, 2.0 mm up, so a 20 mm screw bottomed out before its head seated)
   for (h = holes) translate([bx(h[0]), h[1], insert_floor]) cylinder(d = insert_d, h = pcb_z - insert_floor + 0.01);
  }
}

// lid text reads correctly for someone standing at the front of the box
module lid_text(x, y, s, size) {
    translate([x, y, lid_t - engrave]) rotate([0, 0, 180]) linear_extrude(1) text(s, size = size, halign = "center", valign = "center", font = FONT);
}

module lid() {
    difference() {
        union() {
            rounded_box(out_x0, out_y0, out_x1, out_y1, lid_t);
            translate([0, 0, -2]) difference() {   // locating lip just inside the walls
                rounded_box(in_x0 + 0.25, in_y0 + 0.25, in_x1 - 0.25, in_y1 - 0.25, 2, r = 1);
                translate([0, 0, -0.01]) rounded_box(in_x0 + 1.85, in_y0 + 1.85, in_x1 - 1.85, in_y1 - 1.85, 2.1, r = 1);
            }
            // keys that close the tops of the jack slots
            for (x = rear_jacks) wall_key(bx(x), jack_slot_w, jack_slot_top, out_y0);
            wall_key(bx(front_jack), jack_slot_w, jack_slot_top, in_y1);
            // clamp pillars and their collars, trimmed to the lip's outer face so nothing below the lid reaches the base walls
            intersection() {
                for (h = holes) translate([bx(h[0]), h[1], 0]) {
                    translate([0, 0, -above + pillar_trim]) cylinder(d = pillar_d, h = above - pillar_trim);
                    translate([0, 0, -collar_h]) cylinder(d1 = pillar_d, d2 = collar_d, h = collar_h);   // collar
                }
                translate([0, 0, -above - 1]) rounded_box(in_x0 + 0.25, in_y0 + 0.25, in_x1 - 0.25, in_y1 - 0.25, above + 1, r = 1);
            }
            translate([bx(sw[0]), sw[1], -(above - sw_top - 1)]) cylinder(d = 5.5, h = above - sw_top - 1);  // TEST guide
        }
        for (h = holes) translate([bx(h[0]), h[1], 0]) {                     // M3 x 20 cap screws
            translate([0, 0, -above - 1]) cylinder(d = screw_clear, h = above + lid_t + 2);
            translate([0, 0, lid_t - head_h]) cylinder(d = head_d, h = head_h + 1);   // head recess: top 1.6 mm only
        }
        // the LEDs and the terminal screws sit close to the front wall: leave the front lip out over them (the side and
        // rear lips still locate the lid)
        for (g = lip_gaps) translate([bx(g[1]), in_y1 - 3, -2.1]) cube([g[1] - g[0], 3 - 0.1, 2.1]);
        for (l = leds) translate([bx(l[0]), l[1], -1]) cylinder(d = 3.3, h = lid_t + 2);                 // light pipes
        translate([bx(sw[0]), sw[1], -above]) cylinder(d = 2.6, h = above + lid_t + 1);                  // paperclip TEST
        for (s = alarm_screws) translate([bx(s[0]), s[1], -1]) cylinder(d = 4.5, h = lid_t + 2);       // J4 screwdriver holes (5 mm apart, so 0.5 mm of lid between them)
        for (l = led_labels) lid_text(bx(l[0]), l[1], l[2], l[3]);
        lid_text(bx(sw[0]), sw[1] - 3.6, "T", 3.2);
        lid_text(pcb_w / 2, 24, "PowerMUX 54", 6.0);
    }
}

module pipe() {    // clear/natural PETG; push in from the top; ends 0.5 mm above the LED
    len = above + lid_t - led_top - 0.5;
    cylinder(d = 3.1, h = len);
    translate([0, 0, len - 0.6]) cylinder(d = 4.2, h = 0.6);
}

module pcb_dummy() {
    color("darkgreen") translate([0, 0, pcb_z]) difference() {
        cube([pcb_w, pcb_d, pcb_t]);
        for (h = holes) translate([bx(h[0]), h[1], -1]) cylinder(d = 3.2, h = 4);
    }
    color("dimgray") for (x = rear_jacks) translate([bx(x) - 4.5, -1.5, top_z]) cube([9, 14, jack_h]);
    color("dimgray") translate([bx(front_jack) - 4.5, pcb_d + 1.5 - 14, top_z]) cube([9, 14, jack_h]);
    color("seagreen") translate([bx(alarm_x[1]), 54.4 - 4.0, top_z]) cube([10, 7.6, 10]);
    color("silver") translate([bx(sw[0]) - 2.55, sw[1] - 2.55, top_z]) cube([5.1, 5.1, sw_top]);   // SW1 (no KiCad 10 model)
}

if (part == "base") base();
else if (part == "lid") translate([0, 0, lid_t]) rotate([180, 0, 0]) lid();   // printed upside down, top face on the bed
else if (part == "pipe") pipe();
// fit-check parts in their assembled positions (used by fit_check.py)
else if (part == "lid_fit") translate([0, 0, lid_z]) lid();
else if (part == "pipes_fit") for (l = leds) translate([bx(l[0]), l[1], lid_z - above + led_top + 0.5]) pipe();
else if (part == "blocks_fit") difference() {   // the DC jack and terminal bodies only (KiCad has no 3D models for them)
    pcb_dummy();
    translate([-50, -50, pcb_z - 1]) cube([200, 200, pcb_t + 1]);
}
else {
    color("lightgray", 0.9) base();
    pcb_dummy();
    color("whitesmoke", 0.85) translate([0, 0, lid_z + 20]) lid();
    for (l = leds) color("white") translate([bx(l[0]), l[1], lid_z + 20 - above + led_top + 0.5]) pipe();
}
