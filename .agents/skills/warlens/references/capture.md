# Static previews, replays, and photo mode

Static missions hold their geometry by setting simulation time speed to 0. The replay clock can stop advancing as a result. On the player's client, immediately frozen missions produced zero-second replays, with the latest file about 6 KB. Verify live rendering, replays, and Ansel capture separately.

The historical War Thunder announcement describes pausing a replay for an Ansel photo. Availability depends on the player testing their client and driver. If photo mode is unavailable inside a mission, use supported capture workflows and preserve security and anti-cheat settings. [War Thunder Ansel announcement](https://warthunder.com/en/news/4360-competition-nvidia-ansel-in-war-thunder-and-a-competition-a-new-look-en/)

The first T07 experiment copied the F-84G nine-aircraft v03 configuration shown in the screenshot and added a three-second wait before `missionSetTimeSpeed.speed=0`. It preserved the rest of the configuration. Generate it with `experiments/T07_replay_capture/generate.py` and install with `scene.py install`. The mission is named `WarLens F-84G 9x REPLAY CAPTURE v01`. Replay duration, playable frames, and Ansel availability are still awaiting player verification.

To test manually, run the mission, wait about eight seconds in real time, and exit normally to save the replay. Open the new replay and verify that its duration is greater than zero. Pause at a useful frame within about 0.1 to 0.5 seconds and try Alt+F2 or the player's photo-mode shortcut. The aircraft may fall or change attitude during the three seconds of normal simulation. Early frames are the preferred starting point for this test. Preserve existing zero-second replay files.

Use the capture experiment when a replay or photo-mode result is part of the request. Preserve the accepted static preview when experimenting with recording. A working clock with locked objects needs separate verification beyond the three-second delay.

## V01 framing failure and V02 tracking

The player's V01 screenshots showed the formation growing, moving up, and being cropped as the replay progressed. The player asked for stable framing while simulation time advances. Early-frame selection was insufficient for that requirement.

V01 pointed the camera at the fixed Point `warlens_t06_center` while the nine aircraft continued to respond to physics with zero initial speed. Formation descent toward the lower camera is consistent with the screenshots. Individual flight paths were not measured.

V02 changed the `flat` camera's `target` and `second_target` to the middle aircraft `warlens_t06_slot_05`, which starts at the formation centroid. The offset `[0,-125,0]`, FOV 45, nine-aircraft setup, three seconds of normal simulation, and subsequent freeze were retained. The tracking target is intended to let the camera follow common translation. Generate it with `experiments/T07_replay_capture/generate_tracking.py`. Its display name is `WarLens F-84G 9x REPLAY TRACK CENTER v02`.

Verify whether the nine aircraft retain their on-screen positions and sizes over the full three seconds, whether any aircraft changes attitude or position relative to the others, whether the replay is playable, and whether Ansel is available. Tracking the center aircraft only compensates for the motion shared with that target. Record a stable replay as accepted only after the player confirms it.

## T19 F-5E v06 manual launch photography

On 2026-12-09 (Asia/Shanghai), the player accepted `WarLens Taiwan F-5E NATIVE CAPTURE v06` in-game and requested that it be retained. The mission starts in the player's flying view with normal game time. After a manual launch, the mission detects the separated in-game missile, cuts automatically to a tracking side camera, and freezes the scene. The acceptance screenshot shows the near-side AGM-65B, native exhaust, and aircraft lighting in the same frame.

- Run `experiments/T19_f5e_photo/native_capture_v06.py` with the project `.venv`. This variant needs the F-5E derived from v03 and its loadout preset. Setup details are in the local record `experiments/T19_f5e_photo/RESULTS-v06.md`.
- The mission uses `unitWhenStatus.hasMissilesInWorld` with a configured polling interval of 0.02 seconds. It cuts to a `flat` camera with both targets set to the airplane and freezes after a configured 0.04-second wait. The actual response delay was not measured. Verify the installed CDK schema before reusing this combination.
- Use the game's native missile and exhaust. The standalone prop tests in v04 and v05 showed the fixed exhaust effect and did not display the missile. When refining the photo match, check the aircraft angle, missile position, and exhaust direction in the frozen image first.
- Acceptance covers manual triggering, the automatic camera cut, and a frozen frame suitable for manual capture in T19 v06. Opening playback, automatic screenshots, playable replays, other ordnance, and an exact reference-photo match still need verification. The in-game evidence is at `outputs/warlens_f5e_taiwan_photo_v06/accepted_game_feedback.jpg`, an ignored path.

## T19 automatic release and native launch freeze

T19 v10 is the accepted in-game baseline for the Taiwanese F-5E reference photo. The local custom mission opens automatically on the side camera. The left outboard native AGM-65B separates while the centerline fuel tank and the right-wing photography prop remain attached. The right-wing prop uses the original pylon and native missile appearance, with a static tank-class unit and its automatic jettison option disabled. Use v10 or a subsequent player-accepted skin variant for this photo. Use v06 when the player needs to trigger the launch manually.

| Tested setup | Result and use |
| --- | --- |
| v04/v05 standalone missile placement and exhaust | The fixed exhaust displayed, and the missile did not. The v05 `structures` loader still requested `us_agm_65b_collision` with collision disabled. That resource was unavailable locally. Use the native release effect for moving exhaust. |
| v07 `unitSetProperties.controls.weaponTriggers` | The AGM-65B did not release. A standard Mk 82 tested with the same signal also remained attached. Both the control path and in-game release conditions remain possible factors. |
| Mk 82 release-action comparison and AGM-65B v08 | `unitDropAmmo` automatically released the Mk 82 in the comparison mission and both AGM-65Bs in v08. The action applies to the unit. The tested setup exposed no way to select the left or right pylon individually. |
| v09/v10 single left-wing release | The player verified automatic release in v09 with one native left-wing missile and a centerline tank. The player accepted the overall v10 composition after the right-wing prop was added. |

- Start with a tracking `flat` side camera and normal simulation time. Use the local CDK schema's `hasMissilesInWorld` or `hasBombsInWorld` release condition to confirm that the object exists before freezing. V10's opening wait of 0.18 seconds, polling interval of 0.02 seconds, post-detection wait of 0.20 seconds, and four-second timeout are mission settings. Tune them for the composition. On timeout, leave an identifiable status and end the wait.
- For new aircraft or loadouts, verify the pylon, separated object, and native effects separately. Replays can corroborate release and freeze timing. In the v08 replay, both release-related events fell at 0.163 seconds, with no interval shown for freezing a single release. Verify a frozen frame for manual capture, automatic capture to disk, and full replay separately.
- The local experiment directory `experiments/T19_f5e_photo/` contains `RESULTS-bomb-drop-test.md`, `RESULTS-v08.md`, `RESULTS-v09.md`, and `RESULTS-v10.md`.
