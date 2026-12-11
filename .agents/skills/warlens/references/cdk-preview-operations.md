# CDK preview and troubleshooting

Use the Mission Editor to inspect aircraft models, run camera probes, and export viewport screenshots without launching the game. T13 and T15 were tested locally with client 2.61.0.64 and CDK Sep06 2026, revision `c8315eb`. Repeat the relevant checks when versions change. The correspondence between the editor camera and the game's `flat` camera is still uncalibrated.

## Reuse the working environment

For the mixed F-15/F-16 five-aircraft scene, use the isolated copy at `workspace/cdk-t15-filtered`. The preparation and launch scripts are in `experiments/T15_cdk_spatial_preview/`. Check for an existing editor instance before copying or launching another one. If the directory is absent, use the project `.venv` to run `prepare.py --mode filtered`. The script stops if the directory already exists, preserving the running configuration.

Reuse the verified aircraft-family filter in [Missing unit classes and resource indexing](photo-composition.md#missing-unit-classes-and-resource-indexing). An unrestricted scan and local `model` aliases already failed. Preserve the original CDK installation, user missions, and preferred V07.

Launch the experiment with `open_preview.ps1`. Permission to start the CDK is limited to the editor. Leave **Run mission** untouched unless the player explicitly authorizes game launch. One working instance normally suffices for independent checks. Identify each instance's path before comparing configurations so its window, logs, and model state stay together.

## Verified controls

| Goal | Control | Success criterion |
|---|---|---|
| Load a mission | Select the editor map, then **Mission Editor → Load mission** and choose a copy of the native mission | Check for `Wrong unit` or `empty class` and then inspect the actual aircraft models |
| Show aircraft | **Show units assets** on the Mission Editor toolbar | Fuselage, wings, and tail are visible in addition to the green aircraft icon |
| Run a batch | **Tools → Run batch file**, then select the `.dcmd` | Check console readback and the visible viewport |
| Export an image | **Tools → Create screenshot**, or the verified batch command `screenshot.create` | Open the reported image and check that all aircraft and their orientation are correct |
| Show a mesh overlay | Right-click **Custom/Perspective** at the top left of the viewport and choose **Wireframe, Edged faces** | Confirm the overlay visually and in the export. Solid models with edges have their own status, separate from pure wireframe or untextured white models |
| Return to the viewport | Close **Screenshot saved**, then close the console if it covers the view | The current model view is visible and remains usable |

**Show units assets** and **Wireframe** toggle their current state. Inspect the viewport before toggling. In T15, `editor.command Plugin.MissionEditor.Show.UnitAssets` reported success but left only icons visible. Clicking the toolbar made the real models appear. Use the visible result to verify each operation.

Some local keyboard and text-input attempts had no visible effect while a menu click worked. Refresh the focus and relevant screen state and follow the computer-use recovery procedure. If there is still no change, use the observed menu interaction. Record only visible changes as completed operations.

T15 showed Britain in the editor while the mission still referenced Sinai. This verified models and screenshot export. For ground clearance or background perspective, check which map the editor actually loaded.

## Common computer-use issues

Initialize the available computer-use tool, select the correct window, and observe its current state. If the tool is unavailable, report that blocker. A restored connection only confirms access to the UI.

A file picker can open in a separate window. List the editor's windows, find the returned dialog handle, and inspect its filename field. Prefer entering the full path there. If the file is already visible, double-click it using the latest observation. Use coordinates or element IDs from the current dialog observation.

Refresh after each action that depends on the UI state. If the screenshot still resembles an old frame, observe it again before toggling or concluding that an action failed. Display the returned screenshot directly and keep the image payload out of text output.

Use the actual file path and sequence number shown in the native screenshot notification. Copy the original into ignored `outputs/` or `workspace/` and record its source. Keep the original intact so rotation, cropping, or generated imagery cannot obscure a camera issue. Viewport screenshots use live GPU rendering.

## Calibrate camera experiments separately

Command execution and screenshot capture work locally. Setting a photography camera reliably from an arbitrary initial editor state remains unverified. `probe_upright.dcmd` records the sequence that produced one upright screenshot and is specific to that starting state.

T15 combinations of `camera.at`, `camera.dir`, and `camera.pos` sometimes produced an upside-down view, unexpected movement, or inconsistent framing. Orientation, position, and FOV readbacks describe internal values. The actual image still needs verification. The absolute roll meaning of the up parameter, FOV units, and correspondence to the game are unresolved. Treat switching to radians or setting `up=-Y` as unverified hypotheses.

For further calibration, preserve a usable starting screenshot and its camera readbacks, framing, map, and model visibility setting. Change one factor at a time and record the before/after state and screenshot. Keep aircraft positions, attitudes, and skins fixed. A direction readback alone leaves camera position unverified. Promote a sequence to a reusable preset only when restoring the same starting state reliably reproduces the same image.

## Stop conditions

- Save separate evidence for model display and screenshot export, and for precise camera reproduction. Retain a working resource index when a camera test fails.
- After two rounds with no clear improvement on the same camera issue, keep the best screenshot, list the variables you have yet to isolate, and move to a minimal calibration experiment.
- Revisit failed model aliases or unfiltered aircraft scans only when a log, documentation, or version change provides new evidence.
- Check local logs and command help first. If an online source query times out or yields nothing usable, record the information gap and move on.
- Record the inputs, starting state, commands, screenshots, failure modes, and final status. Select the best image based on the result and record preview, automatic fitting, and in-game acceptance separately.

Detailed evidence is in `experiments/T15_cdk_spatial_preview/RESULTS.md`. The solid-model screenshot is `outputs/warlens_t15_cdk_spatial_preview/solid_models.jpg` and the upright edged-face image is `edged_faces_upright.jpg`. Pure white models, aircraft-only wireframe, reliable automatic reload, and exact camera correspondence remain unverified.
