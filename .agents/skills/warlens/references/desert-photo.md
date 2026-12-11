# T14 desert mixed-formation photo and accepted baseline

Use this reference to build on T14, check terrain clearance for a low-altitude scene, or correct the view of the wings and vertical tails after the player accepts the layout. Read the diagnostic and acceptance guidance in [Photo composition](photo-composition.md). The values below belong to this local example.

## Preferred version and evidence

On 2026-12-06, the player confirmed that the spatial relationships were correct. The preferred mission is `warlens_desert_f15_f16_photo5_v07`, with the display name `WarLens DESERT F-15 F-16 5x SIDE ANGLE v07`.

Acceptance covers the five aircraft's spatial relationships and the side-view layout. Historical variants, aircraft numbers, paint schemes, loadout, terrain recreation, smoke columns, lighting and color, replay, and NVIDIA photo mode still need independent verification. New aircraft, positions, and camera combinations require in-game testing.

Evidence paths are relative to the project root.

- `experiments/T14_desert_mixed5/preferred_baseline.json` records the current baseline and acceptance scope. Use it in preference to candidate notes written at generation time.
- `outputs/warlens_desert_f15_f16_photo5_v07/scene.json` records parameters, BLK and CSV hashes, and the player's explicit pass. Read the latest `feedback` entry for the result.
- `experiments/T14_desert_mixed5/generate_v07.py` and `RESULTS-v07.md` document generation, input screenshots, and iterations. The generator uses a unique name. Check existing output before rerunning and preserve the accepted package.

The file checks used client 2.61.0.64. The CDK revision `c8315eb735bdb49d8412c8dae8da3665ee6c2eb0` came from earlier records and was not independently checked again. The player's screenshot did not show the version. The assistant did not launch or operate War Thunder.

## Reusable final configuration

The map is Sinai `levels/avg_egypt_sinai.bin` with Day / hazy. The aircraft are two `f_15e`, one `f_15a`, and two `f_16a_block_10`. The accepted static setup uses five independent `count=1` units, one player, AI off, `NONE` tasks, zero initial speed, and zero simulation time speed. The game and template supply the default skin and loadout. Historical appearance and an empty loadout were not verified.

All aircraft are level with identity rotation. Positions below are world coordinates.

| Unit | Aircraft | X | Y | Z |
|---|---|---:|---:|---:|
| armada_01 | f_15e | 15.166428224 | 1064.750410634 | 68.801437891 |
| warlens_t14_f16_near | f_16a_block_10 | 8.826060823 | 1067.421542594 | 96.240460712 |
| warlens_t14_f15_left | f_15e | 20.600701612 | 1062.944865004 | 33.134807377 |
| warlens_t14_f15_light | f_15a | 6.311882713 | 1062.960103219 | -13.771153331 |
| warlens_t14_f16_far | f_16a_block_10 | -7.007340117 | 1064.949795329 | -45.545438085 |

Both `flat` camera targets are the Point area `[15,1071,65]`. The offset is `[23.506622214,14,148.193922656]`, the FOV parameter is 22, and the nominal eye point is about `[38.506622214,1085,213.193922656]`. About 5.33 degrees is the geometric depression angle from the offset vector to the target. The actual camera and source-photo angles were not measured.

## Terrain failure and clearance checks

In V01, the aircraft world Y values were about 566–575, target Y was 550, and nominal camera Y was 600. A CDK log already gave the terrain range as `minH=409(real=618.034) maxH=921(real=919.773)`. V01 was installed before that record was checked and the player saw only nearby sand. V02 raised the formation and target by 500 m, and the player's screenshot showed all five aircraft. This supports the underground-placement diagnosis. Client behavior for underground units or cameras was not directly measured.

Check heights for the actual map and area. For initial screening, use map-wide minimum and maximum elevations and distinguish the integer and `real` values in the log. Verify local surface height near each aircraft and the camera before choosing a correction. Sand in the frame is insufficient to establish low altitude or ground Y equal to zero.

## Calibrate viewing angle and layout separately

- V03 moved the camera farther back and moved the target to resolve obvious clipping. V04 revised depth and positions. The player accepted the layout and asked for a slightly lower viewpoint. To correct the relative sizes of distant aircraft, check depth as well as FOV.
- V05 lowered only the Y value of the `flat` offset, from 34 to 31. V06 adjusted a few aircraft heights slightly. Neither was accepted. After two rounds without clear improvement, the player clarified that the issue was the angle at which the wings and tails were seen. Spacing was already acceptable.
- V07 used the preferred V04 as its base and reduced the nominal depression angle from about 13 degrees to about 5.33 degrees while preserving azimuth, eye-to-target distance, FOV, and level aircraft attitudes. Compensating for the positions at the same time produced the spatial relationship the player accepted. Use photo evidence to choose the angle for other scenes.

Check the usable frame for every capture. Early game screenshots had black bars at the top and bottom. Later images did not have the same bars, so a fixed 80 px deduction is inappropriate. Compare the 3:2 source photo to the widescreen screenshot through an explicit crop or through aircraft lengths and landmark spacings. Record manually estimated fuselage centers, perspective depth, and FOV conventions as assumptions. Report only actual outline detections and measured scores.

## Camera compensation for preserving point layout

This example had no fixed-altitude constraint, and the player had been told that compensation would change heights. The generator `generate_v07.py` uses the following geometric aid.

1. Given target T, old and new eye points E, and the world up direction, construct an orthonormal forward, right, and up basis B for each camera.
2. Express the original position relative to T in the old basis and rebuild it in the new basis using the same components. Use `p_new = T + B_new * transpose(B_old) * (p_old − T)`, with basis vectors as the columns of B.
3. Keep the eye-to-target distance fixed and check the nominal camera-space point coordinates, depth, and inverse edit for consistency. Translate the units while preserving their attitudes.

This changes world altitude and position relative to the terrain. If the player specifies a fixed altitude or height above ground for each aircraft, prioritize that constraint and explain how it limits exact projection matching. Rotating all attitudes would change how the wings relate to the ground and requires a separate decision.

The calculation checks projected points. The aircraft outlines, tips, fuel tanks, actual `flat` camera behavior, occlusion, and cropping still require visual checks. The player accepted the spatial relationships for V07. General editor-to-game FOV correspondence and automatic composition remain unestablished.

## CDK, visual effects, and environment limits

The isolated T14 CDK instance used a `f_1*.blk` index and reported `Wrong unit` or `empty class` for all three aircraft types. The editor preview failed. Later in-game screenshots showed all five aircraft, and the player accepted the spatial relationships. T13's successful native F-84G index does not establish F-15/F-16 indexing support. Preserve the source mission if an editor autosave loses its unit types.

The local scheme lists `unitPlayEffect`, and the CDK reference has names for `fire_ground_black_fx` and `smoke_ground_black_fx`. The T14 package places the effect region at Y=0, below the recorded terrain. Particle growth after an immediate freeze remains unverified. Use V07 for a dedicated smoke or fire variant, locate the actual terrain surface, test particle growth and freezing separately, and preserve the accepted camera and spatial relationships.

A host upgrade left the project `.venv` pointing to an unavailable Python interpreter. Check `pyvenv.cfg` and the installed interpreter paths. Preserve the old configuration and repair it only where version compatibility is established. Avoid turning a host-specific absolute path into a skill default. Read and write JSON and Markdown explicitly in UTF-8 so feedback text retains its original characters. Keep dependencies, source photos, logs, caches, and generated media in ignored directories.
