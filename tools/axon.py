"""Axonometric line drawing of a block structure, as an SVG (used for the hero and figures).

Blocks are axis-aligned boxes in build-frame mm: (x0, x1, y0, y1, z0, z1, kind).
Painter's algorithm on whole boxes is enough here: they never interpenetrate.
"""
import math
import sys

THIN = {"top": "#B7865F", "left": "#8A5B3B", "right": "#6F4A31"}
THICK = {"top": "#9A9EA5", "left": "#6E727A", "right": "#585C63"}
EDGE = "#1B1D21"

# camera direction (unit vector from the scene towards the camera): front (-y), right (+x), above
AZ, EL = math.radians(-58), math.radians(30)
C = (math.cos(EL) * math.cos(AZ), math.cos(EL) * math.sin(AZ), math.sin(EL))
R = (-math.sin(AZ), math.cos(AZ), 0.0)                       # screen right
U = (C[1] * R[2] - C[2] * R[1], C[2] * R[0] - C[0] * R[2], C[0] * R[1] - C[1] * R[0])  # screen up = C x R


def proj(x, y, z, s):
    p = (x, y, z)
    dot = lambda a: sum(i * j for i, j in zip(p, a))
    return dot(R) * s, -dot(U) * s, dot(C)


def box_faces(b, s, ox, oy):
    x0, x1, y0, y1, z0, z1, kind = b
    pal = THIN if kind == "thin" else THICK
    P = lambda x, y, z: (lambda p: (p[0] + ox, p[1] + oy))(proj(x, y, z, s))
    top = [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)]
    # visible side faces for this view: -y (front) and +x (right)
    front = [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)]
    right = [P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)]
    return [(front, pal["left"]), (right, pal["right"]), (top, pal["top"])]


def depth(b):
    x0, x1, y0, y1, z0, z1, _ = b
    # farther from the camera first; the corner nearest the camera decides between neighbours
    return proj(x1, y0, z1, 1)[2]


def svg(blocks, s=3.2, pad=40, grid=True, dim=True):
    pts = []
    for b in blocks:
        for x in b[0:2]:
            for y in b[2:4]:
                for z in b[4:6]:
                    pts.append(proj(x, y, z, s))
    # include the plate in the extent
    plate = (-90, 90, -45, 45)
    for x in plate[0:2]:
        for y in plate[2:4]:
            pts.append(proj(x, y, 0, s))
    minx = min(p[0] for p in pts); maxx = max(p[0] for p in pts)
    miny = min(p[1] for p in pts); maxy = max(p[1] for p in pts)
    ox, oy = -minx + pad, -miny + pad
    W, H = maxx - minx + 2 * pad + (60 if dim else 0), maxy - miny + 2 * pad
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" role="img">']
    P = lambda x, y, z: "%.1f,%.1f" % tuple(c + o for c, o in zip(proj(x, y, z, s)[:2], (ox, oy)))
    if grid:
        out.append('<g stroke="#C9D1DA" stroke-width="0.8">')
        for x in range(plate[0], plate[1] + 1, 10):
            out.append(f'<line x1="{P(x, plate[2], 0).split(",")[0]}" y1="{P(x, plate[2], 0).split(",")[1]}" '
                       f'x2="{P(x, plate[3], 0).split(",")[0]}" y2="{P(x, plate[3], 0).split(",")[1]}"/>')
        for y in range(plate[2], plate[3] + 1, 10):
            out.append(f'<line x1="{P(plate[0], y, 0).split(",")[0]}" y1="{P(plate[0], y, 0).split(",")[1]}" '
                       f'x2="{P(plate[1], y, 0).split(",")[0]}" y2="{P(plate[1], y, 0).split(",")[1]}"/>')
        out.append('</g>')
    if dim:
        hi = max(blocks, key=lambda b: b[5])
        xr = max(b[1] for b in blocks); yf = min(b[2] for b in blocks)
        a = [float(v) for v in P(xr, yf, 0).split(",")]
        c = [float(v) for v in P(hi[1], hi[2], hi[5]).split(",")]
        right = max(float(P(b[1], y, z).split(",")[0]) for b in blocks for y in b[2:4] for z in b[4:6])
        x = right + 26
        out.append(f'<g stroke="{EDGE}" stroke-width="0.9" fill="none">'
                   f'<line x1="{a[0]+5:.1f}" y1="{a[1]:.1f}" x2="{x+6:.1f}" y2="{a[1]:.1f}"/>'
                   f'<line x1="{c[0]+5:.1f}" y1="{c[1]:.1f}" x2="{x+6:.1f}" y2="{c[1]:.1f}"/>'
                   f'<line x1="{x:.1f}" y1="{a[1]:.1f}" x2="{x:.1f}" y2="{c[1]:.1f}"/>'
                   f'<path d="M{x-3:.1f},{a[1]-7:.1f} L{x:.1f},{a[1]:.1f} L{x+3:.1f},{a[1]-7:.1f}"/>'
                   f'<path d="M{x-3:.1f},{c[1]+7:.1f} L{x:.1f},{c[1]:.1f} L{x+3:.1f},{c[1]+7:.1f}"/></g>')
        out.append(f'<text x="{x+9:.1f}" y="{(a[1]+c[1])/2+5:.1f}" font-family="Schibsted Grotesk, sans-serif" '
                   f'font-size="15" fill="{EDGE}">{hi[5]:.0f} mm</text>')
    for b in sorted(blocks, key=lambda b: (b[4], depth(b))):
        for face, col in box_faces(b, s, ox, oy):
            d = " ".join("%.1f,%.1f" % p for p in face)
            out.append(f'<polygon points="{d}" fill="{col}" stroke="{EDGE}" stroke-width="1.1" stroke-linejoin="round"/>')
    out.append("</svg>")
    return "\n".join(out)


def capped_bridge():
    b = []
    for x in (-40, 0, 40):                       # thick posts, upright, 20 (x) x 25 (y) x 50 (z)
        b.append((x - 10, x + 10, -12.5, 12.5, 0, 50, "thick"))
    for x in (-25, 25):                          # thin lintels, flat, 50 x 25 x 10
        b.append((x - 25, x + 25, -12.5, 12.5, 50, 60, "thin"))
    b.append((-12.5, 12.5, -25, 25, 60, 70, "thin"))   # thin cap across both lintels
    return b


if __name__ == "__main__":
    sys.stdout.write(svg(capped_bridge()))
