# WarLens

**Recreate an aviation photo or stage an original shot in War Thunder.**

WarLens is a work-in-progress Codex skill for virtual photographers, cinematic creators, and CDK users. Give it a reference image or describe the shot you want. It helps turn that brief into an editable War Thunder CDK mission, from aircraft placement and orientation to camera framing, skins, loadouts, and weather. War Thunder renders the scene with its own 3D assets.

[Get started](#get-started) · [Dynamic scenes from text](#create-dynamic-scenes-from-natural-language) · [See the comparisons](#reference-vs-war-thunder) · [War Thunder forum thread](https://forum.warthunder.com/t/warlens-recreating-real-life-photographs-in-war-thunder-with-ai-and-cdk-wip/370844)

## Create dynamic scenes from natural language

Describe how the aircraft should move and where the camera should follow them. WarLens turns the brief into an editable mission with scripted aircraft movement and camera work.

> Use $warlens to film four F-16CMs in an ascending echelon as they peel off to the left, viewed from a camera aircraft flying above and to their right.

![Four F-16CMs break left one at a time over open water while an accompanying aircraft films from above and to the right](media/readme/f16cm-echelon-break.gif)

The GIF shows the in-game result of the example prompt. The camera aircraft keeps filming as the four jets peel off one at a time. [Dynamic formation workflow](.agents/skills/warlens/references/dynamic-formation.md)

## Reference vs. War Thunder

The reference is on the left and the in-game recreation is on the right. Click either image to open it at full size.

### Formation and camera studies

| Reference image | War Thunder recreation |
| :---: | :---: |
| <a href="https://forum-en-cdn.warthunder.com/original/4X/d/7/e/d7e17ad48f468305c5cd1e710fc0a692f0664dee.jpeg"><img src="https://forum-en-cdn.warthunder.com/optimized/4X/d/7/e/d7e17ad48f468305c5cd1e710fc0a692f0664dee_2_1000x666.jpeg" width="480" alt="Reference image for formation study 1"></a> | <a href="https://forum-en-cdn.warthunder.com/original/4X/2/b/4/2b4f07d12bf067fe56e9e5fe075bf284d95859f6.jpeg"><img src="https://forum-en-cdn.warthunder.com/optimized/4X/2/b/4/2b4f07d12bf067fe56e9e5fe075bf284d95859f6_2_1000x562.jpeg" width="480" alt="War Thunder recreation of formation study 1"></a> |
| <a href="https://forum-en-cdn.warthunder.com/original/4X/2/4/d/24dc4c4434e940a3178cdf2ef521a74cb9ca6491.jpeg"><img src="https://forum-en-cdn.warthunder.com/optimized/4X/2/4/d/24dc4c4434e940a3178cdf2ef521a74cb9ca6491_2_1000x562.jpeg" width="480" alt="Reference image for formation study 2"></a> | <a href="https://forum-en-cdn.warthunder.com/original/4X/8/e/3/8e37b2b68dd1778f1723ad4a3832ae2f8834d704.jpeg"><img src="https://forum-en-cdn.warthunder.com/optimized/4X/8/e/3/8e37b2b68dd1778f1723ad4a3832ae2f8834d704_2_1000x562.jpeg" width="480" alt="War Thunder recreation of formation study 2"></a> |
| <a href="https://forum-en-cdn.warthunder.com/original/4X/7/b/2/7b22cabae2c4545bfa76c1b8ffd7aa284539f913.jpeg"><img src="https://forum-en-cdn.warthunder.com/original/4X/7/b/2/7b22cabae2c4545bfa76c1b8ffd7aa284539f913.jpeg" width="480" alt="Reference image for formation study 3"></a> | <a href="https://forum-en-cdn.warthunder.com/original/4X/b/6/7/b67969046d48249e4c2774a9693497570772bcd2.jpeg"><img src="https://forum-en-cdn.warthunder.com/optimized/4X/b/6/7/b67969046d48249e4c2774a9693497570772bcd2_2_1000x562.jpeg" width="480" alt="War Thunder recreation of formation study 3"></a> |

[Original forum showcase](https://forum.warthunder.com/t/warlens-recreating-real-life-photographs-in-war-thunder-with-ai-and-cdk-wip/370844/1)

### F-16 pair · Experimental loadout recognition

| Reference image | War Thunder recreation |
| :---: | :---: |
| <a href="https://forum-en-cdn.warthunder.com/original/4X/a/f/1/af178ee681b0c1e146b1eb4f450d69b57ec7b7aa.jpeg"><img src="https://forum-en-cdn.warthunder.com/original/4X/a/f/1/af178ee681b0c1e146b1eb4f450d69b57ec7b7aa.jpeg" width="480" alt="Reference image for the two F-16s"></a> | <a href="https://forum-en-cdn.warthunder.com/original/4X/5/d/d/5dd97c5396a23b128dbb1e3d36a9e910c95c8d05.jpeg"><img src="https://forum-en-cdn.warthunder.com/optimized/4X/5/d/d/5dd97c5396a23b128dbb1e3d36a9e910c95c8d05_2_1000x562.jpeg" width="480" alt="War Thunder recreation of the two F-16s"></a> |

WarLens attempted to match the two aircraft’s external stores as well as their formation and camera angle. The reported run took under five minutes, including loadout recognition. In this test, the recognizer confused the background aircraft’s APKWS pods with GBU-38s and misidentified some foreground AIM-9s as bombs. Small stores in low-resolution references still need visual review. [Loadout update](https://forum.warthunder.com/t/warlens-recreating-real-life-photographs-in-war-thunder-with-ai-and-cdk-wip/370844/3) · [Timing and setup discussion](https://forum.warthunder.com/t/warlens-recreating-real-life-photographs-in-war-thunder-with-ai-and-cdk-wip/370844/5)

### F-5E · Experimental launch-moment photography

| Reference image | War Thunder recreation |
| :---: | :---: |
| <a href="https://forum-en-cdn.warthunder.com/original/4X/1/1/7/1179c6fc002e0e104ada859325a883e4d977fe79.jpeg"><img src="https://forum-en-cdn.warthunder.com/optimized/4X/1/1/7/1179c6fc002e0e104ada859325a883e4d977fe79_2_1000x610.jpeg" width="480" alt="Reference image for the F-5E launch moment"></a> | <a href="https://forum-en-cdn.warthunder.com/original/4X/f/2/e/f2e08989465a222b0f42ae88c33357b9837f1325.jpeg"><img src="https://forum-en-cdn.warthunder.com/optimized/4X/f/2/e/f2e08989465a222b0f42ae88c33357b9837f1325_2_1000x562.jpeg" width="480" alt="War Thunder recreation of the F-5E launch moment"></a> |

A tested CDK scene uses a native in-game launch, a camera cut, and a freeze so the player can capture the moment. Exact timing and visual matching are still being refined. [Launch-moment update](https://forum.warthunder.com/t/warlens-recreating-real-life-photographs-in-war-thunder-with-ai-and-cdk-wip/370844/6)

Reference images and in-game captures are shown as posted in the forum thread.

## What works today

- **Text-to-scene and photo recreation.** Start with a shot description or recreate the framing of a supplied image. Refine camera position, aircraft attitudes, and formation spacing through visual feedback.
- **Dynamic scenes from text.** Describe aircraft motion and camera behavior in plain language. The bundled presets cover moving formations and several camera moves.
- **Editable local missions.** WarLens writes a BLK mission, a mission-name CSV, and a scene manifest. Preview the layout in the CDK and open the installed mission in **User Missions** to check the result in-game.
- **Optional aircraft segmentation.** YOLO11n-seg proposes outlines, and SAM 2.1 Tiny helps separate missed or overlapping aircraft using image prompts. You can also match the scene visually without installing the models. [Segmentation workflow](.agents/skills/warlens/references/aircraft-segmentation.md)

Verified examples include single-aircraft camera setups, static multi-aircraft scenes, and the bundled moving formation shots. Loadout recognition and launch-moment capture have early demos. Automatic composition matching, new flight patterns, and longer event sequences still need testing. [Dynamic-scene discussion](https://forum.warthunder.com/t/warlens-recreating-real-life-photographs-in-war-thunder-with-ai-and-cdk-wip/370844/8)

## Get started

1. Open this repository as a workspace in Codex. Use the [WarLens skill](.agents/skills/warlens/SKILL.md) and point it to your local War Thunder installation when you want to install a mission.
2. Attach a reference image or describe the shot. For example:

   > Use $warlens to stage four P-51 Mustangs above the clouds at dawn, with the camera looking across the formation from a neighboring aircraft.

   ![In-game result for the dawn prompt: four P-51 Mustangs above a cloud layer, viewed from a neighboring aircraft](media/readme/p51-mustangs-at-dawn.jpg)

3. Review the generated mission. Open it in the War Thunder CDK to preview the scene, or run the installed mission yourself under **User Missions**.

The scene generator uses Python’s standard library. The optional segmentation workflow requires its own Python packages and local model weights. You can use the skill for ordinary camera and mission work without installing those models. [Mission workflow](.agents/skills/warlens/SKILL.md) · [Model setup](.agents/skills/warlens/references/aircraft-segmentation.md)

## Roadmap

The first free, open-source skill release is targeted for late December 2026. This repository documents Codex usage, and Claude Code is also envisioned for the skill release. A standalone version that uses your own LLM API key is a longer-term plan.

The next priorities are easier setup, more reliable photo matching, steadier dynamic scenes for short films, support for ground and naval vehicles, and environmental details such as vegetation and smoke. [Release plans and discussion](https://forum.warthunder.com/t/warlens-recreating-real-life-photographs-in-war-thunder-with-ai-and-cdk-wip/370844)

If you try WarLens, share the shot you want to recreate, the part of the CDK workflow that slows you down, or a reference and recreation that show where the tool missed. [Share feedback on the War Thunder forum](https://forum.warthunder.com/t/warlens-recreating-real-life-photographs-in-war-thunder-with-ai-and-cdk-wip/370844)
