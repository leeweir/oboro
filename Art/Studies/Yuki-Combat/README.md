# 胧月 · 雪女「霜华」战斗版

[进入游戏](https://leeweir.github.io/oboro/)　·　[Blender 动作库](Yuki-Combat.blend)　·　[实机回放输入](../../../Showcase/Yuki-Combat/Yuki-Web.oboro)　·　[UE 资源](../../../Content/Oboro/Frost)　·　[造型设定](../Yuki-02/README.md)

## 看动作

仓库包含游戏源文件、实机截图、回放输入和试映页。视频和复盘用的 Blender 文件为本地生成物，复录方法见文末。准备好影片后，在本机打开 `Showcase/Yuki-Combat/index.html`。播放器只使用本地文件。四段影片分别是同一局的近景与玩家视角、另一局的雪女胜利、Chrome 的 UE WebGPU 录屏。

- 点击右侧的动作名直接跳转。按 L 循环当前段落，按空格暂停或继续，选 ¼× 或 ½× 放慢观看。按 L 退出循环。
- 前两段从相同时间开始。近景的前 26.3 秒可以随时按 Q 换到游戏相机，也可以暂停后用左右键逐帧对照。当播放超过近景长度时，点击“近景跟拍”会从头开始。
- 三段原生影片都由 UE 游戏视口逐帧输出，固定步长，60 帧/秒。跟拍镜头仅供审片。音频按 UE 同次演算留下的事件表和项目已有音频素材重混。
- 网页影片由浏览器直接采集 Canvas 和 WebAudio，使用原始时间戳。这是一场独立的输入测试。方向键在此片中每次移动 0.1 秒。

双机位衣发慢放 `Yuki-UE-Silk.mp4` 将第 1217 至 1578 帧的两个机位左右并排，按每秒 30 帧播放同一批原帧。此片无声。亦可单看[举扇](../../../Showcase/Yuki-Combat/Yuki-UE-Rise.jpg)、[发束回落](../../../Showcase/Yuki-Combat/Yuki-UE-Silk.jpg)、[三连冰阵](../../../Showcase/Yuki-Combat/Yuki-UE-Ice.jpg)、[迎扇弹反](../../../Showcase/Yuki-Combat/Yuki-UE-Parry.jpg)和[当头下劈](../../../Showcase/Yuki-Combat/Yuki-UE-Whitefall.jpg)的原始视口帧。

## 在 Blender 里对照某一帧

打开本机生成的 `Showcase/Yuki-Combat/Yuki-UE-Poses.blend`。用顶部场景菜单选对局，在时间轴的当前帧框输入下表帧号。鼠标中键旋转视图，滚轮缩放。默认隐藏骨骼，可在“视图叠加层”中打开。

| 场景 | 对应影片 | 可以观察的动作 |
| --- | --- | --- |
| 01 · 修罗对局 | 玩家视角全片，近景跟拍的第 1 至 1578 帧 | 第 611 帧的换手、979 帧的弹反停顿、1269 帧的腾空、1483 帧的第三次落冰 |
| 02 · 雪女取胜 | 雪女取胜全片 | 第 742 帧的下劈、907 帧的回斩、1021 帧的合扇 |

两场动作已包括 UE 的实时发束、衣料惯性、足底校正和战斗停顿。角色固定在原点且面向 −Y，便于转到背面检查每根发束。场地上的整体位移与转向、1.17 倍场景缩放、对手、冰阵和消散特效只在 UE 中出现。Blender 使用造型阶段的材质。网页实录来自独立对局。

这个工程仅供复盘。若要改动游戏中的动作，请使用下文中的源工程，以免重复叠加衣料解算。

## 在本机挑战

在这台 Mac 上双击 [Play-Yuki.command](../../../Showcase/Yuki-Combat/Play-Yuki.command)，直接进入 UE 5.9 的雪女修罗试炼。WASD 移动，J 斩击，K 弹反，空格闪避，L 居合，Q 月影斩。地上的冰阵锁定此前的站位，保持横移，转阶段后留意第三次落冰。

按 C 启用拍照，2 对焦雪女，方向键调整角度和高度，H 隐藏界面。按 C 继续战斗。P 暂停，R 重新挑战。

[Watch-Web.command](../../../Showcase/Yuki-Combat/Watch-Web.command) 启动项目单独打出的网页包。浏览器加载完成后点击进入，即可在 UE 中重演 [Yuki-Web.oboro](../../../Showcase/Yuki-Combat/Yuki-Web.oboro) 记录的那场战斗。按空格暂停，拖动回放进度条，按 Esc 退出回放后可以亲自接战。退出后到终端按 Control + C 停止预览服务。服务只绑定本机，并使用系统分配的空闲端口。各端口有自己的浏览器存储，不会修改线上排行榜。

## 打开动作库

使用 Blender 5.3.1 制作。`Yuki-Combat.blend` 内含 18 个蒙皮部件、134 根骨骼，动作编辑器中有 19 条 `Frost ·` 动作。材质随工程保存，不依赖自动执行脚本。骨架分成身体、战扇、振袖、发束、裙摆、表情与饰物七组。右手 14 根、左手 7 根扇骨可分别编辑。手指保持定妆时的握柄姿势，扇轴与手腕可以独立调整。

打开后默认动作是 `Crescent`。选中骨架，在动作编辑器里切换动作并将场景结束帧设为表中数值。工程每秒 60 帧，Blender 首帧编号为 1，UE 动画数据从 0 开始。游戏运行时会按实际攻击速度、停顿和切换时机重新采样。位移和命中仍由原有战斗逻辑决定。

| Blender 动作 | 结束帧 | 用途 |
| --- | ---: | --- |
| Arrival | 259 | 举扇遮面，睁眼后展开大扇 |
| Vigil | 241 | 待机、呼吸、眨眼 |
| Glide | 61 | 交替换步 |
| Crescent · Return | 121 | 正手横斩与反手回斩 |
| Whitefall · Eclipse · Needle | 121 | 跃起下劈、双扇交错、合扇突刺 |
| Snow_R · Snow_L · Whiteout | 74 | 右、左、双手释放冰阵 |
| Thaw | 61 | 施法收势 |
| Stagger_R · Stagger_L | 37 | 受击偏转与回稳 |
| Kneel | 121 | 破势与跪地 |
| Ascend · Mirror | 145 | 化境与预留的镜界变体。雪女当前规则走 Ascend |
| Fallen | 97 | 落败折身 |
| Triumph | 145 | 胜利合扇 |

五条近战在第 61、70、85 帧标记出手、命中与收势，三条冰阵动作在第 61 帧标记释放。修改动作时保留这些点、骨架静置姿势和片长。用骨盆调整重心，保持根骨不动。

UE 的 `UOboroFrostPlayer` 从原生动画序列取样，叠加足底约束和 85 节实时弹簧链。长发、束发、碎发、振袖、八片裙摆、穗带和铃铛有各自的阻尼、风力和摆角。衣料对身体与小腿做近似碰撞，另有 1,642 个衣缘采样点和 124 个鞋底采样点。快速转向、突进与处决有单独的惯性限制。停顿、暂停和拍照时解算随战斗时间停止。

实时版本使用一档网格精度和发片。布料没有逐纤维模拟或全面自碰撞，极端贴身时仍可能出现局部交叠。Blender 中的基础曲线、UE 实时叠加效果、手绘材质与引擎材质分开保留。UE 网页版在选将与图鉴中显示霜华新造型，Three.js 轻量版保留原模型及对应的图鉴。

## 修改和构建

以下命令在项目根目录执行，按需设置 `BLENDER` 和 `UE_ROOT`。使用随项目配置的本地 UE 5.9、Wasm SDK、FFmpeg 和带 NumPy、SoundFile 的 Python 环境。

**改已有动作**　先保存一份可编辑副本，只回写动作，不改动定妆高模。

```sh
bash tools/forge/hoarfrost/forge.sh from-blender --file /path/to/Yuki-Combat.blend
bash tools/unreal/build.sh
OBORO_FROST=motion bash tools/unreal/frost.sh
```

**从头构建**　以下步骤会从 `../Yuki-02/Yuki-Frostbride.blend` 重新生成本目录中的工程，并更新专用的 `Content/Oboro/Frost`。请将手工改过的动作另存为副本后再执行。

```sh
bash tools/forge/hoarfrost/forge.sh
bash tools/unreal/build.sh
OBORO_FROST=all bash tools/unreal/frost.sh
OBORO_ARCHIVE="$PWD/.tools/atelier-yuki/Web" bash tools/unreal/cook.sh
```

导入脚本只读取项目生成的 `Intermediate/Frost/frost.skin` 和 `frost.dances`，不要导入未知来源的中间文件。网页构建与本机代码编译需要依次执行。网页包保存在独立的本地预览目录。

**复录与验证**　保存到 `Saved/Film-220` 至 `Saved/Film-226`，请为 1440p 视口原帧预留约 20 GB。重新录制同一编号会覆盖该次的临时帧。

```sh
bash tools/forge/hoarfrost/capture.sh game detail chase reverse back challenge
.tools/python/bin/python tools/forge/hoarfrost/verify.py 220 1
.tools/python/bin/python tools/forge/hoarfrost/verify.py 226 1
.tools/python/bin/python tools/forge/hoarfrost/reel.py game close solo silk
bash tools/forge/hoarfrost/forge.sh study
```

`verify.py` 按 UE 导入时的量化权重和逐帧组件空间骨骼，重算所有顶点相对水平地面的高度。`reel.py` 在剪辑前确认不同机位逐帧骨骼与事件完全一致。`reel.py browser` 另需 `BROWSER_RECORDING` 指向本机 `tools/webgpu/playtest.mjs` 以 `CAPTURE=1 TRIAL=6` 录出的目录。

[本次检查记录](../../../Showcase/Yuki-Combat/Verification.json)包含原生对局的最低顶点高度、停顿偏移、相对身体的衣料摆幅、Blender 姿态复核以及网页回放验算结果。行旅和无间使用 720 × 450 视口采样动作，不用来推断性能。网页帧率来自本机 Chrome 的画布采样，触屏为浏览器模拟。工程没有向线上排行榜提交测试成绩。

需要复跑全部检查时，在网页录制目录和上述原生记录准备好后执行下面的命令。只检查修罗时，可省去行旅和无间的四条命令及相应的槽号参数。检查读取骨骼记录和编码后的视频，不需要保留全部临时 JPEG。

```sh
WIDTH=720 HEIGHT=450 SLOT=229 TRIAL=2 FRAMES=4200 bash tools/forge/hoarfrost/preview.sh -OboroFrostCheck
WIDTH=720 HEIGHT=450 SLOT=230 TRIAL=10 FRAMES=4200 bash tools/forge/hoarfrost/preview.sh -OboroFrostCheck
.tools/python/bin/python tools/forge/hoarfrost/verify.py 229 1
.tools/python/bin/python tools/forge/hoarfrost/verify.py 230 1
PILGRIM_SLOT=229 ABYSS_SLOT=230 .tools/python/bin/python tools/forge/hoarfrost/audit.py
node tools/forge/hoarfrost/check-player.mjs
```

`BROWSER_RECORDING` 默认为 `.tools/atelier-yuki/webship`。`TOUCH_RECORDING` 可另外指定用 `MOBILE=1 PLAY=1 TRIAL=6` 跑出的触屏测试目录。`forge.sh study --check` 只读复核已经保存的复盘工程。

造型沿用[已确认的霜华模型](../Yuki-02/README.md)。脸与手由 Blender Studio 和社区的 [Human Base Meshes](https://www.blender.org/download/demo-files/#assets)（资源包标注 CC0）起形并改造。
