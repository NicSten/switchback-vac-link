"""Shaded PNG renders of STL parts, with no GPU, OpenGL or display needed.

Generalised from the Glint housing renderer. A small z-buffer rasterizer (numpy +
numba) with smooth normals, key and fill light and 3x supersampling.

    python tools/render_stl.py                 # uses cad/render.yaml if present
    python tools/render_stl.py --all           # one quick render of every STL in cad/out/

cad/render.yaml (example):

    views:
      - out: assets/housing_hero.png
        size: [1350, 900]
        elev: 14          # degrees above the horizon
        azim: 62          # degrees around +Z
        zoom: 0.95
        title: "Glint head and topside puck"
        subtitle: "Concept housings by Deft Works Designs"
        notes: ["Body 68 x 42 x 118 mm"]
        parts:
          - {stl: cad/out/head_body.stl, color: [0.13, 0.15, 0.18]}
          - {stl: cad/out/head_window.stl, color: [0.93, 0.50, 0.10]}
          - {stl: cad/out/puck_led.stl, color: [0.2, 1.0, 0.6], emissive: true, offset: [-140, -10, 0]}

Optional per part: spec (0..1, default 0.35), shininess (default 40).
"""
import argparse
from pathlib import Path

import numpy as np
import trimesh
import yaml
from numba import njit
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SS = 3  # supersampling factor
BG_TOP, BG_BOT = np.array([0.10, 0.12, 0.15]), np.array([0.035, 0.04, 0.05])
DEFAULT_COL = (0.55, 0.58, 0.62)


def load(stl, offset=(0, 0, 0)):
    m = trimesh.load(ROOT / stl, force="mesh")
    m.apply_translation(offset)
    return trimesh.graph.smooth_shade(m, angle=np.radians(35))


@njit(cache=True)
def raster(px, py, pz, nrm, faces, col, spec, shin, emis, light, fill, view, W, H, img, zbuf):
    for f in range(faces.shape[0]):
        a, b, c = faces[f, 0], faces[f, 1], faces[f, 2]
        x0, y0, x1, y1, x2, y2 = px[a], py[a], px[b], py[b], px[c], py[c]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-12:
            continue
        xmin = max(int(min(x0, x1, x2)), 0)
        xmax = min(int(max(x0, x1, x2)) + 1, W - 1)
        ymin = max(int(min(y0, y1, y2)), 0)
        ymax = min(int(max(y0, y1, y2)) + 1, H - 1)
        for yy in range(ymin, ymax + 1):
            for xx in range(xmin, xmax + 1):
                sx, sy = xx + 0.5, yy + 0.5
                w0 = ((x1 - sx) * (y2 - sy) - (x2 - sx) * (y1 - sy)) / area
                w1 = ((x2 - sx) * (y0 - sy) - (x0 - sx) * (y2 - sy)) / area
                w2 = 1.0 - w0 - w1
                if w0 < 0 or w1 < 0 or w2 < 0:
                    continue
                z = w0 * pz[a] + w1 * pz[b] + w2 * pz[c]
                if z >= zbuf[yy, xx]:
                    continue
                zbuf[yy, xx] = z
                if emis:
                    for k in range(3):
                        img[yy, xx, k] = col[k]
                    continue
                nx = w0 * nrm[a, 0] + w1 * nrm[b, 0] + w2 * nrm[c, 0]
                ny = w0 * nrm[a, 1] + w1 * nrm[b, 1] + w2 * nrm[c, 1]
                nz = w0 * nrm[a, 2] + w1 * nrm[b, 2] + w2 * nrm[c, 2]
                ln = (nx * nx + ny * ny + nz * nz) ** 0.5 + 1e-12
                nx, ny, nz = nx / ln, ny / ln, nz / ln
                if nx * view[0] + ny * view[1] + nz * view[2] < 0:   # back face: flip
                    nx, ny, nz = -nx, -ny, -nz
                dk = max(nx * light[0] + ny * light[1] + nz * light[2], 0.0)
                df = max(nx * fill[0] + ny * fill[1] + nz * fill[2], 0.0)
                hx, hy, hz = light[0] + view[0], light[1] + view[1], light[2] + view[2]
                hl = (hx * hx + hy * hy + hz * hz) ** 0.5
                sp = max((nx * hx + ny * hy + nz * hz) / hl, 0.0) ** shin
                rim = (1.0 - max(nx * view[0] + ny * view[1] + nz * view[2], 0.0)) ** 3
                for k in range(3):
                    v = col[k] * (0.22 + 0.85 * dk + 0.25 * df) + spec * sp + 0.18 * rim
                    img[yy, xx, k] = min(v, 1.0)



def render(parts, elev, azim, size, zoom=1.0):
    W, H = size[0] * SS, size[1] * SS
    e, a = np.radians(elev), np.radians(azim)
    view = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    up = np.array([0.0, 0.0, 1.0])
    right = np.cross(up, view)
    right /= np.linalg.norm(right)
    cam_up = np.cross(view, right)
    key = view + 0.9 * cam_up - 0.6 * right
    key /= np.linalg.norm(key)
    fill = view - 0.3 * cam_up + 0.9 * right
    fill /= np.linalg.norm(fill)

    allv = np.vstack([m.vertices for m, _ in parts])
    pr = allv @ np.stack([right, cam_up]).T
    mid = (pr.min(0) + pr.max(0)) / 2
    span = max(np.ptp(pr[:, 0]) / W, np.ptp(pr[:, 1]) / (H * 0.74))
    scale = zoom / (span * 1.08)
    cx, cy = W / 2, H * 0.55

    yy = np.linspace(0, 1, H)[:, None, None]
    img = np.ascontiguousarray((BG_TOP * (1 - yy) + BG_BOT * yy) * np.ones((1, W, 1)))
    zbuf = np.full((H, W), np.inf)
    for m, mat in parts:
        v = np.asarray(m.vertices)
        px = cx + (v @ right - mid[0]) * scale
        py = cy - (v @ cam_up - mid[1]) * scale
        pz = -(v @ view)
        col, spec, shin, emis = mat
        raster(px, py, pz, np.ascontiguousarray(m.vertex_normals),
               np.ascontiguousarray(m.faces.astype(np.int64)), np.array(col), spec, float(shin),
               emis, key, fill, view, W, H, img, zbuf)
    im = Image.fromarray((np.clip(img, 0, 1) ** (1 / 1.1) * 255).astype(np.uint8))
    return im.resize(size, Image.LANCZOS)


def font(sz, bold=False):
    f = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for d in ("/usr/share/fonts/truetype/dejavu/", ""):
        try:
            return ImageFont.truetype(d + f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def caption(im, title, sub, notes=()):
    d = ImageDraw.Draw(im)
    d.text((28, 22), title, fill=(255, 255, 255), font=font(26, True))
    d.text((28, 58), sub, fill=(154, 164, 178), font=font(14))
    y = im.height - 26 - 20 * len(notes)
    for n in notes:
        d.text((28, y), n, fill=(154, 164, 178), font=font(13))
        y += 20
    return im


def part_list(view):
    parts = []
    for p in view["parts"]:
        m = load(p["stl"], p.get("offset", (0, 0, 0)))
        mat = (tuple(p.get("color", DEFAULT_COL)), float(p.get("spec", 0.35)),
               float(p.get("shininess", 40)), bool(p.get("emissive", False)))
        parts.append((m, mat))
    return parts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="cad/render.yaml")
    ap.add_argument("--all", action="store_true", help="render every STL in cad/out/ together")
    args = ap.parse_args()
    cfg_path = ROOT / args.config
    if args.all or not cfg_path.exists():
        stls = sorted((ROOT / "cad" / "out").glob("*.stl"))
        if not stls:
            raise SystemExit("no STL files in cad/out/ yet")
        views = [{"out": "assets/render_all.png", "size": [1200, 900], "elev": 20, "azim": 55,
                  "title": "All parts", "subtitle": "Quick render of cad/out/*.stl",
                  "parts": [{"stl": str(s.relative_to(ROOT))} for s in stls]}]
    else:
        views = yaml.safe_load(open(cfg_path, encoding="utf-8"))["views"]
    for v in views:
        im = render(part_list(v), v.get("elev", 15), v.get("azim", 55), tuple(v.get("size", (900, 900))),
                    v.get("zoom", 1.0))
        caption(im, v.get("title", ""), v.get("subtitle", ""), tuple(v.get("notes", ())))
        out = ROOT / v["out"]
        out.parent.mkdir(parents=True, exist_ok=True)
        im.save(out)
        print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
