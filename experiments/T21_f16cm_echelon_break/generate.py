"""Stage a four-aircraft display break in one continuous camera shot."""
import argparse
from contextlib import redirect_stdout
import csv
import io
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/T20_f16cm_finger_four"))
from generate_photography import (
    BANK_TEST_AIM, BANK_TEST_EYE, BANK_TEST_POINT, BANK_TEST_TIME, BASE,
    PHOTO_PLANE, PHOTO_UNIT, blk_vector, generate, generate_shot, photo_course,
    replace_once, scene,
)
from generate import ALTITUDE, COURSE_X, FLIGHT_SLOTS, SPEED

NAME = "warlens_f16cm_echelon_left_break_v01"
TITLE = "WarLens F-16CM ECHELON LEFT BREAK v01"
OCEAN_NAME = "warlens_f16cm_echelon_left_break_ocean_v02"
OCEAN_TITLE = "WarLens F-16CM ECHELON OCEAN BREAK v02"
STABLE_NAME = "warlens_f16cm_echelon_left_break_ocean_v03"
STABLE_TITLE = "WarLens F-16CM ECHELON OCEAN BREAK v03"
CLOSE_NAME = "warlens_f16cm_echelon_left_break_ocean_v04"
CLOSE_TITLE = "WarLens F-16CM ECHELON OCEAN BREAK v04"
GUIDED_NAME = "warlens_f16cm_echelon_left_break_ocean_v05"
GUIDED_TITLE = "WarLens F-16CM ECHELON OCEAN BREAK v05"
DIRECT_NAME = "warlens_f16cm_echelon_left_break_ocean_v06"
DIRECT_TITLE = "WarLens F-16CM ECHELON OCEAN BREAK v06"
TIGHT_TURN_NAME = "warlens_f16cm_echelon_left_break_ocean_v07"
TIGHT_TURN_TITLE = "WarLens F-16CM ECHELON OCEAN BREAK v07"
BANK_ASSIST_NAME = "warlens_f16cm_echelon_left_break_ocean_v08"
BANK_ASSIST_TITLE = "WarLens F-16CM ECHELON OCEAN BREAK v08"
ROLL_PROBE_NAME = "warlens_f16cm_echelon_left_break_ocean_v09"
ROLL_PROBE_TITLE = "WarLens F-16CM ECHELON ROLL CHECK v09"
FULL_TURN_NAME = "warlens_f16cm_echelon_left_break_ocean_v10"
FULL_TURN_TITLE = "WarLens F-16CM ECHELON FULL PULL v10"
BLENDED_TURN_NAME = "warlens_f16cm_echelon_left_break_ocean_v11"
BLENDED_TURN_TITLE = "WarLens F-16CM ECHELON BLENDED PULL v11"
LONG_PULL_NAME = "warlens_f16cm_echelon_left_break_ocean_v12"
LONG_PULL_TITLE = "WarLens F-16CM ECHELON LONG PULL v12"
SCRIPTED_NAME = "warlens_f16cm_echelon_left_break_ocean_v13"
SCRIPTED_TITLE = "WarLens F-16CM ECHELON SCRIPTED TURN v13"
LIMITED_BANK_NAME = "warlens_f16cm_echelon_left_break_ocean_v14"
LIMITED_BANK_TITLE = "WarLens F-16CM ECHELON LIMITED BANK v14"
EASED_BANK_NAME = "warlens_f16cm_echelon_left_break_ocean_v15"
EASED_BANK_TITLE = "WarLens F-16CM ECHELON SOFT ROLL STOP v15"
SOFT_ROLLOUT_NAME = "warlens_f16cm_echelon_left_break_ocean_v16"
SOFT_ROLLOUT_TITLE = "WarLens F-16CM ECHELON SOFT ROLLOUT v16"
SLOW_BANK_STOP_NAME = "warlens_f16cm_echelon_left_break_ocean_v17"
SLOW_BANK_STOP_TITLE = "WarLens F-16CM ECHELON SLOW BANK STOP v17"
CAMERA_BASE = "warlens_f16cm_finger_four_onboard_v11"
FORMATION = {
    "warlens_t21_slot_01": (0, 5000, -48),
    "warlens_t21_slot_02": (-42, 5022, -8),
    "warlens_t21_slot_03": (-84, 5044, 32),
    "warlens_t21_slot_04": (-126, 5066, 72),
}
CAMERA_PLANE = "warlens_t21_camera_plane"
CAMERA_SPAWN = (-115, 4950, -310)
CAMERA_EYE = (0, 5, 9)
CAMERA_AIM = (52, 83, 322)
FOV = 60
INTERVAL = 4
DURATION = 22
OCEAN_FORMATION = dict(zip(FORMATION, (
    (0, 850, -33),
    (-12, 852, -11),
    (-24, 854, 11),
    (-36, 856, 33),
)))
OCEAN_CAMERA_SPAWN = (-66, 873, -101)
OCEAN_CAMERA_EYE = (0, 5, 9)
OCEAN_CAMERA_AIM = (48, -20, 101)
OCEAN_SPEED = 648
OCEAN_DURATION = 34
OCEAN_FOV = 52
OCEAN_OUTBOUND_DISTANCE = 9000
STABLE_FORMATION = {unit: (x, y - 3650, z) for unit, (x, y, z) in FORMATION.items()}
STABLE_CAMERA_SPAWN = (-144, 1423, -175)
STABLE_CAMERA_AIM = (81, -40, 187)
STABLE_DURATION = 38
STABLE_FOV = 58
STABLE_FIRST_CUE = 8
CLOSE_FORMATION = dict(zip(FORMATION, (
    (-10, 1358, -40),
    (-45, 1375, -5),
    (-80, 1392, 30),
    (-115, 1409, 65),
)))
CLOSE_BREAK_SPEED = 740
TIGHT_TURN_SPEED = 660
BANK_ASSIST_INPUT = -0.32
BANK_ASSIST_SECONDS = 0.65
ROLL_PROBE_INPUT = -0.72
ROLL_PROBE_SECONDS = 1.25
ROLL_PROBE_THRESHOLD = -0.65
ROLL_PROBE_TRIGGER = "warlens_t21_check_first_aileron"
ROLL_PROBE_HINT = "hints/warlens_t21_aileron_detected"
FULL_ROLL_SECONDS = 1
FULL_PULL_SECONDS = 3.6
BLENDED_TURN_INPUTS = (
    (0, -0.9, 0),
    (0.45, -0.75, 0.25),
    (0.80, -0.45, 0.55),
    (1.15, -0.15, 0.80),
    (1.50, 0, 1),
    (2.95, 0, 0.70),
    (3.40, 0, 0.35),
    (3.85, 0, 0.12),
)
BLENDED_TURN_RELEASE = 4.25
LONG_PULL_EXTEND_SECONDS = 2.5
LONG_PULL_INPUTS = (
    *BLENDED_TURN_INPUTS[:4],
    (1.50, -0.045, 1),
    *((time + LONG_PULL_EXTEND_SECONDS, ailerons, elevator)
      for time, ailerons, elevator in BLENDED_TURN_INPUTS[5:]),
)
LONG_PULL_RELEASE = BLENDED_TURN_RELEASE + LONG_PULL_EXTEND_SECONDS
SCRIPTED_TURN_INPUTS = (
    *LONG_PULL_INPUTS[:5],
    (5.45, 0.15, 0.70),
    (5.90, 0.52, 0.45),
    (6.45, 0.52, 0.22),
    (7.05, 0.20, 0.12),
    (7.50, 0, 0.06),
)
SCRIPTED_THROTTLE = 1
LIMITED_BANK_INPUTS = (
    (0, -0.82, 0),
    (0.45, -0.62, 0.25),
    (0.80, -0.32, 0.55),
    (0.95, 0, 0.55),
    (1.15, 0, 0.80),
    (1.50, 0, 1),
    (5.45, 0.12, 0.70),
    (5.90, 0.39, 0.45),
    (6.45, 0.39, 0.22),
    (7.05, 0.15, 0.12),
    (7.50, 0, 0.06),
)
EASED_BANK_INPUTS = (
    *LIMITED_BANK_INPUTS[:2],
    # Paired taper samples preserve the v14 input integral across this interval.
    (0.80, -0.314, 0.55),
    (0.85, -0.270, 0.55),
    (0.90, -0.200, 0.55),
    (0.95, -0.120, 0.55),
    (1.00, -0.050, 0.55),
    (1.05, -0.006, 0.55),
    (1.10, 0, 0.55),
    *LIMITED_BANK_INPUTS[4:],
)
SOFT_ROLLOUT_FACTOR = 0.55
SOFT_ROLLOUT_INPUTS = tuple(
    (time, round(ailerons * SOFT_ROLLOUT_FACTOR, 4) if ailerons > 0 else ailerons, elevator)
    for time, ailerons, elevator in EASED_BANK_INPUTS
)
SLOW_BANK_STOP_INPUTS = (
    *EASED_BANK_INPUTS[:2],
    (0.80, -0.250, 0.55),
    (0.85, -0.190, 0.55),
    (0.90, -0.145, 0.55),
    (0.95, -0.115, 0.55),
    (1.00, -0.090, 0.55),
    (1.05, -0.065, 0.55),
    (1.10, -0.045, 0.55),
    (1.15, -0.030, 0.80),
    (1.20, -0.018, 0.80),
    (1.25, -0.009, 0.80),
    (1.30, -0.003, 0.80),
    (1.35, 0, 0.80),
    *(step for step in EASED_BANK_INPUTS if step[0] >= 1.50),
)
CLOSE_OUTBOUND_DISTANCE = 6500
TURN_GUIDANCE = ((0, 55), (3, 80), (6, 90))
TURN_LOOKAHEAD = 6500


def position_matrix(position):
    return f"tm:m=[[1, 0, 0] [0, 1, 0] [0, 0, 1] [{blk_vector(position)}]]"


def move_to(unit, point, speed):
    return f'''      unitMoveTo{{
        object:t="{unit}"
        target:t="{point}"
        target_type:t="any"
        move_type:t="move"
        speed:r={speed}
      }}'''


def point_block(name, position):
    return f'''  {name}{{
    type:t="Point"
    {position_matrix(position)}
    props{{}}
  }}'''


def control_input(unit, control, value, *, force):
    return f'''      unitSetControls{{
        objects:t="{unit}"
        controls:t="{control}"
        value:r={value:g}
        force:b={"yes" if force else "no"}
      }}'''


def timed_actions(events):
    actions = []
    elapsed = 0
    for timestamp, action in sorted(events, key=lambda event: event[0]):
        if timestamp > elapsed:
            actions.append(f"      wait{{ time:r={timestamp - elapsed:g} }}")
        actions.append(action)
        elapsed = timestamp
    return actions


def full_turn_actions(schedule, speed):
    events = []
    for departure in schedule:
        unit = departure["aircraft"]
        cue = departure["command_at_s"]
        pull = cue + FULL_ROLL_SECONDS
        release = pull + FULL_PULL_SECONDS
        events.extend((
            (cue, move_to(unit, f"{unit}_left_break", speed)),
            (cue, control_input(unit, "ailerons", -1, force=True)),
            (cue, control_input(unit, "elevator", 0, force=True)),
            (pull, control_input(unit, "ailerons", 0, force=True)),
            (pull, control_input(unit, "elevator", 1, force=True)),
            (release, control_input(unit, "elevator", 0, force=False)),
            (release, control_input(unit, "ailerons", 0, force=False)),
        ))
        departure.update(pull_at_s=pull, controls_release_at_s=release)
    return timed_actions(events)


def blended_turn_actions(schedule, speed, profile, release_after):
    events = []
    for departure in schedule:
        unit = departure["aircraft"]
        cue = departure["command_at_s"]
        events.append((cue, move_to(unit, f"{unit}_left_break", speed)))
        for offset, ailerons, elevator in profile:
            timestamp = cue + offset
            events.extend((
                (timestamp, control_input(unit, "ailerons", ailerons, force=True)),
                (timestamp, control_input(unit, "elevator", elevator, force=True)),
            ))
        release = cue + release_after
        events.extend((
            (release, control_input(unit, "elevator", 0, force=False)),
            (release, control_input(unit, "ailerons", 0, force=False)),
        ))
        departure.update(pull_at_s=cue + profile[1][0], controls_release_at_s=release)
    return timed_actions(events)


def scripted_turn_actions(schedule, profile):
    events = []
    rollout_offset = next(offset for offset, ailerons, _ in profile if ailerons > 0)
    for departure in schedule:
        unit = departure["aircraft"]
        cue = departure["command_at_s"]
        events.extend((
            (cue, f'''      unitSetProperties{{
        object:t="{unit}"
        object_type:t="isAlive"
        aiEnabled:b=no
      }}'''),
            (cue, control_input(unit, "power", SCRIPTED_THROTTLE, force=True)),
            (cue, control_input(unit, "rudder", 0, force=True)),
        ))
        for offset, ailerons, elevator in profile:
            events.extend((
                (cue + offset, control_input(unit, "ailerons", ailerons, force=True)),
                (cue + offset, control_input(unit, "elevator", elevator, force=True)),
            ))
        departure.update(
            pull_at_s=cue + profile[1][0],
            rollout_at_s=cue + rollout_offset,
            exit_inputs_at_s=cue + profile[-1][0],
        )
    return timed_actions(events)


def guided_breaks(formation, speed, first_cue):
    events, points, schedule = [], [], []
    for index, (unit, (x, y, z)) in enumerate(reversed(formation.items())):
        cue = first_cue + index * INTERVAL
        cue_position = (x + round(cue * speed / 3.6), y, z)
        phases = []
        for offset, angle in TURN_GUIDANCE:
            command_at = cue + offset
            point = f"{unit}_left_{angle}"
            # Keep the virtual aim point well beyond the shot so the AI never rounds a waypoint.
            nominal_x = cue_position[0] + round(offset * speed / 3.6)
            destination = (
                nominal_x + round(TURN_LOOKAHEAD * math.cos(math.radians(angle))),
                y,
                z + round(TURN_LOOKAHEAD * math.sin(math.radians(angle))),
            )
            events.append((command_at, move_to(unit, point, speed)))
            points.append(point_block(point, destination))
            phases.append({
                "command_at_s": command_at, "left_guidance_degrees": angle,
                "destination_world_m": destination,
            })
        schedule.append({"aircraft": unit, "command_at_s": cue, "guidance": phases})
    return timed_actions(events), points, schedule


def build(text, name, formation, camera_spawn, eye, aim, duration, fov, *, ocean=False,
          speed=SPEED, first_cue=INTERVAL, break_speed=None, outbound_distance=OCEAN_OUTBOUND_DISTANCE,
          guided=False, bank_assist=False, roll_probe=False, full_turn=False,
          turn_profile=None, scripted=False):
    text = replace_once(text, f'name:t="{CAMERA_BASE}"', f'name:t="{name}"')
    for (old_name, (old_x, old_z)), (new_name, (x, y, z)) in zip(FLIGHT_SLOTS.items(), formation.items()):
        text = replace_once(text, position_matrix((old_x, ALTITUDE, old_z)), position_matrix((x, y, z)))
        text = replace_once(text, position_matrix((old_x + COURSE_X, ALTITUDE, old_z)), position_matrix((x + COURSE_X, y, z)))
        text = text.replace(old_name, new_name)

    if guided:
        actions, points, schedule = guided_breaks(formation, speed, first_cue)
    else:
        actions, points, schedule = [], [], []
        for index, (unit, (x, y, z)) in enumerate(reversed(formation.items()), 1):
            point = f"{unit}_left_break"
            cue = first_cue + (index - 1) * INTERVAL
            if ocean:
                # Aim along +Z from the nominal cue position. The AI flies the turn.
                cue_position = (x + round(cue * speed / 3.6), y, z)
                position = (cue_position[0], y, z + outbound_distance)
            else:
                position = (x + cue * 222 + 3600, y, z + 1950)
            wait_seconds = first_cue if index == 1 else INTERVAL
            if bank_assist and index > 1:
                wait_seconds -= BANK_ASSIST_SECONDS
            if roll_probe and index == 2:
                wait_seconds -= ROLL_PROBE_SECONDS
            actions.extend((f"      wait{{ time:r={wait_seconds:g} }}", move_to(unit, point, break_speed or SPEED)))
            if bank_assist:
                actions.extend((
                    control_input(unit, "ailerons", BANK_ASSIST_INPUT, force=True),
                    f"      wait{{ time:r={BANK_ASSIST_SECONDS:g} }}",
                    control_input(unit, "ailerons", 0, force=False),
                ))
            if roll_probe and index == 1:
                actions.extend((
                    control_input(unit, "ailerons", ROLL_PROBE_INPUT, force=True),
                    f'      triggerEnable{{ target:t="{ROLL_PROBE_TRIGGER}" }}',
                    f"      wait{{ time:r={ROLL_PROBE_SECONDS:g} }}",
                    f'      triggerDisable{{ target:t="{ROLL_PROBE_TRIGGER}" }}',
                    control_input(unit, "ailerons", 0, force=False),
                ))
            points.append(point_block(point, position))
            entry = {"aircraft": unit, "command_at_s": cue, "destination_world_m": position}
            if ocean:
                entry["nominal_cue_world_m"] = cue_position
            schedule.append(entry)
        if full_turn:
            actions = full_turn_actions(schedule, speed)
        if turn_profile:
            if scripted:
                actions = scripted_turn_actions(schedule, turn_profile[0])
                points = []
                for departure in schedule:
                    del departure["destination_world_m"], departure["nominal_cue_world_m"]
            else:
                actions = blended_turn_actions(schedule, speed, *turn_profile)

    old_demo = f"      wait{{ time:r={BANK_TEST_TIME} }}\n" + photo_course(SPEED, "bank_test")
    text = replace_once(text, old_demo, "\n".join(actions))
    text = replace_once(text, point_block(f"{PHOTO_UNIT}_bank_test", BANK_TEST_POINT), "\n".join(points))
    text = replace_once(text, position_matrix(PHOTO_PLANE), position_matrix(camera_spawn))
    old_endpoint = (PHOTO_PLANE[0] + COURSE_X, *PHOTO_PLANE[1:])
    new_endpoint = (camera_spawn[0] + COURSE_X, *camera_spawn[1:])
    text = replace_once(text, position_matrix(old_endpoint), position_matrix(new_endpoint))
    text = text.replace(PHOTO_UNIT, CAMERA_PLANE)

    for old, new in (
        ("duration:r=12", f"duration:r={duration}"),
        ("constant_fov:r=70", f"constant_fov:r={fov}"),
        (f"linear_eye:p3={blk_vector(BANK_TEST_EYE)}", f"linear_eye:p3={blk_vector(eye)}"),
        (f"linear_at:p3={blk_vector(BANK_TEST_AIM)}", f"linear_at:p3={blk_vector(aim)}"),
    ):
        text = replace_once(text, old, new)
    if ocean:
        text = replace_once(text, 'level:t="levels/britain.bin"', 'level:t="levels/water.bin"')
        text = replace_once(text, 'weather:t="good"', 'weather:t="clear"')
        text = text.replace(f"speed:r={SPEED}\n", f"speed:r={speed}\n")
    if roll_probe:
        probe_unit = next(reversed(formation))
        text = replace_once(text, "\n}\n\nmission_objectives{", f'''
  {ROLL_PROBE_TRIGGER}{{
    is_enabled:b=no
    props{{
      actionsType:t="PERFORM_ONE_BY_ONE"
      conditionsType:t="ALL"
      enableAfterComplete:b=no
    }}
    events{{ periodicEvent{{ time:r=0.05 }} }}
    conditions{{
      unitWhenControls{{
        object:t="{probe_unit}"
        property:t="ailerons"
        func:t="less"
        value:r={ROLL_PROBE_THRESHOLD:g}
      }}
    }}
    actions{{
      playHint{{
        name:t="{ROLL_PROBE_HINT}"
        action:t="show"
        time:r=4
      }}
    }}
  }}
}}

mission_objectives{{''')
    return text, schedule


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", choices=tuple(f"v{index:02}" for index in range(1, 18)), default="v01")
    parser.add_argument("--output-root", type=Path, default=ROOT / "outputs")
    args = parser.parse_args()
    ocean = args.revision != "v01"
    name, title = (OCEAN_NAME, OCEAN_TITLE) if ocean else (NAME, TITLE)
    formation = OCEAN_FORMATION if ocean else FORMATION
    camera_spawn, eye, aim = (
        (OCEAN_CAMERA_SPAWN, OCEAN_CAMERA_EYE, OCEAN_CAMERA_AIM)
        if ocean else (CAMERA_SPAWN, CAMERA_EYE, CAMERA_AIM)
    )
    duration, fov = (OCEAN_DURATION, OCEAN_FOV) if ocean else (DURATION, FOV)
    speed, first_cue = (OCEAN_SPEED if ocean else SPEED), INTERVAL
    break_speed, outbound_distance = None, OCEAN_OUTBOUND_DISTANCE
    guided = args.revision == "v05"
    bank_assist = args.revision == "v08"
    roll_probe = args.revision == "v09"
    full_turn = args.revision == "v10"
    turn_profile = None
    scripted = args.revision >= "v13"
    if args.revision >= "v03":
        name, title = STABLE_NAME, STABLE_TITLE
        formation = STABLE_FORMATION
        camera_spawn, aim = STABLE_CAMERA_SPAWN, STABLE_CAMERA_AIM
        duration, fov = STABLE_DURATION, STABLE_FOV
        speed, first_cue = SPEED, STABLE_FIRST_CUE
    if args.revision >= "v04":
        name, title = CLOSE_NAME, CLOSE_TITLE
        formation = CLOSE_FORMATION
        break_speed, outbound_distance = CLOSE_BREAK_SPEED, CLOSE_OUTBOUND_DISTANCE
    if guided:
        name, title = GUIDED_NAME, GUIDED_TITLE
        break_speed = SPEED
    if args.revision == "v06":
        name, title = DIRECT_NAME, DIRECT_TITLE
        break_speed = SPEED
    if args.revision == "v07":
        name, title = TIGHT_TURN_NAME, TIGHT_TURN_TITLE
        break_speed = TIGHT_TURN_SPEED
    if bank_assist:
        name, title = BANK_ASSIST_NAME, BANK_ASSIST_TITLE
        break_speed = SPEED
    if roll_probe:
        name, title = ROLL_PROBE_NAME, ROLL_PROBE_TITLE
        break_speed = SPEED
    if full_turn:
        name, title = FULL_TURN_NAME, FULL_TURN_TITLE
        break_speed = SPEED
    if args.revision == "v11":
        name, title = BLENDED_TURN_NAME, BLENDED_TURN_TITLE
        break_speed = SPEED
        turn_profile = (BLENDED_TURN_INPUTS, BLENDED_TURN_RELEASE)
    if args.revision == "v12":
        name, title = LONG_PULL_NAME, LONG_PULL_TITLE
        break_speed = SPEED
        turn_profile = (LONG_PULL_INPUTS, LONG_PULL_RELEASE)
    if scripted:
        name, title = SCRIPTED_NAME, SCRIPTED_TITLE
        break_speed = None
        turn_profile = (SCRIPTED_TURN_INPUTS, None)
    if args.revision == "v14":
        name, title = LIMITED_BANK_NAME, LIMITED_BANK_TITLE
        turn_profile = (LIMITED_BANK_INPUTS, None)
    if args.revision == "v15":
        name, title = EASED_BANK_NAME, EASED_BANK_TITLE
        turn_profile = (EASED_BANK_INPUTS, None)
    if args.revision == "v16":
        name, title = SOFT_ROLLOUT_NAME, SOFT_ROLLOUT_TITLE
        turn_profile = (SOFT_ROLLOUT_INPUTS, None)
    if args.revision == "v17":
        name, title = SLOW_BANK_STOP_NAME, SLOW_BANK_STOP_TITLE
        turn_profile = (SLOW_BANK_STOP_INPUTS, None)
    output_root = args.output_root.resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    output = output_root / name
    if output.exists():
        raise FileExistsError(output)

    with TemporaryDirectory(prefix="warlens_t21_", dir=output_root) as folder:
        staging = Path(folder)
        with redirect_stdout(io.StringIO()):
            generate(staging, "v05")
            base, base_manifest = scene.load_package(staging / BASE)
            generate_shot(
                "onboard", (base / f"{BASE}.blk").read_text(encoding="utf-8"),
                base_manifest, (base / f"usr_{BASE}.csv").read_text(encoding="utf-8-sig"), staging,
                revision="v11",
            )
        camera_base, base_manifest = scene.load_package(staging / CAMERA_BASE)
        mission_text, schedule = build(
            (camera_base / f"{CAMERA_BASE}.blk").read_text(encoding="utf-8"),
            name, formation, camera_spawn, eye, aim, duration, fov,
            ocean=ocean, speed=speed, first_cue=first_cue,
            break_speed=break_speed, outbound_distance=outbound_distance, guided=guided,
            bank_assist=bank_assist, roll_probe=roll_probe, full_turn=full_turn,
            turn_profile=turn_profile, scripted=scripted,
        )
        rows = list(csv.reader(
            io.StringIO((camera_base / f"usr_{CAMERA_BASE}.csv").read_text(encoding="utf-8-sig")),
            delimiter=";",
        ))
        rows[1][0] = f"missions/{name}"
        rows[1][1:-2] = [title] * (len(rows[1]) - 3)
        rows[2][0] = f"missions/{name}/objective"
        rows[2][1:-2] = ["Observe the four-aircraft display break."] * (len(rows[2]) - 3)
        if roll_probe:
            rows.append([ROLL_PROBE_HINT, *(["Aileron input detected"] * (len(rows[1]) - 3)), "", ""])
        localization_text = io.StringIO(newline="")
        csv.writer(localization_text, delimiter=";", lineterminator="\n").writerows(rows)

        package = staging / name
        package.mkdir()
        mission = package / f"{name}.blk"
        localization = package / f"usr_{name}.csv"
        mission.write_text(mission_text, encoding="utf-8")
        localization.write_text(localization_text.getvalue(), encoding="utf-8-sig")
        params = base_manifest["parameters"]
        del params["camera_aircraft_turn_after_s"], params["camera_aircraft_turn_target_world_m"]
        params.update(
            formation="ascending_left_echelon", flight_slots_world_m=formation,
            camera_aircraft_spawn_world_m=camera_spawn, camera_target=CAMERA_PLANE,
            camera_eye_start_parameter=eye, camera_aim_parameter=aim,
            duration_parameter=duration, fov_parameter=fov, left_break_schedule=schedule,
        )
        if ocean:
            params.update(map="Water", weather="clear", speed_parameter=speed, nominal_left_break_degrees=90)
        if guided:
            params.update(break_speed_parameter=speed, turn_guidance_lookahead_m=TURN_LOOKAHEAD)
        elif break_speed is not None:
            params.update(break_speed_parameter=break_speed, nominal_outbound_distance_m=outbound_distance)
        if bank_assist:
            params.update(bank_assist_input=BANK_ASSIST_INPUT, bank_assist_duration_s=BANK_ASSIST_SECONDS)
        if roll_probe:
            params.update(
                roll_probe_aircraft=next(reversed(formation)), roll_probe_input=ROLL_PROBE_INPUT,
                roll_probe_duration_s=ROLL_PROBE_SECONDS, roll_probe_threshold=ROLL_PROBE_THRESHOLD,
            )
        if full_turn:
            params.update(
                bank_target_degrees=90, full_left_roll_input=-1, full_left_roll_seconds=FULL_ROLL_SECONDS,
                full_pull_input=1, full_pull_seconds=FULL_PULL_SECONDS,
            )
        if turn_profile:
            profile, release_after = turn_profile
            params.update(
                bank_target_degrees=90,
                turn_control_profile=[
                    {"seconds_after_cue": t, "ailerons": ailerons, "elevator": elevator}
                    for t, ailerons, elevator in profile
                ],
                turn_controls_release_after_s=release_after,
            )
        if scripted:
            params.update(
                departure_ai_enabled=False, scripted_throttle_parameter=SCRIPTED_THROTTLE,
                movement_action="unitMoveTo for formation; unitSetControls after departure",
                nominal_left_break_degrees=90,
            )
        if args.revision >= "v14":
            del params["bank_target_degrees"]
        base_manifest.update(
            name=name, display_name=title, baseline=CAMERA_BASE,
            baseline_sha256=base_manifest["files"][f"{CAMERA_BASE}.blk"],
            files={item.name: scene.digest(item) for item in (mission, localization)},
        )
        scene.write_json(package / "scene.json", base_manifest)
        scene.load_package(package)
        package.rename(output)
    print(f"Generated {title} in {output}")


if __name__ == "__main__":
    main()
