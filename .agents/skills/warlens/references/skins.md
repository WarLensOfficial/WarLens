# 本地自定义涂装：多机分别指定

按用户要求只使用本地 UserSkins 资源时，先检索对应机型的 BLK，读取 replace_tex 并验证每个纹理存在，不因目录名字相近就混用其他型号。多个来源的主贴图哈希不同可证明资源不同，不能证明实机显示正确。

只在任务 props 填 UserSkins 目录名不足以确认 AI 涂装可用。官方参考：https://wiki.warthunder.com/cdk/1212-custom-units-creation （Applying custom skins to existing units）。T05 使用每架飞机一个命名派生单位：在 `content/pkg_local/gameData/flightModels` 新增独立 BLK，include 原机型，添加 skin{name, replace_tex...}，任务引用新 unit_class 并在 props 指定 skin 名。

将来源 BLK 中 to 路径解析为该来源文件目录下的纹理，校验路径位于 UserSkins 内，再转为 `UserSkins/...` 路径。保留所有 from 匹配、正常/损伤、法线和附属贴图映射；不只替换颜色主贴图。源涂装、机库选择和原游戏文件不修改。

项目实验脚本：`experiments/T05_f104g_custom_skins/generate.py`、`install.py`。输出包持有四个单位定义及资源来源/哈希清单；安装器在写入前检查所有目标冲突，禁止覆盖，失败只回滚本次新增文件。纹理引用原位置，不复制到技能资源或提交 Git。新增本地单位后建议用户自行重启游戏再运行。

首轮场景 `warlens_f104g_china_low80_4skins_v01`：长机4400、左僚机4391、右僚机4301、尾机4356，沿用已通过的低空仰拍场景。用户实机确认「不错，符合我要求了。这项检测通过」，因此该四机不同本地涂装组合已验收，输出包记录为 user_confirmed_pass。确认范围为当前客户端、该机型及四套资源，不泛化成所有机型/涂装均可用。通用 scene.py install 仅支持两个任务文件，不用于安装本实验的派生单位，必须使用 T05 安装器。
