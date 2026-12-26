# 被放逐者之图书馆 — Minecraft 1.20.1 无限维度与门径系统指南

本数据包面向 **Minecraft Java Edition 1.20.1**（`pack_format = 15`，`DataVersion = 3465`），无需任何 Mod，提供：
1. **独立无限虚空维度 `wanderers_library:library`**：基于 `47×47` 奇对称宏网格并**接入 Minecraft 世界种子（`/seed`）**，采用**上下双层独立边掩码混合迷宫算法**（逐格混合约 50% 工整网格与 50% 曲折 S 弯/L 拐角/T 岔路/可爬梯登二层的秘阁书龛，数学保证全图连通零断头、两座中央大厅永不相邻）；并在约 **77%** 的虚空空洞中以 **2:2:1** 比例生成 **10 种截然不同的悬空植物中庭**（4 款幽邃古秘境温室 / 4 款奇幻菌光深渊 / 2 款雅致古典修道院庭院，5 款可步入 + 5 款纯观景）！
2. **自定义雕纹书架橙色传送门（门径 / Ways）**：在主世界用放满/至少放入 1 本书的雕纹书架围成 4×5 传送门框，丢入 1 个**下界之星（`minecraft:nether_star`）**即可激活橙色流动传送门；踏入后将从图书馆**传送门廊**的随机一扇门（自动转为全雕纹书架并激活）走出，并可从同一扇门原路返回主世界。
3. **配套轻量资源包（强烈推荐/与 0.2.4 同步更新）**：`dist/wanderers_library_1.20.1_resourcepack.zip`，提供 16 帧无缝平铺动态旋转的橙色门径幕布材质，以及站入传送门时的 **5 阶渐强 × 8 帧全屏橙色旋转漩涡覆盖层**。

---

## 1. 安装与游玩流程（Minecraft 1.20.1）

### 安装数据包与配套资源包
1. **重要**：因为包含**自定义维度**，最推荐在**创建新世界 → 更多 → 数据包**时直接拖入：
   - 最新版：`dist/wanderers_library_1.20.1_datapack.zip`（或独立备份 `dist/wanderers_library_1.20.1_datapack_0.3.2.zip`）
   - 若放进已有存档的 `saves/<存档名>/datapacks/`，必须**完全退出存档再重新进入**（单靠 `/reload` 无法注册新维度；弹窗提示实验性设置点“继续”即可）。
2. **安装配套橙色传送门资源包（0.2.4 必更）**：
   - 将最新的 `dist/wanderers_library_1.20.1_resourcepack.zip` 放入 `.minecraft/resourcepacks/` 并在游戏“资源包”界面启用（与 0.2.4 数据包配套，提供无缝拼接橙色幕布与站入传送门时的全屏橙色漩涡特效）。

### 开启前往图书馆的橙色门径（生存 & 创造通用）
1. 在主世界用 **`minecraft:chiseled_bookshelf`（雕纹书架）** 搭建一个标准地狱传送门形状的框架（外框 4×5，中间净空 2×3，东西或南北朝向均可）。
2. 向门框中的**每一个雕纹书架**至少放入 **1 本书**。
3. 往传送门框内部地面丢入 **1 个下界之星（`minecraft:nether_star`）** —— 框架将立刻消耗 1 颗下界之星，亮起橙色流动传送门并伴随橙色漩涡粒子！
4. **站入橙色传送门内停留 4 秒（80 ticks）**：只有真正踏入 2×3 门洞内部才会触发充能；期间会播放原版传送门蓄力音效、出现原版镜头扭曲（反胃扭曲）与渐强的**全屏橙色旋转漩涡覆盖层**；中途走出门洞会自动取消并平滑淡出。
5. 蓄力完成后你会传送至 `wanderers_library:library` 维度起点的**传送门廊**：系统会从 8 扇“雕纹书架+黑曜石交错”门径中随机挑选一扇，将其整体替换为**全雕纹书架**并点亮橙色传送门，你正好站在门洞内面向走廊走出；只有真正走出门洞后门径才会重新进入可触发状态（不会反复来回弹跳）。
6. 随时再次走入并停留在该橙色传送门内 4 秒，即可精确返回主世界原传送门位置！

### 快捷调试指令

| 用途 | 指令 | 效果说明 |
| :--- | :--- | :--- |
| **一键领取建门材料包** | `/function wanderers_library:debug/give_portal_kit` | 直接发放 14 个雕纹书架、16 本书和 1 颗下界之星 |
| **直接传送进图书馆维度** | `/execute in wanderers_library:library run tp @s 23.5 66 23.5` | 直接进入无限图书馆起点，四周自动生成 `47×47` 宏瓦片 |
| **在主世界单独测试 Jigsaw 拼接** | `/place structure wanderers_library:grand_reading_room` | 仍保留原 Jigsaw 独立结构供随时对比测试 |
| **单独查看任一模板 / 宏瓦片** | `/place template wanderers_library:tiles/portal_nexus_tile ~ ~ ~` | 支持预览全部 28 个 `.nbt` 模板 |
| **离线 3D / 剖面预览** | 双击打开 `preview/index.html` | 无需启动游戏即可 3D 剖切浏览全部 28 个建筑与宏瓦片 |

---

## 2. 本批次生成模块清单

| 模板 ID | 尺寸 (X×Y×Z) | 拼图口数 | 建筑与功能说明 |
| :--- | :---: | :---: | :--- |
| `wanderers_library:hall/grand_reading_room` | `35 × 39 × 35` | **8** | **中央穹顶阅读大厅（主）**：八角双层中庭、翡翠铜肋穹顶、悬链星象大吊灯、4 本可读中文成书；南北翼连接中型枢纽。 |
| `wanderers_library:hall/grand_reading_room_secondary` | `35 × 39 × 35` | **8** | **中央穹顶阅读大厅（副）**：仅由中型枢纽远端引出，四向仅连普通走廊，保证最多生成 3 座大厅且永不直连。 |
| `wanderers_library:hubs/reading_atrium` | `21 × 27 × 21` | **8** | **中型枢纽 · 阅读中庭**：8 张阅读长桌 + 24 把座椅（远超中央大厅）、中央司书亭与分层吊灯。 |
| `wanderers_library:hubs/spiral_stair_atrium` | `21 × 27 × 21` | **8** | **中型枢纽 · 旋转楼梯与滑轮书架塔**：中心发光核心柱 + 360° 双宽旋转主梯直达二层及高架观测台、四隅滑轮长爬梯。 |
| `wanderers_library:hubs/suspension_bridge_chasm` | `21 × 27 × 21` | **8** | **中型枢纽 · 悬空吊桥与悬浮阅读台**：星空深渊镜面池底、上下双层交叉锁链木质吊桥、4 座翡翠晶石滞空的悬浮阅读平台。 |
| `wanderers_library:hubs/escher_inverted_vault` | `21 × 27 × 21` | **8** | **中型枢纽 · 非欧倒悬书库与反转梯**：天花板倒悬书架与倒置桌椅、四向倒置埃舍尔阶梯、中央滞空阅读浮岛。 |
| `wanderers_library:corridors/ground_hub_bridge` | `9 × 11 × 11` | **2** | **连接桥 · 底层枢纽引桥**：固定从主大厅南北侧延伸至第一批中型枢纽。 |
| `wanderers_library:corridors/gallery_hub_bridge` | `7 × 11 × 11` | **1** | **连接桥 · 二层枢纽引桥**：与底层引桥/专廊等长对齐，远端开放无缝衔接二层回廊拱门。 |
| `wanderers_library:corridors/ground_hub_link` | `9 × 11 × 11` | **2** | **连接桥 · 中型枢纽互联专廊**：从中型枢纽外向链接口延伸，连接下一座中型枢纽或副中央大厅。 |
| `wanderers_library:corridors/ground_reading_corridor` | `9 × 11 × 13` | **2** | **底层 · 阅读走廊**：西侧通顶双层书架与爬梯，东侧连续木质观景长椅、烛台与翡翠彩绘窗。 |
| `wanderers_library:corridors/ground_portal_hall` | `9 × 11 × 19` | **2** | **底层 · 传送门厅（门径走廊）**：东西错落 4 座黑曜石/哭泣黑曜石未点燃门径，门间与正对面均以通顶书架相隔，绝不面对面。 |
| `wanderers_library:corridors/ground_straight` | `9 × 11 × 13` | **2** | **底层 · 无尽书廊直廊**：哥特拱肋通顶书架、爬梯、居中研读壁龛与悬链暖灯。 |
| `wanderers_library:corridors/ground_corner` | `9 × 11 × 9` | **2** | **底层 · 书廊转角亭**：90° 转向（原版旋转同时覆盖左右转）、书架角龛与烛台读经角。 |
| `wanderers_library:corridors/ground_tjunction` | `9 × 11 × 9` | **3** | **底层 · 书廊 T 形分岔亭**：三向分流、尽头嵌入式书墙与带中文路标成书的讲台。 |
| `wanderers_library:corridors/ground_crossroad` | `9 × 11 × 9` | **4** | **底层 · 书廊十字星象交汇亭**：四向哥特拱廊、中心翠光星象地砖与四角壁灯。 |
| `wanderers_library:corridors/gallery_straight` | `7 × 11 × 11` | **2** | **二层 · 空中书廊直廊**：深色橡木回廊、交替书架龛与翡翠彩绘细长花窗。 |
| `wanderers_library:corridors/gallery_corner` | `7 × 11 × 7` | **2** | **二层 · 书廊转角亭**：二层悬空转角观景亭，配彩绘窗与角灯。 |
| `wanderers_library:corridors/gallery_crossroad` | `7 × 11 × 7` | **4** | **二层 · 书廊十字悬空亭**：二层四向空中连廊交汇点，配灵魂灯笼吊灯。 |
| `wanderers_library:caps/ground_arch_window` | `9 × 11 × 3` | **1** | **底层封端 · 翡翠彩绘玻璃花窗**：哥特式窗台长椅、烛台与绿/青/金彩绘玻璃窗龛（兜底封端）。 |
| `wanderers_library:caps/ground_arch_bookshelf` | `9 × 11 × 3` | **1** | **底层封端 · 嵌入式通顶书龛**：混合普通书架与 1.20 雕纹书架、可读残页讲台与吊灯（兜底封端）。 |
| `wanderers_library:caps/gallery_arch_alcove` | `7 × 11 × 3` | **1** | **二层封端 · 回廊书窗龛**：二层环形回廊专用突窗学习龛，配讲台、盆栽与翡翠细长花窗（兜底封端）。 |

---

## 3. 标准化拼图接口协议（供后续扩建走廊与房间复用）

为保证未来新增的**无尽书廊、门径厅、禁书区、古树庭院、茶室**无需修改大厅即可无缝拼装，本项目定义两套标准水平拼图接口，且**底层与二层在垂直包络盒上严格零重叠**：

### 接口 A：底层主干大拱门 (`wanderers_library:hall_arch_large`)
- **外框截面**：宽 `9` 格（中心偏移 `-4..+4`）× 高 `11` 格（局部 `Y = 0..10`）
- **净空门洞**：宽 `7` 格 × 高 `7` 格哥特尖拱（`Y = 2..8`）
- **地面标高**：地基 `Y = 0`，可行走地板面 `Y = 1`，玩家脚底 `Y = 2`
- **拼图方块坐标**：位于结构**最外侧边界面**的水平正中、`Y = 2`（即脚底高度），朝向指向结构外侧（`north_up` / `east_up` / `south_up` / `west_up`）
- **拼图字段**：
  - `name` / `target`: `wanderers_library:hall_arch_large`
  - `pool`: `wanderers_library:connections/ground_arch`（兜底池：`wanderers_library:caps/ground_arch`）
  - `final_state`: `minecraft:air`
  - `joint`: `aligned`

### 接口 B：二层环形回廊拱门 (`wanderers_library:gallery_arch_medium`)
- **外框截面**：宽 `7` 格（中心偏移 `-3..+3`）× 高 `11` 格（局部 `Y = 0..10`，在大厅世界坐标中对应 `Y = 11..21`，与底层 `[0, 10]` 严丝合缝零重叠）
- **净空门洞**：宽 `5` 格 × 高 `6` 格哥特尖拱（局部 `Y = 2..7`）
- **拼图方块坐标**：位于结构**最外侧边界面**水平正中、局部 `Y = 2`（大厅内为 `Y = 13`）
- **拼图字段**：
  - `name` / `target`: `wanderers_library:gallery_arch_medium`
  - `pool`: `wanderers_library:connections/gallery_arch`（兜底池：`wanderers_library:caps/gallery_arch`）
  - `final_state`: `minecraft:air`
  - `joint`: `aligned`

---

## 4. 如何重新构建与扩展模块

修改 `generator/modules/` 下的代码或新增模块后，在项目根目录运行：

```powershell
python build.py
```

脚本会自动重新导出 `.nbt`、打包 `.zip`、刷新 `preview/index.html`，并自动校验 1.20.1 方块合法性、NBT 格式、8 接口同步拼装零碰撞、楼梯净空与零悬空装饰。
