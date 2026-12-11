# Aircraft instance segmentation

Use this workflow to extract comparable aircraft outlines from a reference photo and CDK or game screenshots aligned to the same framing. First assess the [environment and weather](photo-environment.md). Segmentation identifies visible aircraft pixels. Record aircraft types by instance ID using player input or visual identification verified against the wiki or local assets.

## Tested workflow

1. Identify the usable image area, crop black bars, and record the crop. Run `YOLO11n-seg` for the `airplane` class to generate pixel masks. Review a mask overlay for missed or duplicate detections, truncation, occlusion, and aircraft leaving the frame. Look for merged masks even if the candidate count matches the expected aircraft count.
2. Number the aircraft by their visible fuselages. Place foreground points on distinguishable parts, such as just inside the nose, the cockpit, or the middle of the fuselage. Keep a YOLO mask if it matches only the intended aircraft and stays clear of its neighbors. Use `SAM 2.1 Tiny` to resolve missed, ambiguous, or merged instances. Give it several visible foreground points on the intended aircraft and negative points on recognizable parts of adjacent aircraft. Add negative points if needed. The assistant can select points from the image or use the player's annotations.
3. Review the overlay, boundaries, and aircraft positions. Keep overlap pixels flagged as conflicts and allow `unresolved` instances. For missing or heavily occluded aircraft, use reliable visible landmarks or the formation's overall footprint instead of assuming a full outline. Align the usable image area and compare centers at different depths, visible fuselage widths, and relative spacing. Account for aircraft dimensions before interpreting apparent widths across types as depth. Keep nominal projections and CDK or in-game screenshots in separate records.

## First-time setup

Check locally in the project's `.venv` that the relevant Python packages import. Look for weights at the paths provided by the player, the project's existing example paths, or `workspace/models/`. YOLO requires `yolo11n-seg.pt`. SAM requires a local Transformers-format model directory with at least `config.json`, `preprocessor_config.json`, and `model.safetensors`. Treat a model as installed only when its dependencies and files are available. If a check is inconclusive, ask whether the user has a local copy or wants to install it.

After the player agrees, prepare the missing dependencies in the project `.venv`. Reuse the existing PyTorch installation and weights where possible. YOLO uses PyTorch, Ultralytics, NumPy, and Pillow. SAM also uses Transformers, which was tested locally at version 4.57.3. Download `yolo11n-seg.pt` from the Ultralytics release and the Transformers weights and processor configuration from Meta's model repository. Store downloads under `workspace/models/` or a location the player authorizes. Check imports and files before running the script. If setup fails, explain which component is missing and offer to continue with visual composition. [Ultralytics YOLO11 release](https://github.com/ultralytics/assets/releases/tag/v8.3.0) · [Meta SAM 2.1 Tiny files](https://huggingface.co/facebook/sam2.1-hiera-tiny/tree/main)

## Run locally

Run the script with the project's `.venv`. Transformers is loaded only for SAM refinement. Keep weights and outputs in ignored paths such as `outputs/` or `workspace/`. The following paths are examples from an existing installation. Substitute the actual local paths as needed.

```powershell
& .\.venv\Scripts\python.exe .agents\skills\warlens\scripts\segment_aircraft.py reference.png `
  --yolo-weights outputs\yolo11_smoke\yolo11n-seg.pt --output outputs\photo_candidates
```

Use a fresh output directory for the second pass and add `--prompts points.json --sam-checkpoint outputs\sam2_prompt_test\checkpoint`. The `crop_xyxy` field is optional. `points` and `negative_points` are integer pixel coordinates within the cropped image. The order of the `aircraft` list determines the output instance IDs.

```json
{
  "crop_xyxy": [0, 80, 2560, 1360],
  "aircraft": [
    {"points": [[420, 520], [500, 510]], "negative_points": [[630, 480]]},
    {"points": [[630, 480], [675, 475]]}
  ]
}
```

The outputs are `yolo.jpg`, `segmentation.jpg`, `segmentation.json`, `masks.npz`, and `instance_ids.png`. Pixel value `0` means no current mask covers the pixel, values `1–254` identify instances, and `255` marks overlap. Without prompts, all IDs are candidates that need review. A mask is marked `needs_review` if at least 10% of its own area overlaps other masks. The defaults are `--image-size` 1280 and `--confidence` 0.25. Adjust them for small-object misses or false detections and record any changes.

## Verified scope

- In the T17 source photo of a mixed eight-aircraft formation, YOLO found eight candidates. Seven outlines were retained and prompted SAM refined one F-4F that had merged with its neighbor. Some local overlap remained. The masks provided an initial composition. In-game feedback on V02 guided the final camera correction, and the user accepted the open-water, thin-cloud V04.
- In the tightly packed five-aircraft photo from *Devotion*, YOLO produced two masks. Foreground and negative points roughly separated five subjects, with some mask bleed and missing edges at boundaries. See `outputs/sam2_prompt_test/comparison.jpg` for the original comparison. The generic script flags substantial overlap and leaves candidates with insufficient prompts as `unresolved`. Automatic point selection, full outlines behind occlusion, general candidate ranking, and unattended screenshot iteration remain unverified.
