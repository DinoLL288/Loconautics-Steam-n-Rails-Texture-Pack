# Loconautics — Steam 'n' Rails Colours

A Minecraft **1.21.1** resource pack that recolours **Create: Loconautics
(0.1.3 BETA)** to the **Steam 'n' Rails** palette.

Every block texture in Loconautics is recoloured to the Steam 'n' Rails
Locometal colour of the **same colour**, keeping each pixel's own
lightness so the shading, rivets and panel lines survive. Red goes to
SnR red (`#913c43`), blue goes to SnR blue, green goes to SnR green,
and so on — a colour never crosses families, so a green button stays
green and amber trim stays amber. Steel becomes SnR greys, brass
becomes ochrum, and every other colour lands on its closest match in
the 31-colour SnR palette below.

## What changes (v0.8) — every colour in ONE pack and ONE mod

No more one zip per colour. Loconautics palette-swaps its red textures
to **every colour by itself** — it reads the red source and maps it to
each colour's own shade ramp when the game loads. So this pack (and the
mod) only ever ships the **red** version, and the game makes all 16 dye
colours plus industrial, andesite, brass, copper and zinc from it. One
zip, one jar, every colour — including the blue boiler, the blue
dashboard, the blue combustion engine, the blue analog controller, the
blue buffer and the blue conductor's hat. The 32 separate colour
variants from v0.6/v0.7 are gone; they were fighting the mod's own
system (the game never loads a blue atlas file — it generates the blue
sprite from the red one).

## What changes (v0.7)

The firebox, safety valve and smokestack are now REPLACED too, not just
recoloured. They have no red paint at all — they're plain dark steel —
and SnR has no firebox to copy from, so each pixel is replaced with
SnR's riveted metal: the grey riveted texture whose brightness is
closest to that pixel's own brightness. The firebox's door, grate and
gauge shapes survive (only the flat steel inside them changes), the
smokestack and the plain safety valve get the same treatment. The brass
safety valve keeps its red/brass recolour. Same in every colour —
steel is steel. Built by `scripts/replace_steel.py`.

## What changes (v0.5)

79 block textures — everything the mod draws in the world:

- **Boiler barrel: REPLACED, not recoloured.** The barrel now wears
  Steam 'n' Rails' actual boiler textures — SnR's smokebox door on the
  ends and SnR's boiler_side panels on the barrel — instead of
  Loconautics' atlas with its colours changed. Same 112x176 atlas
  layout, so the mod's models work unchanged.
- Red paint (combustion engine, dashboard, analog controller, buffer,
  brakes, ball, cab controls) → SnR red
- Blue parts (ball, control buttons, glass, fluid tanks) → SnR blue
- Green parts (control buttons, gauges) → SnR green
- Yellow / amber trim → SnR yellow / ochrum
- Steel, iron and grey metal → SnR greys (gray, light gray, tuff, diorite…)

Left alone on purpose: Cerisene (it's a fluid, not paint), the rat
easter egg, GUI art and particles. The conductor's hat and goggles are
in: the hat is palette-swapped to all 16 colours, so it gets the SnR
red treatment too.

## The mod

`mod/` is a NeoForge 1.21.1 mod (id `loconautics_snr`) that ships the
same textures as the pack, so it loads automatically — no enabling a
pack. It declares a dependency on `loconautics` with
`ordering="AFTER"`, so its textures win over Loconautics' own. One jar,
every colour (same palette-swap system as the pack). Build it on a
machine where Gradle can run:

```sh
cd mod && ./gradlew build
```

The jar lands at `mod/build/libs/loconautics-snr-0.8.jar` — drop it in
`.minecraft/mods/` next to Loconautics.

In VS Code, open the repo folder and press **Ctrl+Shift+B** — that runs the default build task (`.vscode/tasks.json`, `./gradlew build` in `mod/`; on Windows it uses `gradlew.bat`). A clean build is also there as "Clean build mod" via Terminal → Run Build Task. The build needs **Java 21**: the task runs `scripts/build-mod.sh` (or `.bat` on Windows), which finds a Java 21 install first — Gradle 8.8 cannot run on Java 25 ("Unsupported class file major version 69" means your default Java is 25). If no Java 21 is found it tells you to install it, e.g. `sudo apt install openjdk-21-jdk`, or set `JAVA_HOME` to one.

## Changelog

- v0.8 — every colour in ONE pack and ONE mod: the 32 colour variants
  are gone. Loconautics palette-swaps its red textures to all 16 dye
  colours (plus industrial, andesite, brass, copper, zinc for the
  boiler) by itself, so the pack/mod only ships the red version and
  the game makes every colour from it. Conductor's hat and goggles
  added too (the hat is palette-swapped).
- v0.7 — firebox, safety valve and smokestack replaced with SnR's
  riveted steel (they're steel-only, no paint, so recolouring barely
  changed them).
- v0.6 — every colour: 32 variants, one zip per SnR palette colour.
  (Removed in v0.8 — the game generates the colours itself.)
- v0.5 — boiler texture REPLACED with SnR's real boiler textures
  (smokebox door ends, boiler_side panels) instead of recolouring
  Loconautics' atlas — recolouring couldn't be told apart from the
  original maroon in game.
- v0.4 — the paint actually lands on the SnR colour now: the paint's
  lightness is shifted so its mean matches the SnR colour's own mean,
  so the boiler is visibly SnR red (v0.3's rule was too timid — the
  mean only moved 16 steps from the original maroon).
- v0.3 — like-for-like: every colour now maps to its own SnR colour
  (blue to blue, green to green), never across families. Blue variant
  added, in SnR blue to match a SnR blue boiler.
- v0.2 — all colours: every block texture mapped to the SnR palette,
  not just the red paint. (The light blue variant was the wrong shade —
  SnR light blue, not SnR blue — and was removed.)
- v0.1 — red paint only (21 textures).

## Install

1. Needs Minecraft **1.21.1** with NeoForge, **Create 6** and
   **Create: Loconautics 0.1.3 BETA** (it only replaces that mod's textures,
   so it does nothing without the mod).
2. Drop the pack folder or its `.zip` into `resourcepacks/`, then enable
   **Loconautics — Steam 'n' Rails Colours** in Options → Resource Packs,
   above any other pack that touches Loconautics.
3. Or use the mod instead of the pack: drop `loconautics-snr-0.8.jar`
   into `.minecraft/mods/` next to Loconautics — nothing to enable.

## Rebuilding the textures

`scripts/recolour.py` does the recolouring. It reads the original
Loconautics textures from `research/loco` (extracted from the mod jar, not
committed) and writes recoloured copies into `assets/`. To rebuild after
changing the mapping:

```sh
python3 scripts/recolour.py
```

## The Steam 'n' Rails palette

Base colours sampled from `railways` `palettes/<colour>/riveted.png`
(Steam 'n' Rails NeoForge 0.3.0-beta.2, 1.21.1). The pack uses `red`;
the game palette-swaps that red to every other colour below by itself,
so no variant needs building.

| colour | hex | colour | hex |
| --- | --- | --- | --- |
| black | `#2d2f36` | maroon | `#732a32` |
| blue | `#486682` | netherite | `#51484c` |
| brown | `#5a453b` | ochrum | `#ab8854` |
| chartreuse | `#79ab4c` | olive_green | `#517440` |
| cyan | `#266b5b` | orange | `#c06450` |
| diorite | `#b7b8bc` | pine_green | `#115233` |
| dripstone | `#916f5c` | pink | `#d46a92` |
| granite | `#9c6952` | purple | `#6e4793` |
| gray | `#555558` | red | `#913c43` |
| green | `#2d773e` | royal_blue | `#37436e` |
| light_blue | `#5aa2b7` | scorchia | `#2a3130` |
| light_gray | `#919193` | sea_green | `#336266` |
| lime | `#4a8735` | tuff | `#727368` |
| limestone | `#c9c3b3` | turquoise | `#29837f` |
| magenta | `#a64075` | vermilion | `#a74f49` |
| white | `#d6d7e0` | yellow | `#d09a53` |

## Notes

- The textures in this pack are recolours of Create: Loconautics' art
  (code MIT, art all rights reserved). This pack is for personal use —
  it only makes sense installed alongside the Loconautics mod itself.
- Steam 'n' Rails itself is not required; only its colours are borrowed.
