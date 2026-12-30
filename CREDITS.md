# 胧月 叁 · 修罗试炼

朔夜、赤鬼武者、鸦天狗、雪女、雷公、三尾灵狐、六臂修罗、四件修罗兵器、神社、倒悬鸟居和战斗演出均为本项目制作。Blender 的角色铠甲、面具、布料和庭院保留了可分层编辑的模型。动作由项目的 C++ 程序根据战斗状态和关节约束计算。选将肖像和图鉴三视图由 Blender Cycles 从角色模型渲染。

## 纹理与模型

新版朔夜、赤鬼武者、鸦天狗和雷公的手、足及部分下颌以 Blender Studio 和社区的 [Human Base Meshes 1.4.1](https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip)（CC0）为基础。面具、甲胄、羽翼、雷鼓和兵器按本项目的角色原稿建模。战斗版本在 Blender 中分层绑定，UE 通过同一套握点和足底约束驱动网格。四位角色还附有可在 Blender 中逐帧编辑的原地动作。

雪女「霜华」的脸和手使用 Blender Studio 与社区发布的 [Human Base Meshes](https://www.blender.org/download/demo-files/#assets)（CC0）作为起始拓扑，经过重新塑形和蒙皮。战斗动作在 Blender 中制作，UE 运行时叠加足底校正和发束、振袖、裙摆的动态解算。

月夜天幕、积水石板、面具彩绘及披风纹样使用本项目生成的图像。以下基础资源来自 [Poly Haven](https://polyhaven.com/license)，采用 CC0 授权。太刀按握点重新调整比例，并增加护手与发光刃纹。岩石按场景重新摆放，织物、木材、金属等贴图参与游戏材质混合。

| 资源 | 作者 |
| --- | --- |
| [Antique Katana 01](https://polyhaven.com/a/antique_katana_01) | Tal Swicegood |
| [Rock Moss Set 01](https://polyhaven.com/a/rock_moss_set_01) | Kless Gyzen |
| [Trident Maple Bark](https://polyhaven.com/a/trident_maple_bark) | Charlotte Baglioni |
| [Japanese Cedar Planks](https://polyhaven.com/a/japanese_cedar_planks) | Charlotte Baglioni、Rico Cilliers |
| [Quatrefoil Jacquard Fabric](https://polyhaven.com/a/quatrefoil_jacquard_fabric) | colormass、Rico Cilliers |
| [Rock Pitted Mossy](https://polyhaven.com/a/rock_pitted_mossy) | Dimitrios Savva、Rico Cilliers |
| [Fabric Leather 01](https://polyhaven.com/a/fabric_leather_01) | Rob Tuytel |
| [Blue Metal Plate](https://polyhaven.com/a/blue_metal_plate) | Rob Tuytel |

## 声音

原始配乐 Oboro、镜界配乐 Kagami、金属拟音 Steel 和庭院环境声 Rain 由 Sound 为本项目生成，分段、剪辑和混音后用于开场、交锋、血月、镜界和结算。镜界的钟声和残影预警音取自 Kagami。环境声包括檐下风铃、夜风和水花。脚步音与足部落点同步，浏览器额外合成了低频风声。原始音轨和游戏片段位于工程的 Art/Audio 与 Art/Mix。

## 软件与字体

UE 工程使用 Epic Games 的 Unreal Engine 5.9。网页直跑版内含引擎编译出的 WebAssembly 运行时。使用引擎或对外发行前请查看 [Unreal Engine 许可](https://www.unrealengine.com/eula/unreal)。引擎随包的声明见 Wasm/NOTICES.txt。

“Oboro uses Unreal® Engine. Unreal® is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere.”
“Unreal® Engine, Copyright 1998 – 2026, Epic Games, Inc. All rights reserved.”

游戏标题使用 [Ma Shan Zheng](https://github.com/googlefonts/mashanzheng) 毛笔字形子集，遵循 SIL Open Font License 1.1。网页直跑版附带 Wasm/shell/OFL.txt，开发工程附带 web/OFL.txt。

## 其他版本

本机串流使用 [Epic Pixel Streaming Infrastructure](https://github.com/EpicGames/PixelStreamingInfrastructure) 的信令与浏览器组件，许可见 [EPIC-LICENSE.md](tools/stream/EPIC-LICENSE.md)。服务仅在本机回环地址监听。

轻量预览使用 Three.js 0.180.0，遵循 MIT 许可。轻量版的 licenses 目录附引擎与字体许可全文。
