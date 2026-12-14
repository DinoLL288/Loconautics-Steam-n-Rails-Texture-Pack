#!/usr/bin/env python3
"""Recolour Loconautics to the Steam 'n' Rails palette.

Reads the original Loconautics textures from ../research/loco (extracted
from loconautics-0.1.3BETA.jar, not committed) and writes recoloured copies
into the pack's assets/loconautics/textures/ tree.

Method: every pixel of every block texture is moved to the nearest
Steam 'n' Rails Locometal colour (sampled below from railways
palettes/<colour>/riveted.png), keeping the pixel's own lightness so
shading, rivets and panel lines survive:

- Red-painted parts go to SnR red (#913c43) — the mod's signature paint.
- Every other colour snaps to the nearest SnR palette colour by hue (or by
  lightness, for greys), keeping the pixel's lightness.

Left alone on purpose: Cerisene (a fluid, not paint), the rat easter egg,
GUI art, particles and items (including the conductor's hat).
"""
import colorsys
import os
import sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PACK_ROOT = os.path.dirname(HERE)
SRC_ROOT = os.path.join(PACK_ROOT, "..", "research", "loco",
                        "assets", "loconautics", "textures")
DST_ROOT = os.path.join(PACK_ROOT, "assets", "loconautics", "textures")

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

# Steam 'n' Rails red, for the mod's painted parts.
SNR_RED = SNR_PALETTE["red"]
SNR_RED_H = PALETTE_HSL["red"][0]

SAT_SCALE = 0.85   # keep it a rich red, close to SnR red's saturation
VAL_SCALE = 1.35   # lift the dark maroon into SnR red's brightness range

# Block textures that are not paint: a fluid and an easter egg.
SKIP_PREFIXES = ("block/cerisene/", "block/important/")


def is_red_paint(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return (h * 360 >= 330 or h * 360 <= 15) and s > 0.25 and v > 0.05


def recolour_red(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    nr, ng, nb = colorsys.hsv_to_rgb(SNR_RED_H / 360,
                                     min(1.0, s * SAT_SCALE),
                                     min(1.0, v * VAL_SCALE))
    return (round(nr * 255), round(ng * 255), round(nb * 255))


def nearest_palette(h, s, lightness):
    """Nearest SnR colour by hue (greys by lightness). Returns (h, s)."""
    if s < 0.08:
        best, best_d = None, 1e9
        for name in GREYS:
            _h, _s, _l = PALETTE_HSL[name]
            d = abs(_l - lightness)
            if d < best_d:
                best, best_d = (_h, _s), d
        return best
    best, best_d = None, 1e9
    for name, (ph, ps, _pl) in PALETTE_HSL.items():
        dh = min(abs(ph - h), 360 - abs(ph - h))
        d = dh + 120 * abs(ps - s)
        if d < best_d:
            best, best_d = (ph, ps), d
    return best


def recolour_pixel(r, g, b):
    if is_red_paint(r, g, b):
        return recolour_red(r, g, b)
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    ph, ps = nearest_palette(h * 360, s, l)
    nr, ng, nb = colorsys.hls_to_rgb(ph / 360, l, ps)
    return (round(nr * 255), round(ng * 255), round(nb * 255))


def main():
    sources = []
    for root, _dirs, files in os.walk(os.path.join(SRC_ROOT, "block")):
        for f in sorted(files):
            if not f.endswith(".png"):
                continue
            rel = os.path.relpath(os.path.join(root, f), SRC_ROOT)
            if rel.startswith(SKIP_PREFIXES):
                continue
            sources.append(rel)
    for rel in sources:
        src = os.path.join(SRC_ROOT, rel)
        dst = os.path.join(DST_ROOT, rel)
        im = Image.open(src).convert("RGBA")
        px = im.load()
        recoloured = 0
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a > 10:
                    nr, ng, nb = recolour_pixel(r, g, b)
                    if (nr, ng, nb) != (r, g, b):
                        px[x, y] = (nr, ng, nb, a)
                        recoloured += 1
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        im.save(dst)
        print(f"{rel}: {recoloured} px recoloured")
    print(f"{len(sources)} textures written to {DST_ROOT}")


if __name__ == "__main__":
    main()
