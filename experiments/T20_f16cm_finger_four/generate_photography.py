"""Generate three camera tests from the accepted T20 v05 formation."""
import argparse
from contextlib import redirect_stdout
import csv
from copy import deepcopy
import io
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from generate import (
    CAMERA_TARGET, CROSSING_AIM, DURATION, OBSERVER, ROOT, generate, replace_once, scene,
)

BASE = "warlens_f16cm_finger_four_flight_v05"
SHOTS = {
    "jib": ("v06", "JIB"),
    "orbit": ("v07", "ORBIT"),
    "onboard": ("v08", "ONBOARD"),
}
FOLLOWUP_SHOTS = {"orbit": "v09", "onboard": "v11"}
ORBIT_RADIUS = 220
ORBIT_HEIGHT = 85
ORBIT_ANGLES = (120, 90, 60, 30, 0)
PHOTO_PLANE = (-265, 4965, -22)
PHOTO_UNIT = "warlens_t20_photo_plane"
PHOTO_EYE = (1, 2.5, 6.5)
PHOTO_AIM = (201, 2.5, 6.5)
BANK_TEST_EYE = (-15, 5, 8.5)
BANK_TEST_AIM = (185, 31, -1.5)
BANK_TEST_TIME = 4
BANK_TEST_POINT = (5235, 4965, 678)


def blk_vector(values):
    return ", ".join(f"{value:.6f}".rstrip("0").rstrip(".") for value in values)


def linear_camera(template, eye, velocity, fov, seconds, reset=True):
    for original, replacement in (
        ("linear_eye:p3=-29, -190, 202", f"linear_eye:p3={blk_vector(eye)}"),
        ("linear_eye_vel:p3=0, 0, -30", f"linear_eye_vel:p3={blk_vector(velocity)}"),
        ("constant_fov:r=62", f"constant_fov:r={fov:g}"),
        ("duration:r=12", f"duration:r={seconds:g}"),
        ("resetCamera:b=yes", f"resetCamera:b={'yes' if reset else 'no'}"),
    ):
        template = replace_once(template, original, replacement)
    return template


def photo_course(speed, point):
    return f'''      unitMoveTo{{
        object:t="{PHOTO_UNIT}"
        target:t="{PHOTO_UNIT}_{point}"
        target_type:t="any"
        move_type:t="move"
        speed:r={speed:g}
      }}'''


def add_photography_aircraft(text, displacement, *, bank_test=False):
    unit_start = text.index("  armada{\n")
    unit_end = text.index("\n  }\n\n", unit_start) + len("\n  }")
    photographer = text[unit_start:unit_end]
    photographer = replace_once(photographer, 'name:t="armada_01"', f'name:t="{PHOTO_UNIT}"')
    photographer = replace_once(photographer, "player:b=yes", "player:b=no")
    photographer = replace_once(photographer, f"[{blk_vector(OBSERVER)}]", f"[{blk_vector(PHOTO_PLANE)}]")
    text = text[:unit_end] + "\n\n" + photographer + text[unit_end:]

    endpoint = (PHOTO_PLANE[0] + displacement, *PHOTO_PLANE[1:])
    points = {"end": endpoint}
    if bank_test:
        points["bank_test"] = BANK_TEST_POINT
    course_points = "\n".join(f'''  {PHOTO_UNIT}_{point}{{
    type:t="Point"
    tm:m=[[1, 0, 0] [0, 1, 0] [0, 0, 1] [{blk_vector(position)}]]
    props{{}}
  }}''' for point, position in points.items())
    return replace_once(text, "areas{", "areas{\n" + course_points)


def generate_shot(shot, base_mission, base_manifest, base_csv, output_root, *, first_trials=False, revision=None):
    initial_revision, label = SHOTS[shot]
    revision = revision or (initial_revision if first_trials else FOLLOWUP_SHOTS.get(shot, initial_revision))
    bank_test = revision == "v11"
    name = f"warlens_f16cm_finger_four_{shot}_{revision}"
    title = f"WarLens F-16CM FINGER FOUR {label} {revision}"
    text = replace_once(base_mission, f'name:t="{BASE}"', f'name:t="{name}"')
    start = text.index("      missionStartCutscene{")
    end = text.index("\n      }", start) + len("\n      }")
    template = text[start:end]
    manifest = deepcopy(base_manifest)
    old_params = manifest["parameters"]
    params = {key: value for key, value in old_params.items() if not key.startswith("camera_")}
    manifest.update(
        name=name, display_name=title, baseline=BASE,
        baseline_sha256=base_manifest["files"][f"{BASE}.blk"], parameters=params,
    )

    if shot == "jib":
        eye = (-119, -125, 207)
        velocity = (0, 23, 0)
        camera = linear_camera(template, eye, velocity, 55, DURATION)
        params.update(
            camera_mode="flat_linear", camera_target=CAMERA_TARGET, camera_relative=True,
            camera_eye_start_parameter=eye, camera_eye_velocity_parameter=velocity,
            camera_aim_parameter=CROSSING_AIM, fov_parameter=55,
        )
    elif shot == "orbit":
        points = [
            (
                CROSSING_AIM[0] + ORBIT_RADIUS * math.cos(math.radians(angle)),
                ORBIT_HEIGHT,
                CROSSING_AIM[2] + ORBIT_RADIUS * math.sin(math.radians(angle)),
            )
            for angle in ORBIT_ANGLES
        ]
        seconds = DURATION / (len(points) - 1)
        actions = []
        for index, (origin, destination) in enumerate(zip(points, points[1:])):
            velocity = [(last - first) / seconds for first, last in zip(origin, destination)]
            last_segment = index == len(points) - 2
            actions.append(linear_camera(
                template, origin, velocity, 54, seconds, reset=last_segment or not first_trials,
            ))
            if not last_segment:
                actions.append(f"      wait{{ time:r={seconds:g} }}")
        camera = "\n".join(actions)
        params.update(
            camera_mode="flat_linear", camera_target=CAMERA_TARGET, camera_relative=True,
            camera_aim_parameter=CROSSING_AIM, fov_parameter=54,
            camera_orbit_radius_m=ORBIT_RADIUS, camera_orbit_angles_deg=ORBIT_ANGLES,
            camera_orbit_eye_points=points, camera_segment_seconds=seconds,
        )
        if not first_trials:
            params["camera_reset_each_segment"] = True
    elif first_trials:
        camera = '''      wait{ time:r=0.35 }
      playerEmulateShortcut{
        control:t="ID_CAMERA_FPS"
        holdTime:r=0.1
      }'''
        params.pop("duration_parameter")
        params.pop("fov_parameter")
        params.update(camera_mode="player_cockpit", observer_spawn_world_m=PHOTO_PLANE)
    else:
        eye, aim, fov = (BANK_TEST_EYE, BANK_TEST_AIM, 70) if bank_test else (PHOTO_EYE, PHOTO_AIM, 60)
        camera = linear_camera(template, eye, (0, 0, 0), fov, DURATION)
        for field in ("target", "second_target"):
            camera = replace_once(camera, f'        {field}:t="{CAMERA_TARGET}"', f'        {field}:t="{PHOTO_UNIT}"')
        camera = replace_once(camera, f"linear_at:p3={blk_vector(CROSSING_AIM)}", f"linear_at:p3={blk_vector(aim)}")
        speed = old_params["speed_parameter"]
        camera = photo_course(speed, "end") + "\n" + camera
        params.update(
            camera_mode="flat_linear", camera_target=PHOTO_UNIT, camera_relative=True,
            camera_eye_start_parameter=eye, camera_aim_parameter=aim,
            camera_eye_velocity_parameter=(0, 0, 0), camera_aircraft_spawn_world_m=PHOTO_PLANE,
            fov_parameter=fov,
        )
        if bank_test:
            camera += f"\n      wait{{ time:r={BANK_TEST_TIME:g} }}\n" + photo_course(speed, "bank_test")
            params.update(camera_aircraft_turn_after_s=BANK_TEST_TIME, camera_aircraft_turn_target_world_m=BANK_TEST_POINT)

    text = text[:start] + camera + text[end:]
    if shot == "onboard":
        if first_trials:
            text = replace_once(text, f"[{blk_vector(OBSERVER)}]", f"[{blk_vector(PHOTO_PLANE)}]")
        else:
            # Require the photography aircraft to exist before starting its camera.
            text = replace_once(text, "    }\n    actions{", f'''      unitWhenStatus{{
        object:t="{PHOTO_UNIT}"
        object_type:t="isAlive"
        check_objects:t="all"
      }}
    }}
    actions{{''')
            text = add_photography_aircraft(text, old_params["course_displacement_m"][0], bank_test=bank_test)

    rows = list(csv.reader(io.StringIO(base_csv), delimiter=";"))
    rows[1][0] = f"missions/{name}"
    rows[1][1:-2] = [title] * (len(rows[1]) - 3)
    rows[2][0] = f"missions/{name}/objective"
    localization_text = io.StringIO(newline="")
    csv.writer(localization_text, delimiter=";", lineterminator="\n").writerows(rows)

    output = output_root / name
    if output.exists():
        raise FileExistsError(output)
    with TemporaryDirectory(prefix="warlens_t20_camera_", dir=output_root) as staging:
        package = Path(staging) / name
        package.mkdir()
        mission = package / f"{name}.blk"
        localization = package / f"usr_{name}.csv"
        mission.write_text(text, encoding="utf-8")
        localization.write_text(localization_text.getvalue(), encoding="utf-8-sig")
        manifest["files"] = {path.name: scene.digest(path) for path in (mission, localization)}
        scene.write_json(package / "scene.json", manifest)
        scene.load_package(package)
        package.rename(output)
    print(f"Generated {title} in {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shot", choices=(*SHOTS, "all"), default="all")
    parser.add_argument("--output-root", type=Path, default=ROOT / "outputs")
    parser.add_argument("--first-trials", action="store_true", help="Reproduce the original v07 and v08 trials")
    parser.add_argument("--revision", choices=["v10"], help="Reproduce the previous onboard trial")
    args = parser.parse_args()
    if args.revision and (args.shot != "onboard" or args.first_trials):
        parser.error("--revision v10 requires --shot onboard without --first-trials")
    output_root = args.output_root.resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="warlens_t20_camera_base_", dir=output_root) as staging:
        with redirect_stdout(io.StringIO()):
            generate(Path(staging), "v05")
        package, manifest = scene.load_package(Path(staging) / BASE)
        text = (package / f"{BASE}.blk").read_text(encoding="utf-8")
        localization = (package / f"usr_{BASE}.csv").read_text(encoding="utf-8-sig")
        shots = SHOTS if args.first_trials else FOLLOWUP_SHOTS
        for shot in shots if args.shot == "all" else (args.shot,):
            generate_shot(
                shot, text, manifest, localization, output_root,
                first_trials=args.first_trials, revision=args.revision,
            )


if __name__ == "__main__":
    main()
