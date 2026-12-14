#!/usr/bin/env python3
"""Recolour Loconautics' red-painted parts to Steam 'n' Rails red Locometal.

Reads the original Loconautics textures from ../research/loco (extracted
from loconautics-0.1.3BETA.jar) and writes recoloured copies into the pack's
assets/loconautics/textures/ tree, keeping every other pixel untouched.

Method: pixels in the red-painted family (hue ~330-15 deg, saturated) are
moved to Steam 'n' Rails red (#913c43, sampled from
railways palettes/red/riveted.png): hue set to 355 deg, saturation scaled
toward SnR red's, value scaled so the family's average brightness matches
SnR red's. Shading, rivets and panel lines keep their relative brightness,
so the parts still read as the same blocks, just painted SnR red.

Only painted locomotive parts are touched. Cerisene (a fluid), GUI art,
items and the conductor's hat are left alone on purpose.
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

# Steam 'n' Rails red, sampled from railways palettes/red/riveted.png
SNR_RED = (0x91, 0x3C, 0x43)
SNR_H, SNR_S, SNR_V = colorsys.rgb_to_hsv(*(c / 255 for c in SNR_RED))
SNR_H *= 360

# Red-painted parts of the mod (relative to assets/loconautics/textures/).
# Cerisene, GUI, items and the conductor hat are deliberately excluded.
RECOLOUR = [
    "block/analogcontroller/red/body.png",
    "block/analogcontroller/red/particle.png",
    "block/ball/side_red.png",
    "block/ball/top_bottom.png",
    "block/boiler/barrel/red/body_atlas.png",
    "block/brakes/off.png",
    "block/brakes/on.png",
    "block/buffer/red/buffer.png",
    "block/combustion/red/engine.png",
    "block/controls/big_body_atlas.png",
    "block/controls/big_button_atlas.png",
    "block/controls/body_atlas.png",
    "block/controls/button_atlas.png",
    "block/controls/gauge_atlas.png",
    "block/controls/lever_atlas.png",
    "block/controls/panel_reciever.png",
    "block/controls/panel_reciever_powered.png",
    "block/controls/slim_body_atlas.png",
    "block/controls/switch_atlas.png",
    "block/controls/valve_atlas.png",
    "block/dashboard/red.png",
]

SAT_SCALE = 0.85   # keep it a rich red, close to SnR red's saturation
VAL_SCALE = 1.35   # lift the dark maroon into SnR red's brightness range


def is_red_paint(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return (h * 360 >= 330 or h * 360 <= 15) and s > 0.25 and v > 0.05


def recolour_pixel(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    nr, ng, nb = colorsys.hsv_to_rgb(SNR_H / 360,
                                     min(1.0, s * SAT_SCALE),
                                     min(1.0, v * VAL_SCALE))
    return (round(nr * 255), round(ng * 255), round(nb * 255))


def main():
    changed = 0
    for rel in RECOLOUR:
        src = os.path.join(SRC_ROOT, rel)
        dst = os.path.join(DST_ROOT, rel)
        if not os.path.exists(src):
            print(f"missing source, skipped: {rel}", file=sys.stderr)
            continue
        im = Image.open(src).convert("RGBA")
        px = im.load()
        recoloured = 0
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a > 10 and is_red_paint(r, g, b):
                    nr, ng, nb = recolour_pixel(r, g, b)
                    px[x, y] = (nr, ng, nb, a)
                    recoloured += 1
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        im.save(dst)
        print(f"{rel}: {recoloured} px recoloured")
        changed += 1
    print(f"{changed} textures written to {DST_ROOT}")


if __name__ == "__main__":
    main()
