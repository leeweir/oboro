# 《胧月 叁 · 修罗试炼》实测记录

2026 年 12 月 30 日，在 Apple Silicon Mac 上用 UE 5.9、Blender 5.3.1 和桌面 Chrome 测试。这里区分 UE 原生固定输入、浏览器读画面按键、纯战斗模拟三种结果。测试使用自动操作，未进行真人难度标定或实体手机兼容性普查。

[在线挑战](https://leeweir.github.io/oboro/) · [朔夜实机画面](Showcase/Guardians-Combat/Sakuya.png) · [构建与操作说明](README.md)

## 朔夜与守门人 · UE 模型更新

- [造型与绑定](Art/Studies/Guardians-Combat/README.md)通过了 Blender 重新打开测试。四个战斗工程共 47 段原地动作、4,123 帧。以 120 Hz 校验握点、刀长和旋转基，30 Hz 采样的腕部相邻两帧最大转角为 74°。每段动作抽查第一帧、中帧和末帧，另在中帧逐顶点比较 Blender 蒙皮和求解器预期位置，四人最大偏差小于 0.011 毫米。
- 原生 UE 以 1920 × 1080 重演修罗难度，四场均通关。赤鬼、鸦天狗、雪女和雷公分别用时 48.37、38.45、47.41、44.33 秒。旧版的分享回放仍使用原有按键格式。四个网页回放合计 21,282 步输入，更新前后的轻量版在角色姿态、战斗状态、灵狐、刀光、倒影、遗迹和涟漪数据上逐步相同。全球榜验证模块的二进制未变化。
- 首轮 WebGPU 版含 177 个闲置的旧角色资源。UE 现在只额外指定神社、灵狐和镜界三组静态装配，由它们引用对应网格。重新打包后运行 `python3 tools/forge/armory/check_cook.py`，核对五位战斗角色、材质、骨架和场景。用于当前页面的文件从 201,896,339 字节降到 173,172,862 字节。发布时另保留一代旧分片供已打开的页面继续使用。
- 本地 Chrome 先载入旧版，再使用同一 Service Worker 和缓存刷新到新版，开战和拍照成功。统计脚本在浏览器内拦截请求核对，未产生线上测试记录。使用内存库测试本机成绩、登榜确认、取消、限流后重试和避免重复提交。
- 触屏长按居合时，敌人的弹反预警会临时盖住蓄力条。触屏和手柄检查改为长按期间连续读取可见像素，并保留松开后的独立读数。通过条件仍是 234 像素的读条充至 197 以上，松开后低于 174。

## 3.0 修罗试炼，包含 2.5 百鬼夜行

以下为角色更新之前的基线数据。回放记录的是输入，用当前网页打开将看到当前角色模型。

### 实战和回放

下面的回放是网页端从画面识别攻击预警、实际发送按键后，从游戏内导出的输入记录。打开链接后点「踏入神社」观看。回放不生成战绩，也不会申请登榜。

| 对手 | 分享回放 | 用时 | 弹反 | 一闪 | 受击 | 最高连击 |
| --- | --- | --- | --- | --- | --- | --- |
| 赤鬼武者 | [观看](https://leeweir.github.io/oboro/#r=T0IDAQQAAAD__78-JxYBAAGIAgUIASGEAQEIAAEhIwEBhQELBbwBAQGFAQgFmQEBCQABIYYCAQGJAgQJBwEBhQEJBcsBAQGJAgQJ2wEBAYkCBQnbAQEBiQIECR8BAYUBCAWuAQEBiQIGCaABAQFDCgPxAQEBhQEIBS8BCAABIa4BAQGJAgYJgwEBCgABISIBAYUBCQXzAQEBQwoD0QEBAYkCBQk-AQGFAQkFLgEJAAEhVwEBiQIGCZUBAQGFAQgFOwEBiQIGCdgBAQGJAgUJ2wEBAYkCBQlRAQGFAQgFMAEVgIgIAcKICAqCiAg2gIgIASHPAQEBiQIHCYYBAQkAASEjAQGFAQkFqwEBCQABIT0BAYkCBAmDAQEBhQEKBTABAYUBCAUtAReA-AcBwvgHC4L4BzSA-AcBIWYBAYkCBgnKAQEhAAEhDQG2AQA) · [下载](Showcase/V3/Akaki.oboro) | 00 分 47.25 秒 | 8 | 4 | 0 | 27 |
| 鸦天狗 | [观看](https://leeweir.github.io/oboro/#r=T0IDAQUAAADLzMw-HREBAAGIAgYIASGCAQELAAEhIQEBhQELBWEBF4CICAHCiAgLgogINICICAEhAwEBiQIECdoBAQGJAgYJJAEBhQEJBVUBCgABIUgBAYkCBgnZAQEBhQEKBdMBAQGJAgYJOwEBhQEJBUoBCQABISEBAYUBCgXrAQEBiQIGCVkBGID4BwHC-AcKgvgHM4D4BwEhKAEBiQIFCS4BFoCICAHCiAgKgogINoCICAEhUQEBiQIFCYoBAQGFAQsFRQEBiQIFCbIBAQcAASElAQGFAQkFyQEBAYkCBgkYAQFDCgO4AQEBiQIFCQMBAYUBCgXBAQEXgPgHAcL4BwqC-AczgPgHAwABIWcBAgAWgIgIAcKICAiCiAg1gIgIASFJAQkAASFOAQGJAgYJuAEBAUMKA-0BAQGJAggJBAEhAAEhDQG2AQA) · [下载](Showcase/V3/Tengu.oboro) | 00 分 36.50 秒 | 4 | 7 | 0 | 24 |
| 雪女 | [观看](https://leeweir.github.io/oboro/#r=T0IDAQYAAAC7u7s-YBoBAAGIAgYIASGFAQEIAAEhIgEBhQELBWABF4CICAHCiAgLgogIHICICAEhHAEBiQIGCT0BF4D4BwHC-AcKgvgHHoD4BwEhWgEBiQIGCaUBAQGFAQsFgQIBAYkCBgkvAQGFAQoFLQEBhQEIBWoBAYkCBQmFAQEJAAEhJQEBhQEIBeIBAQGFAQoFwAEBF4CICAHCiAgJgogIHoCICAEhZAEWgPgHAcL4BwqC-AcegPgHASEVAQGJAgYJiwEBF4CICAHCiAgKgogIHYCICAEhDwEBiQIFCasBARaA-AcBwvgHCoL4Bx-A-AcBIVoBF4CICAHCiAgKgogIHICICAEhLQEBiQIFCQIBGYD4BwHC-AcIgvgHH4D4BwEhlgEBAYkCBwlBAQGFAQkFjAEBAYkCBgk9AQGFAQoFhQEBF4CICAHCiAgIgogIIICICAEhWgECABeA-AcBwvgHCoL4Bx6A-AcBIQYBAYkCBgklARiAiAgBwogICIKICB2AiAgBIXQBAYkCBQmdAQEJAAEhIQEBhQEKBd8BAQGJAgYJCgEBQwsDnQEBGYD4BwHC-AcIgvgHHoD4BwEhbAEWgIgIAcKICAuCiAgcgIgIASERAQGJAgYJQAEWgPgHAcL4BwqC-AcdgPgHASEbAQkAASEjAQGFAQkFgAEBCQABIVUBAYkCBgmoAQEBhQEJBS0BAYUBCgWvAQECABaAiAgBwogICoKICB2AiAgBIV4BF4D4BwHC-AcKgvgHHYD4BwEhFQEBiQIGCTkBGICICAHCiAgJgogIHYCICAEhGwEJAAEhIQEBhQELBaoBAQGFAQoFLgEBhQEIBTABBwABIXgBIwABIQwBtwEA) · [下载](Showcase/V3/Yuki.oboro) | 00 分 56.26 秒 | 4 | 15 | 4 | 15 |
| 雷公 | [观看](https://leeweir.github.io/oboro/#r=T0IDAQcAAAD__78-ohcBAAGIAgUIASGEAQEJAAEhIQEBhQEKBb0BAQGJAgIJAY0BAw0FBZoBAQoAASGHAgEBiQIFCQwBAcOA8A8Kg4DwD8MBAQGJAgYJtwEBAUMJA_UBAQGJAgYJSAEBhQEIBT8BCQABISMBAYUBCAUzAQkAASGsAQEBiQIHCQYBAYUBCwUuAQGFAQgFjQEBAYkCBgnbAQEBiQIFCWcBAcOA8A8Lg4DwD2cBAYkCBgkrAQHDgPAPCoOA8A-hAQEBiQIECVIBAYUBCwV8AQGJAgYJgwEBCQABISUBAYUBCgX1AQEBiQIBCQFLBAsGA9EBAQGJAgMJIwEBhQEIBbABAQGJAgQJYQEDgYDwDwHDgPAPCoOA8A9oAQGJAgYJZwEBw4DwDwqDgPAPQAEBhQELBdkBAQGFAQoFbgEKAAEhbwEBiQIGCasBAQFDCwPzAQEBhQEJBdgBAQGJAgYJCQEBw4DwDwmDgPAPwgEBAcOA8A8Ig4DwD3wBIAABIQ8BtAEA) · [下载](Showcase/V3/Raijin.oboro) | 00 分 50.41 秒 | 3 | 8 | 3 | 21 |

**同一场每日试炼，换个时机闪避**

2026 年 12 月 30 日的雷公带有「枯泉」，精力恢复减慢。看[第一局的败北回放](https://leeweir.github.io/oboro/#r=T0IDARcVBQBDRMQ-_xH_AAGIAgYIASGDAQEKAAEhIgEBhQEJBbwBAQGNAwYNBAXWAQEBiQIGCTcBAcOA8A8Kg4DwD5MBAQGJAgYJ2wEBAYkCBQkHAQFDCQN6AQgAASFJAQGJAgYJ0wEBAYUBCgXQAQEBiQIHCQsBAYUBCgXDAQEBiQIGCR8BAcOA8A8Kg4DwD0IBCQABISMBAYUBCgWNAgEBiQIFCQFLAQsIA3oBCQABIUwBAYkCBgnWAQEBiQIGCdgBAQHDgPAPCoOA8A-dAQEBw4DwDwmDgPAPgQIBAYkCBwmDAQEHAAEhJAEBhQEJBbkBAQGFAQsFLAEJAAEh0wEBAYkCBQmEAQEBhQEJBU0BAYkCBwnJAQEBw4DwDwmDgPAPFwE)，第 5 秒第一次抢先闪避，雷环抵达时已过无敌时段。第 16 秒召唤灵狐时又撞上雷环，38.39 秒败北。[第二局的无伤回放](https://leeweir.github.io/oboro/#r=T0IDARcVBQDLzMw-mhYBAAGIAgYIASGCAQEJAAEhJAEBhQEKBbsBAQGJAgIJAY0BAw0HBZgBAQkAASGjAgEBw4DwDwqDgPAPpAIBAUMIA2IBAYkCBAmFAQEJAAEhIQEBhQELBfUBAQGJAgYJAYUBCQUtAQkAASGYAQEBiQIGCdYBAQGJAgYJvAIBAcOA8A8Kg4DwD5gBAQKBgPAPAcOA8A8Ig4DwD6MCAQGFAQoFTQEBiQIGCZ4BAQoAASEhAQGFAQoF2gEBAYkCBgkZAQFDCgO0AQEBiQIECTwBAYUBCAXyAQEBw4DwDwqDgPAPxgEBAcOA8A8Lg4DwD6kCAQGFAQsFKwEKAAEhuwEBAYkCBgkwAQGFAQgFagEJAAEhJgEBhQEJBdMBAQGJAgYJEgEBhQEKBeoBAQHDgPAPCIOA8A9JASEAASENAbYBAA)改成等雷环接近再迎面闪，连续两环之间留住召唤。[结算](Showcase/V3/Daily.jpg)用时 48.21 秒，弹反 4 次，一闪 7 次，最高 40 连击。两局使用同一份正式包，改动仅在按键测试脚本。

[下载败局](Showcase/V3/DailyLoss.oboro) · [下载胜局](Showcase/V3/DailyWin.oboro)

### 固定输入和难度

- UE 原生按固定输入在修罗难度挑战赤鬼、鸦天狗、雪女、雷公，四局胜利。重演时间分别为 48.37、38.45、47.41、44.33 秒。固定输入直接读模拟状态，反应时间比浏览器读画面更稳定。
- `node tools/input-bench.mjs` 在 12 组对手和难度组合中测试持续斩击，全部落败。为同一个读招脚本加入 125 毫秒固定输入延迟后，四场修罗通关，四场无间败北。这组结果只能比较当前策略对输入时机的敏感度。
- 运行 `npm test` 验证 12 种固定组合、连续 8 天的每日挑战和失败回放。验证器重演并校验胜败、用时、弹反、受击和连击。覆盖非法按键、截断、错报胜负、重复登榜和跨日提交。每日测试还检查北京时间零点和 16 天组合轮换。

### 模型、动作与镜头

- 重新打开 8 个 Blender 工程并核对贴图和层级。神社总场景包含 846 个对象、662 个网格、32 份内嵌资源和 19 个时间轴标记。新角色另存为独立工程，鸦天狗、雪女、雷公分别有 105、118、85 个网格对象。角色图鉴采用同一模型的正交渲染，五张三视图已检查本地路径元数据。另附[三份站姿和武器拆件图](Art/Sculpt/README.md)，渲染时校验各栏不越界、不重叠。
- [动作测试](tests/motion.cpp)在每秒 120 步下运行三段各 12 秒的固定输入。与 2.0 的 `657ce1a` 相比，步行时靠近地面的鞋底水平速度中位数从 2.065 米/秒降至 0.001 米/秒以下。25 次斩击、闪避和格挡状态切换时，刀尖单步位移中位数从 2.402 米降至 0.060 米，最大值从 3.216 米降至 0.205 米。该指标不包含挥刀途中的正常高速位移。
- 逐帧检查俯冲、冻结和雷环时发现，贴墙召灵曾让相机穿过树干与低垂树冠。调整后沿边界取 48 个方向、5 种攻击角度、61 个时间点和 4 种画幅检查最终机位。手动拍照保留自由镜头。

### 榜单与隐私

- `tools/webgpu/rank-check.mjs` 在独立浏览器用实际网页启动器、Worker 处理函数和临时 SQLite 表验证。取消时零请求，模拟限流后保留本机记录，主动重试才写入一行，再次看榜不会重复提交。
- 正式 Worker 与 D1 在游戏专用环境完成四位对手和当日挑战的提交、查询与复算测试。使用专属测试代号，完成后仅清理测试记录。正式比赛只在玩家确认提交后发送操作序列。服务器复算能校验输入和结果，无法证明操作由真人完成。
- 共享链接中的回放内容位于网址片段。首次打开时 UE 为跨源隔离刷新页面，等游戏接手回放后再清理片段。两套渲染入口均不为观看者生成新战绩。原 Umami 网站和标签不变，测试统计采用禁用或本地拦截。

### 打包与浏览器

- 用已提交的引擎输入在干净目录构建 UE 5.9 Shipping 包，在本机以 `/oboro/` 路径服务发布文件。常规桌面 1440 × 900 冷启动读 51 个游戏分块，共 173,391,400 字节。赤鬼和鸦天狗两场重新加载均未再下载游戏分块，分别用 1.48、1.53 秒返回可点击封面。此处不计页面、图鉴和统计脚本，公网加载时间取决于网络和 GPU。
- 桌面 Chrome 中，四局修罗实战的定时采样范围为 50 至 56 帧/秒。检查了从封面到开战、阶段转换、终结、结算和再战的游戏事件。四次浏览器实战均无 WebGPU 报错。[鸦天狗无伤结算](Showcase/V3/Flawless.jpg) · [雪女图鉴](Showcase/V3/Study.jpg)
- 前向渲染模拟触屏从 390 × 844 旋转到 844 × 390，像素比 2，首次读取 49 个游戏分块，共 166,799,175 字节。验证了双向旋转、选人、图鉴、蓄力松刀，以及延长抓图耗时后的无界面截图。模拟手柄也通过摇杆死区、居合、拍照、静音和恢复测试。
- 两档渲染分别模拟 503 和损坏的下载，重试成功，再次访问复用全部游戏分块。同一浏览器保留 2.0 的缓存与 Service Worker 升级到 3.0，能开战、截屏并载入新脚本。
- 触控模拟下的[赤鬼胜局](Showcase/V3/Touch.jpg)计时 49.05 秒，弹反 8 次，一闪 7 次，受击 1 次，最高 21 连击。另一场只按住斩击的桌面前向渲染对局在 11.55 秒失败。败北时解除静音，八段音频都匹配结算曲 `Resolve`，相关值为 0.997 至 0.999。
- 用 Mac 原生 Shipping 包通过 WebRTC 实战挑战鸦天狗。浏览器接收的 H.264 视频分辨率为 1920 × 1080，本次共解码 3,490 帧，报告零丢帧。[串流结算](Showcase/V3/Stream.jpg)用时 37.9 秒，受击为零。确认了暂停、拍照和结算界面不会误开全屏。
- 在无网络的 Chrome 中直接打开轻量预览 HTML，验证手柄、键盘、拍照方向与 PNG 下载。网页直跑版另测一次全新浏览器打开分享链接，以及本机败局导入、拖动、重播和退出。
- `npm test` 通过 32 项，`python3 -m unittest discover -s tests` 通过 7 项。
- `npm run ue:verify` 完成静态检查。打包检查识别出引擎自带字体的历史导入路径，没有项目工作目录泄漏。

### GitHub Pages 上的实际运行

[线上游戏](https://leeweir.github.io/oboro/) · [每日试炼界面](Showcase/V3/Challenge.jpg) · [线上结算和登榜入口](Showcase/V3/Pages.jpg) · [首次部署记录](https://github.com/leeweir/oboro/actions/runs/52680516518)

- 对照 `web-build` 的 `967dac1` 验证线上首页、Service Worker、启动脚本、资源清单和五张图鉴，内容逐字节一致，首页包含一份原有的 Umami 标签。在线测试用独立浏览器禁用统计，不向正式榜单写入测试成绩。
- Chrome 冷启动共读取 51 个游戏分块，HTTP 响应体合计 170,225,784 字节。网络传输有额外的 gzip 压缩，解码后与本机文件一致。本次网络条件下，首次到封面可点击用时 53.05 秒，刷新后为 2.80 秒，游戏分块请求为零。两次启动无 WebGPU 错误。
- 在线选择鸦天狗，修罗难度。通过画面识别预警，完成 39.63 秒无伤胜局，弹反 3 次，一闪 7 次，最高 21 连击。采样值为 56 至 59 帧/秒。按键序列通过与全球榜相同的验证器复算。
- 逐一打开上方六条回放链接，核对暂停、跳转、重播、退出和最终步数。首次打开后的五次切换均复用缓存。六次观看未生成战绩。
- [全球榜页面](Showcase/V3/Board.jpg)请求当日试炼 `333079`。Worker 返回 200，页面正确显示空榜。首次验收脚本在 Service Worker 转交的响应里读不到跨域标头，现分别校验实际 JSON、界面行数和源站的 `Access-Control-Allow-Origin`。复测来源与 `https://leeweir.github.io` 一致，提交接口的 OPTIONS 预检返回 204。

---

# 《胧月 贰 · 水月镜界》实测记录

2026 年 12 月 29 日。Apple M5 Pro，24 GB，macOS 27.3。引擎为 Unreal Engine 5.9.0，构建使用 Xcode 27.3、Metal、Emscripten 6.0.10、Node.js 26.15.1。浏览器使用本机 Chrome 159.0.8154.113，在 Playwright 控制下以 Metal 后端运行。本地验收后另行发布到 GitHub Pages，以下分开记录。

[游玩与重建说明](README.md) · [启动画面](Showcase/V2/Arrival.jpg) · [UE 浏览器实战](Showcase/V2/Echo.jpg) · [UE 终结镜头](Showcase/V2/Still.jpg)

## 2.0 水月镜界，包含 1.5 刀锋

本节记录发布前的本机测试。浏览器对战从正式包画面识别提示，再发送按键。另有固定步长的输入回放，专门用于逐帧比较动作和画面。两者节奏和战绩会有差别。

### UE 网页直跑

- UE 5.9 的 `check_stage.py` 和 `webrun.py` 通过。延迟、前向渲染均进入可运行状态，WebGPU 错误均为 0。发行扫描仅提示引擎自带 DroidSans 字体的历史导入路径。
- 桌面 Chrome 以 1440 × 900 运行本地 Pages 包。读金色预警条弹反、红色预警闪避、青色刀路横移，看到「天诛」后松开并再按 J。[首轮胜利](Showcase/V2/Victory.jpg)用时 48.8 秒，弹反 7、一闪 6、受击 1。核对结算字形和三项统计后按 R 重开。实际 UE 阶段依次为开战、血月、镜界、终结、胜利和重开。
- 另一场选择前向渲染，全程静音，只按住 J，验证败北和重开。结算时恢复声音，8 个采样窗口与 Resolve 母带的相关系数为 0.998 至 0.999。暂停、拍照和结算均不会误触隐藏的全屏按钮。
- 以 Chrome 模拟触控，从 390 × 844 转至横屏，另测 844 × 390，像素比 2。检查[触控居合](Showcase/V2/Touch.jpg)、双指缩放、延迟 1.25 秒的截图、界面恢复、移动与斩击。标准虚拟手柄检查死区、拍照旋转、取消后重拍、静音切换和 RB 蓄力。触控和手柄的满蓄力条都测得 234 个归一化像素，松手后消失。另以 844 × 390、像素比 2 和前向渲染，仅通过触摸事件通关，用时 47.1 秒。开战、血月、镜界、终结、胜利、重开顺序正确。未覆盖实体手机或实体手柄。
- 独立浏览器测试中，将上一版 `web-build` 站点替换为新版，保留同一个 Service Worker 和缓存，重新进入、开战并保存 PNG。两种渲染路径都能从一次 HTTP 503 和一次损坏分片中恢复，再次打开时没有重新下载分片。本机首轮请求 48 个分片，共 158,884,891 字节。缓存重访 1.87 秒，不代表公网加载速度。
- 对正式入口运行本地拦截测试。原 Umami 网站和 `oboro` 标签保持不变。检查镜界、终结、重复和乱序消息、胜败互斥、重开、加载失败和隐私开关，未发送测试流量到正式统计。
- 另以 UE 5.9 开发模式通过本机 WebRTC 串流 1920 × 1080 画面。[串流胜利](Showcase/V2/Stream.jpg)用时 51.83 秒，剩余 82 血，弹反 5、一闪 9。收到游戏音频，暂停、拍照、全屏、重开通过。

### 动作、模型与镜头

- `npm test` 通过 19 项，Python 测试通过 7 项。原生 C++ 和轻量 Wasm 在 4,700 步混合输入与 7,100 步通关输入中逐段比较战斗、骨骼、镜头、雨水及遗构。检查松手出刀、护臂与招式、影刀横移判定、最后一刀不能由长按自动触发、重开清场和窄屏镜头。
- `node tools/duel-bench.mjs` 使用固定输入策略。持续攻击 16.31 秒败北。偏弹反 57.27 秒、偏闪避 80.60 秒和见切反击 48.55 秒均能满血获胜。只挡真刀、留在影刀范围内时，即使首领仅剩 1 点血也会败北。
- UE 原生 1600 × 900 与 716 × 1456 各采集 27 个检查画面，覆盖开场、召灵、破势、见切、断臂、倒悬神社、残影、终结、收刀与结算。固定输入均为 48.41 秒、100 血、7 次弹反和 7 次一闪。横屏共 3,434 个渲染帧，枫叶网格只创建 1 次。
- Blender 5.3.1 逐一重新打开 5 个工程并检查贴图、层级和关键镜头。主场景共 843 个对象，659 个网格，32 张内嵌贴图，1,718 帧，19 个标记。UE 编辑器预览另核对 10 个时间点。
- UE 1080p 实机录制 3,480 帧，共 58 秒，核对 2,784,000 个立体声采样帧、5 段配乐和 445 个音效事件。画面无黑帧，终结前的配乐减弱、刀声、钟声和收刀时点均纳入检查。
- 轻量 WebGL 版覆盖桌面和横竖屏模拟，逐段检查蓄力、镜界、残影、终结、收刀及结算。验证拍照方向键、PNG 下载、静音启动，并在禁用网络的 Chrome 中打开单文件离线版。

## 历史记录 · 操作、声音与 WebGPU 修复版

[在线游戏](https://leeweir.github.io/oboro/) · [发布提交](https://github.com/leeweir/leeweir.github.io/commit/7f2547489569c52733e46532be79b13c18973748) · [构建与部署](https://github.com/leeweir/leeweir.github.io/actions/runs/52483824524)

### 该版公网验证

从正式地址用全新 Chrome 会话进入。延迟渲染 1440 × 900，首次准备好用时 50.07 秒，请求了 46 个分片。重访用时 1.94 秒，没有再次请求分片，Service Worker 只控制 `/oboro/`。耗时包含当时的网络条件。

[实战结算截图](Showcase/WebGPU/ReviewedVictory.jpg)显示用时 22.4 秒、最高连击 18、弹反 6、一闪 1、受击 0。游戏阶段依次为开战、血月、胜利、重开。定时采样为每秒 57–59 帧。未见页面异常、失败请求、重试或跨域统计请求。通过 HTTPS 对比 33 个文件，包括本次推送的 31 个文件、游戏入口和博客首页，均与构建产物逐字节相同。游戏入口与上次接入 Umami 的文件也相同。

另从正式地址以 `?tier=forward` 进入，模拟触控、横竖屏切换、双指缩放和延迟保存，首次用时 51.76 秒，重访 2.90 秒，重访分片请求为 0。独立验证 Mac 串流的胜利和战败，两种结果均可重开。轻量版正式构建在桌面端以 100 生命通关，触控模拟也通过。

### 战斗、输入与声音

- **长按 K** 的前 0.29 秒沿用起手保护，之后每游戏秒消耗 6 点精力。最初 0.266 秒是弹反窗口。按住不会延长或重开弹反窗口。格挡普通攻击另扣 24 点，重劈另扣 34 点，精力耗尽需松开再按。原生 C++ 和轻量 Wasm 均测过超过 2.37 秒的长按。后者挡下两击，剩余 96 生命，没有误触弹反。
- **场地边界** 同时断言玩家半径不超过 8.22、赤鬼半径不超过 7.84、间隔至少 1.235。在 135,000 组角度、半径与重叠组合下通过，浮点容差为 0.00001。
- **摇杆** UE 的输入路径已有引擎轴处理。项目显式将左右摇杆四轴死区设为 0.193，与轻量版对齐。Chrome 虚拟手柄轻微偏移未导致开战，拍照画面采样的平均像素差为 0.073，主动转动时为 32.77。超过死区并达到移动阈值后可以开战。未接实体手柄。
- **静音** 原生测试覆盖四个配乐阶段和五处涉水触发点。桌面 WebGPU 在静音中分别打到[败北](Showcase/WebGPU/ReviewedDefeat.jpg)和胜利，静音期间未检测到新增的有效声音采样。结算按 M 后均恢复。解压版胜利后取 8 段混音与工程里的 `Resolve.wav` 做归一化互相关，各段峰值为 0.996–0.998。
- **全屏** 由画出工具栏的 UE 端判断命中。WebGPU 和 [Mac 串流](Showcase/UE/ReviewedStream.jpg) 都通过暂停、拍照、结算的空白区点击测试，可见按钮仍可切换全屏。串流实测 H.264、1920 × 1080，该局解码 3,186 帧，未报告丢帧或丢包。两端胜败界面均显示用时、最高连击、弹反、一闪和受击。

### 拍照与渲染

- 轻量版按两次 ↑（含长按重复事件）升高 0.12，按两次 ↓ 回到原高度。← 和 → 各转动 0.055 弧度，反向可复原。四个方向键均未触发下载，S 只下载一次。退出后方向键仍能移动和开战。静音启动无 MP3 文件请求。在暂停菜单首次解除静音，点击继续即按需加载。
- 触控测试使用桌面 Chrome 模拟竖屏转横屏、双指缩放、保存、隐藏界面与重开。人为把浏览器抓帧延后 1.25 秒，抓取期间仍保留同一请求编号，[保存的 PNG](Showcase/WebGPU/ReviewedPhoto.png) 不含工具栏，保存后按钮重新出现。另测连续发起两次保存，中途退出第一次拍照，只有第二张成功下载。照片静止时仅在镜头或窗口变化时重新提交反射与特效更新。
- UE 编辑器固定步长回放共 1,866 帧。特效网格的建立与更新次数见下表。这里测量的是调用次数，尚未单独测量帧率增益。

| 网格 | 建立或扩容 | 更新顶点 |
| --- | ---: | ---: |
| 火花 | 7 | 1,518 |
| 光晕 | 2 | 1,865 |
| 枫叶 | 1 | 1,866 |

### 构建与检查

- `npm test` 通过 16 项，Python 通过 2 项。覆盖 C++ 与 Wasm 数值、命名字段布局、过期模块拒绝加载、Three.js 着色器插入点和引擎 Service Worker 补丁。用新字段表在副本中重新生成并打开 Blender 场景，核对 540 个对象、403 个网格、24 张嵌入贴图、934 帧、11 个标记和 6 台相机。
- UE 5.9 网页 Shipping 两条启动验证均通过。延迟渲染用时 5.286 秒，前向渲染用时 5.099 秒。发布扫描无阻断项，保留引擎自带字体旧导入路径的警告。Mac Shipping 通过本机签名验证。
- 本次网页包共 67 项，190,703,541 字节。校验 16 个 UE 清单项、压缩包完整性和启动权限。解压后逐文件比对，并用包内服务在 1920 × 1080 下通关和重开。网页包 SHA-256 为 `53d303d3afce09addb7ad9da3c3ab7f0767ea0f98035b288bff1446501823ecd`。轻量单文件已在断网的 Chrome 内检查键盘和虚拟手柄。演示视频保留早期版本画面。
- 站点检查和构建通过。对比构建产物，游戏目录外 93 个 HTML（含跳转页）逐字节不变。只在 `public/oboro/` 新增 25 个分片，更新 6 个文件。保留旧分片，未改动游戏入口、Umami 站点 ID 或标签。用正式统计脚本配合本地接收端回归页面去重、事件顺序、脚本拦截与隐私过滤。本轮公网自动化禁用统计。
- 直接从站点构建产物完成无伤通关和重开。两种渲染模式都能恢复 HTTP 503 和等长但内容损坏的分片，热启动均未再次请求分片。旧版先启动，再在同一份缓存中升级，进入新对局并通过新的拍照请求编号验证。
- 将工程归档解压到空目录，在副本中用本地缓存安装依赖，重跑 16 项项目测试、2 项 Python 测试并编译轻量版。生成的字段表、Wasm 模块和整个 `dist` 与主工程一致。用解压出来的工程单独重编 OboroEditor，离屏打开月影神社，检查第 42、145、165、461、890 和 922 帧的六个镜头，均通过并恢复原位。

## 早期版本记录

以下是首发和首次接入 Umami 时的实测。归档大小、截图和校验值对应当时版本。

### Umami 对局统计

[埋点提交](https://github.com/leeweir/leeweir.github.io/commit/560cfc5d4c312914c6a15b49c24d76496de63b8d)与[部署记录](https://github.com/leeweir/leeweir.github.io/actions/runs/52476512603)。此版只改动了 `public/oboro/` 下的程序、入口和缓存清单。新增的 UE 浏览器事件由对战状态触发。网页只转发固定的事件名，不传具体输入、战斗数值或下载的图片。在 [Umami](https://cloud.umami.is/analytics/us/websites/b72a1b50-0b5a-4d61-a9f5-d3878d826048) 中按 `Tag = oboro` 查询，事件定义见 [README](README.md)。

- UE 启动自检通过。延迟渲染 5.198 秒，前向渲染 5.066 秒，WebGPU 报错均为 0。引擎发布扫描无阻断项，保留字体的旧导入路径提示。
- 本地分别验证真实的胜利、战败与重开。暂停菜单在开战前重置两次，未计为再战。禁用统计时，游戏仍能正常运行。
- 用 Umami Cloud 正式脚本和本机模拟接收端验证首次隔离刷新去重、延迟脚本、失败页面、统计被拦截、查询串与锚点过滤，以及 DNT、GPC、Umami 停用标记和非正式域名。以上测试不向线上写入事件。
- 首次打开旧版后，在同一份浏览器缓存上切换到新版本。场景资源沿用原缓存，程序更新 18 个分片，共 40,885,716 字节。上个版本的 18 个分片仍在站点，可供尚在加载的页面使用。
- [公网启动页](Showcase/WebGPU/UmamiGate.jpg)载入时显示统计说明，战斗界面无叠加。普通 Chrome 窗口通过公开游戏地址打通一局。首次自动刷新只产生 1 次页面访问。加载完成、进入、开战、血月、胜利和重开各上报 1 次，7 个请求的标签均为 `oboro`，均返回 HTTP 200 及有效的 Umami 会话缓存。没有在报告中保存令牌或个人标识。
- 无头 Chrome 另测一局，7 个请求均返回 HTTP 200，但没有会话缓存，未把这次测试视作已入库。随后在 `github-pages` 站点按 `Tag = oboro` 核对，普通 Chrome 的一局显示为 1 次浏览和 6 个事件。常规网页回归默认停用统计。
- 站点构建及部署成功，原有 89 个页面本地构建前后一致。公网游戏入口、Service Worker、缓存清单及原博客首页均已逐字节核对。项目 10 个本地测试全部通过。

### GitHub Pages 首发版

《胧月 · 月影神社》已发布到 [leeweir.github.io/oboro/](https://leeweir.github.io/oboro/)。[首发提交](https://github.com/leeweir/leeweir.github.io/commit/e6efb534a4c37078f77d51f4255655d1a8950f60) 只新增了 `public/oboro/` 下的 77 个文件。[GitHub Actions 构建及部署](https://github.com/leeweir/leeweir.github.io/actions/runs/52474449288)均已通过。未修改站点首页、工作流和项目依赖，未上传 UE 工程、Blender 文件、调试符号或录像。

- 首发目录共 155,631,063 字节。46 个分片均经校验，拼回后的程序和资源与 UE 发布包一致。首页、游戏入口、资源清单与加载脚本通过 HTTPS 访问，分别与原站基线或发布包逐字节一致。本地构建对比中，原有 89 个页面没有变化。
- 在没有额外响应头的本地站点上，用前向和延迟两种渲染路径模拟 HTTP 503 与一个等长但内容有误的分片。两个分片均在第二次请求时恢复。浏览器在每条路径下重访同一画质时均未重新下载资源分片。Service Worker 的作用范围仅为 `/oboro/`。
- 对同一发布目录进行本机触摸模拟，已验证从竖屏切到横屏、移动并出刀、暂停、重开、相机、双指缩放、保存图片和全屏。未使用手机真机。

#### 首发版公网对战实测

在全新的 Chrome 环境打开 [公开入口](https://leeweir.github.io/oboro/)，由游戏自动选择 1440 × 900 延迟渲染。页面为启用隔离自动重载一次。UE 在第 47.67 秒报告就绪，第 51.17 秒显示可点击的「踏入神社」。同一浏览器重新载入只用了 2.34 秒，46 个游戏分片均从已有缓存复用。以上是本次网络和设备的实测值。

- [神社实景](Showcase/WebGPU/PagesShrine.jpg)和[胜利画面](Showcase/WebGPU/PagesVictory.jpg)均来自公网版本。Chrome 按画面反馈模拟键盘输入，22.4 秒无伤击败赤鬼，最高 18 连击，6 次完美弹反，随后按 R 成功重开。
- 战斗画布定期采样为每秒 55 至 60 帧。检测到 WebAudio 真实输出。全屏、暂停、游戏内相机和 PNG 下载均正常。首次 GPU 测速遇到一次时间戳过期警告，引擎切换至实际耗时计时并成功完成测试。
- 无页面异常、失败的 HTTP 响应、外域加载或资源分片重试。原始 Chrome 报告位于验收机的 `.tools/pagesPublic/report.json`，复测方法见 [README.md](README.md)。

### UE 网页直跑（本机）

UE 的 Shipping 构建在 Chrome 内运行 WebAssembly，用 WebGPU 渲染。浏览器从本机 HTTP 服务下载静态文件。测试使用本地回环地址。

| UE 启动自检 | 实际渲染路径 | 首次可交互 | WebGPU 报错 |
| --- | --- | --- | --- |
| 延迟渲染 | SP_WEBGPU_ES3_1_DEFERRED | 5.818 秒 | 0 |
| 前向渲染 | SP_WEBGPU_ES3_1 | 5.890 秒 | 0 |

以上数字取自引擎随附的 webrun 启动测试，网络限制为 300 Mbit/s。读数取 ready 标记。下载、缓存、着色器编译和设备差异都会影响实际耗时。

**实际对战**使用看到的预警颜色和金线长度决定何时按键。测试脚本经 Chrome 发送键盘输入，不读取 UE 内存。不同局的连击和耗时有变化。

| 测试 | 观察结果 |
| --- | --- |
| 1920 × 1080 直跑录像 | 两阶段无伤胜利，21.8 秒，最高 18 连击，7 次完美弹反。录下 34.5 秒可变帧率画面与游戏立体声，保留了拔刀、变身及结局，剪短了结算停留，末尾声音淡出。 |
| 1440 × 900 键盘对战 | 22.4 秒，最高 18 连击，6 次完美弹反。红色预警时按空格，最终获得[无伤印](Showcase/WebGPU/Victory.jpg)。暂停、重开、全屏、拍照、旋转、隐藏界面、保存 PNG 均通过。 |
| 1280 × 800 前向渲染 | 只按住 J，13.5 秒后出现[战败和弹反提示](Showcase/WebGPU/Defeat.jpg)。R 重开恢复双方生命。 |
| [横屏触控](Showcase/WebGPU/Touch.jpg) | 在 844 × 390、设备像素比 2 的触摸模拟中，同时移动和斩击、召狐、暂停重开、全屏均可用。按相机 95 毫秒不会误切焦点，能切换人物、双指推拉、[存图](Showcase/WebGPU/TouchPhoto.png)和恢复界面。 |
| 本地串流 | Mac Shipping 应用通过 WebRTC 传回 1920 × 1080 H.264 画面和声音。一次独立运行的周期采样为 59–60 帧/秒。另一次[无伤胜利](Showcase/UE/StreamVictory.jpg)为 21.4 秒，16 连击、6 次弹反。这两局的丢包和视频丢帧均为 0。在额外一次同时运行网页对战及工程解压与构建的测试中，浏览器报告了 24 帧丢弃、0 丢包，仍然成功通关重开。退出后游戏进程按空闲计时释放。 |

录像和游戏帧率分开计算。Chrome 实录包含 1,828 帧，平均约 52.9 帧/秒。采样包含自动测试和录制负载，不能用作其他电脑的性能保证。UE 的另两份演示以每秒 60 帧定步长渲染，共 1,974 帧、32.9 秒。按游戏事件离线混合 213 个音效，核对拔刀、弹反和铃声等 11 个位置。两种清晰度均完整解码，没有黑帧，音频没有削波。

### 美术与逻辑

- Blender 5.3.1 分别重新打开 Warriors、Sanctuary、Spirit、Oboro，检查贴图和外部库。主场景有 540 个对象、403 个网格对象、24 张嵌入贴图、934 帧和 11 个时间轴标记。检查了 6 个镜头和灵狐的出场帧。
- 导出的网格数据共 1,126,814 个三角形，其中场景 705,034，武士与修罗 386,490，灵狐 35,290。这里统计源网格，并非每一帧的实际渲染量。
- 10 项自动测试通过。覆盖刀身与刀鞘对齐、三尾运动、回场落脚、材质和网格索引、格挡与反击、两阶段胜负、水花残留和边界约束等。另在 4,700 步输入中每 20 步比较一次原生 C++ 与轻量版 Wasm 的数值。
- UE 编辑器自动打开 MoonShrine，检查第 42、145、165、461、890、922 帧的相机位置并复原。中文环境下引擎初始化时出现 13 条通用的 Condition failed，项目镜头测试仍通过。仅将自检进程切到英文后，6 个镜头结果一致，错误不再出现。游戏界面仍然是中文，未改动系统语言设置。
- 轻量版离线 HTML 已在禁用网络的浏览器中检查启动、键盘和虚拟手柄。它使用 Three.js 渲染，与主版本共用 C++ 战斗逻辑。

### 交付与复现

- 网页压缩包共 67 项，190,683,920 字节。逐个核验引擎清单的 16 个文件、压缩包完整性与 Mac 启动器执行权限。另行解压后，Wasm 目录与本机服务目录逐文件相同。以包内服务器和 1920 × 1080 的 Chrome 完整对战并重开。该局定期采集的画布帧率为 56–58 帧/秒，未发现外域请求、HTTP 失败或页面异常。通过界面图集比对确认[结算含无伤印](Showcase/WebGPU/PackagedVictory.jpg)，重开后结算界面消失。
- 网页包 SHA-256 为 `afcc4d24446b1332898111e2d0d1caff202c77280130aae329dda29f9262057e`。
- 从工程归档另行解压，重装 Node 依赖，重跑测试和轻量构建，重新编译编辑器、Mac Shipping 与 Wasm Shipping。两条 WebGPU 渲染路径再次通过。两次网页构建的 16 个清单项中，15 个文件逐字节一致。另一个 pak 的容器散列不同，UnrealPak 列出的 1,146 个条目的路径及内容散列全部一致。
- UE 发布扫描结果为 0 项问题和 1 条警告。警告来自引擎自带 DroidSansFallback 字体的旧导入路径。附带调试符号的目录未进入发布包。原始部署方案共 59 个对象，约 300 MB，仅生成配置。GitHub Pages 使用上文的独立分片包。
- 附带的通用启动脚本启用 UE 会话模式时，可能对内置调试日志端点发出一次请求并收到 404。引擎的 serve.py 在非 UAT 运行时主动关闭该端点。Mac 中文启动器使用普通入口。
- Mac 串流仅作本机备用。应用保持沙盒，采用 UE 的网络收发配置。签名仅在本机验证，未做商店分发或公证。网络权限背景见 [Apple 的客户端网络权限说明](https://developer.apple.com/documentation/BundleResources/Entitlements/com.apple.security.network.client)。

**验证边界**为这台 Mac 上的 Chrome。公网与本机均已在这台 Mac 上进行测试。没有实测 iPhone、Android、Windows、Linux 或实体手柄。手机端可用性取决于浏览器、显存和可用内存。单个 HTML 是兼容预览，无法替代 UE 版的所有材质和镜头效果。
