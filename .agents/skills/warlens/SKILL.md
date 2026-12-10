---
name: warlens
description: 为战争雷霆生成和修改可复现的军事摄影任务，安装 BLK 场景并记录用户实机反馈。用于 WarLens 场景创作、侧面机位和 CDK 任务迭代；不用于实战自动操作。
metadata:
  version: "0.1.13"
---

# WarLens

将画面要求变为可编辑的任务文件，交付名称和手动查看步骤。已有单机侧面/斜向摄影、显式布局静态编队及混合五机、八机照片场景的用户验收记录；新机位、队形和姿态组合仍需实测。

## 执行方式

- 读取项目 `AGENTS.md` 和 `config/local.json`（若存在），确认游戏路径和用户要求。
- 本项目用户自行启动游戏和运行任务。没有另行明确授权时，不启动游戏、不操作游戏界面。
- 首次创作或修改机位前，阅读 [references/baseline.md](references/baseline.md)。已通过的是 F-15EX V04 的组合，不是所有 CDK 相机参数。
- 每次按原照片还原场景，先按 [照片环境与天气](references/photo-environment.md) 分析并记录背景、地表、云量、能见度和光照，确认地图与预设依据，再拟合构图和生成任务。
- 照片与截图的飞机轮廓按 [飞机实例分割](references/aircraft-segmentation.md) 获取。先用 YOLO 初筛，对粘连或漏检实例采用看图选点的 SAM 2.1 Tiny 补分割。构图、机位和改动范围遵循 [照片构图](references/photo-composition.md)。T17 八机开阔海面薄云 V04 已获用户验收。
- 照片复刻优先在 CDK 中预览、截图与比对构图，收敛后交由用户进游戏验收，减少用户反复截图。T13已验证原生F-84G四机；T15又验证隔离索引下的F-15/F-16五机真实模型与原生截图。编辑器相机/FOV仍有未校准现象，不能据此直接回写已验收机位；全机型索引、稳定自动重载及自动校正链路仍待验证。遇到空机型时按该参考的资源诊断执行，不保存覆盖任务。
- 操作 CDK 预览、排查模型不显示、运行批处理或导出截图时，先读 [references/cdk-preview-operations.md](references/cdk-preview-operations.md)。复用已验证隔离环境，分别验收模型导出和相机校准；同类相机异常连续两轮无明确改善时转入独立校准，避免在构图任务中反复试参。
- 沙漠低空、混合机型照片或需保留布局来修正观察角时，另读 [references/desert-photo.md](references/desert-photo.md)。T14 当前首选是用户确认“空间关系正确”的 V07；不得扩大为烟火、历史涂装或完整照片复刻通过。
- 用项目 `.venv` 的 Python 运行本技能 `scripts/scene.py`，脚本仅需标准库。以下脚本位置应替换为当前技能实际路径。

## 生成与安装

使用新的 `warlens_` 开头的小写任务 ID。沿用用户指定参数；未指定时可采用基线并说明，无需为例行参数选择再次询问。

```powershell
& .\.venv\Scripts\python.exe .agents\skills\warlens\scripts\scene.py create --name warlens_f15ex_right_01 --output outputs\warlens_f15ex_right_01
```

可选参数：`--aircraft f_15ex --altitude 5000 --side right --distance 45 --fov 40 --duration 12`，默认即为这些值。`left` 是另一侧配置，不代表已完成实机验收。速度、挂载和默认涂装沿用模板；初版不承诺精确速度控制。

斜向机位可用 `--camera-offset X Y Z` 直接指定 `flat_offs`，覆盖 `--side/--distance`。中系 F-84G、5000 米、默认朝向、`--camera-offset -30 25 35 --speed 600 --fov 35 --duration 12` 的左后上方场景已获用户验收。不要称其为已验证的通用机体坐标。`--speed` 可修改 CDK 速度参数（默认 900），不保证某个实际空速。更换慢速飞机时结合机型选择合理初值并记录。

生成包包含 BLK、任务名称 CSV、参数与哈希清单 `scene.json`。检查结果及变更后，当前请求若要求在本机查看场景，安装属于该请求范围：

固定编队摆拍先阅读 [references/formation.md](references/formation.md)，沿用已验收的独立单位、显式位置与暂停方案，使用对应项目实验脚本；通用 `create` 尚未提供该静态模式。取景需容纳整组飞机，不能直接继承单机近景。

`--count 4 --formation diamond --formation-spacing 1.5` 是原生 AI 编队研究配置。T03 V01/V02 已被用户报告无法从起始帧保持摄影所需的相对静止，不作为固定摆拍的默认方案。静态画面验收不代表动态编队或录像通过。

```powershell
& .\.venv\Scripts\python.exe .agents\skills\warlens\scripts\scene.py install outputs\warlens_f15ex_right_01 --game-root "D:\Steam\steamapps\common\War Thunder"
```

工具验证哈希和游戏路径，有同名文件则停止。生成新 ID，不覆盖用户任务。权限受限时使用宿主正常文件写入授权机制。脚本不启动任何程序。

## 交付与反馈

告知实际安装的显示名称、场景参数和验证状态。指导用户返回 **自定义任务 / User Missions** 选择新名称并运行，列表未刷新时重新进入列表。遇到机型所有权提示时记录提示，不购买载具。

用户反馈后，将观察与推测分开记录：

```powershell
& .\.venv\Scripts\python.exe .agents\skills\warlens\scripts\scene.py record outputs\warlens_f15ex_right_01 --result pass --note "用户确认符合要求；反馈原文或截图位置"
```

`--result` 支持 `pass`、`partial`、`fail`。只在用户明确确认通过时记录 `pass`。文件检查、哈希一致和 CDK 解析成功均不能算实机通过。

用户选择旧版为最佳时，更新首选基线及反馈记录，后续从该版派生；将被拒新版标为弃用，不继续以编号最新的一版为基线。保留“当前最佳”的验收范围与尚未解决的差异，不自动扩大为精确复刻或通用能力。

## 修改边界

涉及发射瞬间取景、录像、截图输出或 NVIDIA 照片模式时，先阅读 [references/capture.md](references/capture.md)。T19 F-5E v06 已验收手动发射后自动切镜定格，v10 已验收开场自动演出及左翼单枚离架的摄影构图。立即冻结的静态任务已有0秒录像问题；区分静态预览和录像采集，不将实时画面通过等同于录像/照片模式通过。T07三秒记录窗口方案仍待实测。

涉及本地自定义涂装或多机不同涂装时，阅读 [references/skins.md](references/skins.md)，核对资源引用并使用对应实验安装器。四架中系 F-104G 各用一套不同本地涂装的 T05 场景已获用户实机确认；沿用命名派生单位与显式 skin 引用，不依赖机库长机自动继承。其他机型和涂装组合仍需实测。

普通参数修改优先用生成器。发射瞬间摄影可从已验收的 T19 配置派生。新机型、弹种、自动投放或录像组合应查本机 CDK 或官方资料，并用最小实验验证。可在用户请求范围内扩展本技能和工具，保留成功基线，使用新版本并说明待验证点。

失败时先用截图或记录定位环节，避免同时修改无关参数。飞机已正常生成时，优先检查相机。`flat_linear` 已连续失败，不能当作可用后备。每轮交付一个明确修正版，等待用户结果后再继续依赖实机反馈的工作。
