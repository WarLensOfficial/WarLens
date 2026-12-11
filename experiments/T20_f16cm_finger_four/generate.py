"""Build the T20 four-aircraft formation trial from the WarLens camera baseline."""
import argparse
from contextlib import redirect_stdout
import csv
import io
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/skills/warlens/scripts"))
import scene

REVISIONS = {
    "v01": {"spacing": 3, "camera": [-135, 110, 155], "fov": 50},
    "v02": {"spacing": 1.5, "camera": [-195, 160, 225], "fov": 58},
    "v03": {"camera": [-105, 110, 140], "fov": 50},
    "v04": {"camera": [-105, 110, 140], "fov": 50},
    "v05": {"camera": [-29, -190, 202], "fov": 62},
}
AIRCRAFT = "f_16c_block_50"
ALTITUDE = 5000
SPEED = 800
DURATION = 12
COURSE_X = 12000
FLIGHT_SLOTS = {
    "warlens_t20_lead": (0, 0),
    "warlens_t20_left": (-42, 42),
    "warlens_t20_right": (-54, -44),
    "warlens_t20_outer": (-96, -86),
}
CAMERA_TARGET = "warlens_t20_right"
DUAL_TARGETS = ("warlens_t20_lead", "warlens_t20_outer")
CROSSING_AIM = (6, 0, 22)
CROSSING_VELOCITY = (0, 0, -30)
OBSERVER = (-4500, ALTITUDE - 1000, 3500)


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Unexpected baseline content: {old}")
    return text.replace(old, new)


def build_parallel_flight(text):
    unit_start = text.index("  armada{\n")
    unit_end = text.index("\n  }\n}", unit_start) + len("\n  }")
    template = text[unit_start:unit_end]
    observer = replace_once(template, f"[0, {ALTITUDE}, 0]", f"[{', '.join(map(str, OBSERVER))}]")
    units = [observer]
    conditions = []
    routes = []
    points = []
    template = replace_once(template, "player:b=yes", "player:b=no")
    for name, (x, z) in FLIGHT_SLOTS.items():
        point = f"{name}_end"
        unit = replace_once(template, 'name:t="armada_01"', f'name:t="{name}"')
        units.append(replace_once(unit, f"[0, {ALTITUDE}, 0]", f"[{x}, {ALTITUDE}, {z}]"))
        conditions.append(f'''      unitWhenStatus{{
        object:t="{name}"
        object_type:t="isAlive"
        check_objects:t="all"
      }}''')
        routes.append(f'''      unitMoveTo{{
        object:t="{name}"
        target:t="{point}"
        target_type:t="any"
        move_type:t="move"
        speed:r={SPEED}
      }}''')
        points.append(f'''  {point}{{
    type:t="Point"
    tm:m=[[1, 0, 0] [0, 1, 0] [0, 0, 1] [{x + COURSE_X}, {ALTITUDE}, {z}]]
    props{{}}
  }}''')

    text = text[:unit_start] + "\n\n".join(units) + text[unit_end:]
    start = text.index("      unitWhenStatus{")
    end = text.index("\n    }\n    actions{", start)
    text = text[:start] + "\n".join(conditions) + text[end:]
    text = replace_once(text, "periodicEvent{ time:r=1 }", "periodicEvent{ time:r=0.05 }")
    text = replace_once(text, "      missionStartCutscene{", "\n".join(routes) + "\n      missionStartCutscene{")
    for field in ("target", "second_target"):
        text = replace_once(text, f'        {field}:t="armada_01"', f'        {field}:t="{CAMERA_TARGET}"')
    return replace_once(text, "areas{\n}", "areas{\n" + "\n".join(points) + "\n}")


def generate(output_root, revision):
    settings = REVISIONS[revision]
    parallel = revision in ("v03", "v04", "v05")
    dual_camera = revision == "v04"
    crossing_camera = revision == "v05"
    name = f"warlens_f16cm_finger_four_flight_{revision}"
    title = (
        "WarLens F-16CM FINGER FOUR UNDERPASS v05"
        if crossing_camera else f"WarLens F-16CM FINGER FOUR FLIGHT {revision}"
    )
    output_root = output_root.resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    output = output_root / name
    if output.exists():
        raise FileExistsError(output)
    with TemporaryDirectory(prefix="warlens_t20_", dir=output_root) as staging:
        package = Path(staging) / name
        with redirect_stdout(io.StringIO()):
            scene.create(argparse.Namespace(
                name=name, aircraft=AIRCRAFT, output=package, count=1 if parallel else 4,
                formation="single" if parallel else "diamond",
                formation_spacing=settings.get("spacing"), altitude=ALTITUDE,
                speed=SPEED, camera_offset=settings["camera"], fov=settings["fov"], duration=DURATION,
            ))
        package, manifest = scene.load_package(package)
        mission = package / f"{name}.blk"
        localization = package / f"usr_{name}.csv"
        text = mission.read_text(encoding="utf-8")
        text = replace_once(text, 'attack_type:t="fire_at_will"', 'attack_type:t="hold_fire"')
        grouped_changes = (
            ('wing_formation:t="Diamond"', 'wing_formation:t="Finger"'),
            ('super_formation:t="Diamond"', 'super_formation:t="Finger"'),
            ('      missionStartCutscene{', f'''      unitMoveTo{{
        object:t="armada_01"
        target:t="warlens_t20_course_end"
        target_type:t="any"
        move_type:t="move"
        speed:r={SPEED}
        shouldKeepAirFormation:b=yes
      }}
      missionStartCutscene{{'''),
            ('areas{\n}', f'''areas{{
  warlens_t20_course_end{{
    type:t="Point"
    tm:m=[[1, 0, 0] [0, 1, 0] [0, 0, 1] [{COURSE_X}, {ALTITUDE}, 0]]
    props{{}}
  }}
}}'''),
        )
        if parallel:
            text = build_parallel_flight(text)
        else:
            for old, new in grouped_changes:
                text = replace_once(text, old, new)
        if dual_camera:
            text = replace_once(text, '        camera_type:t="flat"', '        camera_type:t="two_obj"')
            for field, target in zip(("target", "second_target"), DUAL_TARGETS):
                text = replace_once(text, f'        {field}:t="{CAMERA_TARGET}"', f'        {field}:t="{target}"')
            offset = ", ".join(map(str, settings["camera"]))
            text = replace_once(text, f'        flat_offs:p3={offset}\n', "")
            text = replace_once(text, f'        constant_fov:r={settings["fov"]}\n', "")
        if crossing_camera:
            eye = ", ".join(map(str, settings["camera"]))
            aim = ", ".join(map(str, CROSSING_AIM))
            velocity = ", ".join(map(str, CROSSING_VELOCITY))
            text = replace_once(
                text,
                f'        camera_type:t="flat"\n        flat_offs:p3={eye}',
                f'''        camera_type:t="flat_linear"
        linear_relative:b=yes
        linear_eye:p3={eye}
        linear_at:p3={aim}
        linear_eye_vel:p3={velocity}
        linear_at_vel:p3=0, 0, 0
        linear_eye_accel:r=0
        linear_at_accel:r=0''',
            )
        mission.write_text(text, encoding="utf-8")

        rows = list(csv.reader(localization.read_text(encoding="utf-8-sig").splitlines(), delimiter=";"))
        rows[1][1:-2] = [title] * (len(rows[1]) - 3)
        rows[2][1:-2] = ["Observe four F-16CMs in formation."] * (len(rows[2]) - 3)
        buffer = io.StringIO(newline="")
        csv.writer(buffer, delimiter=";", lineterminator="\n").writerows(rows)
        localization.write_text(buffer.getvalue(), encoding="utf-8-sig")

        manifest["display_name"] = title
        manifest["parameters"].update({
            "formation": "finger_four",
            "map": "Britain",
            "environment": "Day",
            "weather": "good",
            "time_speed": 1,
            "movement_action": "unitMoveTo",
        })
        if parallel:
            manifest["parameters"].update({
                "count": len(FLIGHT_SLOTS),
                "flight_slots_world_m": {slot: [x, ALTITUDE, z] for slot, (x, z) in FLIGHT_SLOTS.items()},
                "course_displacement_m": [COURSE_X, 0, 0],
                "camera_target": CAMERA_TARGET,
                "observer_spawn_world_m": OBSERVER,
            })
        else:
            manifest["parameters"].update({
                "course_end_world_m": [COURSE_X, ALTITUDE, 0],
                "should_keep_air_formation": True,
            })
        if dual_camera:
            for key in ("camera_target", "side", "camera_offset_parameter", "fov_parameter"):
                del manifest["parameters"][key]
            manifest["parameters"].update({
                "camera_mode": "two_obj",
                "camera_targets": DUAL_TARGETS,
            })
        if crossing_camera:
            for key in ("side", "camera_offset_parameter"):
                del manifest["parameters"][key]
            manifest["parameters"].update({
                "camera_mode": "flat_linear",
                "camera_relative": True,
                "camera_eye_start_parameter": settings["camera"],
                "camera_eye_velocity_parameter": CROSSING_VELOCITY,
                "camera_aim_parameter": CROSSING_AIM,
            })
        manifest["files"] = {file.name: scene.digest(file) for file in (mission, localization)}
        scene.write_json(package / "scene.json", manifest)
        scene.load_package(package)
        package.rename(output)
    print(f"Generated {title} in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, default=ROOT / "outputs")
    parser.add_argument("--revision", choices=REVISIONS, default="v01")
    args = parser.parse_args()
    generate(args.output_root, args.revision)
