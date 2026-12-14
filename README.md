# Loconautics — Steam 'n' Rails Colours

A Minecraft **1.21.1** resource pack that recolours **Create: Loconautics
(0.1.3 BETA)** to the **Steam 'n' Rails** palette.

Every block texture in Loconautics is recoloured to the nearest
Steam 'n' Rails Locometal colour, keeping each pixel's own lightness so
the shading, rivets and panel lines survive. The mod's dark maroon paint
becomes Steam 'n' Rails red Locometal (`#913c43`, sampled from `railways`
palettes/red/riveted.png); steel becomes SnR greys, brass becomes ochrum,
and every other colour lands on its closest match in the 31-colour SnR
palette below.

## What changes (v0.2)

79 block textures — everything the mod draws in the world:

- Red paint (boiler barrel, combustion engine, dashboard, analog
  controller, buffer, brakes, ball, cab controls) → SnR red
- Steel, iron and grey metal → SnR greys (gray, light gray, tuff, diorite…)
- Brass and gold trim → ochrum / yellow
- Every other coloured part → its nearest SnR Locometal colour

Left alone on purpose: Cerisene (it's a fluid, not paint), the rat
easter egg, GUI art, particles, items and the conductor's hat.

## Colour variants

The pack ships in red by default, but the painted parts can be any
SnR Locometal colour. Rebuild it with:

```sh
python3 scripts/recolour.py --paint-colour light_blue
```

That regenerates the pack in light blue (`--paint-colour` takes any
colour from the palette table above). The light blue variant is also
attached to the [v0.2 release](https://github.com/DinoLL288/Loconautics-Steam-n-Rails-Texture-Pack/releases/tag/v0.2)
as `Loconautics-Steam-n-Rails-Light-Blue-v0.2.zip` — just drop it in
`resourcepacks/` like the red one. Everything except the paint colour
is identical between variants.

## Changelog

- v0.2 — all colours: every block texture mapped to the SnR palette,
  not just the red paint. Light blue variant added.
- v0.1 — red paint only (21 textures).

## Install

1. Needs Minecraft **1.21.1** with NeoForge, **Create 6** and
   **Create: Loconautics 0.1.3 BETA** (it only replaces that mod's textures,
   so it does nothing without the mod).
2. Drop the pack folder or its `.zip` into `resourcepacks/`, then enable
   **Loconautics — Steam 'n' Rails Colours** in Options → Resource Packs,
   above any other pack that touches Loconautics.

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
(Steam 'n' Rails NeoForge 0.3.0-beta.2, 1.21.1). v0.1 uses `red`; other
colours are listed here so a variant (maroon, vermilion, royal blue…)
can be built by changing one value in `scripts/recolour.py`.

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
