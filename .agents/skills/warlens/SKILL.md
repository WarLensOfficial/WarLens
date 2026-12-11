---
name: warlens
description: Create and revise War Thunder photography and cinematic missions, including moving formations and scripted camera shots. Install local BLK scenarios and record in-game feedback. Excludes live gameplay automation.
metadata:
  version: "0.1.15"
---

# WarLens

Turn a visual brief into an editable local mission and provide its name and viewing steps. Reuse accepted static and dynamic setups. Verify new combinations of aircraft, formation, and camera motion in-game.

## Workflow

- Read the project's `AGENTS.md` and `config/local.json`, if present, to confirm the game path and user requirements. Use English for in-skill prompts and instructions shown to players.
- The user launches War Thunder and runs the mission. Obtain explicit authorization before launching or operating the game UI.
- Before creating a scene or changing the camera position, read [Verified baselines](references/baseline.md). Acceptance of the F-15EX V04 setup applies to that combination of CDK camera settings.
- For moving formations, cinematic camera moves, and staged formation breaks, read [Dynamic formation photography](references/dynamic-formation.md). Use `scripts/dynamic_scene.py` to generate an editable copy of a bundled preset, then install it with `scripts/scene.py install`.
- For each photo recreation, first follow [Matching the environment and weather](references/photo-environment.md). Record the background, terrain, cloud cover, visibility, and lighting. Establish the basis for the map and preset before fitting the composition or generating the mission.
- For shots aimed toward the Sun or Moon, or with either body in frame, follow [Position the Sun or Moon in a shot](references/celestial-lighting.md) to set the sky time, calculate the direction, and check alignment in-game.
- When matching a photo or screenshot requires aircraft outlines, check local dependencies and model weights as described in [Aircraft instance segmentation](references/aircraft-segmentation.md). Treat models as unavailable on a fresh setup until verified. If both are missing, ask once before segmentation and wait for the user's choice: “For a closer match to the reference, we recommend using **YOLO11n-seg** and **SAM 2.1 Tiny** to refine the aircraft outlines. These models are not installed. Would you like to install them? You can continue without them, though the match may be less precise.” If only one model is missing, name that model in the prompt. Prepare missing dependencies and weights only after the user agrees. If the user skips installation, continue by comparing the composition visually. If YOLO is available, it can still provide candidates for visual review. If both models are available, proceed. Skip this check and prompt for mission generation or camera adjustments that do not require segmentation.
- For segmentation, use YOLO to find candidates and use visually placed SAM 2.1 Tiny prompts for missed or merged aircraft. Follow [Photo composition](references/photo-composition.md) for framing, camera placement, and the scope of changes. The user accepted T17 V04, the eight-aircraft scene over open water with thin clouds.
- For photo recreation, preview in CDK, capture screenshots, and compare composition before asking the user for final in-game acceptance. T13 verified four native F-84Gs. T15 verified the models and native screenshots for a mixed five-aircraft F-15/F-16 scene using an isolated resource index. Some editor camera and FOV behavior remains uncalibrated. Preserve accepted mission cameras until the correspondence is verified. Full aircraft indexing, reliable automatic reload, and automatic calibration remain unverified. For missing unit classes, follow the resource diagnostics and preserve the original mission.
- Before previewing in CDK, troubleshooting model visibility, running batches, or capturing screenshots, read [CDK preview and troubleshooting](references/cdk-preview-operations.md). Reuse the verified isolated environment. Verify model output and camera calibration separately. If two rounds produce no clear improvement for the same camera issue, move to a separate calibration experiment.
- For low-altitude desert scenes, mixed-aircraft reference photos, or view angle changes that need to preserve a layout, read [Desert photo recreation](references/desert-photo.md). The user accepted T14 V07 for spatial relationships. Smoke, fire, historical paint schemes, and overall photo fidelity have separate acceptance criteria.
- Run `scripts/scene.py` with the project's `.venv` Python. The script requires only the standard library. Adjust the script path in the examples to match the skill's actual location.

## Generate and install a mission

Use a new lowercase mission ID beginning with `warlens_`. Use the parameters the player specified. For unspecified routine settings, use the baseline and tell the player which defaults you used.

```powershell
& .\.venv\Scripts\python.exe .agents\skills\warlens\scripts\scene.py create --name warlens_f15ex_right_01 --output outputs\warlens_f15ex_right_01
```

The defaults are `--aircraft f_15ex --altitude 5000 --side right --distance 45 --fov 40 --duration 12`. `left` selects the opposite side and still needs in-game acceptance. The template supplies the speed, loadout, and default paint scheme. Exact airspeed control has yet to be verified.

For an oblique view, use `--camera-offset X Y Z` to set `flat_offs` directly and override `--side` and `--distance`. The user accepted a left-rear elevated view of the Chinese F-84G at an initial world Y of 5000 with the default heading and `--camera-offset -30 25 35 --speed 600 --fov 35 --duration 12`. The offset mapping is specific to this setup. `--speed` changes the CDK speed parameter, whose default is 900. Actual airspeed can vary. Choose and record a reasonable initial value when switching to a slower aircraft.

The generated package contains the BLK mission, a mission-name CSV, and a `scene.json` manifest with parameters and hashes. Review the package and any changes before installing it when the user asks to view the mission in their local game.

For a fixed formation photograph, read [Formation experiments](references/formation.md). Use the accepted approach with independent aircraft, explicit positions, and paused time through the relevant experiment script. The generic `create` command currently lacks this static mode. Frame the full formation and allow more space than a single-aircraft close-up requires.

`--count 4 --formation diamond --formation-spacing 1.5` is an experimental native AI formation. The user reported that T03 V01 and V02 failed to hold the relative positions needed from the first frame. Use the accepted static configuration for fixed formations. Dynamic flight and replay capture require separate acceptance.

```powershell
& .\.venv\Scripts\python.exe .agents\skills\warlens\scripts\scene.py install outputs\warlens_f15ex_right_01 --game-root "D:\Steam\steamapps\common\War Thunder"
```

The tool validates package hashes and the game path and stops if a same-name file exists. Use a new ID to preserve existing player missions. If writes are restricted, use the host's normal file-write approval mechanism. The script only writes files.

## Delivery and feedback

Report the installed display name, scene parameters, and verification status. Ask the player to open **User Missions**, select the new name, and run it. If the list has not refreshed, reopen it. Record any aircraft ownership prompt and leave purchases to the player.

When the player reports back, record observations and hypotheses separately.

```powershell
& .\.venv\Scripts\python.exe .agents\skills\warlens\scripts\scene.py record outputs\warlens_f15ex_right_01 --result pass --note "The player accepted the result. Include the feedback text or screenshot path."
```

`--result` accepts `pass`, `partial`, or `fail`. Use `pass` only when the player explicitly accepts the in-game result. Keep file checks, matching hashes, and successful CDK parsing separate from in-game acceptance.

If the player prefers an older version, update the preferred baseline and feedback record, mark the rejected candidate as superseded, and derive future work from the preferred version. Record the scope of the acceptance and the remaining differences.

## Related workflows and limits

For launch-moment framing, replays, screenshots, and NVIDIA photo mode, read [Capture and replays](references/capture.md). In T19 F-5E v06, the player accepted the automatic camera cut and freeze after manual launch. In v10, the player accepted the automatic opening sequence and the composition with a single missile leaving the left wing. Immediate freeze has produced zero-second replays in static missions. Track live scene, replay, and photo-mode acceptance separately. T07's three-second recording window still needs in-game verification.

For local custom skins or mixed skins within a formation, read [Local custom skins](references/skins.md), verify the resource references, and use the corresponding experimental installer. The player verified four Chinese F-104Gs with four distinct local skins in T05. Reuse individually named derived units and explicit `skin` references. Other aircraft and skin combinations still need in-game verification.

Use the generator for routine parameter edits. Launch-moment photography can build on the accepted T19 variants. For a new aircraft, ordnance, automatic release, or replay combination, consult the installed CDK or official resources and verify with a small experiment. Keep any skill or tool extensions within the user's request, retain successful baselines, version new experiments, and identify the remaining checks.

When something fails, use screenshots or logs to identify the failing step before changing parameters. If the aircraft already appears, check the camera first. For `flat_linear`, begin with the accepted T20 relative setup and verify changes to the anchor, trigger, or coordinate mode. Deliver clearly identified revisions and use the player's feedback to guide the next change.
