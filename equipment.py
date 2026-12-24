"""Offline equipment catalog. Each scene stores the effective combination it uses."""

import base64
import hashlib
import json
import math
import os
import tempfile
from functools import lru_cache
from pathlib import Path
from contextlib import contextmanager

import bpy

ASSETS = Path(__file__).parent / "assets"
UNMOUNTED_BRIGHTLINK_ASSET = "eb-bl700-unmounted.blend"
BUILTIN_ASSETS = {"front.blend", "x02.blend", "pu10-front.blend", "pu20-x02.blend", "pu10-x01.blend"}
INTEGRATED = json.loads((ASSETS / "integrated.json").read_text(encoding="utf8"))
BUILTIN_ASSETS.update(
    spec.get("asset", model.lower() + ".blend") for model, spec in INTEGRATED["models"].items()
)
PROFILE = "projector_equipment_v2"
BUILTIN_ASSETS.add(UNMOUNTED_BRIGHTLINK_ASSET)
_records = {}
_enum_strings = {}


def settings_dir():
    return Path(bpy.utils.user_resource("CONFIG", path="projector_addon", create=True))


def key(record):
    return record["model"], record["lens"]


def builtin_records():
    for filename in ("catalog.json", "pu2010.json", "pu1000.json"):
        yield from _family_records(json.loads((ASSETS / filename).read_text(encoding="utf8")))
    for model, optics in INTEGRATED["models"].items():
        record = dict(model=model, manufacturer="Epson", integrated=True, lens="Integrated",
                      resolution="1920x1200", region=INTEGRATED["region"], offset=0,
                      asset=model.lower() + ".blend", rotation=[90, 0, 180], revision=1)
        record.update(optics)
        yield record
        if model in {"EB-760Wi", "EB-770Fi"}:
            yield dict(record, model=f"{model} (No Mount)", asset=UNMOUNTED_BRIGHTLINK_ASSET,
                       unmounted=True, wall_long_mount_row=0)


def _family_records(data):
    for model in data["models"]:
        for lens, spec in data["lenses"].items():
            folded = spec["region"] == "folded"
            yield dict(
                model=model,
                lens=lens,
                manufacturer="Epson",
                integrated=False,
                resolution="1920x1200",
                lumens=spec["lumens"][model],
                throw=spec["throw"],
                region=data["regions"][spec["region"]],
                offset=spec["offset"],
                asset=spec["asset"],
                rotation=[-90, 0, 0] if folded else [90, 0, 180],
                revision=1,
            )


def reload():
    records = {key(item): item for item in builtin_records()}
    path = settings_dir() / "equipment-v2.json"
    if path.exists():
        data = read_package(path)
        records.update((key(item), item) for item in data["records"])
        for hidden in data.get("archived", []):
            records.pop(tuple(hidden), None)
    _records.clear()
    _records.update(records)


def records():
    if not _records:
        reload()
    return _records


def items(names):
    # Blender retains pointers to strings returned by dynamic EnumProperty callbacks.
    return [enum_item(name, name) for name in dict.fromkeys(names)]


def enum_item(identifier, label):
    return _enum_strings.setdefault((identifier, label), (identifier, label, ""))


def models(self, context):
    return items(m for m, lens in records())


def model_changed(self, context):
    choices = [lens for model, lens in records() if model == self.equipment_model]
    if choices and self.equipment_lens not in choices:
        self.equipment_lens = choices[0]


def lenses(self, context):
    return items(lens for m, lens in records() if m == self.equipment_model)


@lru_cache(maxsize=256)
def decode(raw):
    return json.loads(raw)


def profile(obj):
    raw = obj.get(PROFILE) if obj is not None else None
    return decode(raw) if raw else None


def axis_range(points, axis, other):
    """Intersect a convex contour (also a segment or point) with an axis line."""
    values = []
    for a, b in zip(points, points[1:] + points[:1]):
        start, end = a[1 - axis], b[1 - axis]
        if min(start, end) - 1e-6 <= other <= max(start, end) + 1e-6:
            if start == end:
                values.extend([a[axis], b[axis]])
            else:
                fraction = min(1, max(0, (other - start) / (end - start)))
                values.append(a[axis] + fraction * (b[axis] - a[axis]))
    return (min(values), max(values)) if values else (0, 0)


def clamp(value, bounds):
    return max(bounds[0], min(bounds[1], value))


WALL_MOUNT_ASSET = "eb-bl700-mount.blend"
# The supplied CAD depicts the long mounting position on the ELPMB62.
WALL_DISTANCE_REFERENCE_MM = 462.724
WALL_REAR_TO_LENS_MM = 328.5
WALL_HOLE_ABOVE_LENS_MM = 43.0
WALL_BEAM_CLEARANCE_M = 0.008
WALL_LENS_EXIT = (-0.05, 0.002, -0.018)


def reverse_projection(spec):
    return spec and spec["model"] == "EB-815E" and spec["asset"] == "eb-815e.blend"


def wall_distance_range(spec):
    rows = spec["wall_table_mm"]
    return rows[spec["wall_long_mount_row"]][0], rows[-1][0]


def wall_projection(spec, distance_mm):
    """Interpolate Epson's native-aspect width, height and top-edge drop."""
    rows = spec["wall_table_mm"]
    for left, right in zip(rows, rows[1:]):
        if distance_mm <= right[0]:
            fraction = clamp((distance_mm - left[0]) / (right[0] - left[0]), (0, 1))
            return tuple((a + fraction * (b - a)) / 1000 for a, b in zip(left[1:], right[1:]))
    return tuple(value / 1000 for value in rows[-1][1:])


def vertical_offset(projector, throw_ratio):
    spec = profile(projector)
    if spec is None:
        return 0
    wide, tele = spec["throw"]
    offset = spec["offset"]
    if "offset_tele" in spec and wide < tele:
        fraction = (clamp(throw_ratio, (wide, tele)) - wide) / (tele - wide)
        return offset + fraction * (spec["offset_tele"] - offset)
    return offset


def assign(settings, name, value):
    if not math.isclose(getattr(settings, name), value, abs_tol=1e-6, rel_tol=1e-7):
        setattr(settings, name, value)


OPTICAL_CONTROLS = ("throw_ratio", "h_shift", "v_shift")


def sync_slider_ranges(settings):
    """Give each object's native Blender sliders the current physical limits."""
    obj = settings.id_data
    spec = profile(obj)
    if not spec:
        return
    bounds = (spec["throw"], axis_range(spec["region"], 0, settings.v_shift),
              axis_range(spec["region"], 1, settings.h_shift))
    for name, (low, high) in zip(OPTICAL_CONTROLS, bounds):
        prop = "slider_" + name
        value = getattr(settings, name)
        if obj.get(prop) != value:
            obj[prop] = value
        ui = obj.id_properties_ui(prop)
        ui.update(min=low, max=high, soft_min=low, soft_max=high, precision=3)


def apply_slider_edits(obj):
    settings = obj.proj_settings
    for name in OPTICAL_CONTROLS:
        prop = "slider_" + name
        if prop not in obj:
            sync_slider_ranges(settings)
            return
        value = obj[prop]
        if value != getattr(settings, name):
            setattr(settings, name, value)


def constrain(settings, axis=None):
    spec = profile(settings.id_data)
    if not spec:
        return
    assign(settings, "power", spec["lumens"])
    assign(settings, "throw_ratio", clamp(settings.throw_ratio, spec["throw"]))
    points = spec["region"]
    if axis == 0:
        assign(
            settings,
            "h_shift",
            clamp(settings.h_shift, axis_range(points, 0, settings.v_shift)),
        )
    elif axis == 1:
        assign(
            settings,
            "v_shift",
            clamp(settings.v_shift, axis_range(points, 1, settings.h_shift)),
        )
    sync_slider_ranges(settings)


def validate(item):
    from .projector import RESOLUTIONS

    if not all(
        isinstance(item[k], str) and item[k].strip()
        for k in ("manufacturer", "model", "lens")
    ):
        raise ValueError("Enter manufacturer, model and lens.")
    if (
        not isinstance(item["integrated"], bool)
        or not isinstance(item["revision"], int)
        or item["revision"] < 1
    ):
        raise ValueError("Invalid mounting type or revision.")
    if item["resolution"] not in {r[0] for r in RESOLUTIONS}:
        raise ValueError("Unsupported native resolution.")
    lo, hi = item["throw"]
    points = item["region"]
    if not points or any(len(p) != 2 for p in points) or len(item["rotation"]) != 3:
        raise ValueError("Invalid shift contour or asset orientation.")
    numbers = [
        lo,
        hi,
        item["lumens"],
        item["offset"],
        item.get("offset_tele", item["offset"]),
        *item["rotation"],
        *(v for p in points for v in p),
    ]
    if not all(isinstance(v, (float, int)) and math.isfinite(v) for v in numbers):
        raise ValueError("Optical values must be finite numbers.")
    if lo <= 0 or hi < lo or item["lumens"] <= 0:
        raise ValueError("Check throw limits and nominal lumens.")
    # Every vertex and home must be on the same side of each boundary edge.
    if len({tuple(point) for point in points}) != len(points):
        raise ValueError("Each contour vertex must appear once.")
    signs = set()
    for a, b in zip(points, points[1:] + points[:1]):
        for c in [*points, [0, 0]]:
            cross = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(cross) > 1e-7:
                signs.add(cross > 0)
    if len(points) == 2 and signs:
        raise ValueError("A single-axis shift segment must contain home.")
    if len(signs) > 1 or any(
        not min(p[i] for p in points) <= 0 <= max(p[i] for p in points) for i in (0, 1)
    ):
        raise ValueError("Use an ordered convex shift contour containing home [0,0].")
    asset = item["asset"]
    if asset not in BUILTIN_ASSETS and not (
        len(asset) == 70
        and asset.endswith(".blend")
        and all(c in "0123456789abcdef" for c in asset[:-6])
    ):
        raise ValueError("Invalid body asset identifier.")


def validate_package(data):
    if (
        not isinstance(data, dict)
        or data.get("version") != 2
        or not isinstance(data.get("records"), list)
        or not isinstance(data.get("assets"), dict)
    ):
        raise ValueError("Expected a version 2 equipment library.")
    seen = set()
    for item in data["records"]:
        validate(item)
        if key(item) in seen:
            raise ValueError("Duplicate equipment combination.")
        seen.add(key(item))
        name = item["asset"]
        if name not in BUILTIN_ASSETS:
            blob = base64.b64decode(data["assets"][name], validate=True)
            if name != asset_name(blob):
                raise ValueError("Damaged body asset.")
    for pair in data.get("archived", []):
        if (
            not isinstance(pair, list)
            or len(pair) != 2
            or not all(isinstance(s, str) for s in pair)
        ):
            raise ValueError("Invalid archived combination.")
    return data


def read_package(path):
    return validate_package(json.loads(Path(path).read_text(encoding="utf8")))


def asset_name(blob):
    return hashlib.sha256(blob).hexdigest() + ".blend"


def write_package(path, data):
    path = Path(path)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf8", dir=path.parent, delete=False
    ) as handle:
        tmp = Path(handle.name)
    try:
        tmp.write_text(json.dumps(data, allow_nan=False), encoding="utf8")
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


@contextmanager
def library_update():
    # Serialize independent Blender sessions and release the OS lock on process exit.
    path = settings_dir() / "equipment.lock"
    with path.open("a+b") as lock:
        lock.seek(0)
        if os.name == "nt":
            import msvcrt

            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            data = personal()
            yield data
            validate_package(data)
            write_package(settings_dir() / "equipment-v2.json", data)
        finally:
            if os.name == "nt":
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
    reload()


def personal():
    path = settings_dir() / "equipment-v2.json"
    return (
        read_package(path) if path.exists() else dict(version=2, records=[], assets={})
    )


def merge(entries, assets, replace=True):
    with library_update() as data:
        reload()
        local = {key(r): r for r in data["records"]}
        for r in entries:
            validate(r)
            if not replace and key(r) in records() and r != records()[key(r)]:
                raise ValueError(
                    "A different combination with the same model and lens already exists."
                )
            local[key(r)] = r
        combined = dict(records())
        combined.update(local)
        for r in entries:
            group = [s for s in combined.values() if s["model"] == r["model"]]
            if len(group) > 1 and any(s["integrated"] for s in group):
                raise ValueError("An integrated model can have only one lens.")
        data["records"] = list(local.values())
        data["assets"].update(assets)
        data["archived"] = [
            pair
            for pair in data.get("archived", [])
            if tuple(pair) not in {key(r) for r in entries}
        ]


def manage(pair, action):
    with library_update() as data:
        archived = [tuple(p) for p in data.get("archived", [])]
        if action == "ARCHIVE" and pair not in archived:
            archived.append(pair)
        elif action == "RESTORE":
            archived = [p for p in archived if p != pair]
        elif action == "FACTORY":
            if pair not in {key(r) for r in builtin_records()}:
                raise ValueError("This combination has no factory revision.")
            data["records"] = [r for r in data["records"] if key(r) != pair]
            archived = [p for p in archived if p != pair]
        data["archived"] = [list(p) for p in archived]


def body_mesh(spec):
    return asset_mesh(spec["asset"])


def asset_mesh(name):
    # Reuse embedded data, including when reopening on another machine.
    for mesh in bpy.data.meshes:
        if mesh.get("projector_asset") == name:
            return mesh
    path = ASSETS / name
    if not path.is_file():
        # Unique temporary files keep simultaneous appends independent.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / name
            path.write_bytes(base64.b64decode(personal()["assets"][name]))
            return append_mesh(path, name)
    return append_mesh(path, name)


def append_mesh(path, name):
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        if not src.meshes:
            raise ValueError("The asset contains no mesh.")
        dst.meshes = [src.meshes[0]]
    mesh = dst.meshes[0]
    mesh["projector_asset"] = name
    return mesh


def install(obj, spec, mesh=None, *, wall_distance_mm=None, pose_is_optical=False):
    from . import projector as p

    mesh = mesh if mesh is not None else body_mesh(spec)
    previous = profile(obj)
    obj["projector_equipment_mesh"] = mesh
    s = obj.proj_settings
    obj[PROFILE] = json.dumps(spec, sort_keys=True)
    p._place_optical_camera(obj, spec, pose_is_optical=pose_is_optical)
    body = p.get_projector_body(obj) or p._ensure_default_body(obj)
    old = body.data
    body.data = mesh
    if "wall_table_mm" in spec:
        if wall_distance_mm is not None:
            s["wall_distance_mm"] = float(clamp(wall_distance_mm, wall_distance_range(spec)))
        elif not previous or "wall_table_mm" not in previous:
            s["wall_distance_mm"] = WALL_DISTANCE_REFERENCE_MM
    if old != mesh and old.users == 0:
        bpy.data.meshes.remove(old)
    s.body_type = "SELECTED_OBJECT"
    s.body_offset = (0, 0, 0)
    s.body_rotation = tuple(math.radians(a) for a in spec["rotation"])
    s.emitter_offset = (0, 0, 0)
    s.emitter_rotation = (0, 0, 0)
    s.use_custom_texture_res = False
    s.resolution = spec["resolution"]
    s.throw_ratio = (
        clamp(s.throw_ratio, spec["throw"]) if previous else spec["throw"][0]
    )
    h, v = (s.h_shift, s.v_shift) if previous else (0, 0)
    points = spec["region"]
    if not axis_range(points, 1, h)[0] <= v <= axis_range(points, 1, h)[1] or not min(
        p[0] for p in points
    ) <= h <= max(p[0] for p in points):
        # Find the closest boundary point in projected-image coordinates.
        w, height = map(int, spec["resolution"].split("x"))
        aspect = w / height
        best = None
        for a, b in zip(points, points[1:] + points[:1]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            length = (dx * aspect) ** 2 + dy**2
            t = (
                clamp(((h - a[0]) * dx * aspect**2 + (v - a[1]) * dy) / length, (0, 1))
                if length
                else 0
            )
            x, y = a[0] + t * dx, a[1] + t * dy
            candidate = (((h - x) * aspect) ** 2 + (v - y) ** 2, x, y)
            if best is None or candidate < best:
                best = candidate
        _, h, v = best
    s.h_shift = 0
    s.v_shift = 0
    s.h_shift = h
    s.v_shift = v
    constrain(s)
    if ("wall_table_mm" in spec and wall_distance_mm is None
            and previous and "wall_table_mm" in previous):
        p.update_wall_distance(s, None)
    p._refresh_projector_derived_state(obj)
