# 霜华 · Blender 建模与复现

只想查看或编辑模型时，直接打开 [Blender 工程](../../../Art/Studies/Yuki-02/README.md)。三份文件均已打包材质与预览，不需要安装插件、下载原始人体库或运行下面的脚本。

## 文件与坐标

- `presets.py` 集中管理文件名、镜头、画幅、帧数和采样数。
- `studio.py` 提供网格、曲线、材质与变换工具。建模坐标以毫米输入，Blender 内部以米存储。角色面向 −Y，+X 为她的左侧，+Z 朝上。
- `pose.py` 定义两套身体姿势。`visage.py`、`hair.py` 和 `hands.py` 分别构造面部、发型和手势。持扇与自然站姿是分别构造的两套静态模型。
- `dress.py`、`skirt.py`、`sleeve.py` 和 `armor.py` 构造层叠衣物、护腕、腿甲和鞋。`brocade.py`、`surfaces.py`、`florals.py` 和 `cord.py` 提供织纹、材质、梅枝、结绳等细节。
- `ice.py` 与 `relics.py` 构造冰扇、肩甲、冰轮和残面。`shrine.py` 构造雪庭，`showroom.py` 和 `objects.py` 负责灯光、相机和陈列。
- `delivery.py` 组装工程，`photograph.py` 重新载入工程后校验或渲染，`clay.py` 在内存中换用素模材质。`guard.py` 负责持扇转台。`present.py` 在持扇工程增加共用模型的第二场景，并将已有成片存入 Rendering 工作区，成片不参与着色。`bundle.py` 拼接三视图、编码转台或打包离线副本。

## 从已有工程试渲染

在解压目录或项目根目录执行。示例使用 macOS、Blender 5.3.1 和 RTK，其他机器按安装位置修改 Blender 路径。未装 RTK 时可去掉命令前的 `rtk proxy`。Blender 脚本使用自带的 Python 和 NumPy。只有拼图、编码和打包使用独立的 Python 3，拼图和编码还需要 FFmpeg，编码器为 libx264。`bundle.py` 依次查找环境变量 `FFMPEG`、项目中的 `.tools/ffmpeg` 和系统路径。

```sh
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
YUKI=tools/forge/yuki02
rtk proxy "$BLENDER" --factory-startup -b --disable-autoexec --python-exit-code 1 -P "$YUKI/photograph.py" -- scene hero,studio,relics audit
rtk proxy "$BLENDER" --factory-startup -b --disable-autoexec --python-exit-code 1 -P "$YUKI/photograph.py" -- scene hero shots Key-Art,Close draft res 720 spp 8
```

`audit` 检查外部依赖、打包图像、部件归属、顶点、毛发、双扇尖数、冰轮晶体和转台关键角度。报告与 `draft` 草图位于 `.tools/atelier-yuki/`。`res` 指长边像素，`spp` 为最大采样数。默认使用 CPU，在支持 Metal 的 Mac 上可在最后添加 `metal`。镜头名称大小写以 `presets.py` 为准。

## 重新生成全套内容

**请先复制一份单独的工作目录。** 以下命令会写入同名的工程、成片与压缩包。`studio.py` 初始化时会清空当前 Blender 场景，因此每个建模任务都应使用独立的后台进程。若只想重拍手工编辑过的工程，请跳过第一段，直接渲染。

```sh
for scene in hero studio relics
do
  rtk proxy "$BLENDER" --factory-startup -b --disable-autoexec --python-exit-code 1 -P "$YUKI/delivery.py" -- scene "$scene" || break
done
```

下面的步骤在生成的工程上拍摄。棚拍在第 1、55、109、163 帧分别对应正、左、背、右。三视图按正、左、背横向拼接。转台只取第 1 至 216 帧，避免重复首帧。`spin` 和持扇转台均可添加 `resume` 接续中断的任务，使用前请确认已有帧采用同一模型、分辨率和种子。两套转台输出各自的 PNG 序列，分别放在 `.tools/atelier-yuki/spin/` 和 `.tools/atelier-yuki/guard/`。

```sh
rtk proxy "$BLENDER" --factory-startup -b --disable-autoexec --python-exit-code 1 -P "$YUKI/photograph.py" -- scene hero,studio,relics
rtk proxy "$BLENDER" --factory-startup -b --disable-autoexec --python-exit-code 1 -P "$YUKI/clay.py" -- res 2400 spp 36
rtk proxy python3 "$YUKI/bundle.py" plate
rtk proxy "$BLENDER" --factory-startup -b --disable-autoexec --python-exit-code 1 -P "$YUKI/photograph.py" -- scene studio spin w 768 h 1344 spp 14
rtk proxy "$BLENDER" --factory-startup -b --disable-autoexec --python-exit-code 1 -P "$YUKI/guard.py" -- h 1120 spp 16
rtk proxy python3 "$YUKI/bundle.py" movie guard
rtk proxy "$BLENDER" --factory-startup -b --disable-autoexec --python-exit-code 1 -P "$YUKI/present.py" -- scene hero,studio,relics include
rtk proxy python3 "$YUKI/bundle.py" archive
```

持扇转台采用独立的摄影棚和灯光设置。脚下冰纹与雪女同步旋转。`bundle.py guard` 使用编码前的第 1、55、109 帧拼出持扇三视图，同时保留首帧和背面原图。工程内的「持扇转台」场景通过集合实例引用主场景里的角色，修改网格或发束后两处会同步更新。可用 `guard.py` 的 `shared draft frames 1,55,109,163 h 560 spp 4` 参数快速试拍内置转台。

`present.py` 依次内嵌雪庭主图、三视图与器物陈列。省略 `include` 时只生成临时副本。压缩包为 `Showcase/Oboro-Yuki-02-Blender.zip`，保留 [离线对照页](../../../Showcase/Yuki-02/index.html) 使用的相对路径。`bundle.py verify` 可解码两段视频，检查帧数、画面空白及意外跳帧。打包脚本只收录逐一列出的本组素材，完成后重新读取每一项并核对 SHA-256。

## 人体基础网格

[Blender Studio / Community · Human Base Meshes](https://www.blender.org/download/demo-files/#assets) 的 [v1.4.1 资源包](https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip) 随附说明将其中资产列为 CC0。原始压缩包的 SHA-256 为 `811f43accbb31a88266d932f8f5563b2d13586fca0ba2693aad1f5fe582b3515`。

随工程附带的 `Cranium.npz` 和 `Palm.npz` 是从基础网格裁出的头部和手部数据，含顶点、面、原始顶点序号。`topology.py` 保留提取过程，正常复现无需重跑。五官、妆面、发束、手势以及道具定位在后续脚本中完成。原画只作目视参考和对照页展示，不参与三维渲染。
