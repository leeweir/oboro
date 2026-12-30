# 胧月 · 雪女「霜华」

一把扇张开，一把收在身侧。她不再笑了，笑意留在那半张面具上。

[持扇成片](../../../Showcase/Yuki-02/Yuki-Key-Art.png)　·　[灰模](../../../Showcase/Yuki-02/Yuki-Clay.png)　·　[自然站姿三视图](../../../Showcase/Yuki-02/Yuki-Turnaround.png)　·　[持扇三视图](../../../Showcase/Yuki-02/Yuki-Guard-Turnaround.png)　·　[建模与复现](../../../tools/forge/yuki02/README.md)

## 看造型

在附带原画和转台的本地造型评审包内，保留文件夹结构，双击 `Showcase/Yuki-02/index.html`。选择“滑动对照”后，左侧显示原画，右侧显示 Blender 实渲。“原画”可查看原作的完整画幅。方向键切换镜头，Esc 返回实渲。转台可以播放、暂停和拖动，按住 Shift 再按方向键可逐帧检查。暂停后切换“持扇”和“自然站姿”，可在同一角度看两套造型。

## 打开 Blender

使用 Blender 5.3.1 制作，渲染器为 Cycles。每一份工程都可单独移动。毛发、织纹、材质和相机已存入文件，不需要运行脚本或连接网络。

| 工程 | 内容 |
| --- | --- |
| [Yuki-Frostbride.blend](Yuki-Frostbride.blend) | 雪夜持扇。包含角色、双扇、冰轮、冰池、鸟居、阶梯、石灯、雪松和落雪。第二个场景是持扇转台。 |
| [Yuki-Atelier.blend](Yuki-Atelier.blend) | 棚拍自然站姿。取下双扇和冰轮，以便检查袖口、肩甲和背面。时间轴上有九秒的匀速转台。 |
| [Yuki-Relics.blend](Yuki-Relics.blend) | 独立陈列双扇、六晶冰轮和金缮残面。为看清做工，各件分别缩放。实际佩戴比例请参考持扇工程。 |

- **Layout** 进入实体视图，方便选择和编辑。数字键盘 `0` 进出相机视角。实体模式会简化眼妆、布纹、发丝和冰晶的显示。
- **Rendering** 内嵌该工程的实渲预览。将鼠标放在图像编辑器内按 `Home` 可适应窗口。预览是静态的，修改造型后按 `F12` 重新渲染。预览图不参与材质或合成。
- **Modeling** 可从透视视图检查轮廓。`00` 是变换控制对象，`01–09` 是各组零件。持扇工程的 `80` 为雪庭，`90` 和 `91` 为镜头和灯光。隐藏的 `99` 保留低密度面部底网。
- **Scripting** 的文本编辑器内附有工程说明、机位与对应画幅。成片使用 AgX 色彩管理。

在 `Yuki-Frostbride.blend` 右上角场景菜单切换到“持扇转台”，按空格即可播放。该场景复用主场景的角色集合和脚下冰纹。要调整扇骨、头发或衣摆，请回到 `hero` 场景编辑，修改会同步到转台。`Yuki-Atelier.blend` 打开后即可直接播放自然站姿。

| 两套转台时间点 | 正面 | 她的左侧 | 背面 | 她的右侧 |
| --- | --- | --- | --- | --- |
| 帧号 | 1 | 55 | 109 | 163 |
| 角度 | 0° | 90° | 180° | 270° |

时间轴每秒 24 帧，第 217 帧与起点重合，导出 1–216 帧组成无重复端点的循环。两套转台均为根对象带动整套造型旋转，灯光和镜头固定。

## 近看

- [面容](../../../Showcase/Yuki-02/Yuki-Close.png) 与 [金缮残面](../../../Showcase/Yuki-02/Yuki-Kintsugi.png)　右鬓的残面有镂空眼窝、开片釉、金边和线穗。
- [冰肩甲](../../../Showcase/Yuki-02/Yuki-Portrait.png) 与 [大扇](../../../Showcase/Yuki-02/Yuki-Fan.png)　肩甲分层搭接。右手十四尖，左手七尖，背后是一圈六枚菱晶。
- [红绳双铃](../../../Showcase/Yuki-02/Yuki-Obi.png) 与 [银线梅枝](../../../Showcase/Yuki-02/Yuki-Embroidery.png)　束结用多股曲线编成。四朵红梅沿着渐染裙摆下行。
- [横幅](../../../Showcase/Yuki-02/Yuki-Duel.png)、[持扇背面](../../../Showcase/Yuki-02/Yuki-Guard-Back.png) 与 [器物陈列](../../../Showcase/Yuki-02/Yuki-Catalog.png)

## 制作范围与来源

这是供造型确认的高精度三维模型。持扇和自然站姿单独塑形，褶皱、发束、扇柄和冰甲叠片随姿势调整。这两份造型工程保留静态高模。[战斗工程](../Yuki-Combat/README.md)从持扇造型提取网格、绑定骨骼并制作动画。实际游戏由 UE 实时解算发束和衣摆。

造型以已确认的定妆与三视图为依据。头部与手部使用 Blender Studio 和社区的 [Human Base Meshes](https://www.blender.org/download/demo-files/#assets) 作为起始拓扑，资源包说明为 CC0。仅截取需要的几何，并对脸型、五官和手部姿态重新塑形。其余服装、发型、器物和雪庭由本项目构造。

[建模与复现说明](../../../tools/forge/yuki02/README.md)
