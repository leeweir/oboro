# 胧月 叁 · 修罗试炼

夜雨落在神社的石庭。你是戴狐面的剑客朔夜。四位守门人，四种杀招。看清落点，留好最后一刀。

**[进入游戏](https://leeweir.github.io/oboro/)**　[观看四场实战回放](QA.md#实战和回放)　[实测记录](QA.md)　[打开 UE 工程](Oboro.uproject)

![朔夜在雨夜拔刀，UE 实机](Showcase/Guardians-Combat/Sakuya.png)

**朔夜与守门人**　点「踏入神社」看朔夜拔刀。按 **B** 可换对手，按 **I** 翻看模型的正面、侧面、背面。战斗中按 **C** 定格，按 **1** 看朔夜，按 **2** 看对手。试试在赤鬼变身时转到他身后看四臂举起兵器，或者在鸦天狗俯冲前查看四翼的折叠。

[战斗骨架与 47 段动作](Art/Studies/Guardians-Combat/README.md)　·　[四人造型工程](Art/Studies/Guardians-02/README.md)　·　[原画与模型对照册](output/pdf/Oboro-Comparison.pdf)　·　[赤鬼展开修罗轮](Showcase/Guardians-Combat/Akaki.png)

**雪女 · 霜华**　打开游戏按 **B**，选择第三位守门人「雪女」，再点「挑战雪女」。右鬓的残面、腰间的双铃和两柄冰扇都已入场。按 **C** 定格，按 **2** 对焦雪女。想直接看一局，可以在「回放录」导入[这场修罗试炼](Showcase/Yuki-Combat/Yuki-Web.oboro)。

[角色与动作工程](Art/Studies/Yuki-Combat/README.md)　·　[化境时的发束和振袖](Showcase/Yuki-Combat/Yuki-UE-Silk.jpg)　·　[三视图](Art/UI/Trials/Frost-views.jpg)

## 百鬼夜行 · 2.5

封面点「百鬼夜行」或按 **B**，左右选人，上下切换难度，按回车挑战。对局中先暂停再换人。点「角色图鉴」或在选将页按 **I**，左右翻页，数字 1 至 4 切换正面、侧面、背面和三视图。图鉴使用可编辑模型的 Blender 渲染。[建模指南](Art/Sculpt/README.md)保留旧版造型与武器拆件。UE 雪女的新版模型和素材来源见[霜华造型说明](Art/Studies/Yuki-02/README.md)。

| 对手 | 应对 | Blender 原件 | 三视图 |
| --- | --- | --- | --- |
| 赤鬼武者 | 弹反断臂，镜界里横移避开两次残影。 | [赤鬼](Art/Studies/Guardians-Combat/Akaki-Combat.blend) · [朔夜](Art/Studies/Guardians-Combat/Sakuya-Combat.blend) | [赤鬼](Art/UI/Trials/Guardians/Akaki-views.jpg) · [朔夜](Art/UI/Trials/Guardians/Sakuya-views.jpg) |
| 鸦天狗 | 刀路锁定后横移，避开俯冲。第二阶段还有一次折返。 | [鸦天狗](Art/Studies/Guardians-Combat/Tengu-Combat.blend) | [四翼与羽扇](Art/UI/Trials/Guardians/Tengu-views.jpg) |
| 雪女 | 冰花记住你刚才的位置。沿圆阵切线移动，第二阶段提防三连冰刺。 | [霜华](Art/Studies/Yuki-02/Yuki-Frostbride.blend) · [动作](Art/Studies/Yuki-Combat/Yuki-Combat.blend) | [双扇与冰轮](Art/UI/Trials/Frost-views.jpg) |
| 雷公 | 雷环将触脚时迎着它向前闪避。第二阶段留精力穿第二道雷环。 | [雷公](Art/Studies/Guardians-Combat/Raijin-Combat.blend) | [七鼓与双槌](Art/UI/Trials/Guardians/Raijin-views.jpg) |

| 风葬 · 鸦天狗 | 霜华 · 雪女 | 万钧 · 雷公 |
| --- | --- | --- |
| ![UE 实机，鸦天狗](Showcase/Guardians-Combat/Tengu.png) | ![UE 实机，雪女](Showcase/Guardians-Combat/Frost.png) | ![UE 实机，雷公](Showcase/Guardians-Combat/Raijin.png) |

## 修罗试炼 · 3.0

- **行旅、修罗、无间**　默认修罗。三档弹反窗口分别为 284、219、158 毫秒。敌人的攻击节奏、失误代价、架势与精力恢复也会变化。
- **每日试炼**　按北京时间零点轮换，固定修罗。四位对手和疾风、枯泉、怒雷、铁壁四种誓约构成 16 天一轮的挑战。跨日完成的旧试炼仍可保存在本机，全球榜只接受当日挑战。
- **本机榜**　通关自动记录，每组取前十。比赛用时从首次移动或出招算到胜负判定，不计暂停、选单和结算动画。浏览器存储按站点区分，清除网站数据会丢失记录和匿名代号。
- **全球榜**　只在正式 Pages 入口开放。通关后点「登全球榜」，或从「回放录」选择「登榜」，确认后才会提交。按用时短、受击少、弹反多排序，每个代号在同组只留最佳，展示前 20 名。服务不可用时可以继续玩，稍后从回放录重试。
- **回放录**　保留最近十场胜负。单场录制上限八分钟，存储紧张时优先保留成绩和新回放。空格暂停，左右键跳转五秒，支持拖动、半速和两倍速。按 Esc 退出。分享会复制带回放的链接，过长或剪贴板不可用时保存为 `.oboro`，对方可在回放录导入。观看不会写入榜单。

![UE 实战，落冰](Showcase/Yuki-Combat/Yuki-UE-Ice.jpg)

## 直接玩

建议使用支持 WebGPU 的桌面 Chrome。首次打开会自动刷新一次并下载约 174 MB，等「踏入神社」亮起后点进游戏。

**从源码开始**　克隆 `git@github.com:leeweir/oboro.git` 即可取得 [UE 工程](Oboro.uproject)、[C++ 源码](Source/Oboro/Duel.h) 和可编辑的 Blender 工程。可以直接打开[完整场景](Art/Sculpt/Oboro.blend)，也可以单独编辑[角色](Art/Sculpt/Warriors.blend)、[神社](Art/Sculpt/Sanctuary.blend)、[灵狐](Art/Sculpt/Spirit.blend)和[镜界遗构](Art/Sculpt/Ruins.blend)。构建步骤见下文。

**已构建网页包的 Mac**　双击 [启动胧月-网页直跑.command](启动胧月-网页直跑.command)。本地服务器已经运行时，可以用 Chrome 打开 [修罗试炼](http://127.0.0.1:8900/)。金色圆环走完后，点「踏入神社」。首次载入时需要编译浏览器图形管线。建议接通电源并启用浏览器硬件加速。

这个版本将 UE 5.9 编译成 WebAssembly，使用 WebGPU 在玩家浏览器中渲染。启动器只在 `127.0.0.1` 上提供静态文件，不需要启动 Unreal Editor。玩的时候请保留终端窗口，结束后按 Control + C 即可关闭服务。

| 文件 | 用途 |
| --- | --- |
| `Oboro-WebGPU.zip` | 换一台电脑玩。完整解压，Mac 双击中文启动器，Windows 双击 `Play_Oboro.bat`。本地服务需要 Python 3.8+，游戏需要支持 WebGPU 的浏览器。 |
| `Oboro-Browser.mp4` | 由浏览器画布和游戏声音录制。可在本地网页服务运行时执行 `CAPTURE=1 WIDTH=1920 HEIGHT=1080 npm run ue:webtest`。 |
| `Oboro-UE-V3.mp4` | 47.4 秒，1080p 60 帧。三位新守门人的 UE 实战剪辑，保留对应的战斗音效。 |
| `Oboro-UE.mp4` | UE 以固定步长录制，每秒 60 帧，共 58 秒。声音按游戏事件混合，可用 `OBORO_MOVIE` 指定输出路径。 |
| [UE 串流启动器](启动胧月-UE.command) | 备用入口。在 Mac 上运行 UE，通过本机 WebRTC 将画面送到 [浏览器](http://127.0.0.1:8808/)。 |
| `胧月-离线预览.html` | 直接用桌面 Chrome 打开单个 HTML 文件，可断网运行。Three.js 负责渲染，共用 C++ 动作与战斗逻辑。 |
| [UE 工程](Oboro.uproject) · [Blender 场景](Art/Sculpt/Oboro.blend) | 修改角色、场景、材质、镜头和战斗。运行 `npm run source:zip` 可另存为 `Oboro-Source.zip`。 |

压缩包、离线预览和录像在本地 `Showcase/` 目录生成，单独分发。源码仓库保留可编辑源文件、素材、构建工具和实测截图。

## 第一局 · 赤鬼武者

开场按回车可以跳过拔刀。站在原地时，赤鬼会等你先动。

1. **起手**　按住 **L** 约 0.65 秒，等刀光一闪便松手。按住 **J** 衔接连斩。**Q** 召唤灵狐，趁它缚住对手，绕到侧面补一刀。
2. **接招**　金色提示出现后，等刀锋贴近再按 **K** 弹反。突刺可以迎着枪尖按 **W + 空格** 见切。对手破势跪地时，近身再按一次 **J** 处决。红色「危」无法格挡，朝侧面闪避。
3. **血月**　看清是哪只手在挥动兵器。精准弹反、见切或蓄满的居合迎击可以斩断对应的修罗臂。赤鬼会换招，也会在你连续用同一种方式应对时故意迟一拍。
4. **镜界**　真刀过后还有影刀。水中亮起青色刀路时，向 **A / D** 方向移出标记。必须避开两次残影，并将赤鬼打到最后一丝血。看到「天诛」后，松开斩击，再按一次 **J**。
5. **收刀**　满血通关可得「无伤」朱印。结算按 **R** 再战。想留住某个瞬间，战斗或演出时按 **C**。

| 血月 · 修罗展臂 | 镜界 · 鸟居倒悬 |
| --- | --- |
| ![UE 实机，血月](Showcase/V2/Asura.jpg) | ![UE 实机，倒悬神社](Showcase/V2/Realm.jpg) |

## 操作

| 键位 | 操作 |
| --- | --- |
| B | 封面、待战、暂停或结算时打开选将 |
| I | 从选将页打开图鉴 |
| W A S D 或方向键 | 移动，自动面向对手 |
| J 或鼠标左键 | 斩击，按住自动衔接 |
| K 或鼠标右键 | 瞬间弹反，按住防御 |
| L | 长按蓄力，松开居合。消耗 18 点精力 |
| 空格或 Shift | 朝移动方向闪避 |
| W + 空格 | 在突刺将至时迎向长枪见切 |
| Q | 能量蓄满后释放月影斩，灵狐短暂牵制敌人 |
| P / Esc | 暂停或继续 |
| R | 暂停或结算时重新挑战 |
| M / F | 静音或全屏 |
| C | 冻结场面，进入或退出拍照 |
| 1、2、3、0 | 拍照时依次选择朔夜、当前对手、双方、原镜头 |
| 拖动 / 滚轮 | 环绕 / 推拉 |
| ← → / ↑ ↓ | 拍照时环绕 / 升降。可以长按连续调整。 |
| H | 拍照时隐藏或恢复界面 |
| V | UE 网页直跑版在拍照时自动隐藏界面并保存 PNG，其他时候保存当前画面。串流版可先按 H 隐藏界面再按 V。轻量版在拍照时按 S。 |

暂停菜单的「设置」可以调整总音量、音乐与音效、镜头震动、色弱配色和动态效果，并重绑五个战斗键；设置保存在本机。暂停菜单的「练习模式」会保持满血、满精力和满专注，方便熟悉招式，练习局不写入本机榜也不申请登榜。

防御超过 0.29 秒后，每秒消耗 6 点精力。挡住普通攻击另扣 24 点，重劈另扣 34 点。精力耗尽会放下刀，松开再按才能重新防御。持续按住不会重复触发弹反。

手柄按 Xbox 布局使用左摇杆移动，X 斩击、RB 蓄力居合、LB 格挡与弹反、A 闪避、Y 月影斩。按下右摇杆打开选将，方向键切换角色和难度，A 确认，B 返回，X 进入图鉴。触屏横向使用左侧摇杆和右侧五键，拍照可单指拖动，双指缩放，隐藏界面后轻触画面恢复。手机端以设备的 WebGPU 和内存能力为准，测试覆盖情况见 [实测记录](QA.md)。

## 查看与修改

- UE 网页版、原生版和串流版使用[新版角色](Art/Studies/Guardians-Combat/README.md)和[雪女](Art/Studies/Yuki-Combat/README.md)。`GuardianMotion.h` 负责握柄、足底校正以及发束、披风、羽翼和雷鼓的跟随。使用 `bash tools/forge/armory/forge.sh` 重建四份战斗工程，再执行 `npm run ue:build` 和 `bash tools/unreal/guardians.sh` 导入。已提交的 UE 网格可以直接使用。
- 独立的轻量版仍用原有模型。用 Blender 5.3 打开 [Oboro.blend](Art/Sculpt/Oboro.blend)。贴图已打包，赤鬼对决时间轴共 1717 帧，每秒 30 帧，包含 19 个标记。其他三位对手各有独立的模型、武器、关节层级和演示动画。
- 在 Unreal Engine 5.9 中打开 [Oboro.uproject](Oboro.uproject)，默认地图是 [MoonShrine](Content/Oboro/Maps/MoonShrine.umap)。按 Play 进入实战。原生游戏中，待战、暂停和结算时可用数字 1 至 4 换人，Tab 切换难度。榜单、每日试炼、图鉴和回放在 UE 网页直跑版和轻量版中提供。编辑时选中大纲中的「Oboro · Preview frame」，修改「Preview frame (30 fps)」后查看「Oboro · Director」相机。预览使用临时生成的场景，角色不需要逐个拖入地图。
- `Source/Oboro/Duel.h` 以每秒 120 步处理连招、精力、受击停顿、格挡、变身和敌人决策。`Pose.h`、`Kinematics.h`、`Spirit.h` 驱动关节和镜头。`BladeHistory.h`、`RainTrace.h` 保存刀尖轨迹和水面接触。`Ruins.h` 驱动石灯、断片和倒悬神社，`Framing.h` 为窄屏调整镜头。
- 帧数据的字段名和次序见 `Source/Oboro/FrameStats.inl`。修改字段、关节或相关枚举后运行 `npm run wasm`，同步生成 `web/schema.js`、`web/duel.wasm` 与 `worker/referee.wasm`。布局版本不一致时轻量版会停止初始化。更新 Three.js 时请运行 `npm test` 和 `npm run playtest`，检查自定义着色器插入位置和实际渲染。
- `npm test` 现在也覆盖随机输入稳定性、练习模式和设置校验；`.github/workflows/test.yml` 在每次推送和合并请求时运行 Node 与 Python 测试。
- `tools/forge/` 中的 Blender 脚本生成可编辑模型和 `Content/Stage/` 中的网格数据。`tools/unreal/materials.py` 与 `OboroMesh.cpp` 将它们转为 UE 材质和静态网格。`Art/Mix/` 包含游戏实际使用的声音片段。
- `tools/webgpu/` 提供 UE 网页入口、静态服务器、实机测试和归档。`tools/stream/` 提供本机串流。`web/` 是备用轻量渲染器，`tools/wasm.cpp` 只把共用 C++ 逻辑编译成小型 WebAssembly 模块。

## 从源代码构建

以下命令在项目根目录执行。编辑器自检默认使用英文环境，以避免引擎启动自检受系统语言影响。可设置 `OBORO_EDITOR_CULTURE=zh-Hans` 复核中文环境。这只对测试进程生效，游戏界面均为中文。此工程在 Apple Silicon Mac、完整 Xcode 与 Metal 工具链、Unreal Engine 5.9、Node.js 26 上完成构建。默认引擎目录为 `/Users/Shared/Epic Games/UE_5.9`，可设置 `UE_ROOT`。工程已包含导入后的资产与地图。

```sh
npm ci
npm run ue:build
bash tools/unreal/check_editor.sh
npm run ue:review
```

**UE 网页直跑**需要在 Epic 安装选项中启用 Wasm 平台，并准备与引擎匹配的 Emscripten SDK。本机使用 6.0.10，启动脚本默认从 `.tools/emsdk` 载入，可用 `WASM_EMSDK_ROOT` 指定已有路径。官方启动验证脚本使用带 Playwright 的 Python 环境和本机 Chrome。

```sh
npm run ue:web
npm run ue:verify
npm run ue:zip
npm run ue:serve
```

另开终端执行 `PLAY=1 npm run ue:webtest`。测试读取游戏画面中的预警条发出真实按键，结束后会比对胜败字形并检查是否成功重开，结果和各阶段画面保存在 `.tools/webgpu-local`。可追加 `FLAWLESS=1` 检查胜利时是否获得「无伤」印。使用 `HOLD=1` 仅按住攻击，检查战败与重开。触控模拟可使用 `MOBILE=1 TOUCH_CHECK=1 TIER=forward WIDTH=430 HEIGHT=900 npm run ue:webtest`。完整的纯触屏战斗可以另跑 `MOBILE=1 PLAY=1 UE_EVENTS=1 WIDTH=844 HEIGHT=390 DPR=2 TIER=forward npm run ue:webtest`，从踏入神社、横移避影，到轻点终结与结算重开都使用触摸事件。

可以在本机启动服务后单独复测输入、静音和拍照。下面三条命令分别检查虚拟手柄与截图取消、静音打到结算再恢复，以及触屏旋转和延迟抓帧。`CHECK_THEME=1` 仅在本机使用，将游戏混音与 `Art/Mix/Resolve.wav` 对齐比对，报告只保留相似度。

```sh
node tools/webgpu/control-check.mjs
HOLD=1 MUTE_FIGHT=1 CHECK_THEME=1 UE_EVENTS=1 npm run ue:webtest
MOBILE=1 TOUCH_CHECK=1 TIER=forward WIDTH=390 HEIGHT=844 DPR=2 FINGER=95 PINCH=1 SLOW_SHOT=1 npm run ue:webtest
```

要录下浏览器里的完整一局，在支持 H.264 和 AAC 录制的 Chrome 上执行 `CAPTURE=1 WIDTH=1920 HEIGHT=1080 npm run ue:webtest`。游戏画布和游戏自己的音频会保存到 `.tools/webgpu-local/Oboro-Browser.mp4`，不会录制桌面或麦克风。

**本机串流**使用 Node.js 和 Apple Silicon 上的 UE。每次只接入一个玩家。关闭标签页约 25 秒后释放游戏进程。本机信令端口为 8898，浏览器入口为 8808。可用 `USE_EDITOR=1` 临时改为开发模式。

```sh
npm ci --prefix tools/stream
npm run ue:package
npm run ue:play
```

另开终端执行 `npm run ue:test`，测试需要独占本机串流会话。也可用 `TRIAL=5 npm run ue:test` 通过真实按键切换至修罗难度的鸦天狗。普通挑战编号按行旅、修罗、无间分成三组，依次为 0 至 3、4 至 7、8 至 11，每组依次对应赤鬼、鸦天狗、雪女和雷公。

**更新素材与录像**时，修改过的 Blender 工程和手工调整过的材质应先另存一份。下列生成脚本会重建同名的派生文件。

- 检查八个 Blender 文件是否能独立打开、贴图是否内嵌、相机和灵狐出场时机是否正确，可运行 `blender --factory-startup --background --python-exit-code 1 --python tools/forge/check_scene.py`。Mac 上也可用 `/Applications/Blender.app/Contents/MacOS/Blender`。
- 全量重新建模用 `npm run bake`，需要 Blender、Clang 与 wasm-ld。单独更新动作，可先执行 `npm run wasm`、`node tools/pose.mjs`，再让 Blender 在后台运行 `tools/forge/assemble.py`。`tools/forge/cover.py` 可以从第 42 帧重绘启动封面。
- 模型更新后使用 `OBORO_REBAKE=1 npm run ue:import`。只改贴图或声音时用 `OBORO_REIMPORT=1 npm run ue:import`。导入会重建生成的材质。修改材质时请同步保存脚本与着色器源码。
- 更新界面图集时先运行 `npm run dev`，再执行 `npm run draw:hud`、`npm run ue:build` 和 `OBORO_REIMPORT=T_Hud npm run ue:import`。
- 需要创建缺失的地图时用 `npm run ue:level`，脚本会保留已经存在的地图。
- 录像依赖 FFmpeg 和带有 NumPy、SoundFile 的 Python。执行 `WIDTH=2560 HEIGHT=1440 npm run ue:film`，再执行 `python3 tools/unreal/check_film.py` 检查完整帧数和音频时间点。
- 快速检查难度用 `node tools/input-bench.mjs`。测试菜单、图鉴和回放用 `node tools/trial-check.mjs`，用 `GAME_URL` 指定本机入口。运行 UE 网页版时附加 `UE=1`，触控附加 `MOBILE=1`。设置 `LINK=1` 可单测分享链接。运行 `TRIAL=daily PLAY=1 npm run ue:webtest` 可从游戏画面读招，完成一次每日挑战并用服务端模块复算。
- 轻量版使用 `npm run wasm`、`npm test`、`npm run build`、`npm run offline`、`node tools/offline-check.mjs`。开发服运行期间可以执行 `npm run playtest`、`node tools/photo-check.mjs` 和 `node tools/mirror-check.mjs`。执行 `npm run reel` 可重新录轻量版演示。

**复现三人实战短片**　使用默认的 1920 × 1080 分辨率，录制完成后再剪辑。每次录制会更新自己的 `Saved/Film-数字` 目录。

```sh
OBORO_FILM_SLOT=5 OBORO_MOVIE=.tools/tengu.mp4 FRAMES=2150 npm run ue:film -- -OboroTrial=5
OBORO_FILM_SLOT=6 OBORO_MOVIE=.tools/yuki.mp4 FRAMES=2050 npm run ue:film -- -OboroTrial=6
OBORO_FILM_SLOT=7 OBORO_MOVIE=.tools/raijin.mp4 FRAMES=3225 npm run ue:film -- -OboroTrial=7
python3 tools/unreal/trials_film.py
python3 tools/unreal/check_film.py Showcase/Oboro-UE-V3.mp4
```

## 全球榜的运行与更新

- [Worker 入口](worker/index.js) 和 [D1 表结构](worker/schema.sql) 负责榜单。正式接口为 [今日挑战](https://oboro-ranks.leeweir.workers.dev/v1/today) 和 [赤鬼修罗榜](https://oboro-ranks.leeweir.workers.dev/v1/board/4)。全球榜的公开读取与成绩提交独立于 Umami。
- 浏览器在首次主动提交时生成本机随机代号。服务端用同一份 C++ 逻辑从操作记录逐步重演，只将代号摘要、操作摘要、组别、用时、受击、弹反、最高连击和时间戳写入 D1。回放原文不进数据库。限流使用请求来源地址，成绩表不保存地址。各组最多保留前 100 条，提交新成绩时分批清理超过 31 天的每日榜。
- [验证器](worker/referee.cpp) 只接收操作序列，要求在指定最后一帧正常胜利。能够拒绝篡改的成绩、无效输入和未完成的回放。它无法判断有效操作是人还是脚本发出的。匿名代号也不提供跨设备账号身份保证。
- `npm run wasm` 会同时编译浏览器与服务端的 Wasm。变更 `Duel.h`、`Trial.h` 和输入协议后，请执行 `npm test` 与 `node tools/verify-bench.mjs`，确认两端一致。破坏回放兼容性的规则变更要先升级协议和榜单分组。
- 用 `node tools/webgpu/rank-check.mjs .tools/pages-build/oboro` 测试浏览器主动提交、取消、限流重试和两张榜单。此脚本只连接内存数据库，第二个路径参数可传入从游戏导出的普通挑战通关文件。
- 提交全球榜时可填写最多 12 字的昵称，仅用于榜单展示；成绩仍按本机随机代号归并。昵称只允许文字、数字、空格和 `_ · . -`。
- 修改 `Duel.h` 等战斗逻辑后，必须先用同一提交重新部署 Worker 的 `referee.wasm`，再发布网页；网页先更新会让旧 Worker 复算新回放时报「未通过复算」。
- Pages 的 Actions 只发布网站。更新 Worker 时，在已获授权的部署机上先设置 `OBORO_D1_ID` 指向现有的 `oboro-ranks`，再按顺序执行 `wrangler d1 execute oboro-ranks --file worker/migrations/001_nickname.sql`（已有数据库只需执行一次），然后在 `worker/` 运行 `npm ci`、`npx cf deploy --dry-run --no-provision` 和 `npx cf deploy --prebuilt --no-provision`。此仓库不包含本机令牌或生产数据库绑定值。

## 网页部署

[GitHub Pages 在线版](https://leeweir.github.io/oboro/)使用与本地版相同的 UE 5.9 Shipping 程序、场景和战斗内容。游戏按画质选择下载内容。首次打开会自动刷新一次以启用跨源隔离，下载约 174 MB。后续访问可以复用相同版本的缓存。请允许网站使用本地存储，并使用支持 WebGPU 的桌面 Chrome。

### 更新 GitHub Pages

从打包用的 Mac 执行 `git push origin main`，即可更新 [线上游戏](https://leeweir.github.io/oboro/)。在 [Actions](https://github.com/leeweir/oboro/actions/workflows/pages.yml) 查看发布进度。[线上版本](https://leeweir.github.io/oboro/oboro-release.json) 中的 `source` 是源码提交，`build` 是网页成品提交。游戏由这个仓库的项目 Pages 独立托管，博客可以单独更新。

**新打包机只需配置一次。** 先按上文装好 UE 5.9、Wasm 平台、Xcode、Node 和 Emscripten。仓库的 `origin` 需指向 `leeweir/oboro`。在可信的打包副本中执行以下命令。若当前仓库已经使用其他 Git 钩子，请将 [.githooks/pre-push](.githooks/pre-push) 的逻辑合并到现有钩子中。

```sh
git config --local core.hooksPath .githooks
```

- [本机打包程序](tools/webgpu/prepare_push.py) 读取准备推送的 Git 提交，在临时目录编译并打包。未提交的改动不会进入游戏。修改 Blender 工程后请先导出并提交 UE 使用的 `Content` 资源。
- 游戏输入变化时，推送会等本机完成编译。脚本把验证过的网页文件放入 [web-build 分支](https://github.com/leeweir/oboro/tree/web-build)，并保留上一版本的分片，供已经打开的网页继续加载。只更新文档时复用匹配的成品。打包失败会中止本次推送。
- [发布工作流](.github/workflows/pages.yml) 仅在 `main` 更新或从该分支手动触发时运行。它按源码和资源指纹选择成品，校验 UE 资源、站点地址及 Umami 标识，只部署游戏文件。GitHub 托管的 Linux 机器负责发布，打包机无需常驻服务。
- 在其他电脑或网页修改 UE 输入后，如果 Actions 提示缺少对应成品，先在打包机同步到该版本，运行 `npm run pages:prepare`，然后在 Actions 中重跑该次发布。检查失败时保留上一版在线游戏。需要回退时，用 `git revert` 撤回相关源码提交并推送，已打包过的版本可直接复用。

### 在本机核对发布包

重新生成上文的 UE 网页包后，在项目根目录执行以下命令。每次选择一个空的输出目录，避免混入旧文件。

```sh
python3 tools/webgpu/pages.py --out .tools/pages-next/oboro
python3 tools/webgpu/check_publish.py .tools/pages-next/oboro
node tools/webgpu/pages-check.mjs .tools/pages-next/oboro
TIER=forward node tools/webgpu/pages-check.mjs .tools/pages-next/oboro
```

生成器将程序与资源分片，按需压缩，核对每个分片和拼回后的原文件。默认从 `Build/Web/Wasm` 读取成品，也可用 `--stage` 指定其他构建目录。页面用游戏目录下的 Service Worker 启用跨源隔离、还原文件并响应 UE 的分段读取。检查脚本会在临时本地站点模拟下载失败与文件损坏，再用同一画质进入第二次，验证无需重新下载分片。

执行 `python3 -m unittest discover -s tests -p 'test_*.py'` 检查引擎脚本补丁。将当前线上目录保留一份，用 `node tools/webgpu/upgrade-check.mjs 旧版目录 新版目录` 在同一浏览器中验证缓存升级。

部署完成后可执行公网对战测试。测试默认关闭 Umami 上报。

```sh
GAME_URL=https://leeweir.github.io/oboro/ PLAY=1 PAGES_NETWORK=1 PAGES_WARM=1 READY_TIMEOUT=720000 OUT=.tools/pages-live npm run ue:webtest
```

### Umami 统计

在[站点的 Umami 后台](https://cloud.umami.is/analytics/us/websites/b72a1b50-0b5a-4d61-a9f5-d3878d826048)选择 **Tag = oboro**。访问量、访客数和来源看概览，对局漏斗看事件。与博客共用同一统计站点，所有游戏事件都带 `oboro-` 前缀。路径统一为 `/oboro/`，不保留查询参数和锚点，外部来路只保留来源站点。

| 统计项 | 触发条件 |
| --- | --- |
| 页面浏览 | 正式游戏页面开始加载。首次开启跨源隔离时的自动刷新不另计。 |
| `oboro-ready` | 「踏入神社」可点击。 |
| `oboro-enter` | 玩家实际进入游戏，启动封面收起。 |
| `oboro-duel-start` | UE 确认玩家开始一场对战。开场动画和原地等待不计入。 |
| `oboro-blood-moon` | 首领进入第二阶段，保留原统计名。 |
| `oboro-mirror` | 神社进入镜界。 |
| `oboro-finisher` | 玩家主动出刀且终结一击命中。 |
| `oboro-win`、`oboro-loss` | UE 确认该局胜利或战败，每局最多记录一个结果。 |
| `oboro-restart` | 玩家在对战中或结算后重开。未开战时从菜单重置不计。 |
| `oboro-load-failed` | 可交互之前出现终止错误页。关闭标签页、未触发错误页的网络中断不在此列。 |

3.0 的统计标题为「胧月 · 修罗试炼」。播放回放不会产生对局胜负事件。跨版本查看时按路径或标签筛选。按次数计算胜率时，以胜利次数除以胜利与战败次数之和。重开后首次移动或出招会再计一次开战。开战次数可能高于进入游戏的次数。

只有正式域名上的游戏入口会加载统计。脚本尊重浏览器的“请勿跟踪”、全局隐私控制和 Umami 本地停用标记。不上报具体按键、玩家 ID、截图或报错文本。浏览器拦截统计时可以照常游戏，对应访问和事件可能缺失。统计范围见 [Umami 跟踪配置](https://docs.umami.is/docs/tracker-configuration)和[事件接口](https://docs.umami.is/docs/tracker-functions)。

`tools/webgpu/pages-analytics.js` 由 `pages.py` 嵌入发布入口。UE 通过 `oboro-duel` 通知页面阶段变化。下载包与开发服均不引入 Umami。常规浏览器回归默认在独立测试环境关闭统计。本地验证可先将 [Umami 官方脚本](https://cloud.umami.is/script.js)保存到 `.tools/umami-cloud.js`，再执行 `node tools/webgpu/analytics-check.mjs .tools/pages-next/oboro`。该测试会拦截所有浏览器请求，不向线上写入模拟事件。

### 其他静态托管

要放到能自定义响应头的静态站点，使用 `Build/Web/Wasm/` 的内容，保留文件名及相对路径。主站需提供 HTTPS、正确的 Wasm 类型、跨源隔离响应头和字节范围请求。直接双击 `index.html` 无法建立所需环境。Nginx、Apache 与 IIS 配置样例及文件清单位于 `Build/Web/Plan/`。调试符号放在 `Wasm-Debug`，请保留在构建机上。

素材来源、字体与许可见 [CREDITS.md](CREDITS.md)。
