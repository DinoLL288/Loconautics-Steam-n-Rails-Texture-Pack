#!/usr/bin/env python3
"""Replace the Loconautics boiler barrel texture with SnR's real one.

Recolouring the boiler was not enough — the maroon and SnR red are too
close to tell apart in game. So instead of changing the colour of
Loconautics' atlas, this rebuilds the atlas out of Steam 'n' Rails'
actual boiler textures:

- the two 32x32 end caps become SnR's smokebox_door and boiler_slashed
- every painted barrel panel becomes SnR's boiler_side, tiled
- the steel trim becomes SnR's gray riveted

The atlas stays 112x176 with the same region layout, so the mod's models
(and their UVs) work unchanged — only the art inside each region is now
SnR's. Run after recolour.py; recolour.py skips body_atlas.png.

Usage: python3 scripts/replace_boiler.py [--paint-colour blue]
       [--out-dir ../variants/blue/assets/loconautics/textures]
"""
import argparse
import colorsys
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PACK_ROOT = os.path.dirname(HERE)
ORIG = os.path.join(PACK_ROOT, "..", "research", "loco",
                    "assets", "loconautics", "textures",
                    "block", "boiler", "barrel", "red", "body_atlas.png")
SNR = os.path.join(PACK_ROOT, "..", "research", "snr-boiler",
                   "assets", "railways", "textures", "block", "palettes")
DEFAULT_DST = os.path.join(PACK_ROOT, "assets", "loconautics",
                           "textures", "block", "boiler", "barrel",
                           "red", "body_atlas.png")


def tile(src, w, h):
    im = Image.open(src).convert("RGBA")
    out = Image.new("RGBA", (w, h))
    for y in range(0, h, im.height):
        for x in range(0, w, im.width):
            out.paste(im, (x, y))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paint-colour", default="red",
                        help="SnR colour for the boiler (red, blue, ...)")
    parser.add_argument("--out-dir", default=None,
                        help="where to write body_atlas.png")
    args = parser.parse_args()
    colour = args.paint_colour
    dst = args.out_dir
    if dst is None:
        dst = DEFAULT_DST
    else:
        dst = os.path.join(dst, "block", "boiler", "barrel", "red",
                           "body_atlas.png")

    orig = Image.open(ORIG).convert("RGBA")
    W, H = orig.size
    side = tile(os.path.join(SNR, colour, "boiler_side.png"), W, H)
    grey = tile(os.path.join(SNR, "gray", "riveted.png"), W, H)
    door = Image.open(os.path.join(SNR, colour,
                                   "smokebox_door.png")).convert("RGBA")
    slashed = Image.open(os.path.join(SNR, colour,
                                      "boiler_slashed.png")).convert("RGBA")
    new = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    opx = orig.load()
    npx = new.load()
    spx = side.load()
    gpx = grey.load()
    for y in range(H):
        for x in range(W):
            r, g, b, a = opx[x, y]
            if a <= 10:
                continue
            h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if 1 <= x < 33 and 1 <= y < 33:
                npx[x, y] = door.getpixel((x - 1, y - 1))
            elif 35 <= x < 67 and 1 <= y < 33:
                npx[x, y] = slashed.getpixel((x - 35, y - 1))
            elif s > 0.2 and (h * 360 >= 330 or h * 360 <= 45):
                npx[x, y] = spx[x, y]
            elif s < 0.12:
                npx[x, y] = gpx[x, y]
            else:
                npx[x, y] = spx[x, y]
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    new.save(dst)
    print(f"replaced {dst} with SnR {colour} boiler textures")


if __name__ == "__main__":
    main()
