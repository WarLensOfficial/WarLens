# Verified baselines and limits

On 2026-12-04, the player manually ran `warlens_f15ex_5000_right_v04` and confirmed it met the request. The recorded game version was 2.61.0.64 and the CDK revision was `c8315eb735bdb49d8412c8dae8da3665ee6c2eb0`. The accepted combination is stored in `assets/side_camera.blk` and can be reused independently of mutable in-game samples.

The aircraft spawned, the scene was set in daylight, and the camera framed the right side as requested. An earlier HUD showed an altitude of about 4998 m. The configured 5000 m is the initial world Y. Height above ground and altitude throughout the shot were not measured. The 45 m offset, FOV of 40, and duration of 12 seconds are configuration values that were not independently measured.

## Key settings

- One player aircraft, `f_15ex`, with the identity rotation matrix at `[0,5000,0]` in Britain / Day / good.
- A trigger checks the player's `isAlive` condition at one-second intervals and runs its actions once.
- `camera_type=flat`, with `target` and `second_target` both set to `armada_01`.
- At this heading, `flat_offs=[0,0,-45]` places the camera on the right. The player reported that the opposite sign gave the wrong side.
- `direction_amp=0`, `frequency=0`, `shake_mult=0`, `resetCamera=yes`, and `delayPlayer=no`.
- Normal time speed and no teleportation. The left/right mapping was calibrated for this heading and camera mode.

## Prior failures

V01 started `flat_linear` at initialization with relative coordinates and slow motion. It showed a moving view near the ground. V02 started the camera after spawn at an absolute 5000 m, and the cinematic still showed the ground. A screenshot confirmed that the aircraft had spawned. In V03, switching to `flat` and providing both targets brought the aircraft into the frame from the opposite side. V04 only reversed the lateral offset, and the player accepted it.

During V02 validation, the CDK reported a missing second target and did not recognize the newer `f_15ex` unit. The game client loaded it successfully. Check client behavior separately from an older CDK unit list. The specific cause of the `flat_linear` failure remains unknown. The missing second target is one known configuration gap.

T20 subsequently verified relative `flat_linear` at normal time, with both references set to the same live anchor. See [Dynamic formation photography](dynamic-formation.md) for the accepted moving and aircraft-mounted cameras.

## Initial parameterized version

The tool can replace the aircraft ID, initial altitude, side, offset distance, FOV, and duration. The default combination inherits the accepted baseline. Each new package and parameter combination still needs in-game verification.

The template retains `speed=900`. The HUD has reported a different actual speed, so treat 900 as the configured value. The game and template determine the default loadout.

## Oblique camera experiment in 0.1.1

The script added explicit `--camera-offset X Y Z` and `--speed` arguments. The Chinese F-84G-21-RE uses the unit ID `f-84g_china`. On 2026-12-04, the player manually ran `warlens_f84g_china_left_rear_high_v01` and confirmed that the single-aircraft test passed. This became the second accepted single-aircraft setup. It uses initial Y 5000, Britain / Day / good, identity rotation, offset `[-30,25,35]`, speed parameter 600, FOV 35, duration parameter 12, and the `flat` camera with both targets set. [War Thunder unit reference](https://wiki.warthunder.com/unit/f-84g_china)

The player accepted the left-rear elevated view. For the default heading in this setup, negative X corresponds to the rear, positive Y to above, and positive Z to the left. Other headings still need calibration. Exact offset distance, depression angle, and altitude over the full shot remain unmeasured. Test new aircraft and camera combinations individually.

## Reference photos and independent attitudes

See [Photo composition](photo-composition.md) for guidance on camera placement, attitude, projection, and T08's preferred F-84G four-aircraft V04. That V04 and the single F-15EX V04 are separate missions with separate acceptance records. The player rejected T08 V05 and preferred V04.

## T14 mixed five-aircraft spatial layout

On 2026-12-06, the player ran `warlens_desert_f15_f16_photo5_v07` and confirmed that the spatial relationships were correct. V07 replaced T14 V04 as the baseline for subsequent T14 variants. The single F-15EX V04 and T08 four-aircraft V04 remain separate baselines. Smoke and fire, historical skins and aircraft numbers, loadout, lighting and color, and replays were outside this acceptance. [T14 setup, parameters, terrain errors, and camera angle corrections](desert-photo.md)
