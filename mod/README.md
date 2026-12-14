# Loconautics: Steam 'n' Rails Colours — as a mod

The same textures as the resource pack, but as a NeoForge mod, so it loads
automatically with the game — no enabling a pack, no wrong folder. Drop the
built jar in `mods/` next to Loconautics and it just works.

## Build (on your Mac — Gradle can't run on the VM)

```sh
cd mod
./gradlew build
```

The jar lands at `build/libs/loconautics-snr-0.5.jar`. Copy it into
`.minecraft/mods/` alongside `loconautics-0.1.3BETA.jar`.

That builds the red version. For any other colour:

```sh
cd mod
./build-colour.sh blue
```

That swaps in that colour's textures from `../variants/<colour>/` and
builds the same jar. All 32 SnR colours work: black, blue, brown,
chartreuse, cyan, diorite, dripstone, granite, gray, green, light_blue,
light_gray, lime, limestone, magenta, maroon, netherite, ochrum,
olive_green, orange, pine_green, pink, purple, red, royal_blue,
scorchia, sea_green, tuff, turquoise, vermilion, white, yellow.

Gradle downloads Java 21 itself if the Mac only has Java 17 (see
`gradle.properties`).

## How it works

The mod ships the replacement textures as its own assets at
`assets/loconautics/textures/...` — the same paths Loconautics uses.
`neoforge.mods.toml` declares a dependency on `loconautics` with
`ordering="AFTER"`, so this mod loads after Loconautics and its textures
win. No code, no mixins — just assets plus one empty mod class.

The textures themselves are built by the scripts in `../pack/scripts/`:
`recolour.py` (like-for-like recolour of the 78 block textures) and
`replace_boiler.py` (the boiler barrel atlas rebuilt from SnR's real
boiler textures). If you change a texture, rebuild it there and copy it
into `src/main/resources/assets/loconautics/textures/`.
