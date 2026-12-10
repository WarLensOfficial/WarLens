# 飞机照片的实例分割

用于从参考照片和同画幅的 CDK／游戏截图取得可比较的逐机轮廓。环境与天气先按 [照片环境](photo-environment.md) 分析。分割只定位飞机的可见像素。机型由用户说明或看图判断并另据 Wiki／本机资产核对，可按实例编号记录。

## 实测流程

1. 从原图确认有效画幅，去黑边并记录裁切。先用 `YOLO11n-seg` 找 `airplane` 类并输出像素掩膜。显示纯掩膜叠图检查漏检、重复、裁切、遮挡和出画。候选数与预计数量一致时仍要检查粘连。
2. 按图中可见的机身为各机编号。在机鼻内侧、座舱或机身中段等彼此易区分的位置放前景点。保留唯一命中自身而未跨到邻机的 YOLO 掩膜。有漏检、歧义或粘连的单位才交给 `SAM 2.1 Tiny`。给该机多个可见前景点，邻机的明确部位作为排除点；需要时补额外负点。提示点由助手看图选取，用户已有标注也可复用。
3. 复核分割叠图、轮廓交界及每架位置。允许 `unresolved`，重叠像素保留为冲突，缺失实例或严重遮挡的完整轮廓不用于逐机几何拟合。可用可见稳定地标或整组占幅继续。按有效画幅对齐后，用近远机中心、可见机身宽度和相对间距筛选构图；跨机型的宽度不能直接当深度，需结合尺寸先验。把名义投影与 CDK／实机截图分别记录。

## 本地入口

用项目 `.venv` 的 PyTorch、Ultralytics、NumPy、Pillow；只有执行 SAM 补分割才加载 Transformers（实测 4.57.3）。模型权重与输出放在忽略的 `outputs/` 或 `workspace/`。示例路径是本机已经下载的权重位置，如不在该目录，传入实际本地路径。

```powershell
& .\.venv\Scripts\python.exe .agents\skills\warlens\scripts\segment_aircraft.py reference.png `
  --yolo-weights outputs\yolo11_smoke\yolo11n-seg.pt --output outputs\photo_candidates
```

第二次用新输出目录，同时传 `--prompts points.json --sam-checkpoint outputs\sam2_prompt_test\checkpoint`。提示 JSON 使用下列格式。`crop_xyxy` 可省略，`points` 和 `negative_points` 均为裁切后的整数像素坐标，`aircraft` 列表顺序就是输出实例 ID 顺序。

```json
{
  "crop_xyxy": [0, 80, 2560, 1360],
  "aircraft": [
    {"points": [[420, 520], [500, 510]], "negative_points": [[630, 480]]},
    {"points": [[630, 480], [675, 475]]}
  ]
}
```

输出 `yolo.jpg`、`segmentation.jpg`、`segmentation.json`、`masks.npz` 和 `instance_ids.png`。像素编号 `0` 表示未被当前掩膜覆盖，`1–254` 为实例，`255` 表示冲突。未提供提示时，所有编号都是待复核候选。单掩膜与其他掩膜重叠达到自身面积的 10% 时标记 `needs_review`，此值用于提示人工核对。`--image-size` 默认 1280，`--confidence` 默认 0.25，按小目标漏检和误检情况调整并记录。

## 已验证范围

- T17 八机混编原图，YOLO 产生八个候选。七个轮廓保留，SAM 通过人工视觉提示补分割一架与邻机粘连的 F-4F。局部仍有重叠。此流程支持用轮廓建立可用的初始构图，最终机位由 V02 实机反馈修正，开阔海面薄云版 V04 获用户验收。
- 《Devotion》密集五机图，原 YOLO 只有两个掩膜。加前景和排除点能大致分出五个主体，但交界仍有串色和漏边。见原始对照 `outputs/sam2_prompt_test/comparison.jpg`。通用入口标记较大的重叠区域，提示不足的候选留为 `unresolved`。当前全自动选点、遮挡处完整轮廓、通用候选排序及无人值守截图迭代仍待验证。
