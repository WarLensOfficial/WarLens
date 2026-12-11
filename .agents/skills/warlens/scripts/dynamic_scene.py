"""Create an editable copy of a WarLens dynamic mission preset."""
import argparse
import csv
from pathlib import Path

import scene


ASSETS = scene.SKILL / "assets/dynamic"
PRESETS = {
    "finger-four": (
        "warlens_f16cm_finger_four_flight_v03", "WarLens F-16CM FINGER FOUR FLIGHT",
    ),
    "underpass": (
        "warlens_f16cm_finger_four_flight_v05", "WarLens F-16CM FINGER FOUR UNDERPASS",
    ),
    "jib": (
        "warlens_f16cm_finger_four_jib_v06", "WarLens F-16CM FINGER FOUR JIB",
    ),
    "onboard": (
        "warlens_f16cm_finger_four_onboard_v11", "WarLens F-16CM FINGER FOUR ONBOARD",
    ),
    "echelon-break": (
        "warlens_f16cm_echelon_left_break_ocean_v17", "WarLens F-16CM ECHELON BREAK",
    ),
}
LANGUAGES = "English French Italian German Spanish Russian Polish Czech Turkish Chinese Japanese Portuguese Vietnamese TChinese".split()


def create(args):
    name = scene.identifier(args.name, r"warlens_[a-z0-9_]{1,100}")
    baseline, title = PRESETS[args.preset]
    template = ASSETS / f"{args.preset}.blk"
    text = template.read_text(encoding="utf-8")
    original_id = f'name:t="{baseline}"'
    if text.count(original_id) != 1:
        raise ValueError(f"Unexpected mission ID in {template}")
    title = f"{title} [{name}]"
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    mission = output / f"{name}.blk"
    localization = output / f"usr_{name}.csv"
    mission.write_text(text.replace(original_id, f'name:t="{name}"'), encoding="utf-8")
    with localization.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, delimiter=";", lineterminator="\n")
        writer.writerow(["<ID|readonly|noverify>", *[f"<{lang}>" for lang in LANGUAGES], "<Comments>", "<max_chars>"])
        writer.writerow([f"missions/{name}", *([title] * len(LANGUAGES)), "", ""])
    scene.write_json(output / "scene.json", {
        "format_version": 1,
        "skill_version": "0.1.15",
        "name": name,
        "display_name": title,
        "parameters": {"preset": args.preset},
        "baseline": baseline,
        "baseline_sha256": scene.digest(template),
        "runtime_status": "awaiting_manual_verification",
        "files": {file.name: scene.digest(file) for file in (mission, localization)},
        "feedback": [],
    })
    scene.load_package(output)
    print(title)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preset", required=True, choices=PRESETS)
    parser.add_argument("--name", required=True)
    parser.add_argument("--output", type=Path, required=True)
    try:
        create(parser.parse_args())
    except (OSError, ValueError) as error:
        parser.exit(1, f"WarLens: {error}\n")


if __name__ == "__main__":
    main()
