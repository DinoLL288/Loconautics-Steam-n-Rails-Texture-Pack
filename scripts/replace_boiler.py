#!/usr/bin/env python3
"""Replace the Loconautics boiler barrel textures with SnR's real ones.

Recolouring the boiler was not enough — the maroon and SnR red are too
close to tell apart in game. So instead of changing the colour of
Loconautics' atlas, this rebuilds the atlas out of Steam 'n' Rails'
actual boiler textures:

- both barrel ends use SnR's boiler_gullet
- every barrel face uses SnR's boiler_side
- the steel trim becomes SnR's gray riveted

The body atlas is rebuilt for its existing layout. The actual barrel models
use shell_atlas.png, so this script bakes SnR textures into the OBJ UV regions
for all five shell styles. The model files stay unchanged.

Usage: python3 scripts/replace_boiler.py [--paint-colour blue]
       [--railways-jar path/to/railways.jar]
       [--loconautics-jar path/to/loconautics.jar]
       [--out-dir ../variants/blue/assets/loconautics/textures]
"""
import argparse
from collections import Counter
import colorsys
from io import BytesIO
import json
import os
import zipfile
from PIL import Image, ImageDraw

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
    if isinstance(src, Image.Image):
        im = src.convert("RGBA")
    else:
        im = Image.open(src).convert("RGBA")
    out = Image.new("RGBA", (w, h))
    for y in range(0, h, im.height):
        for x in range(0, w, im.width):
            out.paste(im, (x, y))
    return out


def overlaid_texture(texture, underlay):
    base = underlay.resize(texture.size, Image.Resampling.NEAREST)
    base.alpha_composite(texture.convert("RGBA"))
    return base


def opaque_palette_texture(texture):
    """Fill CTM transparency with the palette's base boiler-red pixel."""
    texture = texture.convert("RGBA")
    colors = Counter(pixel for pixel in texture.getdata() if pixel[3] > 0)
    base_color = colors.most_common(1)[0][0]
    base = Image.new("RGBA", texture.size, base_color)
    base.alpha_composite(texture)
    return base


def palette_texture(palette_root, colour, name, railways_jar):
    if railways_jar:
        entry = f"assets/railways/textures/block/palettes/{colour}/{name}.png"
        with zipfile.ZipFile(railways_jar) as jar:
            return Image.open(BytesIO(jar.read(entry))).convert("RGBA")
    return Image.open(os.path.join(palette_root, colour,
                                   name + ".png")).convert("RGBA")


def model_text(entry, loconautics_jar):
    if loconautics_jar:
        with zipfile.ZipFile(loconautics_jar) as jar:
            return jar.read(entry).decode("utf-8")
    with open(os.path.join(PACK_ROOT, "..", "research", "loco", entry),
              encoding="utf-8") as model:
        return model.read()


def uv_pixel(uv, width, height):
    u, v = uv
    return (max(0, min(width - 1, round(u * (width - 1)))),
            max(0, min(height - 1, round((1 - v) * (height - 1)))))


def paste_uv_region(atlas, texture, polygons):
    width, height = atlas.size
    points = [uv_pixel(uv, width, height)
              for polygon in polygons for uv in polygon]
    left, top = min(x for x, _ in points), min(y for _, y in points)
    right = min(width, max(x for x, _ in points) + 1)
    bottom = min(height, max(y for _, y in points) + 1)
    if right <= left or bottom <= top:
        return
    scaled = texture.resize((right - left, bottom - top),
                            Image.Resampling.NEAREST)
    mask = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(mask)
    for polygon in polygons:
        draw.polygon([uv_pixel(uv, width, height) for uv in polygon],
                     fill=255)
    layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    layer.paste(scaled, (left, top))
    transparent = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    atlas.alpha_composite(Image.composite(layer, transparent, mask))


def planarize_cap_uvs(obj_text, atlas_size=256, single=False):
    """Map barrel caps and side faces onto square, correctly sized SnR tiles."""
    lines = obj_text.splitlines()
    positions, texcoords = [], []
    group = ""
    faces = []
    cap_vertices = set()
    for line in lines:
        if line.startswith("v "):
            positions.append(tuple(map(float, line.split()[1:4])))
        elif line.startswith("vt "):
            texcoords.append(line)
        elif line.startswith("o "):
            group = line[2:]
        elif line.startswith("f ") and (group in ("cap0", "cap16")
                                               or group.startswith("sides_")):
            refs = [part.split("/") for part in line[2:].split()]
            faces.append((group, refs))
            if group in ("cap0", "cap16"):
                cap_vertices.update(int(ref[0]) for ref in refs)

    cap_positions = [positions[v - 1] for v in cap_vertices]
    x0, x1 = min(p[0] for p in cap_positions), max(p[0] for p in cap_positions)
    y0, y1 = min(p[1] for p in cap_positions), max(p[1] for p in cap_positions)
    new_uvs, face_uvs = [], []

    def add_uv(vertex, rect, size, local_u, local_v):
        tx = rect[0] + local_u * (size - 1)
        ty = rect[1] + local_v * (size - 1)
        u = tx / (atlas_size - 1)
        # OBJ JSON sets flip_v=true; invert image-row coordinates for the mesh.
        v = 1 - ty / (atlas_size - 1)
        new_uvs.append(f"vt {u:.8f} {v:.8f}")
        return len(texcoords) + len(new_uvs)

    for face_group, refs in faces:
        vertex_ids = [int(ref[0]) for ref in refs]
        face_positions = [positions[v - 1] for v in vertex_ids]
        uv_ids = {}
        if face_group in ("cap0", "cap16"):
            for vertex, (x, y, _) in zip(vertex_ids, face_positions):
                local_u = (x - x0) / (x1 - x0)
                local_v = 1 - (y - y0) / (y1 - y0)
                uv_ids[vertex] = add_uv(vertex, (224, 224), 32,
                                        local_u, local_v)
        elif len(refs) == 4:
            # Loconautics renders these groups according to neighbouring
            # boiler sections. Match SnR's CTM states: end groups get the
            # single band facing the exposed end; middle gets the seamless
            # tile. Using the middle tile everywhere erases the connection
            # detail at the ends.
            tile = {
                # Keep the outside band at both barrel ends, including the
                # end that joins the firebox. Middle sections stay seamless.
                "sides_front": (208, 208),
                "sides_back": (224, 208),
                "sides_middle": (208, 224),
            }.get(face_group)
            if single and face_group == "sides_front":
                # A standalone barrel uses only sides_front, so it needs both
                # end bands in that group's UVs. Multi-piece models keep the
                # one-edge front/back states above.
                tile = (192, 224)
            if tile is None:
                continue
            tile_size = 16
            edge = [i for i, p in enumerate(face_positions)
                    if abs(p[2] - min(q[2] for q in face_positions)) < 1e-6]
            if len(edge) != 2:
                continue
            a, b = (face_positions[i] for i in edge)
            dx, dy = b[0] - a[0], b[1] - a[1]
            length2 = dx * dx + dy * dy
            for vertex, (x, y, z) in zip(vertex_ids, face_positions):
                local_u = ((x - a[0]) * dx + (y - a[1]) * dy) / length2
                local_v = z
                uv_ids[vertex] = add_uv(vertex, tile, tile_size,
                                        local_u, local_v)
        face_uvs.append(uv_ids)

    output, group, face_index = [], "", 0
    inserted_uvs = False
    for line in lines:
        if line.startswith("o ") and not inserted_uvs:
            output.extend(new_uvs)
            inserted_uvs = True
        if line.startswith("o "):
            group = line[2:]
        if line.startswith("f ") and (group in ("cap0", "cap16")
                                               or group.startswith("sides_")):
            _, refs = faces[face_index]
            face_index += 1
            rewritten = []
            for ref in refs:
                vertex = int(ref[0])
                ref[1] = str(face_uvs[face_index - 1][vertex])
                rewritten.append("/".join(ref))
            output.append("f " + " ".join(rewritten))
        else:
            output.append(line)
    return "\n".join(output) + "\n"


def uv_islands(polygons, gap=0.003):
    boxes = [(min(u for u, _ in polygon), min(v for _, v in polygon),
              max(u for u, _ in polygon), max(v for _, v in polygon))
             for polygon in polygons]
    parents = list(range(len(boxes)))

    def root(index):
        while parents[index] != index:
            parents[index] = parents[parents[index]]
            index = parents[index]
        return index

    for i, a in enumerate(boxes):
        for j, b in enumerate(boxes[:i]):
            if (a[0] <= b[2] + gap and b[0] <= a[2] + gap
                    and a[1] <= b[3] + gap and b[1] <= a[3] + gap):
                parents[root(i)] = root(j)

    islands = {}
    for i, polygon in enumerate(polygons):
        islands.setdefault(root(i), []).append(polygon)
    return list(islands.values())


def replace_shell_atlas(dst, connected_texture, gullet_texture,
                        riveted_texture):
    # The atlas is opaque underneath every UV island. This prevents empty
    # pixels in Loconautics' cutout atlas from becoming holes in the model.
    atlas = tile(riveted_texture, 256, 256)
    connected_texture = opaque_palette_texture(connected_texture)
    # Preserve all SnR CTM states for the OBJ's front/back/middle groups.
    gullet_texture = overlaid_texture(gullet_texture, riveted_texture)
    # The rewritten OBJ UVs point at dedicated 16x16 CTM states and a 32x32
    # cap tile. The source atlas is 2x2: front edge, back edge, and no edge.
    for source_box, dest in (
            ((0, 16, 16, 32), (208, 208)),
            ((16, 16, 32, 32), (224, 208)),
            ((16, 0, 32, 16), (208, 224)),
            ((0, 0, 16, 16), (192, 224))):
        atlas.paste(connected_texture.crop(source_box).resize(
            (16, 16), Image.Resampling.NEAREST), dest)
    atlas.paste(gullet_texture.resize((32, 32), Image.Resampling.NEAREST),
                (224, 224))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    atlas.save(dst)


def write_planar_barrel_models(loconautics_jar):
    for style in ("paneled", "framed", "plated", "ribbed", "slatted"):
        entry = f"assets/loconautics/models/block/boiler/barrel/obj/{style}.obj"
        source = model_text(entry, loconautics_jar)
        result = planarize_cap_uvs(source)
        out = os.path.join(PACK_ROOT, "assets", "loconautics", "models",
                           "block", "boiler", "barrel", "obj", style + ".obj")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as model:
            model.write(result)

        single_result = planarize_cap_uvs(source, single=True)
        single_obj = os.path.join(
            PACK_ROOT, "assets", "loconautics", "models", "block",
            "boiler", "barrel", "obj", "single_" + style + ".obj")
        with open(single_obj, "w", encoding="utf-8", newline="\n") as model:
            model.write(single_result)

        # The game's single.json hides the back and middle groups and leaves
        # sides_front visible. Point it at the single-specific UV variant.
        json_entry = (f"assets/loconautics/models/block/boiler/barrel/red/"
                      f"{style}/single.json")
        if loconautics_jar:
            with zipfile.ZipFile(loconautics_jar) as jar:
                model_json = jar.read(json_entry).decode("utf-8")
        else:
            with open(os.path.join(PACK_ROOT, "..", "research", "loco",
                                   json_entry), encoding="utf-8") as source:
                model_json = source.read()
        old_model = f"obj/{style}.obj"
        new_model = f"obj/single_{style}.obj"
        if old_model not in model_json:
            raise ValueError(f"could not find {old_model} in {json_entry}")
        model_json = model_json.replace(old_model, new_model)
        json_out = os.path.join(
            PACK_ROOT, "assets", "loconautics", "models", "block",
            "boiler", "barrel", "red", style, "single.json")
        os.makedirs(os.path.dirname(json_out), exist_ok=True)
        with open(json_out, "w", encoding="utf-8", newline="\n") as model:
            model.write(model_json)


def replace_firebox_atlas(dst, side_texture, connected_texture,
                          gullet_texture, loconautics_jar):
    # Each firebox connection state gets its own atlas. Loconautics' shell
    # groups share UV islands, so painting all states into one atlas makes
    # front/middle/end variants overwrite each other and leaves visible seams.
    # Keeping the original atlas as the base preserves the open interior,
    # grey front plate, frame, and fittings.
    source_entry = ("assets/loconautics/textures/block/boiler/firebox/red/"
                    "body_atlas.png")
    if loconautics_jar:
        with zipfile.ZipFile(loconautics_jar) as jar:
            original = Image.open(BytesIO(jar.read(source_entry))).convert("RGBA")
    else:
        source_path = os.path.join(PACK_ROOT, "..", "research", "loco",
                                   source_entry)
        original = Image.open(source_path).convert("RGBA")
    side_texture = opaque_palette_texture(side_texture)
    connected_texture = opaque_palette_texture(connected_texture)
    # The far cross-section is visible through the open firebox entrance.
    # Use SnR's boiler gullet as an interior lining so the entrance stays open
    # without showing the world through the joined end.
    gullet_texture = opaque_palette_texture(gullet_texture)
    variant_tiles = {
        "single": (0, 0, 16, 16),
        # The exposed firebox end and connected boiler end both keep the
        # outside rim. The no-edge tile is reserved for middle sections.
        "front": (16, 16, 32, 32),
        "middle": (16, 0, 32, 16),
        "end": (16, 16, 32, 32),
    }
    # All firebox shell faces use one dedicated atlas tile. Per-state atlases
    # let that UV tile carry the matching CTM edge state without colliding
    # with the original, shared shell UV islands.
    shell_tile = (192, 224)
    texture_dir = os.path.dirname(dst)
    json_root = os.path.join(PACK_ROOT, "assets", "loconautics", "models",
                             "block", "boiler", "firebox", "red")
    fallback = original.copy()
    for style in ("paneled", "framed", "plated", "ribbed", "slatted"):
        coords = []
        positions = []
        current_group = ""
        groups = {}
        cap_polygons = {}
        path = ("assets/loconautics/models/block/boiler/firebox/obj/"
                f"firebox_{style}.obj")
        source_obj = model_text(path, loconautics_jar)
        join_outline = firebox_shell_end_outline(source_obj)
        for line in source_obj.splitlines():
            if line.startswith("v "):
                positions.append(tuple(map(float, line.split()[1:4])))
            elif line.startswith("vt "):
                _, u, v, *_ = line.split()
                coords.append((float(u), float(v)))
            elif line.startswith("o "):
                current_group = line[2:]
                groups.setdefault(current_group, [])
            elif line.startswith("f "):
                refs = [part.split("/") for part in line[2:].split()]
                polygon = [coords[int(ref[1]) - 1] for ref in refs]
                groups[current_group].append(polygon)
                if current_group.startswith("shell_"):
                    face_positions = [positions[int(ref[0]) - 1]
                                      for ref in refs]
                    xs = [position[0] for position in face_positions]
                    ys = [position[1] for position in face_positions]
                    zs = [position[2] for position in face_positions]
                    # These broad, flat faces cap the far end of each shell
                    # group. Their source UVs are fully transparent by
                    # design, but at the boiler join they expose the world.
                    if (max(zs) - min(zs) < 1e-5
                            and max(xs) - min(xs) > 0.5
                            and max(ys) - min(ys) > 0.5):
                        cap_polygons.setdefault(current_group, []).append(
                            polygon)
        remapped_obj = remap_firebox_shell_uvs(source_obj, shell_tile)
        # The firebox shell ends at z=1 without a back face. The adjacent
        # boiler hides most of this opening, but oblique views expose the
        # world through the join. Back it with SnR's gullet across the shell.
        remapped_obj = add_firebox_join_cap(remapped_obj, join_outline)
        obj_out = os.path.join(PACK_ROOT, "assets", "loconautics", "models",
                               "block", "boiler", "firebox", "obj",
                               f"firebox_{style}.obj")
        os.makedirs(os.path.dirname(obj_out), exist_ok=True)
        with open(obj_out, "w", encoding="utf-8", newline="\n") as model:
            model.write(remapped_obj)
        for state, source_box in variant_tiles.items():
            json_entry = (f"assets/loconautics/models/block/boiler/"
                          f"firebox/red/{style}/{state}.json")
            model_json = model_text(json_entry, loconautics_jar)
            model_data = json.loads(model_json)
            visibility = model_data.get("visibility", {})
            atlas = original.copy()
            shell_texture = connected_texture.crop(source_box)
            atlas.paste(shell_texture, shell_tile)
            for group, polygons in cap_polygons.items():
                if visibility.get(group, True):
                    for polygon in polygons:
                        paste_uv_region(atlas, gullet_texture, [polygon])
            # The orange fire tubes are colored Loconautics parts too; keep
            # the SnR red palette on them while leaving steel groups untouched.
            for polygon in groups.get("orange", []):
                paste_uv_region(atlas, side_texture, [polygon])
            atlas_path = os.path.join(
                texture_dir, f"body_atlas_{style}_{state}.png")
            os.makedirs(os.path.dirname(atlas_path), exist_ok=True)
            atlas.save(atlas_path)

            # Different shell styles expose different OBJ groups. Give each
            # style its own atlas so a later style cannot overwrite this one.
            model_json = model_json.replace(
                "firebox/red/body_atlas",
                f"firebox/red/body_atlas_{style}_{state}")
            json_out = os.path.join(json_root, style, state + ".json")
            os.makedirs(os.path.dirname(json_out), exist_ok=True)
            with open(json_out, "w", encoding="utf-8",
                      newline="\n") as model:
                model.write(model_json)

        # Keep the shared atlas textured too, for model paths that resolve
        # through Loconautics' default firebox texture rather than a joined
        # connection-state model. All shell groups use the same base tile so
        # overlapping UV islands cannot overwrite each other with mismatched
        # end bands.
        for group, polygons in groups.items():
            if group == "orange":
                for polygon in polygons:
                    paste_uv_region(fallback, side_texture, [polygon])
        for polygons in cap_polygons.values():
            for polygon in polygons:
                paste_uv_region(fallback, gullet_texture, [polygon])
        fallback.paste(side_texture.resize((16, 16), Image.Resampling.NEAREST),
                       shell_tile)

        for model_state, atlas_state in (("single_open", "front"),
                                         ("end_open", "end")):
            json_entry = (f"assets/loconautics/models/block/boiler/firebox/"
                          f"red/{style}/{model_state}.json")
            model_json = model_text(json_entry, loconautics_jar)
            model_json = model_json.replace(
                "firebox/red/body_atlas",
                f"firebox/red/body_atlas_{style}_{atlas_state}")
            json_out = os.path.join(json_root, style,
                                    model_state + ".json")
            os.makedirs(os.path.dirname(json_out), exist_ok=True)
            with open(json_out, "w", encoding="utf-8", newline="\n") as model:
                model.write(model_json)

    os.makedirs(os.path.dirname(dst), exist_ok=True)
    fallback.save(dst)


def remap_firebox_shell_uvs(obj_text, tile, atlas_size=256):
    """Map longitudinal firebox shell faces consistently onto one CTM tile."""
    lines = obj_text.splitlines()
    positions = []
    texcoords = []
    group = ""
    new_uvs = []
    rewritten_faces = {}

    def convex_hull(points):
        points = sorted(set(points))
        if len(points) <= 2:
            return points

        def cross(o, a, b):
            return ((a[0] - o[0]) * (b[1] - o[1])
                    - (a[1] - o[1]) * (b[0] - o[0]))

        lower = []
        for point in points:
            while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
                lower.pop()
            lower.append(point)
        upper = []
        for point in reversed(points):
            while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
                upper.pop()
            upper.append(point)
        return lower[:-1] + upper[:-1]

    outline = convex_hull([(float(line.split()[1]), float(line.split()[2]))
                           for line in lines if line.startswith("v ")])

    def nearest_outline_edge(x, y):
        best = None
        for a, b in zip(outline, outline[1:] + outline[:1]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            length2 = dx * dx + dy * dy
            amount = max(0.0, min(1.0,
                          ((x - a[0]) * dx + (y - a[1]) * dy) / length2))
            px, py = a[0] + amount * dx, a[1] + amount * dy
            distance2 = (x - px) ** 2 + (y - py) ** 2
            if best is None or distance2 < best[0]:
                best = (distance2, a, b)
        return best[1], best[2]

    def project_u(a, b, x, y):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length2 = dx * dx + dy * dy
        if length2 <= 1e-10:
            return 0.0
        return max(0.0, min(1.0,
                    ((x - a[0]) * dx + (y - a[1]) * dy) / length2))

    def make_uv(x, y):
        px = tile[0] + x * 15
        py = tile[1] + y * 15
        u = px / (atlas_size - 1)
        v = 1 - py / (atlas_size - 1)
        new_uvs.append(f"vt {u:.8f} {v:.8f}")
        return len(texcoords) + len(new_uvs)

    for line_index, line in enumerate(lines):
        if line.startswith("v "):
            positions.append(tuple(map(float, line.split()[1:4])))
        elif line.startswith("vt "):
            texcoords.append(line)
        elif line.startswith("o "):
            group = line[2:]
        elif line.startswith("f ") and group.startswith("shell_"):
            refs = [part.split("/") for part in line[2:].split()]
            vertex_ids = [int(ref[0]) for ref in refs]
            face_positions = [positions[index - 1] for index in vertex_ids]
            zs = [position[2] for position in face_positions]
            z_min, z_max = min(zs), max(zs)
            if z_min < -1e-5 or z_max > 1.00001 or z_max - z_min < 0.1:
                continue
            center_x = sum(position[0] for position in face_positions) / len(face_positions)
            center_y = sum(position[1] for position in face_positions) / len(face_positions)
            a, b = nearest_outline_edge(center_x, center_y)
            rewritten = []
            for ref, (x, y, z) in zip(refs, face_positions):
                local_u = project_u(a, b, x, y)
                local_v = max(0.0, min(1.0, z))
                ref[1] = str(make_uv(local_u, local_v))
                rewritten.append("/".join(ref))
            rewritten_faces[line_index] = "f " + " ".join(rewritten)

    output = []
    inserted = False
    for line_index, line in enumerate(lines):
        if line.startswith("o ") and not inserted:
            output.extend(new_uvs)
            inserted = True
        output.append(rewritten_faces.get(line_index, line))
    if not inserted:
        output.extend(new_uvs)
    return "\n".join(output) + "\n"


def convex_hull_2d(points):
    """Return the outer counter-clockwise outline of a 2D point set."""
    points = sorted(set(points))
    if len(points) <= 2:
        return points

    def cross(o, a, b):
        return ((a[0] - o[0]) * (b[1] - o[1])
                - (a[1] - o[1]) * (b[0] - o[0]))

    lower = []
    for point in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def firebox_shell_end_outline(obj_text):
    """Read the entire firebox shell boundary at the open boiler-facing end."""
    positions = []
    group = ""
    shell_end_vertices = set()
    for line in obj_text.splitlines():
        if line.startswith("v "):
            positions.append(tuple(map(float, line.split()[1:4])))
        elif line.startswith("o "):
            group = line[2:]
        elif line.startswith("f ") and group.startswith("shell_"):
            refs = [int(ref.split("/")[0]) for ref in line[2:].split()]
            shell_end_vertices.update(
                index for index in refs
                if abs(positions[index - 1][2] - 1) < 1e-6)
    outline = convex_hull_2d(
        [positions[index - 1][:2] for index in shell_end_vertices])
    if len(outline) < 3:
        raise ValueError("could not find the firebox shell's open end outline")
    return outline


def add_firebox_join_cap(obj_text, outline, atlas_size=256, z=1.001):
    """Add a two-sided boiler end disk to each switchable shell group."""
    lines = obj_text.splitlines()
    positions = [tuple(map(float, line.split()[1:4]))
                 for line in lines if line.startswith("v ")]
    texcoords = [line for line in lines if line.startswith("vt ")]
    vertex_start = len(positions) + 1
    uv_start = len(texcoords) + 1
    center_x = sum(point[0] for point in outline) / len(outline)
    center_y = sum(point[1] for point in outline) / len(outline)
    x0, x1 = min(point[0] for point in outline), max(
        point[0] for point in outline)
    y0, y1 = min(point[1] for point in outline), max(
        point[1] for point in outline)
    # This is the original firebox end-face UV island, which the pack paints
    # with the SnR gullet texture in every state-specific atlas.
    u0, u1 = 69 / 256, 93 / 256
    v0, v1 = 183 / 256, 162 / 256

    cap_points = [(center_x, center_y)] + outline
    layer_count = 2
    new_vertices = []
    new_uvs = []
    vertices_per_layer = len(cap_points)
    for layer in range(layer_count):
        layer_z = z + layer * 0.001
        for x, y in cap_points:
            new_vertices.append(f"v {x:.8f} {y:.8f} {layer_z:.8f}")
            local_x = (x - x0) / (x1 - x0)
            local_y = (y - y0) / (y1 - y0)
            u = u0 + local_x * (u1 - u0)
            v = v0 + local_y * (v1 - v0)
            new_uvs.append(f"vt {u:.8f} {v:.8f}")

    front_vertex = vertex_start
    front_uv = uv_start
    front_hull_vertices = [front_vertex + index + 1
                           for index in range(len(outline))]
    front_hull_uvs = [front_uv + index + 1
                      for index in range(len(outline))]
    back_vertex = vertex_start + vertices_per_layer
    back_uv = uv_start + vertices_per_layer
    back_hull_vertices = [back_vertex + index + 1
                          for index in range(len(outline))]
    back_hull_uvs = [back_uv + index + 1
                     for index in range(len(outline))]
    cap_faces = []
    for index in range(len(outline)):
        next_index = (index + 1) % len(outline)
        front_face = (f"f {front_vertex}/{front_uv} "
                      f"{front_hull_vertices[index]}/{front_hull_uvs[index]} "
                      f"{front_hull_vertices[next_index]}/{front_hull_uvs[next_index]}")
        # A second, closely-spaced reverse-wound copy makes the cap visible
        # from both inside and outside even if the OBJ renderer culls backs.
        reverse_face = (f"f {back_vertex}/{back_uv} "
                        f"{back_hull_vertices[next_index]}/{back_hull_uvs[next_index]} "
                        f"{back_hull_vertices[index]}/{back_hull_uvs[index]}")
        cap_faces.extend((front_face, reverse_face))

    shell_groups = {line[2:] for line in lines
                    if line.startswith("o shell_")}
    if not shell_groups:
        raise ValueError("firebox OBJ has no shell groups for the join cap")
    output = []
    inserted = False
    current_group = ""
    for line in lines:
        if line.startswith("o ") and not inserted:
            output.extend(new_vertices)
            output.extend(new_uvs)
            inserted = True
        if line.startswith("o "):
            if current_group in shell_groups:
                output.extend(cap_faces)
            current_group = line[2:]
        output.append(line)
    if not inserted:
        output.extend(new_vertices)
        output.extend(new_uvs)
    if current_group in shell_groups:
        output.extend(cap_faces)
    return "\n".join(output) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paint-colour", default="red",
                        help="SnR colour for the boiler (red, blue, ...)")
    parser.add_argument("--out-dir", default=None,
                        help="where to write body_atlas.png")
    parser.add_argument("--railways-jar", default=None,
                        help="Steam 'n' Rails NeoForge jar to read textures from")
    parser.add_argument("--loconautics-jar", default=None,
                        help="Loconautics jar to read barrel model UVs from")
    args = parser.parse_args()
    colour = args.paint_colour
    dst = args.out_dir
    if dst is None:
        dst = DEFAULT_DST
    else:
        dst = os.path.join(dst, "block", "boiler", "barrel", "red",
                           "body_atlas.png")

    body_source = ORIG if os.path.isfile(ORIG) else DEFAULT_DST
    orig = Image.open(body_source).convert("RGBA")
    W, H = orig.size
    side_texture = palette_texture(SNR, colour, "boiler_side",
                                  args.railways_jar)
    connected_texture = palette_texture(SNR, colour,
                                        "boiler_side_connected",
                                        args.railways_jar)
    grey_texture = palette_texture(SNR, "gray", "riveted",
                                   args.railways_jar)
    riveted_texture = palette_texture(SNR, colour, "riveted",
                                      args.railways_jar)
    gullet = palette_texture(SNR, colour, "boiler_gullet", args.railways_jar)
    if gullet.size != (32, 32):
        gullet = tile(gullet, 32, 32)
    side = tile(side_texture, W, H)
    grey = tile(grey_texture, W, H)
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
                npx[x, y] = gullet.getpixel((x - 1, y - 1))
            elif 35 <= x < 67 and 1 <= y < 33:
                npx[x, y] = gullet.getpixel((x - 35, y - 1))
            elif s > 0.2 and (h * 360 >= 330 or h * 360 <= 45):
                npx[x, y] = spx[x, y]
            elif s < 0.12:
                npx[x, y] = gpx[x, y]
            else:
                npx[x, y] = spx[x, y]
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    new.save(dst)
    shell_dst = os.path.join(os.path.dirname(dst), "shell_atlas.png")
    replace_shell_atlas(shell_dst, connected_texture, gullet,
                        riveted_texture)
    write_planar_barrel_models(args.loconautics_jar)
    if args.out_dir:
        firebox_dst = os.path.join(args.out_dir, "block", "boiler",
                                   "firebox", "red", "body_atlas.png")
    else:
        firebox_dst = os.path.join(PACK_ROOT, "assets", "loconautics",
                                   "textures", "block", "boiler", "firebox",
                                   "red", "body_atlas.png")
    replace_firebox_atlas(firebox_dst, side_texture, connected_texture,
                          gullet, args.loconautics_jar)
    print(f"replaced barrel and firebox atlases with SnR {colour} textures")


if __name__ == "__main__":
    main()
