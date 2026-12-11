# Dynamic formation photography

The T20 and T21 experiments used native F-16CMs (`f_16c_block_50`) in local War Thunder user missions. Recorded client version was 2.61.0.69. The local CDK revision was `c8315eb735bdb49d8412c8dae8da3665ee6c2eb0`. The player confirmed the visual results described below. Airspeed, exact attitude, turn radius, measured G, and frame-by-frame timing need separate measurement.

## Reuse a baseline

Run `scripts/dynamic_scene.py` with the project Python. Each preset makes an editable copy with a new mission ID and matching localization. The source settings and task logic are in the bundled BLK. Use the normal installer and record feedback on the new package.

| Preset | Source | Verified use |
| --- | --- | --- |
| `finger-four` | T20 v03 | Player-preferred fixed-angle follow shot. Four independent aircraft start in explicit finger-four positions and receive parallel level-flight commands at the same speed setting. The camera follows an inner wingman close to the geometric center. |
| `underpass` | T20 v05 | Accepted 12-second follow shot from left to right beneath the formation. The camera moves relative to a live anchor and looks toward the nominal formation center. |
| `jib` | T20 v06 | Accepted 12-second rise from below to above the formation, transitioning from an upward to a downward view. |
| `onboard` | T20 v11 | Accepted fixed-direction camera on a separate AI photography aircraft. The cockpit canopy is visible along the lower edge in the evidence frame, and the player confirmed that the camera moved with the aircraft. |
| `echelon-break` | T21 v17 | Accepted 38-second ocean shot of a dense ascending four-aircraft echelon. The independent photographer keeps filming as jets peel left every four seconds. The scripted departures use a gradual roll stop and remain under script control. |

```powershell
& .\.venv\Scripts\python.exe .agents\skills\warlens\scripts\dynamic_scene.py --preset echelon-break --name warlens_ocean_break_01 --output outputs\warlens_ocean_break_01
& .\.venv\Scripts\python.exe .agents\skills\warlens\scripts\scene.py install outputs\warlens_ocean_break_01 --game-root "D:\Steam\steamapps\common\War Thunder"
```

For parameter changes in the WarLens project, use the original T20 `generate.py` (`--revision v03` or `v05`), T20 `generate_photography.py` (`--shot jib` or `onboard`), or T21 `generate.py --revision v17` as the source for a new revision. The preset command copies the source camera and movement settings as a unit. Validate the cloned or revised task and have the player run it manually.

## Formation and camera

- Give every visible aircraft its own `armada` with `count=1`, a named slot, and an explicit start position. Give them equivalent initial conditions and parallel `unitMoveTo` destinations for the opening hold. Put the player aircraft off camera. In T20 v02 the native `Finger` group showed a player leader pulling away and AI wingmen catching up. T20 v03's parallel geometry is repeatable. Its exact in-flight spacing was not measured.
- For fixed follow framing, use the accepted `flat` settings with both camera targets referring to the same anchor. For camera motion, use T20's relative `flat_linear` configuration at normal time. Launch it once after the required actors are alive, set both targets to the same live anchor, and set explicit `linear_eye`, `linear_at`, and velocity fields. The underpass varies lateral camera position and the jib varies height. The onboard shot uses zero relative eye and aim velocities. Keep their respective accepted eye and aim offsets for exact reuse.
- Aim at the formation's nominal center using offsets from the anchor. The T20 scenes approximate that center from explicit geometry. A runtime four-aircraft centroid is still unverified. The T20 v04 `two_obj` alternative visibly shook. The T20 v07 orbit used four linear segments and briefly returned to player view. T20 v09 enabled each segment's camera reset and remains unverified. Keep orbit out of the accepted presets until continuous playback is demonstrated.
- For a camera mounted on an aircraft, test a slight turn and use a visible canopy, wing, or fuselage edge as a reference. T20 v08's cockpit shortcut left the player piloting normally. T20 v11 uses a distinct AI photographer as the camera anchor and keeps the player's aircraft outside the shot.
- For formation breaks, give the photographer its own course and fixed relative camera. Keep filming along that course while the visible aircraft leave one at a time. The camera follows the photographer through the last departure. Set the initial framing and leave margin for aircraft banking away.

## T21 v17 ocean break

- Reuse `levels/water.bin`, `Day`, and `clear` for the accepted open-water composition. The independent photographer flies along the formation's right rear and above it. The four F-16CMs use the accepted `35 / 35 / 17` m nominal longitudinal, lateral, and vertical step between adjacent slots. The shot lasts 38 seconds. From the left outer aircraft to the lead, departure cues occur at 8, 12, 16, and 20 seconds. The opening speed parameter is 800. The departure script gives a fixed throttle command, and actual airspeed through the turn was not measured.
- At each departure, set `unitSetProperties.aiEnabled=no` for that aircraft and use forced `unitSetControls` for its ailerons, elevator, rudder, and power. Keep scripted control through rollout and the end of the shot. Overlap bank and pull, limit the initial left-roll input, use the timed right-roll sequence to level the aircraft, and preserve the last flight-control inputs. The accepted profile lives in the v17 BLK. Actual heading change and peak bank were not measured as exact 90-degree angles.
- Keep the entry roll taper distinct from rollout. The entry taper ends left roll at the intended bank at the start of the turn. The later right-roll input levels the aircraft as it exits. v17 lengthens the entry taper from 0.30 s to 0.55 s while preserving the cumulative left aileron input and v15's elevator and rollout profiles. The player accepted this version. Input integral describes the scripted controls. Check the resulting angle separately when changing it.

## Diagnose changes in flight and framing

- Check the opening hold separately from the departure. T21 v02's very tight opening scattered in-game. v03 restored the v01 speed and wider spacing, and v04 tightened the slots in smaller steps. Use the v17 spacing as the accepted starting point.
- T21 v06's direct destination and v08's brief roll pulse showed no visible improvement in turn radius. A stronger pulse on just the first aircraft in v09 produced a visible bank difference. v10's abrupt transition from full roll to full pull visibly rocked. Overlapping roll and pull in v11 improved the entry, v12 held the commanded turn longer, and v13's continued scripted control made the movement much smoother but over-rolled into a dive. v14 reduced the roll input. After the player localized the remaining stiffness to entry, v17 adjusted that taper and kept the v15 rollout. v16's reduced rollout is an unaccepted alternative.
- Keep phase timestamps with the feedback. Compare the initial hold, bank-in, arrival at bank, turn, rollout, and the last aircraft's departure. Distinguish a loose composition from changing separation, and a sudden controller input change from a camera jump. A still frame cannot establish G, actual turn radius, or an exact command handoff.

The source generators are included for the [T20 formation flight](../../../../experiments/T20_f16cm_finger_four/generate.py), [T20 photography shots](../../../../experiments/T20_f16cm_finger_four/generate_photography.py), and [T21 formation break](../../../../experiments/T21_f16cm_echelon_break/generate.py). The original experiment directories also contain local evidence and generation history in their respective `RESULTS.md` files.
