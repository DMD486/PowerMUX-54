"""Shaded renders of the PowerMUX 54 case with the board inside, drawn in software (numpy z-buffer, no OpenGL needed).

OpenSCAD's PNG export needs an OpenGL framebuffer, which this machine's shells don't have, and render_views.py (from
the 5C case) draws faces without depth sorting, so far walls can show through near ones. This rasterizes every triangle
into a depth buffer with perspective, two lights and outlines, so hidden surfaces stay hidden.

Run fit_check.py first: it writes the assembled lid, light pipes and part blocks to fit/.
Usage: python render_case.py   (writes case_render.png and lid_render.png)
"""
import os

import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PCB_W, PCB_Z, PCB_T = 72.0, 6.0, 1.6
SS = 2   # supersampling


def load(path, color, shift=(0, 0, 0)):
    m = trimesh.load(path, force="mesh")
    m.apply_translation(shift)
    return m, np.array(color, float) / 255


def board(shift=(0, 0, 0)):
    """The KiCad board model in case coordinates (as fit_check.py places it), split into board and parts colours."""
    m = trimesh.load(os.path.join(HERE, "board", "powermux54_board.stl"), force="mesh")
    t = trimesh.transformations.rotation_matrix(np.pi, [0, 0, 1])
    t[:3, 3] = [PCB_W, 0.0, PCB_Z]
    m.apply_transform(t)
    m.apply_translation(shift)
    zc = m.triangles_center[:, 2] - shift[2]
    top = PCB_Z + PCB_T
    on_board = (zc <= top + 0.02) & (zc >= PCB_Z - 0.02)
    parts = m.submesh([np.where(~on_board)[0]], append=True)
    pcb = m.submesh([np.where(on_board)[0]], append=True)
    return [(pcb, np.array([28, 110, 62]) / 255), (parts, np.array([55, 58, 64]) / 255)]


def look_at(eye, target, up=(0, 0, 1)):
    f = np.array(target, float) - eye
    f /= np.linalg.norm(f)
    r = np.cross(f, up); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return r, u, f


def render(scene, eye, target, size=(1400, 1000), fov=24.0, lights=((0.4, -0.6, 0.9), (-0.7, 0.4, 0.5))):
    W, H = size[0] * SS, size[1] * SS
    eye = np.array(eye, float)
    r, u, f = look_at(eye, target)
    fpx = (H / 2) / np.tan(np.radians(fov) / 2)
    depth = np.full((H, W), np.inf)
    img = np.ones((H, W, 3))
    nbuf = np.zeros((H, W, 3))
    L = [np.array(l, float) / np.linalg.norm(l) for l in lights]
    for mesh, color in scene:
        tri = mesh.triangles - eye                               # (n, 3, 3)
        cam = np.stack([tri @ r, tri @ u, tri @ f], axis=-1)     # camera coords: x right, y up, z forward
        if (cam[..., 2] <= 1).any():
            continue
        px = W / 2 + fpx * cam[..., 0] / cam[..., 2]
        py = H / 2 - fpx * cam[..., 1] / cam[..., 2]
        z = cam[..., 2]
        n = mesh.face_normals
        k = 0.30 + 0.55 * np.clip(n @ L[0], 0, 1) + 0.25 * np.clip(n @ L[1], 0, 1)
        shade = np.clip(color[None, :] * k[:, None], 0, 1)
        x0 = np.clip(np.floor(px.min(1)), 0, W - 1).astype(int); x1 = np.clip(np.ceil(px.max(1)), 0, W - 1).astype(int)
        y0 = np.clip(np.floor(py.min(1)), 0, H - 1).astype(int); y1 = np.clip(np.ceil(py.max(1)), 0, H - 1).astype(int)
        for i in np.where((x1 >= x0) & (y1 >= y0))[0]:
            ax, bx_, cx = px[i]; ay, by, cy = py[i]
            den = (by - cy) * (ax - cx) + (cx - bx_) * (ay - cy)
            if abs(den) < 1e-9:
                continue
            xs = np.arange(x0[i], x1[i] + 1) + 0.5
            ys = np.arange(y0[i], y1[i] + 1) + 0.5
            X, Y = np.meshgrid(xs, ys)
            w0 = ((by - cy) * (X - cx) + (cx - bx_) * (Y - cy)) / den
            w1 = ((cy - ay) * (X - cx) + (ax - cx) * (Y - cy)) / den
            w2 = 1 - w0 - w1
            inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not inside.any():
                continue
            zz = 1.0 / (w0 / z[i, 0] + w1 / z[i, 1] + w2 / z[i, 2])   # perspective-correct depth
            sl = (slice(y0[i], y1[i] + 1), slice(x0[i], x1[i] + 1))
            closer = inside & (zz < depth[sl])
            if closer.any():
                depth[sl][closer] = zz[closer]
                img[sl][closer] = shade[i]
                nbuf[sl][closer] = n[i]
    # outlines: depth jumps and creases
    hit = np.isfinite(depth)
    d = np.where(hit, depth, depth[hit].max() * 1.5 if hit.any() else 1)
    edge = np.zeros_like(hit)
    for ax_ in (0, 1):
        dd = np.abs(np.diff(d, axis=ax_)) / d.take(range(d.shape[ax_] - 1), axis=ax_)
        nn = 1 - np.sum(nbuf.take(range(nbuf.shape[ax_] - 1), axis=ax_) * np.diff(nbuf, axis=ax_) + nbuf.take(range(nbuf.shape[ax_] - 1), axis=ax_) ** 2, axis=-1)
        e = (dd > 0.02) | (nn > 0.25)
        if ax_ == 0:
            edge[:-1] |= e
        else:
            edge[:, :-1] |= e
    edge &= hit                                              # no outlines in empty background
    img[edge] *= 0.45
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    return im.resize(size, Image.LANCZOS)


def panel(images, titles, cols, out, heading):
    w, h = images[0].size
    rows = (len(images) + cols - 1) // cols
    sheet = Image.new("RGB", (w * cols, (h + 40) * rows + 60), "white")
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arialbd.ttf", 30); small = ImageFont.truetype("arial.ttf", 24)
    except OSError:
        font = small = ImageFont.load_default()
    dr.text((20, 14), heading, fill=(15, 23, 42), font=font)
    for i, (im, t) in enumerate(zip(images, titles)):
        x, y = (i % cols) * w, (i // cols) * (h + 40) + 60
        sheet.paste(im, (x, y + 40))
        dr.text((x + 20, y + 6), t, fill=(51, 65, 85), font=small)
    sheet.save(out)
    print("wrote", out)


def main():
    fit = os.path.join(HERE, "fit")
    case_c, lid_c, pipe_c, blk_c = (150, 158, 170), (190, 196, 206), (245, 240, 205), (45, 48, 54)
    base = load(os.path.join(HERE, "stl", "powermux54_base.stl"), case_c)
    lid = lambda dz=0: load(os.path.join(fit, "lid_fit.stl"), lid_c, (0, 0, dz))
    pipes = lambda dz=0: load(os.path.join(fit, "pipes_fit.stl"), pipe_c, (0, 0, dz))
    blocks = load(os.path.join(fit, "blocks_fit.stl"), blk_c)
    inside = [base, blocks] + board()
    c = (37.0, 29.25, 12)                                   # centre of the case
    front, rear = (37 - 70, 29.25 + 150, 95), (37 + 70, 29.25 - 150, 95)   # the case's front is +y
    views = [
        (inside + [lid(), pipes()], front, "Closed, from the front: OUT (pigtail), OUT (J5), ALARM"),
        (inside + [lid(), pipes()], rear, "Closed, from the rear: IN B, IN A"),
        (inside + [lid(32), pipes(32)], (37 - 85, 29.25 + 185, 140), "Lid lifted: keys over the jack slots"),
        (inside, (37, 29.25 + 60, 175), "Base with the board, from above (front at the bottom)"),
    ]
    targets = [c, c, (37, 29.25, 26), (37, 29.25, 6)]
    imgs = [render(s, e, t) for (s, e, _), t in zip(views, targets)]
    panel(imgs, [v[2] for v in views], 2, os.path.join(HERE, "case_render.png"),
          "PowerMUX 54 case (rev F board): base, board, lid and light pipes")
    # lid on its own, from above, standing at the front, then underside
    lid_top = render([lid()], (37, 29.25 + 55, 190), (37, 29.25, 21), size=(1400, 1100), fov=26)
    lid_under = render([lid()], (37 - 60, 29.25 + 120, -90), (37, 29.25, 18), size=(1400, 1100), fov=28,
                       lights=((0.3, -0.4, -0.9), (-0.6, 0.5, -0.4)))
    panel([lid_top, lid_under], ["Lid from above, standing at the front", "Lid underside: pillars, keys, lip, TEST guide"],
          2, os.path.join(HERE, "lid_render.png"), "PowerMUX 54 case lid")


if __name__ == "__main__":
    main()
