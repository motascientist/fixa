"""Draws the Fixa icon in VectorCraft and exports every icon file the app needs.

The icon is a fan of three cards with one size, one corner radius and one pivot, like cards held in a hand.
VectorCraft (the ArtCraft vector editor) rotates them, offsets the outline of each card in front and subtracts it
from the cards behind (Pathfinder > Minus Front), so the gap between cards is part of the shape, not a painted
stroke. Two colours: forest green ground, white cards, and the front card lit in bright green.
The source stays editable in design/icon.vectorcraft (each card is a named object: back, middle, front).

    python tools/icon.py        # needs VectorCraft's command line (vectorcraft-cli) on this machine
"""
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

VECTORCRAFT = r"C:\Program Files\VectorCraft\vectorcraft-cli.exe"
ROOT = Path(__file__).resolve().parent.parent
DESIGN, ICONS = ROOT / "design", ROOT / "icons"
ANDROID_RES = ROOT / "android" / "app" / "src" / "main" / "res"

FOREST, WHITE, GLOW = "#0B3D2C", "#FFFFFF", "#2BE38A"
W, H, R = 30, 42, 5.5                                  # one card size and one corner radius, in loose units
PIVOT = (54, 104)                                      # every card turns about this point
CARDS = [("back", 22, WHITE), ("middle", 9, WHITE), ("front", -5, GLOW)]  # degrees, counter-clockwise
GAP = 2.0                                              # gap between cards, before fitting
SAFE_R = 31.0    # adaptive icons are 108 units and launchers keep a circle of radius 33: stay inside it
OPTICAL_UP = 1.5  # the eye reads the geometric centre as low


def rotated_corners(angle):
    x0, y0 = 54 - W / 2, 74 - H
    a = math.radians(angle)
    pts = []
    for x, y in [(x0, y0), (x0 + W, y0), (x0, y0 + H), (x0 + W, y0 + H)]:
        dx, dy = x - PIVOT[0], y - PIVOT[1]
        pts.append((PIVOT[0] + dx * math.cos(a) + dy * math.sin(a), PIVOT[1] - dx * math.sin(a) + dy * math.cos(a)))
    return pts


# Fit the fan into the safe circle (a rounded corner reaches 0.414·R less far than a sharp one) and centre it.
pts = [p for _, angle, _ in CARDS for p in rotated_corners(angle)]
mx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
my = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
S = SAFE_R / (max(math.hypot(x - mx, y - my) for x, y in pts) - 0.414 * R)
fit = lambda x, y: (x * S + 54 - mx * S, y * S + 54 - OPTICAL_UP - my * S)
PIV = [round(v, 3) for v in fit(*PIVOT)]
X0, Y0 = fit(54 - W / 2, 74 - H)


def source_svg():
    cards = "".join(f'<rect id="{name}" x="{X0:.3f}" y="{Y0:.3f}" width="{W * S:.3f}" height="{H * S:.3f}" '
                    f'rx="{R * S:.3f}" fill="{fill}"/>' for name, _, fill in CARDS)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="108" height="108" viewBox="0 0 108 108">'
            f'<rect id="bg" width="108" height="108" fill="{FOREST}"/>{cards}</svg>')


def vectorcraft(*args):
    r = subprocess.run([VECTORCRAFT, *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(f"VectorCraft failed:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    return [json.loads(line) for line in r.stdout.splitlines() if line.startswith("{")]


def draw(tmp):
    src = tmp / "source.svg"
    src.write_text(source_svg(), encoding="utf-8")
    ids = {o["name"]: o["id"] for o in vectorcraft("run", "--in", src, "--cmd", "document.inspect",
                                                    "--params", '{"kind": "Path"}')[1]["result"]["nodes"]}
    gap = round(GAP * S, 3)
    offset = {"command": "object.path.offsetPath", "params": {"offset": gap, "joins": "round"}}
    select = lambda name: {"command": "select.set", "params": {"ids": [ids[name]]}}
    steps = [{"command": "object.rotate", "params": {"ids": [ids[n]], "angle": a, "origin": PIV}} for n, a, _ in CARDS]
    steps += [select("front"), offset,     # 3, 4: gap around the front card, cut from the middle one
              select("front"), offset,     # 5, 6: and again, cut from the back one
              select("middle"), offset,    # 7, 8: gap around the middle card, cut from the back one
              {"command": "object.pathfinder.minusFront", "params": {"ids": [ids["middle"], "$4.ids.0"]}},
              {"command": "object.pathfinder.minusFront", "params": {"ids": [ids["back"], "$8.ids.0", "$6.ids.0"]}},
              {"command": "document.export", "params": {"path": str(DESIGN / "icon.svg")}},
              {"command": "document.export", "params": {"path": str(DESIGN / "icon.vectorcraft")}},
              {"command": "select.set", "params": {"ids": ["$10.ids.0", "$9.ids.0", ids["front"]]}},
              {"command": "document.export", "params": {"path": str(DESIGN / "icon-foreground.svg"), "selectedOnly": True}}]
    (tmp / "steps.json").write_text(json.dumps(steps), encoding="utf-8")
    vectorcraft("run", "--in", src, "--commands", tmp / "steps.json")


def png(svg_path, px, tmp):
    """Renders a 108-unit SVG to a px-wide PNG with VectorCraft."""
    out = tmp / f"{Path(svg_path).stem}-{px}.png"
    vectorcraft("convert", svg_path, out, "--scale", px / 108)
    return Image.open(out).convert("RGBA").resize((px, px), Image.LANCZOS)


def launcher_view(img, px):
    """What a launcher shows of an adaptive icon: the central 72 of 108 units."""
    n = img.width
    return img.crop((n // 6, n // 6, n - n // 6, n - n // 6)).resize((px, px), Image.LANCZOS)


def body(svg_text):
    return re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", svg_text, flags=re.S).replace("<title>source.svg</title>", "")


DESIGN.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as t:
    tmp = Path(t)
    draw(tmp)
    full = png(DESIGN / "icon.svg", 1536, tmp)
    launcher_view(full, 512).save(ICONS / "icon-512.png")
    launcher_view(full, 192).save(ICONS / "icon-192.png")
    launcher_view(full, 180).convert("RGB").save(ICONS / "apple-touch-icon.png")
    full.resize((512, 512), Image.LANCZOS).save(ICONS / "maskable-512.png")  # whole canvas: the browser masks it

    # Android adaptive icon: the cards on a transparent layer (the ground is @color/icon_background), and a
    # white silhouette for Android 13 themed icons, which the system tints.
    fg = (DESIGN / "icon-foreground.svg").read_text(encoding="utf-8")
    png(DESIGN / "icon-foreground.svg", 432, tmp).save(ANDROID_RES / "mipmap-xxxhdpi" / "ic_launcher_fg.png")
    mono = tmp / "mono.svg"
    mono.write_text(re.sub(r'fill="#[0-9a-fA-F]{6}"', 'fill="#FFFFFF"', fg), encoding="utf-8")
    png(mono, 432, tmp).save(ANDROID_RES / "mipmap-xxxhdpi" / "ic_launcher_mono.png")

# The mark beside the app name: the launcher view as a rounded tile, as a small SVG.
(ICONS / "mark.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="18 18 72 72"><clipPath id="t"><rect x="18" y="18" width="72" '
    f'height="72" rx="16"/></clipPath><g clip-path="url(#t)">{body((DESIGN / "icon.svg").read_text(encoding="utf-8"))}'
    '</g></svg>\n', encoding="utf-8")
print("icons written: design/, icons/, android mipmap-xxxhdpi/")
