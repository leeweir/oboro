# 胧月 · 四人造型的 Blender 制作文件

模型在 [Art/Studies/Guardians-02](../../../Art/Studies/Guardians-02/README.md)，离线画册在 [Showcase/Guardians-02](../../../Showcase/Guardians-02/index.html)。双击工程就能查看模型。下列命令用于重新拍摄、校验或从部件源文件重建。

本次使用 macOS、Blender 5.3.1、Cycles、AgX、Python 3 和带 libx264 的 FFmpeg。Blender 内运行的脚本使用其内置的 Python 和 NumPy。其他机器可调整 `BLENDER` 和 `FFMPEG` 环境变量。不使用 RTK 的环境可省略命令前的 `rtk proxy`。所有示例均从解压后的项目根目录执行。命令 `--disable-autoexec` 用于关闭 Blender 工程内的自动执行，建模逻辑由指定的外部脚本运行。

## 先试一个镜头

以下示例读取交付的工程。第一条只做校验。第二条从朔夜的雨夜工程渲染一张小图，生成在 `.tools/atelier-guardians/proof/Sakuya/Sakuya-Close.png`。`metal` 可选，仅适用于支持 Metal 的机器。

```sh
export BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
export G=tools/forge/guardians
rtk proxy "$BLENDER" --factory-startup -b -t 7 --disable-autoexec --python-exit-code 1 -P "$G/capture.py" -- role Sakuya,Akaki,Tengu,Raijin kind hero,guard,studio,relics final audit
rtk proxy "$BLENDER" --factory-startup -b -t 7 --disable-autoexec --python-exit-code 1 -P "$G/capture.py" -- role Sakuya kind hero final draft select Close res 960 spp 8
```

`role` 使用 `Sakuya`、`Akaki`、`Tengu`、`Raijin`。`hero` 和 `guard` 指向同一个 Duel 工程中的两个场景。`studio` 和 `relics` 分别打开 Atelier 和 Relics。`final` 从 Art 读工程，省略时从工作目录 build 读工程。`capture.py` 的 `draft` 把结果写到 proof，`model.py` 的 `draft` 则改用较少的发丝与细分。`select` 支持 `spec.py` 中定义的镜头键和文件后缀。

## 原始部件

| 范围 | 主要文件 | 作用 |
| --- | --- | --- |
| 共用 | `atelier.py`、`finish.py`、`groom.py`、`gear.py`、`bindings.py`、`glove.py` | 曲面、材质、发束、绳股、盔甲和手掌 |
| 朔夜 | `sakuya.py`、`kitsune.py`、`kasa.py`、`tsuki.py`、`crane.py`、`haori.py`、`doeskin.py`、`kage.py` | 白狐面、竹笠、胸甲、月鹤纹、披风、皮手套与佩刀 |
| 赤鬼武者 | `akaki.py`、`menpo.py`、`votive.py`、`lamellar.py`、`mantle.py`、`blades.py` | 面甲、背轮与铜臂、赤甲、披风、大太刀 |
| 鸦天狗 | `tengu.py`、`karasu.py`、`wings.py`、`plumage.py`、`ponytail.py`、`gale.py` | 长喙、上翼与短翼、羽片、发束、薙刀与羽扇 |
| 雷公 | `raijin.py`、`deva.py`、`raihair.py`、`sumo.py`、`taiko.py`、`shimenawa.py`、`vajra.py` | 五官、盘角、躯体、七鼓、绳结与金刚槌 |
| 场景 | `garden.py`、`tsukiyo.py`、`storm.py`、`raindrops.py`、`lighting.py` | 雨庭、石灯、林木、闪电、雨滴、棚拍与相机 |
| 同场 | `encounter.py`、`lineup.py` | 从已有工程载入两人或四人，在新镜头下保持原尺寸共同渲染。不会写回模型 |

脚本按毫米定义几何，场景存储为米。+Z 朝上，−Y 朝前，+X 是人物左手一侧。`spec.py` 确定输出尺寸、采样、命名、24 帧每秒的时间轴和目录。`bindery.py` 设置视口、材质、机位说明和转台。`present.py` 保留正式机位，给机位标注中文名称、尺寸和采样数，并将对应成片打包到 Rendering 工作区。成片只用于预览，不接入材质节点。预览图与参考画都不用于生成三维深度。

## 重建与出图

建议在压缩包的工作副本上执行。下面的命令会向当前副本的 Art、Showcase 和 .tools 写入文件。四人各用三个独立的新 Blender 进程构建，`night` 生成雨夜及共享全装转台，`studio` 生成站姿，`relics` 生成陈列。

```sh
export BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
export G=tools/forge/guardians
export CAST=Sakuya,Akaki,Tengu,Raijin
for role in Sakuya Akaki Tengu Raijin; do
  threads=7
  if [ "$role" = "Akaki" ]; then threads=12; fi
  for pose in night studio relics; do
    rtk proxy "$BLENDER" --factory-startup -b -t "$threads" --disable-autoexec --python-exit-code 1 -P "$G/model.py" -- role "$role" "$pose" save shots none || exit 1
  done
done
rtk proxy python3 "$G/sequence.py" role "$CAST" print lineup pairs spin block 24 metal
rtk proxy python3 "$G/plates.py" sheets encode
rtk proxy python3 "$G/series.py"
rtk proxy python3 "$G/reel.py"
rtk proxy python3 "$G/proofs.py"
rtk proxy "$BLENDER" --factory-startup -b --disable-autoexec --python-exit-code 1 -P "$G/present.py" -- role "$CAST"
```

建模命令中赤鬼武者用 12 个线程，其他三人用 7 个。在本机重建时，改变线程数会改变部分边的内部顺序，倒角之后的面序也会变化。雨珠按面取样，面序变化会使它们移动。已经保存的工程含有完整的雨珠几何，直接打开或渲染不受此限制。

`sequence.py` 一次只运行一个 Blender 进程。`print` 负责单人照片，`lineup` 负责四人同尺站姿，`pairs` 负责全景及肩后对阵，`spin` 负责逐帧导出。macOS 使用 Metal 时，如果已有后台 Blender 或系统内存压力偏高，会等候再开始下一批。去掉 `metal` 可使用 CPU。每批帧数可用 `block` 调整。`sequence.py` 会跳过已存在且有完整 PNG 尾标的输出。需要重拍时，把旧照片和相关的 `.tools/atelier-guardians/frames` 子目录先移出工作副本。也可直接用不带 `resume` 的 `capture.py` 覆盖指定镜头。请勿在素材已更新的情况下沿用旧帧。

`plates.py` 从正、侧、背三张相同画幅的照片拼出三视图。两种转台均使用 216 张原始帧，帧率 24，时长 9 秒。`series.py` 用原始图像和原始帧拼出四人同览，`reel.py` 用原始全装帧、雨夜横幅、近景和对阵图生成 55 秒短片。需要 FFmpeg 的 `drawtext` 和 `gradients` 滤镜。只有已压缩的转台视频时，可运行 `reel.py from-video`，会有二次编码损失。`reel.py verify` 可在未导出原始帧时校验成片。`proofs.py` 生成封面和头像的轻量副本。画册无需服务器。`ink/Titles.ttf` 与 `ink/MaShanZheng.woff2` 使用同一份随附字体许可。

## 对照册

压缩包包含一份可单独阅读的[对照册](../../../output/pdf/Oboro-Comparison.pdf)。`folio.py` 读取原画、成片、标题字体和 `Inventory.json`，生成 PDF 并检查 14 页的中文字形、图片和跳转目标。构建使用 Python 3.12、reportlab 4.4.10、pypdf 6.21.4 和上述 FFmpeg。正文字体默认为 macOS 的 `/Library/Fonts/Arial Unicode.ttf`，可通过 `OBORO_TEXT` 指定一款支持简体中文和文档嵌入的 TrueType 字体。阅读成品无需安装这些依赖。

## 验收与封装

```sh
rtk proxy "$BLENDER" --factory-startup -b --disable-autoexec --python-exit-code 1 -P "$G/capture.py" -- role "$CAST" kind hero,guard,studio,relics final audit
rtk proxy "$BLENDER" --factory-startup -b --disable-autoexec --python-exit-code 1 -P "$G/survey.py" -- final strict
rtk proxy python3 "$G/motion.py" group
rtk proxy python3 "$G/reel.py" verify
rtk proxy python3 "$G/bundle.py" inventory
rtk proxy python3 "$G/folio.py"
rtk proxy node "$G/test-book.mjs"
rtk proxy python3 "$G/bundle.py" check build
```

- `capture.py` 重新打开工程检查素材、部件归属、相机、成片摘要、共享实例及旋转轨迹。`survey.py` 用完整一周的顶点、样条和发丝坐标估计正交取景边距。统计是细分前的控制网格，包含服装、配件和持械姿势下的兵器，不能用来推算游戏三角面预算。
- `motion.py` 解码各段 H.264，检查时长、总帧数、重复帧、画面亮度变化和最后一帧接回第一帧时的变化。画册回归测试需要本机 Chrome、Node.js 和 `playwright-core`，可用 `CHROME` 覆盖浏览器可执行路径。
- `bundle.py` 按清单封装。它将工程清单写入 Art/Studies/Guardians-02/Inventory.json，对压缩包内文件逐一回读并校验 SHA-256。产物是 `Showcase/Oboro-Characters-02.zip` 和同名的 `.sha256`。`bundle.py verify` 可复核压缩包。`bundle.py standalone trial clean01` 可单独抽出构建脚本和所需的底网，检查从空目录重建的路径。

## 来源

[Human Base Meshes 1.4.1](https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip) 来自 Blender Studio 和社区，资产随附说明为 CC0。本项目沿用雪女的手部基础拓扑 `Art/Studies/Yuki-02/Palm.npz`，并从男性人体底网截取下颌、足部等几何。`extract.py` 保留最初提取过程，另需原始资源包内的 `human.blend`。随工程附上的 `Temple.npz`、`Foot.npz` 已能直接使用，`Chest.npz` 是早期比例参考。雷公躯体与面部由本项目单独塑形。共用的七个 yuki02 模块随压缩包分发。

定妆参考由 ImageGen 生成，造型工程在 Blender 中用几何、曲线和材质重建。离线画册的 Ma Shan Zheng 字体许可见 [OFL.txt](../../../Showcase/Guardians-02/ink/OFL.txt)。
