#!/usr/bin/env python3
"""Recolour Loconautics to the Steam 'n' Rails palette.

Reads the original Loconautics textures from ../research/loco (extracted
from loconautics-0.1.3BETA.jar, not committed) and writes recoloured copies
into the pack's assets/loconautics/textures/ tree.

Method: every pixel of every block texture is moved to the Steam 'n'
Rails Locometal colour of the SAME colour, keeping the pixel's own
lightness so shading, rivets and panel lines survive:

- Paint goes to the SnR paint colour (default red #913c43). The paint's
  lightness is shifted so its mean lands on the SnR colour's own mean
  lightness, keeping the family's own spread — so the result reads as
  the SnR colour, not just a tint of the original maroon.
- Every other colour snaps to the nearest SnR palette colour in its own
  hue family — blue to blue, green to green, yellow to yellow, and so on.
  A colour never crosses families: a green button stays green, an amber
  trim stays amber, never red or teal.

Usage: python3 scripts/recolour.py [--paint-colour blue]

The paint colour defaults to red (like-for-like). --paint-colour rebuilds
the pack with the painted parts in a different SnR colour instead — for
example blue, to match a train built from SnR blue parts.

Left alone on purpose: Cerisene (a fluid, not paint), the rat easter egg,
GUI art, particles and items (including the conductor's hat).
"""
import argparse
import colorsys
import os
import sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PACK_ROOT = os.path.dirname(HERE)
SRC_ROOT = os.path.join(PACK_ROOT, "..", "research", "loco",
                        "assets", "loconautics", "textures")
DEFAULT_DST_ROOT = os.path.join(PACK_ROOT, "assets", "loconautics",
                                "textures")

# Steam 'n' Rails Locometal base colours, sampled from
# railways palettes/<colour>/riveted.png (Steam 'n' Rails NeoForge
# 0.3.0-beta.2, Minecraft 1.21.1).
SNR_PALETTE = {
    "black": (0x2D, 0x2F, 0x36), "blue": (0x48, 0x66, 0x82),
    "brown": (0x5A, 0x45, 0x3B), "chartreuse": (0x79, 0xAB, 0x4C),
    "cyan": (0x26, 0x6B, 0x5B), "diorite": (0xB7, 0xB8, 0xBC),
    "dripstone": (0x91, 0x6F, 0x5C), "granite": (0x9C, 0x69, 0x52),
    "gray": (0x55, 0x55, 0x58), "green": (0x2D, 0x77, 0x3E),
    "light_blue": (0x5A, 0xA2, 0xB7), "light_gray": (0x91, 0x91, 0x93),
    "lime": (0x4A, 0x87, 0x35), "limestone": (0xC9, 0xC3, 0xB3),
    "magenta": (0xA6, 0x40, 0x75), "maroon": (0x73, 0x2A, 0x32),
    "netherite": (0x51, 0x48, 0x4C), "ochrum": (0xAB, 0x88, 0x54),
    "olive_green": (0x51, 0x74, 0x40), "orange": (0xC0, 0x64, 0x50),
    "pine_green": (0x11, 0x52, 0x33), "pink": (0xD4, 0x6A, 0x92),
    "purple": (0x6E, 0x47, 0x93), "red": (0x91, 0x3C, 0x43),
    "royal_blue": (0x37, 0x43, 0x6E), "scorchia": (0x2A, 0x31, 0x30),
    "sea_green": (0x33, 0x62, 0x66), "tuff": (0x72, 0x73, 0x68),
    "turquoise": (0x29, 0x83, 0x7F), "vermilion": (0xA7, 0x4F, 0x49),
    "white": (0xD6, 0xD7, 0xE0), "yellow": (0xD0, 0x9A, 0x53),
}
# (hue, saturation, lightness) for each palette colour, for snapping.
PALETTE_HSL = {}
for _name, (_r, _g, _b) in SNR_PALETTE.items():
    _h, _l, _s = colorsys.rgb_to_hls(_r / 255, _g / 255, _b / 255)
    PALETTE_HSL[_name] = (_h * 360, _s, _l)

# Greys in the SnR palette, for low-saturation pixels.
GREYS = ["black", "scorchia", "netherite", "gray", "tuff",
         "light_gray", "diorite", "limestone", "white"]

# The paint colour defaults to SnR red. Its hue and saturation are applied
# flat, and its lightness is shifted so the family's mean lightness lands
# on the target colour's mean lightness (measured from the SnR riveted
# texture), keeping the family's own spread.

# Block textures that are not paint: a fluid and an easter egg.
SKIP_PREFIXES = ("block/cerisene/", "block/important/")
# The boiler barrel atlas is REPLACED with SnR's real boiler textures by
# scripts/replace_boiler.py — never recoloured, or the replacement is lost.
SKIP_FILES = ("block/boiler/barrel/red/body_atlas.png",)


def is_red_paint(r, g, b):
    # The mod's maroon paint spans hue 330-358. Catch all of it (330+),
    # but not the amber/orange trim at hue 10-30, which belongs to the
    # orange family.
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return (h * 360 >= 330 or h * 360 <= 8) and s > 0.25 and v > 0.05


# Hue families: a pixel may only map to a SnR colour in its own family,
# so colours never cross — blue stays blue, green stays green.
# Each band is (low, high, [palette colours]); the red band wraps 360.
FAMILIES = [
    (330, 372, ["red", "maroon", "vermilion"]),
    (12, 45, ["orange", "yellow", "ochrum", "granite", "dripstone",
              "brown"]),
    (45, 70, ["yellow", "chartreuse", "lime"]),
    (70, 160, ["green", "lime", "olive_green", "pine_green",
               "chartreuse"]),
    (160, 200, ["turquoise", "sea_green", "cyan", "light_blue"]),
    (200, 250, ["blue", "royal_blue", "light_blue", "cyan"]),
    (250, 290, ["purple", "magenta"]),
    (290, 330, ["pink", "magenta", "maroon"]),
]


class Paint:
    """The SnR colour used for the mod's painted parts."""

    def __init__(self, name):
        if name not in SNR_PALETTE:
            raise SystemExit(f"unknown SnR colour: {name} "
                             f"(pick one of: {', '.join(SNR_PALETTE)})")
        self.name = name
        self.h, self.s, self.l = PALETTE_HSL[name]
        # Mean lightness of the paint family (pass 1) and of the target
        # SnR colour's riveted texture; the paint is shifted so the means
        # line up.
        self.fam_mean_l = None
        self.tgt_mean_l = target_mean_lightness(name)

    def recolour(self, r, g, b):
        _h, l, _s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        new_l = self.tgt_mean_l + (l - self.fam_mean_l)
        new_l = min(0.97, max(0.02, new_l))
        nr, ng, nb = colorsys.hls_to_rgb(self.h / 360, new_l, self.s)
        return (round(nr * 255), round(ng * 255), round(nb * 255))


def target_mean_lightness(name):
    """Mean lightness of the SnR colour's riveted texture."""
    path = os.path.join(PACK_ROOT, "..", "research", "snr",
                        "assets", "railways", "textures", "block",
                        "palettes", name, "riveted.png")
    im = Image.open(path).convert("RGBA")
    ls = [colorsys.rgb_to_hls(r / 255, g / 255, b / 255)[1]
          for r, g, b, a in im.getdata() if a > 10]
    return sum(ls) / max(len(ls), 1)


def nearest_palette(h, s, lightness):
    """Nearest SnR colour in the pixel's own hue family (greys by
    lightness). Returns (h, s)."""
    if s < 0.08:
        best, best_d = None, 1e9
        for name in GREYS:
            _h, _s, _l = PALETTE_HSL[name]
            d = abs(_l - lightness)
            if d < best_d:
                best, best_d = (_h, _s), d
        return best
    candidates = None
    for lo, hi, names in FAMILIES:
        if lo <= h < hi or (hi > 360 and h < hi - 360):
            candidates = names
            break
    if candidates is None:
        candidates = list(SNR_PALETTE)
    best, best_d = None, 1e9
    for name in candidates:
        ph, ps, _pl = PALETTE_HSL[name]
        dh = min(abs(ph - h), 360 - abs(ph - h))
        d = dh + 30 * abs(ps - s)
        if d < best_d:
            best, best_d = (ph, ps), d
    return best


def recolour_pixel(r, g, b, paint):
    if is_red_paint(r, g, b):
        return paint.recolour(r, g, b)
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    ph, ps = nearest_palette(h * 360, s, l)
    nr, ng, nb = colorsys.hls_to_rgb(ph / 360, l, ps)
    return (round(nr * 255), round(ng * 255), round(nb * 255))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paint-colour", default="red",
                        help="SnR colour for the painted parts")
    parser.add_argument("--out-dir", default=DEFAULT_DST_ROOT,
                        help="where to write the recoloured textures")
    args = parser.parse_args()
    paint = Paint(args.paint_colour)
    dst_root = args.out_dir
    sources = []
    for root, _dirs, files in os.walk(os.path.join(SRC_ROOT, "block")):
        for f in sorted(files):
            if not f.endswith(".png"):
                continue
            rel = os.path.relpath(os.path.join(root, f), SRC_ROOT)
            if rel.startswith(SKIP_PREFIXES) or rel in SKIP_FILES:
                continue
            sources.append(rel)
    # Pass 1: mean lightness of the paint family, for the mean-shift paint
    # mapping.
    total_l, count = 0.0, 0
    for rel in sources:
        im = Image.open(os.path.join(SRC_ROOT, rel)).convert("RGBA")
        for r, g, b, a in im.getdata():
            if a > 10 and is_red_paint(r, g, b):
                _h, l, _s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
                total_l += l
                count += 1
    paint.fam_mean_l = total_l / max(count, 1)
    print(f"paint: {paint.name} (family mean lightness "
          f"{paint.fam_mean_l:.3f} -> target {paint.tgt_mean_l:.3f})")
    for rel in sources:
        src = os.path.join(SRC_ROOT, rel)
        dst = os.path.join(dst_root, rel)
        im = Image.open(src).convert("RGBA")
        px = im.load()
        recoloured = 0
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a > 10:
                    nr, ng, nb = recolour_pixel(r, g, b, paint)
                    if (nr, ng, nb) != (r, g, b):
                        px[x, y] = (nr, ng, nb, a)
                        recoloured += 1
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        im.save(dst)
        print(f"{rel}: {recoloured} px recoloured")
    print(f"{len(sources)} textures written to {dst_root}")


if __name__ == "__main__":
    main()
