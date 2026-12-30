# 胧月 · 一名剑客，三位守门人

[原画与模型对照册](../../../output/pdf/Oboro-Comparison.pdf)　·　[打开离线人物志](../../../Showcase/Guardians-02/index.html)　·　[四人雨夜定妆](../../../Showcase/Guardians-02/Four-Characters.png)　·　[同一比例的正面](../../../Showcase/Guardians-02/Scale-Front.png) / [背面](../../../Showcase/Guardians-02/Scale-Back.png)　·　[造型画册](../../../Showcase/Guardians-02/README.md)

四人都保留三份可编辑的 Blender 5.3.1 高模。先看雨夜工程，按数字键盘 0 退出相机，选中部件后按数字键盘小数点可对准该部件。打开工程即可编辑，无需额外插件。制作环境使用 Cycles 与 AgX。

| 人物 | 雨夜与持械转台 | 自然站姿转台 | 装备陈列 |
| --- | --- | --- | --- |
| 月影 · 朔夜 | [Sakuya-Duel](Sakuya/Sakuya-Duel.blend) | [Atelier](Sakuya/Sakuya-Atelier.blend) | [Relics](Sakuya/Sakuya-Relics.blend) |
| 镜界 · 赤鬼武者 | [Akaki-Duel](Akaki/Akaki-Duel.blend) | [Atelier](Akaki/Akaki-Atelier.blend) | [Relics](Akaki/Akaki-Relics.blend) |
| 风葬 · 鸦天狗 | [Tengu-Duel](Tengu/Tengu-Duel.blend) | [Atelier](Tengu/Tengu-Atelier.blend) | [Relics](Tengu/Tengu-Relics.blend) |
| 万钧 · 雷公 | [Raijin-Duel](Raijin/Raijin-Duel.blend) | [Atelier](Raijin/Raijin-Atelier.blend) | [Relics](Raijin/Raijin-Relics.blend) |

## 怎么看模型

- **Duel** 打开后是持械姿势。场景列表中选择「持械转台」，空格播放。两处引用同一套角色，回到「雨夜定妆」编辑人物。80 组内的部分环境物件在视口隐藏，按 Alt + H 可显示，F12 渲染照常包含它们。
- **Atelier** 用站姿检查身形和服装。大件武器、背轮、鼓架和双层羽翼收起，肩背与腰部更好观察。持械与站姿分别塑形，衣褶、重心、发束和手势随姿势调整。
- **Relics** 展示关键部件。为便于看清细节，部分器物有旋转、放大。装配比例以 Duel 为准。
- **Rendering** 工作区内有一张已打包的成片，按 Home 适应窗口。预览图只供查看。模型、雨滴、材质和灯光都在场景内，可重新渲染。Scripting 工作区的「打开先读」文本列有机位和画幅。
- **切换相机**　在大纲视图选中机位，将鼠标放到 3D 视口，按 Ctrl + 数字键盘 0，或使用视图菜单里的相机选项。输出属性里按机位名设置宽高。机位的自定义属性 `PrintSize` 与 `Samples` 也列出了画幅和采样数。

世界单位为米，向上为 +Z，角色朝 −Y，正对角色时画面右边是角色的左侧。00 是控制对象，01 至 10 是人物与兵装，90、91 是相机与灯光。转台每秒 24 帧，取 1 至 216 帧，正面、左侧、背面、右侧分别在第 1、55、109、163 帧。第 217 帧回到起点，成片省略重复端点。

## 对着原稿看

- **朔夜**　[白狐面](../../../Showcase/Guardians-02/Sakuya/Sakuya-Close.png)的朱焰、蓝眼和釉面开片藏在[竹笠](../../../Showcase/Guardians-02/Sakuya/Sakuya-Kasa.png)下。40 道笠骨承托 280 片竹篾。左肩单侧披甲，右手执刀、左手按鞘。[月鹤绣纹](../../../Showcase/Guardians-02/Sakuya/Sakuya-Embroidery.png)沿披风两面的起伏铺开。[背后机位](../../../Showcase/Guardians-02/Sakuya/Sakuya-Player.png)可看清双巾、低马尾和披风各自的走向。
- **赤鬼武者**　[鬼面与盔下白发](../../../Showcase/Guardians-02/Akaki/Akaki-Close.png)下方是层叠赤甲和[八瓣家纹](../../../Showcase/Guardians-02/Akaki/Akaki-Crest.png)。主手握大太刀，背轮四条铜臂分持祭器。[看背面](../../../Showcase/Guardians-02/Akaki/Akaki-Guard-Back.png)可辨别肩甲、披风、轮架和四臂之间的前后关系。
- **鸦天狗**　长翼从肩后抬起，短翼从腰后展开。[近看飞羽](../../../Showcase/Guardians-02/Tengu/Tengu-Plume.png)的羽轴和蓝黑层次，再看[扇面和掌心](../../../Showcase/Guardians-02/Tengu/Tengu-Fan.png)以及[单齿木屐](../../../Showcase/Guardians-02/Tengu/Tengu-Profile.png)。
- **雷公**　[盘角、赤眉和獠牙](../../../Showcase/Guardians-02/Raijin/Raijin-Close.png)围住发光的眼睛。背后七鼓排成上弧，[鼓面](../../../Showcase/Guardians-02/Raijin/Raijin-Thunder.png)两侧都有三巴纹。腰部有[注连绳、纸垂和围裙](../../../Showcase/Guardians-02/Raijin/Raijin-Knot.png)，两把金刚槌以铜肋包住玉芯。

## 对阵与制作范围

以雨庭为场地，朔夜与每位对手用原尺寸同场拍摄。全景看站位和兵器的距离，肩后机位看角色遮挡。鸦天狗的对阵镜头单独调整了头部朝向。

| 对手 | 全景 | 朔夜肩后 |
| --- | --- | --- |
| 赤鬼武者 | [双刀相向](../../../Showcase/Guardians-02/Akaki/Akaki-Encounter.png) | [修罗轮](../../../Showcase/Guardians-02/Akaki/Akaki-Gaze.png) |
| 鸦天狗 | [山风](../../../Showcase/Guardians-02/Tengu/Tengu-Encounter.png) | [展翼](../../../Showcase/Guardians-02/Tengu/Tengu-Gaze.png) |
| 雷公 | [雷庭](../../../Showcase/Guardians-02/Raijin/Raijin-Encounter.png) | [金刚槌](../../../Showcase/Guardians-02/Raijin/Raijin-Gaze.png) |

本目录是造型原件。转台由根对象匀速旋转，衣发为静态塑形。对阵图为 Blender 离线渲染。UE 游戏使用另行减面和绑定的战斗网格，完整游戏仓库中的对应工程位于 `Art/Studies/Guardians-Combat`。离线人物志压缩包专供造型评审，内含转台视频。

[朔夜原稿](../../Concepts/Sakuya-02/README.md)与[守门人原稿](../../Concepts/Guardians-02/README.md)是造型依据。原稿各视角间不完全一致的部位，以一个三维装配关系为准。手、足和部分下颌等起始拓扑取自 Blender Studio 与社区的 [Human Base Meshes 1.4.1](https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip)，资源包随附说明列为 CC0。具体来源及复现方式见[建模说明](../../../tools/forge/guardians/README.md)。
