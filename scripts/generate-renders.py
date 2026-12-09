"""Orthographic, depth-buffered views and a dimension sheet from exported triangles."""

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont

from cad.geometry import ROOT, envelopes, iso_parts, mesh_at, values

BACKGROUND = "#eef1f3"
COLORS = {
    "front": "#303c46",
    "cover": "#414d58",
    "tray": "#507987",
    "retainer": "#bb763d",
    "glass": "#dfdfd1",
    "pcb": "#287060",
    "battery": "#b3a17d",
    "usb_metal": "#a9b5b9",
    "sensor": "#e6af55",
    "jst": "#ead6aa",
    "ribbon": "#db9354",
    "antenna": "#966cc6",
}


def font(size):
    return ImageFont.truetype("DejaVuSans.ttf", size)


def view(items, eye, up=(0, 1, 0), size=(1060, 750), region=None):
    eye = np.array(eye, dtype=float)
    eye /= np.linalg.norm(eye)
    horizontal = np.cross(eye, up)
    horizontal /= np.linalg.norm(horizontal)
    vertical = np.cross(horizontal, eye)
    basis = np.array([horizontal, -vertical, eye]).T
    width, height = size
    canv = np.empty((height, width, 3), dtype=np.uint8)
    canv[...] = ImageColor.getrgb(BACKGROUND)
    depth = np.full((height, width), -np.inf)
    projected = [(name, mesh, mesh.vertices @ basis) for name, mesh in items]
    data = np.vstack([v for _, _, v in projected])
    low, high = data.min(axis=0), data.max(axis=0)
    center = (low + high)[:2] / 2
    scale = 0.83 * min(width / (high[0] - low[0]), height / (high[1] - low[1]))
    if region:
        center = (np.array(region[0]) @ basis)[:2]
        scale = min(width, height) / region[1]
    light = np.array([-0.42, 0.58, 0.7])
    light /= np.linalg.norm(light)
    world_light = light @ basis.T
    for name, mesh, points in projected:
        points[:, :2] = (points[:, :2] - center) * scale + [width / 2, height / 2]
        shade = 0.60 + 0.40 * np.clip(mesh.face_normals @ world_light, 0, 1)
        rgb = shade[:, None] * ImageColor.getrgb(COLORS[name])
        for (a, b, c), color in zip(points[mesh.faces], rgb, strict=True):
            left, right = b - a, c - a
            det = left[0] * right[1] - left[1] * right[0]
            if abs(det) < 1e-10:
                continue
            x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)[:2]).astype(int)
            x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)[:2]).astype(int) + 1
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, width), min(y1, height)
            if x1 <= x0 or y1 <= y0:
                continue
            y, x = np.ogrid[y0:y1, x0:x1]
            u = ((x + 0.5 - a[0]) * right[1] - (y + 0.5 - a[1]) * right[0]) / det
            v = ((y + 0.5 - a[1]) * left[0] - (x + 0.5 - a[0]) * left[1]) / det
            d = a[2] + u * left[2] + v * right[2]
            window = depth[y0:y1, x0:x1]
            selection = (u >= -1e-8) & (v >= -1e-8) & (u + v <= 1 + 1e-8) & (d > window)
            window[selection] = d[selection]
            canv[y0:y1, x0:x1][selection] = color
    return Image.fromarray(canv), scale


def labelled(image, heading, note):
    w, h = image.size
    page = Image.new("RGB", (w, h + 105), BACKGROUND)
    page.paste(image, (0, 60))
    draw = ImageDraw.Draw(page)
    draw.text((34, 20), heading, font=font(27), fill="#10232f")
    draw.text((34, h + 71), note, font=font(16), fill="#354a55")
    return page


def line_dimension(draw, start, end, label):
    color = "#084960"
    draw.line([start, end], fill=color, width=2)
    a, b = np.array(start), np.array(end)
    tangent = (b - a) / np.linalg.norm(b - a)
    normal = np.array([-tangent[1], tangent[0]])
    for q, sign in ((a, 1), (b, -1)):
        tri = (q, q + sign * tangent * 8 + normal * 4, q + sign * tangent * 8 - normal * 4)
        draw.polygon([tuple(t) for t in tri], fill=color)
    mid = (a + b) / 2 + normal * 13
    draw.text(
        tuple(mid),
        label,
        font=font(16),
        anchor="mm",
        fill=color,
        stroke_width=2,
        stroke_fill=BACKGROUND,
    )


def drawings(items, dest):
    p = values()
    front, scale = view(items, [0, 0, -1], size=(570, 500))
    side, ss = view(items, [1, 0, 0], size=(335, 500))
    page = Image.new("RGB", (1000, 700), BACKGROUND)
    page.paste(front, (45, 92))
    page.paste(side, (650, 92))
    draw = ImageDraw.Draw(page)
    draw.text((36, 22), "ESPink-4.2 enclosure · dimensional views", font=font(32), fill="#10232f")
    draw.text(
        (36, 64),
        "Millimeters · orthographic views from the printable mesh",
        font=font(18),
        fill="#354a55",
    )
    cx, cy = 330, 342
    hw, hh = [scale * v / 2 for v in p["outside"]]
    depth = p["depth_front"] + p["cover_thickness"]
    line_dimension(draw, (cx - hw, cy - hh - 16), (cx + hw, cy - hh - 16), f"{p['outside'][0]:.1f}")
    line_dimension(draw, (cx + hw + 25, cy - hh), (cx + hw + 25, cy + hh), f"{p['outside'][1]:.1f}")
    x0 = 650 + 335 / 2
    line_dimension(
        draw,
        (x0 - depth * ss / 2, cy + hh + 16),
        (x0 + depth * ss / 2, cy + hh + 16),
        f"{depth:.1f}",
    )
    draw.text(
        (65, 600),
        f"Aperture at face {p['aperture_face'][0]:.2f} × {p['aperture_face'][1]:.2f} mm",
        font=font(18),
        fill="#10232f",
    )
    draw.text(
        (65, 632),
        f"Battery pocket {p['cell_pocket'][1]} × {p['cell_pocket'][0]} × {p['cell_pocket'][2]} mm",
        font=font(18),
        fill="#10232f",
    )
    page.save(dest / "mechanical-drawing.png")


def main():
    directory = ROOT / "renders"
    directory.mkdir(exist_ok=True)
    items = iso_parts()
    refs = envelopes()
    screen = [("glass", refs["glass"])]
    shell = items + screen
    empty_back = [p for p in items if p[0] != "cover"]
    drawings(items, directory)
    views = {
        "front": (shell, [0, 0, -1], (0, 1, 0), None, "Original aperture datums retained"),
        "rear": (items, [0, 0, 1], (0, 1, 0), None, "Four rear M2.5 fasteners"),
        "left": (items, [-1, 0, 0], (0, 1, 0), None, "Recessed button and slide-switch access"),
        "right": (items, [1, 0, 0], (0, 1, 0), None, "Right-side SHT40 ventilation"),
        "top": (items, [0, 1, 0], (0, 0, 1), None, "Seam between the front and removable cover"),
        "bottom": (items, [0, -1, 0], (0, 0, 1), None, "USB-C, reset and lower SHT40 vents"),
        "isometric": (
            shell,
            [0.8, -0.6, -1.2],
            (0, 1, 0),
            None,
            "Landscape bezel with no front fasteners",
        ),
        "exploded-assembly": (
            [item for item in iso_parts(38, True) if item[0] != "antenna"],
            [0.85, -0.65, 0.8],
            (0, 1, 0),
            None,
            "Exploded along the assembly axis · hardware shown as envelopes",
        ),
        "battery-compartment": (
            empty_back + [(k, refs[k]) for k in ("glass", "pcb", "battery")],
            [0.45, -0.75, 1.3],
            (0, 1, 0),
            None,
            "Battery envelope, separator, finger relief and lead exit",
        ),
        "usb-c-opening": (
            items,
            [0.12, -1, 0.22],
            (0, 0, 1),
            ((-23, -52, 8), 36),
            "Recessed cable corridor with self-supporting roof",
        ),
        "sensor-ventilation": (
            items,
            [0.65, -1, 0.32],
            (0, 0, 1),
            ((43, -48, 8), 47),
            "Four lower vents and three right-side vents",
        ),
        "component-placement": (
            [("front", mesh_at("front"))]
            + [
                (k, refs[k])
                for k in ("glass", "pcb", "sensor", "jst", "usb_metal", "ribbon", "antenna")
            ],
            [0.17, -0.21, 1],
            (0, 1, 0),
            None,
            "Simplified hardware envelopes · violet marks the estimated antenna zone",
        ),
        "desktop-stand": (
            [("front", mesh_at("stand"))],
            [0.7, -0.8, 1.2],
            (0, 1, 0),
            None,
            "Optional desktop accessory and open-ended slot",
        ),
    }
    for name, (things, eye, up, region, note) in views.items():
        frame, _ = view(things, eye, up, region=region)
        labelled(frame, name.replace("-", " ").title(), note).save(directory / f"{name}.png")
    print(f"Generated {len(views) + 1} CAD-derived PNGs")


if __name__ == "__main__":
    main()
