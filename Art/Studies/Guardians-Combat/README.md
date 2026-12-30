# 胧月 · 战斗骨架与动作

直接用 Blender 5.3 打开下表中的文件。选中角色骨架，在动作编辑器里选择片段。每段从第 1 帧开始，按空格播放。需要调姿时，在视图叠加层中显示骨骼。身体、武器、衣料、发束和背部装置可分组选择。

| 模型 | 骨骼与定位点 | 三角面 | 动作 | 推荐片段 | UE 实机 |
| --- | ---: | ---: | ---: | --- | --- |
| [朔夜](Sakuya-Combat.blend) | 80 | 273,719 | 13 | First draw 拔刀、Three cuts 三连斩、Noto 纳刀 | [狐面与刀鞘](../../../Showcase/Guardians-Combat/Sakuya.png) |
| [赤鬼武者](Akaki-Combat.blend) | 86 | 213,178 | 12 | Four vows 展轮、Broken vow 断臂 | [六臂修罗](../../../Showcase/Guardians-Combat/Akaki.png) |
| [鸦天狗](Tengu-Combat.blend) | 63 | 208,246 | 11 | Falling wind 起飞与俯冲 | [羽扇与四翼](../../../Showcase/Guardians-Combat/Tengu.png) |
| [雷公](Raijin-Combat.blend) | 58 | 299,411 | 11 | Seven peals 霍然举槌、雷鼓回震 | [七曜雷鼓](../../../Showcase/Guardians-Combat/Raijin.png) |

## 哪个文件用来改什么

- [造型工程](../Guardians-02/README.md)保留高精度的甲片、纹样、发丝和兵器。游戏网格从持械版中提取握柄、上身与武器，从站姿版中提取下肢和长披风，再减面、重建细线、烘焙近距离遮蔽并绑定。每个顶点最多四个影响骨骼，权重和 UE 版一样量化为 8 位。
- 本目录的战斗工程以米为单位，正面朝 −Y。每秒 30 帧，47 段动作共 4,123 帧。文件中的姿态来自[运行时求解器](../../../Source/Oboro/GuardianMotion.h)按 120 Hz 计算的原地演示，每四步记录一帧。战斗中的位移、转向、变速、停顿和受击由引擎实时处理。雨水、受击闪光、灰化与倒影也由 UE 绘制。
- 可在战斗工程中改姿态并比较轮廓。游戏运行时直接读取 UE 骨骼网格并用 C++ 驱动，改动演示工程的曲线不会自动改变实战。修改招式应调整 [Pose.h](../../../Source/Oboro/Pose.h) 或求解器。雪女继续使用[霜华动作工程](../Yuki-Combat/README.md)。

## 重建

在仓库根目录执行。已有 UE 资源可以直接使用。以下命令会重新生成战斗工程和绑定表，请先保存需要保留的自定义修改。

```bash
bash tools/forge/armory/forge.sh
bash tools/unreal/build.sh
bash tools/unreal/guardians.sh
python3 tools/forge/armory/review.py
```

第一步需要 Blender 5.3 和支持 C++20 的编译器。可通过 `BLENDER`、`CXX` 指定路径。它先生成 `Intermediate/Guardians` 下的临时文件和 `Source/Oboro/GuardianBind.inl`，然后导出上述四个工程。脚本重新打开输出，检查每段首、中、末帧的骨骼变换，另外在中帧逐顶点比对线性蒙皮与引擎输入值。后续步骤需要本机的 UE 5.9 和 Xcode。最后一步以固定输入分别出战，检查四种结算和关键帧。实机图写入 `Showcase/Guardians-Combat`。

重制网页选将图和三视图时，先按[造型工程说明](../../../tools/forge/guardians/README.md)输出原始画面，再用安装了 FFmpeg 的环境执行 `python3 tools/forge/armory/cards.py`。网页运行时只加载导出的图像和 UE 资源，无需 Blender。
