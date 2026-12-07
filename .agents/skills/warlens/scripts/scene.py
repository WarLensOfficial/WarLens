"""WarLens 0.1.3: generate/install missions and record manual feedback. No game control."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sys

SKILL = Path(__file__).resolve().parents[1]
BASE = "warlens_f15ex_5000_right_v04"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def positive(value):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError("Value must be finite and positive")
    return number


def finite(value):
    number = float(value)
    if not math.isfinite(number):
        raise argparse.ArgumentTypeError("Camera components must be finite")
    return number


def identifier(value, pattern):
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise ValueError(f"Invalid identifier: {value!r}")
    return value


def create(args):
    name = identifier(args.name, r"warlens_[a-z0-9_]{1,100}")
    aircraft = identifier(args.aircraft, r"[a-z0-9_-]{1,100}")
    if args.fov >= 180:
        raise ValueError("FOV must be below 180 degrees")
    if (args.count, args.formation) not in ((1, "single"), (4, "diamond")):
        raise ValueError("Supported combinations: count=1/single or count=4/diamond")
    altitude = format(args.altitude, "g")
    camera_offset = args.camera_offset if args.camera_offset is not None else [0, 0, args.distance * (-1 if args.side == "right" else 1)]
    if not any(camera_offset):
        raise ValueError("Camera offset must not be the zero vector")
    offset = ", ".join(format(x, "g") for x in camera_offset)
    template = SKILL / "assets/side_camera.blk"
    text = template.read_text(encoding="utf-8")
    for old, new in {
        f'name:t="{BASE}"': f'name:t="{name}"',
        'unit_class:t="f_15ex"': f'unit_class:t="{aircraft}"',
        '[0, 5000, 0]': f'[0, {altitude}, 0]',
        'flat_offs:p3=0, 0, -45': f'flat_offs:p3={offset}',
        'constant_fov:r=40': f'constant_fov:r={args.fov:g}',
        'duration:r=12': f'duration:r={args.duration:g}',
        'speed:r=900': f'speed:r={args.speed:g}',
    }.items():
        if text.count(old) != 1:
            raise ValueError(f"Baseline template changed: {old}")
        text = text.replace(old, new)
    if args.count == 4:
        formation_replacements = {
            '      count:i=1': '      count:i=4\n      numInWing:i=4',
            '        row_distances:r=3': f'        row_distances:r={args.formation_spacing:g}',
            '        col_distances:r=3': f'        col_distances:r={args.formation_spacing:g}',
            '        task:t="FLY_WAYPOINT"': '        task:t="STAY_FROMATION"',
        }
        for old, new in formation_replacements.items():
            if text.count(old) != 1:
                raise ValueError(f"Formation template changed: {old}")
            text = text.replace(old, new)
    view = args.side.upper() if args.camera_offset is None else "OFFSET " + ",".join(format(x, "g") for x in camera_offset)
    group_label = " 4x DIAMOND" if args.count == 4 else ""
    title = f"WarLens {aircraft}{group_label} {altitude}m {view} [{name}]"
    languages = "English French Italian German Spanish Russian Polish Czech Turkish Chinese Japanese Portuguese Vietnamese TChinese".split()
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, delimiter=";", lineterminator="\n")
    writer.writerow(["<ID|readonly|noverify>", *[f"<{x}>" for x in languages], "<Comments>", "<max_chars>"])
    writer.writerow([f"missions/{name}", *([title] * len(languages)), "", ""])
    writer.writerow([f"missions/{name}/objective", *(["WarLens side camera experiment"] * len(languages)), "", ""])
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    mission, localization = output / f"{name}.blk", output / f"usr_{name}.csv"
    mission.write_text(text, encoding="utf-8")
    localization.write_text(buffer.getvalue(), encoding="utf-8-sig")
    match = args.count == 1 and (aircraft, args.altitude, list(camera_offset), args.fov, args.duration, args.speed) == ("f_15ex", 5000, [0, 0, -45], 40, 12, 900)
    manifest = {
        "format_version": 1, "skill_version": "0.1.3", "name": name, "display_name": title,
        "parameters": {"aircraft": aircraft, "initial_altitude_m": args.altitude,
                       "side": args.side if args.camera_offset is None else "custom_unverified",
                       "camera_offset_parameter": list(camera_offset), "speed_parameter": args.speed,
                       "count": args.count, "formation": args.formation,
                       "flight_task": "STAY_FROMATION" if args.count == 4 else "FLY_WAYPOINT",
                       "formation_spacing_parameter": args.formation_spacing if args.count > 1 else None,
                       "fov_parameter": args.fov, "duration_parameter": args.duration},
        "baseline": BASE, "matches_accepted_parameters": match, "baseline_sha256": digest(template),
        "runtime_status": "awaiting_manual_verification",
        "files": {p.name: digest(p) for p in (mission, localization)}, "feedback": [],
    }
    write_json(output / "scene.json", manifest)
    print(json.dumps({"package": str(output), "display_name": title, "runtime_status": manifest["runtime_status"]}, ensure_ascii=False))


def load_package(directory):
    directory = directory.resolve()
    manifest = json.loads((directory / "scene.json").read_text(encoding="utf-8"))
    if manifest.get("format_version") != 1:
        raise ValueError("Unsupported package format")
    name = identifier(manifest["name"], r"warlens_[a-z0-9_]{1,100}")
    if set(manifest["files"]) != {f"{name}.blk", f"usr_{name}.csv"}:
        raise ValueError("Package must contain only the expected mission and localization filenames")
    for filename, expected in manifest["files"].items():
        path = (directory / filename).resolve()
        if path.parent != directory or digest(path) != expected:
            raise ValueError(f"Package changed or escapes its directory: {filename}")
    return directory, manifest


def install(args):
    directory, manifest = load_package(args.package)
    game = args.game_root.resolve()
    if not (game / "win64/aces.exe").is_file():
        raise ValueError("Not a War Thunder installation: win64/aces.exe missing")
    target = (game / "UserMissions").resolve()
    if target.parent != game:
        raise ValueError("UserMissions must resolve directly inside the game directory")
    destinations = [target / name for name in manifest["files"]]
    if any(path.exists() for path in destinations):
        raise FileExistsError("Name already installed; create a new name instead of overwriting")
    target.mkdir(exist_ok=True)
    created = []
    try:
        for destination in destinations:
            content = (directory / destination.name).read_bytes()
            if hashlib.sha256(content).hexdigest() != manifest["files"][destination.name]:
                raise ValueError("Package changed during installation")
            with destination.open("xb") as stream:
                created.append(destination)
                stream.write(content)
            if digest(destination) != manifest["files"][destination.name]:
                raise ValueError("Installed file hash differs")
        write_json(directory / "installation.json", {
            "game_root": str(game), "installed_utc": datetime.now(timezone.utc).isoformat(),
            "files": {str(p): digest(p) for p in destinations},
        })
    except Exception:
        # Roll back only files exclusively created by this attempt.
        for path in reversed(created):
            path.unlink()
        raise
    print(json.dumps({"installed": [str(p) for p in destinations], "display_name": manifest["display_name"]}, ensure_ascii=False))


def record(args):
    directory, manifest = load_package(args.package)
    if not args.note.strip():
        raise ValueError("Feedback needs the user's observation or confirmation")
    manifest["feedback"].append({"recorded_utc": datetime.now(timezone.utc).isoformat(), "result": args.result, "note": args.note})
    manifest["runtime_status"] = {"pass": "user_confirmed_pass", "partial": "user_reported_partial", "fail": "user_reported_fail"}[args.result]
    write_json(directory / "scene.json", manifest)
    print(manifest["runtime_status"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("create")
    build.add_argument("--name", required=True)
    build.add_argument("--output", required=True, type=Path)
    build.add_argument("--aircraft", default="f_15ex")
    build.add_argument("--altitude", type=positive, default=5000)
    build.add_argument("--side", choices=["right", "left"], default="right")
    build.add_argument("--distance", type=positive, default=45)
    build.add_argument("--camera-offset", nargs=3, type=finite, metavar=("X", "Y", "Z"), help="Explicit flat_offs vector; overrides --side/--distance. Non-side axes need runtime calibration.")
    build.add_argument("--speed", type=positive, default=900, help="CDK speed parameter, not a guaranteed measured airspeed")
    build.add_argument("--fov", type=positive, default=40)
    build.add_argument("--duration", type=positive, default=12)
    build.add_argument("--count", type=int, choices=[1, 4], default=1)
    build.add_argument("--formation", choices=["single", "diamond"], default="single")
    build.add_argument("--formation-spacing", type=positive, default=1.5, help="Native row/column spacing parameter, not a verified distance in meters")
    build.set_defaults(run=create)
    deployment = commands.add_parser("install")
    deployment.add_argument("package", type=Path)
    deployment.add_argument("--game-root", required=True, type=Path)
    deployment.set_defaults(run=install)
    feedback = commands.add_parser("record")
    feedback.add_argument("package", type=Path)
    feedback.add_argument("--result", required=True, choices=["pass", "partial", "fail"])
    feedback.add_argument("--note", required=True)
    feedback.set_defaults(run=record)
    args = parser.parse_args()
    try:
        args.run(args)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"WarLens: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
