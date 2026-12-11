# Four-aircraft diamond experiments

Version 0.1.2 uses the CDK's native `armada` grouping with `count=4`, `numInWing=4`, and `plane.wing_formation=Diamond`. The player controls one aircraft and the game AI controls the other three. The fields come from the installed `units/aircraft.scheme.nut` and the bundled `sample03_britain_simple.blk`, which includes an `armada` with `count=4`.

`row_distances` and `col_distances` were reduced from the default 3 to 1.5 as a starting point for a tight formation. Their units and relationship to aircraft dimensions are unverified. A single group forms its own diamond. The template's `super_formation` parameters are retained.

T03 V01 uses the Chinese F-104G (`f-104g_china`) at initial Y 5000, Britain / Day / good, speed parameter 700, camera offset `[-90,65,100]`, FOV 45, and duration 12. It reuses the accepted `flat` camera, both targets, the alive condition, normal time speed, and the setup without teleportation. [War Thunder unit reference](https://wiki.warthunder.com/unit/f-104g_china)

The camera targets the `armada` group. Whether that reference resolves to the lead aircraft or the geometric center remains unmeasured. The first version moved the camera back to fit the group.

Verify four aircraft of the correct type, with one at the front, two abreast in the middle, and one at the rear. Check spacing, model intersections, the left-rear elevated view, full inclusion of all four aircraft, and whether the formation holds during the shot. Native spacing and AI movement require in-game testing. Avoid abrupt player inputs on the first viewing because player maneuvers can affect the formation.

If only one aircraft appears, check `count` and `numInWing`. If the four aircraft spread out, check the native formation settings and AI behavior. If the formation is correct and cropped, adjust the camera or FOV first. Use a new mission ID for each revision and record the observed result.

## V01 failure and V02 revision

An in-game screenshot confirmed four F-104Gs spawned. Their attitudes and positions diverged during the cinematic and the wingmen drifted out of frame. V01 failed the formation requirement.

V01 inherited `task=FLY_WAYPOINT` from the single-aircraft template with an empty `way{}` block. The missing waypoints are an observable configuration gap. The screenshot alone cannot establish which factors caused the divergence.

Version 0.1.3 uses `STAY_FROMATION` for the four-aircraft task. This is the exact enum spelling in the local `units/aircraft.scheme.nut`. V02 changed only the task value and version name. Aircraft type, count, spacing, speed, and camera all stayed the same. This diagnostic run used continuous flight without pausing or teleporting each frame. The single-aircraft default task was unchanged.

## V02 failure and fixed geometry

The player reported that V02 behaved like V01. Wingmen were pursuing the leader and trying to stay in formation. The requirement was then clarified as a fixed relative layout from the first frame. Use explicit geometry for this photography mode. The decision to keep V02 running at normal time speed applied to that earlier dynamic-flight diagnostic.

V03 STATIC was a separate experiment. It used four independent `count=1` aircraft with identical attitudes and only the leader assigned to the player. Positions were `[0,5000,0]` for the leader, `[-22,5000,±14]` for the two wingmen, and `[-44,5000,0]` for the trailing aircraft. AI was disabled and tasks were set to `NONE`. Once all four were alive, the trigger started the verified `flat` camera and immediately set `missionSetTimeSpeed.speed=0`. At this stage, pause behavior and camera updates after freezing were awaiting in-game verification.

The experiment covers static photography. Use `experiments/T03_f104g_diamond/generate_static.py` to reproduce it. Static formation generation is still outside the generic `create` command. For normal-time matched flight paths and staged departures, follow [Dynamic formation photography](dynamic-formation.md). Tight native diamond flight and strictly rigid dynamic spacing still need verification.

The player subsequently ran V03 STATIC and confirmed that the formation looked perfect. Four independent aircraft, explicit diamond positions, AI off, and a time multiplier of 0 form the accepted static baseline. The player did not independently measure the clock or individual coordinates. Dynamic flight remains a separate capability.

T04's low-angle shot uses `experiments/T04_f104g_low_pass/generate.py`. The 80 m brief means height above ground. About 120 m for the Britain's original ground location came from an earlier HUD estimate. T04 used an area target at the formation centroid and a nominal geometric elevation angle of 45 degrees. This configuration was initially awaiting acceptance.

The player later accepted the overall T04 visual result and confirmed the formation looked correct. Use it as a baseline for the subsequent paint-scheme experiment. Ground elevation, precise height above terrain, and angle were not instrumentally measured.
