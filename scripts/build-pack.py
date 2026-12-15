#!/usr/bin/env python3
"""Build the distributable resource-pack zip from the checked-in files."""
from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "Loconautics-Steam-n-Rails-Colours.zip"
PALETTE_DIRS = (
    ROOT / "assets/loconautics/textures/block/boiler/barrel",
    ROOT / "assets/loconautics/textures/block/boiler/firebox",
)


def main():
    for parent in PALETTE_DIRS:
        unexpected = sorted(path.name for path in parent.iterdir()
                            if path.is_dir() and path.name != "red")
        if unexpected:
            raise SystemExit(
                f"{parent.relative_to(ROOT)} contains generated palette "
                f"textures that prevent Loconautics palette swaps: "
                f"{', '.join(unexpected)}"
            )

    files = [ROOT / "pack.mcmeta", ROOT / "pack.png", ROOT / "README.md"]
    files.extend(sorted((ROOT / "assets").rglob("*")))
    files = [path for path in files if path.is_file()]
    with zipfile.ZipFile(OUTPUT, "w", compression=zipfile.ZIP_DEFLATED) as pack:
        for path in files:
            pack.write(path, path.relative_to(ROOT).as_posix())
    print(f"Built {OUTPUT.name} with {len(files)} files")


if __name__ == "__main__":
    main()
