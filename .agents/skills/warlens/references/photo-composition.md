# Photo recreation: Camera placement, attitude, and formation

Use this reference to create a static photography mission from a photo or to revise a composition based on the player's in-game screenshots. Start with the [verified camera baseline](baseline.md) and [formation experiments](formation.md). The example values identify individual WarLens experiments and have limited scope. Before generation, complete the [environment and weather match](photo-environment.md). When aircraft outlines need to be measured, use [aircraft instance segmentation](aircraft-segmentation.md) and retain the segmentation evidence.

## Connect visible differences to settings

Compare the reference and in-game screenshot. Record what changed on screen before choosing the smallest adjustment.

| Visible difference | Check first | Other factors |
| --- | --- | --- |
| Noses point the opposite way on screen, or the far side of the fuselage is visible | Camera side and viewing azimuth | Screen direction depends on the camera and aircraft heading as well as world coordinates |
| Wing slope, visible wing surfaces, or cockpit visibility differ | Aircraft roll, pitch, yaw, and viewing direction | Different camera and attitude combinations can yield similar projections. A wing line in a single photograph gives limited evidence for the roll angle |
| Vertical spacing changes across the whole formation and ground perspective also differs | Camera height, target position, and viewing depression | Aircraft height differences and depth affect on-screen spacing. Without a horizon, multiple angles can fit the image |
| Only two aircraft are misplaced | The positions of those two aircraft and their occlusion | Isolate the local displacement before changing formation-wide positions or the camera |
| Near aircraft are too small relative to distant aircraft | Individual depths and camera distance | FOV mainly changes the overall size in frame. Depth controls the relative sizes of near and far aircraft |
| A nose, tail, or wingtip is cropped | Full visible outline, distance, FOV, and framing target | An in-frame center still leaves wings, tips, or external fuel tanks at risk of clipping after roll changes |

Describe actual differences such as nose direction, wing slope, and which aircraft occludes another. If you reuse an interpretation such as “above and to the left rear,” document the aircraft type, target type, and heading for which screenshots support it.

## Terrain clearance and interpreting feedback

- When changing maps or working near the ground, check the world Y of the aircraft, camera, and area target relative to local terrain before generation and installation. World Y alone does not establish height above ground. Local CDK terrain logs can rule out some underground setups. Check the surface in the target area and leave the ground height unknown where there is no measurement.
- If the foreground terrain fills the frame and aircraft are absent, check clearance, spawn positions, and target references first. That screenshot alone cannot establish a spawn failure. When a game screenshot already verifies the aircraft type, retain it while diagnosing a missing unit class in the editor.
- For feedback such as “it still looks off,” compare wing top and underside visibility, overlap between the two vertical tails, nose and tail directions, aircraft spacing, and overall framing. If these checks do not resolve the ambiguity, ask whether the player meant the viewing angle, layout, or framing before continuing to change heights.
- “Lower the camera” can mean reducing the downward viewing angle. A height change alone may compress the vertical gaps between near and far aircraft. If the player has accepted the layout, check whether the compensation conditions later in this reference and in [the T14 desert experiment](desert-photo.md) apply.

## Measure useful proportions from the photo

- Number the aircraft from nearest to farthest. Compare center offsets, apparent fuselage length and wingspan, neighboring gaps, and occlusion. Normalize by aircraft size or the usable image area when comparing different resolutions.
- Compare the geometry formed by aircraft centers and the full outline formed by the fuselages and wings. A square diamond of unit centers can project to a different visible silhouette. Use the image to guide the fit.
- The default identity attitude gives four aircraft the same level orientation. If the reference shows individual tilt, adjust each aircraft independently. Label angles as visual estimates and calibrate them with screenshots before making large changes.
- Recheck the usable frame and black bars in every screenshot. A fixed 80-pixel crop from a previous screenshot may remove real image content. Compare a widescreen game screenshot and a nearly square historical photo within their usable areas. Treat scene composition and final crop as separate choices and keep all intended aircraft in frame. Record black-and-white grading, grain, aircraft numbers, and terrain separately from geometric changes.

## CDK-first composition workflow

On 2026-12-05 the player chose to have the assistant preview in CDK, capture screenshots, and revise the composition against the photo before requesting final in-game acceptance. Request game screenshots only when they are needed to resolve a gap in the preview. Explicit authorization is still required to launch or operate War Thunder. Use supported tools for editor interaction and follow the relevant computer-use skill.

See [CDK preview and troubleshooting](cdk-preview-operations.md) for menu paths, separate file dialogs, model toggles, saved screenshots, and camera stop conditions.

### Evidence and initial calibration

- The official Mission Editor instructions describe `Show units assets`, editing viewpoints, and changing unit position and attitude. Local preview acceptance requires separate evidence. [War Thunder Mission Editor instructions](https://wiki.warthunder.com/cdk/225-instructions-for-using-the-mission-editor)
- On the first run, use a copy of an accepted static mission to check that the local CDK can load the required map and aircraft types. Reuse evidence for the same version and units when available. Inspect the models' silhouette, attitude, and visibility in the viewport.
- Separately calibrate editor camera position, orientation, usable framing, and FOV against the gameplay mission's two `flat` targets and offset. Treat the editor's free camera and mission camera as separate instruments. Verify mission-triggered cuts, freezes, and other actions independently.
- Compare existing game screenshots where possible. If a specific part of the camera mapping cannot be checked, explain the gap and request one targeted in-game check. Use an uncalibrated CDK view as layout evidence only.
- T12 and T13 verified batches in a loaded CDK instance, setting and reading camera values, `queue` with `wait.frame`, and native screenshots. Loading the mission, starting the batch, and dismissing the screenshot notification still used the UI. Noninteractive mission loading, reliable automatic reload, landmark detection, and parameter optimization remain unimplemented or unverified locally. Follow the available interface and report each verified step separately.

### Missing unit classes and resource indexing

T13, verified on 2026-12-05, used an isolated CDK copy. In `missions/config.blk`, the `armada.classes` setup kept `gameData/FlightModels`, `pkg_china/gameData/FlightModels`, `pkg_dev/gameData/FlightModels`, and the local `pkg_local` path, removed an appended `armada` override that scanned only `pkg_local`, and set `wildcard:t="f-84g_china.blk"`. The native four-aircraft mission loaded without empty classes, the real models appeared, and native screenshots worked. Preserve the other `classes` fields. Apply only the verified settings to the isolated copy.

An unrestricted `*.blk` index failed to finish initializing in two attempts. The successful single-type setup also used `-no_dabuild`. Its effect was not isolated. Verify other aircraft and complete-index configurations separately. See `experiments/T13_cdk_aircraft_index/RESULTS.md` and `prepare.py` in that directory. Use `open_preview.ps1` to reopen the isolated editor. The original CDK configuration was preserved.

On 2026-12-06, T15 verified a mixed F-15/F-16 five-aircraft setup. It kept three native virtual resource paths, used standard `wildcard:t="*.blk"` and `exclude:t="^[^f]|^f[^_]|^f_[^1]|^f_1[^56]"` to limit scanning to the `f_15*` and `f_16*` families, and removed the `pkg_local`-only override. The editor identified all five units, displayed the actual models, and exported native screenshots. The exact `f_15e` index only recognized that type. The absolute local-path `model` alias failed. Combined camera commands sometimes gave an upside-down view or inconsistent framing. Verify projection from images as well as FOV readback. Edged-face screenshots worked. Pure aircraft wireframe and untextured white models remain unverified. See `experiments/T15_cdk_spatial_preview/RESULTS.md` for inputs, failure details, screenshots, and reproduction steps.

When the editor shows `Wrong unit` or `empty class`, check resource paths and indexing before changing an aircraft ID that works in the game. The model visibility control is a toggle. Repeating `Show.UnitAssets` can turn models off. Inspect the actual outline in the native screenshot. Icons, logs, and an image that is merely nonblack give limited evidence. Preserve the source mission if an old CDK version writes an autosave with missing aircraft.

### Compare and revise

1. Save the source photo, usable frame, and aircraft numbers from near to far. Mark noses, tails, wingtips, centers, and occlusion manually or with available detection tools. Reduce the weight of uncertain occluded landmarks or omit them. Keep default paint when requested and leave historical markings or custom skins out of that candidate.
2. Capture a preview from a calibrated CDK viewpoint. Normalize positions using the same aspect ratio or defined crop. Compare fuselage direction, outlines, relative sizes, centers, adjacent gaps, and overall framing. Prefer these features over whole-image pixel differences, which can be dominated by background, grain, lighting, or skins.
3. Record the clearest discrepancy and the parameter to change, then derive a separate candidate from the preferred baseline. For global differences, start with camera placement, target, or FOV. For a local difference, adjust the specified aircraft's position or attitude. Preserve the player's altitude, aircraft, formation, and skin constraints. Mathematical projection is useful for screening candidate settings. Inspect real aircraft outlines separately.
4. Reload and capture another screenshot. Retain the parameters, screenshot, and observations for every round. Where reliable detection and optimization exist, measure normalized landmark distances, size ratios, and orientation errors. Otherwise, record the visual comparison without inventing scores or precision.
5. Stop when the stated framing goal is met, two rounds yield no clear improvement, or a camera or model blocker prevents useful comparison. Keep the best candidate and explain the remaining differences. After reaching a stopping condition, install the candidate under a unique name and ask the player to verify it in the game.

### Record and accept results

For every CDK experiment, record the actual game and CDK versions, source mission and parameters, reference image, steps, preview screenshots, camera calibration evidence, and grounds for choosing the candidate. If a version is unavailable, say it is unknown or cite the prior record. Keep media in ignored `outputs/` or `workspace/`. Record official documentation, local CDK preview, editor-to-mission camera calibration, and final game acceptance as separate evidence. Reserve the player's in-game `pass` for a result the player actually accepted.

If models are missing, viewpoints cannot be matched, or screenshots cannot be captured reliably, preserve the checks already performed and report the specific blocker and available fallback. Ask for a game screenshot only when it is needed. Verify gameplay rendering, triggers, replays, and NVIDIA photo mode in their respective environments.

## Independent aircraft attitudes and direction calibration

Use the existing `tm:m` matrix to set basis vectors and position for each independent unit. The T08 screenshots verified that different matrices change the visible tilt of individual aircraft. Test new rotation signs, magnitudes, and visual results. Use fields supported by the installed CDK schema.

For the project's example with default forward along +X, keep the first basis vector `[1,0,0]` and write the basis for a rotation about that axis as follows.

```text
tm:m=[[1,0,0] [0,cos(a),sin(a)] [0,-sin(a),cos(a)] [x,y,z]]
```

Convert angles to radians first. Check orthogonality, unit lengths, and a determinant of +1 to avoid introducing scale or reflection. Keep a comparison of the positions and other settings. This convention applies to the documented heading and basis. The sign that appears clockwise or counterclockwise on screen depends on the view.

When the visible direction is still unknown, start with a small rotation to calibrate it before applying large progressive angles to several aircraft. Reuse player screenshots that already establish the direction. A report that aircraft tilt differently can involve roll, yaw, pitch, or perspective. Isolate the likely cause before changing a matrix.

## Explain each iteration and verify the effect

Derive new work from the player's currently accepted version. Identify the difference with the greatest visual impact and keep the next change focused. When a request contains several edits, record them individually. Rejection of the overall candidate does not establish which individual edits failed.

Record camera position, target, FOV, aircraft attitudes, and coordinates separately. Use inverse transforms or a diff to check that unrelated settings were preserved. Point projections, unit-center depths, and matrix checks can identify configuration problems. Actual model geometry, game camera behavior, and occlusion need screenshot evidence.

Rotating the whole formation to compensate for a camera change can introduce height differences, and rotating aircraft attitudes changes their relationship to the ground. Check the player's altitude and level-flight constraints first. A brief of “each aircraft at 3000 m” constrains every unit. Record any trade-offs and unverified effects. An unchanged mathematical projection of aircraft centers alone does not establish that the composition was preserved.

When the player selects an older revision, stop iterating on the rejected candidate and document the preferred baseline for future work. Record updates can be made while preserving existing installed missions. A preferred visual result covers the preference the player expressed. Exact angles, complete photo matching, dynamic flight, and replays require separate evidence.

## T08 four-aircraft F-84G reference

On 2026-12-05, the player rejected V05 and said the previous version looked best. Based on the sequence of the discussion, this referred to V04, `warlens_f84g_china_echelon4_photo_v04`, displayed as `WarLens F-84G 4x GENTLE BANK PHOTO v04`. It is the preferred visual baseline for this photo. Ground angle and the positions of the two farthest aircraft still differed from the reference.

V04 positions from nearest to farthest are `[-21,3000,-33]`, `[-7,3000,-11]`, `[7,3000,11]`, and `[21,3000,33]`. The setup uses the native Chinese F-84G, an empty `skin` field for the default skin, X-axis angles of +18/+22/+26/+30 degrees, two `flat` targets both set to the area `[-10,3000,-15]`, offset `[-40,12,-65]`, and FOV 24. AI is off, the task is `NONE`, and initial speed and time speed are both 0. The generator `experiments/T08_f84g_echelon/generate_v04.py` reuses that experiment's attitude writer. Check the output manifest and dependencies before reuse.

- V01 showed noses pointing the wrong way on screen, undersized aircraft, and large vertical gaps. V02 mirrored the camera side and layout and narrowed the FOV, improving orientation and framing.
- In V03, angles of -25/-35/-45/-55 degrees produced wing slopes opposite to the reference, occlusion, and clipping. The screenshots verified that the attitude change appeared on screen and showed why those angles failed.
- V04 reversed the sign and reduced the angles, and the player preferred the result. This sign was verified for that setup.
- V05 increased nominal depression, compensated aircraft positions, and moved the far aircraft. It introduced a height difference spanning about 2990–3011 m and was rejected. Other depression and position-compensation combinations have separate verification requirements.

The file checks used client 2.61.0.64. The earlier CDK revision on record was `c8315eb735bdb49d8412c8dae8da3665ee6c2eb0`. Player screenshots did not independently show the version, and the game and CDK were not launched during this round to measure it. Refer to each package's `scene.json` and installation manifest for player feedback, source screenshot paths, hashes, and status.

## T14 desert mixed five-aircraft photo

The player accepted the spatial relationships in V07. In V05 and V06, small changes to camera height or individual aircraft heights had not resolved the reported difference. After identifying the issue as the view of the wings and vertical tails, the experiment derived V07 from V04. Use feedback to select a meaningful next adjustment and generate a new version when that adjustment is justified. [T14 accepted baseline and angle correction](desert-photo.md)

## T16 five-aircraft *Devotion* photo

On 2026-12-07, the player provided an in-game screenshot of `warlens_devotion_f4u4_photo5_v05` and said the result was close enough. V05 is the preferred baseline for spatial relationships and viewing angle. Lighting, film color grading, and the exact skins or aircraft numbers of the three rear aircraft remained outside acceptance.

### Viewpoint adjustments

- First account for the usable frame and overall size, then assess horizontal azimuth and downward angle separately. If the far wing disappears behind the fuselage, compare the engine front, apparent fuselage shortening, and wingtip positions to see whether the camera is too far aft. If too much upper wing is visible, check camera height and depression relative to the aircraft. FOV mainly changes framing. Use multiple landmarks to infer a viewing direction.
- In this experiment, V03 to V04 moved the forward-side angle from about 16.7 degrees to 40 degrees from the side under the default +X forward convention. The player's screenshot showed the far wing. V04 to V05 then reduced the relative height from 5 to 2 m and was accepted. Preserve the improved azimuth when adjusting height. These angles and the order of the edits were specific to this photo.
- Once the player accepts the formation layout, changing camera orientation may allow position compensation if altitude constraints permit it. Let B and B′ be the old and new orthonormal camera bases and E and E′ the eye points. Compute the old camera-space position `c=Bᵀ(P−E)`, then compute `P′=E′+B′c`. Preserve aircraft attitudes. V05 left the depth scale unchanged. The transform preserves the nominal camera-space coordinates of unit origins. Aircraft outlines, wingtip occlusion, and the real mission camera projection still need visual verification. Reuse the tested signs and matrix layout from the scripts.
- Changing horizontal azimuth also changes fuselage foreshortening. V04 used a nominal depth compensation of about 0.7998 based on identity attitude, default +X forward, and a small-field-of-view approximation. The cosine ratio is specific to those assumptions. V05 adjusted the vertical viewing angle without reapplying the depth scale.
- Use an inverse edit or a diff to verify the stated modifications. Check the camera coordinates, identity attitudes, FOV, and source package hashes. Verify the effect using actual models and in-game screenshots. When the player explicitly accepts it, record the `pass`, screenshot, and preferred version, and stop iterating on that request.

### Reuse and evidence

V05 uses target `[0,3000,0]`, `flat` offset about `[40.372998,2,-48.114665]`, FOV parameter `17.451412756`, and identity attitudes for all five aircraft. Its nominal depression to the target is about 1.82 degrees. Individual aircraft angles and the original film camera angle were not measured. When reusing this scene, check `scene.json`, the explicit aircraft positions, and the three derived skin units used by V02. The offset alone is insufficient to recreate the composition.

See `experiments/T16_devotion_corsair/RESULTS-v05.md` for evidence and `refine_v04.py` and `refine_v05.py` in the same directory for the transforms. The in-game acceptance screenshot is in the ignored directory at `outputs/warlens_devotion_f4u4_photo5_v05/accepted_game_feedback.jpg`. Source paths are relative to the project root. Game 2.61.0.64 and CDK revision `c8315eb735bdb49d8412c8dae8da3665ee6c2eb0` came from previous records and were not queried again.

Early T16 work captured a native F4U-4 model in CDK. Later attempts to restore the editor window repeatedly showed a black screen, so V04 and V05 were reviewed using the player's game screenshots. V05's game acceptance leaves editor-to-mission camera calibration, reliable reload, and automatic photo fitting unverified. Follow the CDK troubleshooting stop conditions for repeated black screens and preserve security settings.
