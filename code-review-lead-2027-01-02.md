# Wanderers' Library 1.20.1 数据包生成器代码审查报告

| 项目 | 内容 |
| --- | --- |
| 审查人 | lead（DeepSeek Harness） |
| 审查日期 | 2027-01-02 |
| 审查基线 | `main` · `f14e1ff` |
| 目标环境 | Minecraft Java 版 1.20.1，纯原版数据包与配套资源包 |
| 审查范围 | `build.py`、`generator/` 全部模块、`books/extract_wanderers.py`、`overrides/`、生成产物 `datapack/wanderers_library_1_20_1/`（485 个文件）与 `resourcepack/wanderers_library_1_20_1/`（9 个文件） |
| 审查方式 | 只读审查。本次唯一写入工作区的文件是本报告；未运行 `git`，未启动 Minecraft |

## 0. 结论

构建可复现，产物与源码一致，1.20.1 语法与引用闭环全部合规。运行时逻辑有 5 个高优先级缺陷，其中 3 个会让玩家窒息、灼伤或永久卡死。

历史评审（`code-review-claude-sonnet-5.5.md`、`code-review-gpt-6.3-astra.md`）指出的 6 个问题中，5 个仍然存在，1 个部分修复。本报告为每个问题给出当前行号与复现证据，并补充 20 余个新问题。

## 1. 验证基线

| 验证项 | 方法 | 结果 |
| --- | --- | --- |
| 构建可复现 | 在 `%TEMP%` 副本执行 `python -B build.py --version 0.5.1` | 退出码 0，53.9 秒 |
| 产物新鲜度 | 重建产物与工作区 `datapack/wanderers_library_1_20_1` 逐文件 SHA-256 比对 | 485 个文件，0 差异 |
| 备份一致性 | `datapack/wanderers_library_1_20_1_0.5.1` 与最新版比对 | 485 个文件，0 差异 |
| 书库未被改写 | 构建前后 `overrides/books.json` 哈希比对 | 一致（本次构建未触发写盘） |
| 预览一致性 | 重建 `preview/index.html` 与工作区比对 | 一致 |
| zip 可复现性 | 重建 zip 与 `dist/wanderers_library_1.20.1_datapack.zip` 哈希比对 | 不同（zip 条目沿用源文件 mtime） |
| 自带校验 | 只读执行 `verify_datapack` | 372 行 `[OK]`，17.1 秒 |
| 落点方块 | 解析 7 个可定位房间核心的 `.nbt` | 见 H1 |
| override 影响 | 用源码重新生成 360 个结构，与产物逐方块比对 | 23 个不一致，见 H5 |
| 1.20.2+ 语法 | 正则扫描 72 个 `.mcfunction` | 0 命中 |
| 引用闭环 | 模板池、jigsaw `pool`、函数调用、函数标签、方块标签、战利品表、容器 `LootTable`、`place template` 目标、模型与字体链条 | 15 类全部闭合，0 缺失 |
| 校验假阴性 | 复制产物到 `%TEMP%`，逐个注入 11 类缺陷后重跑 verify | 11 类全部 PASSED |

## 2. 高优先级问题

### H1 定位传送把玩家送进实心方块或营火

**状态**：方块证据已复现；窒息与灼伤的具体表现需实机确认。

**位置**

- 落点计算：`generator/dimension_pack.py:2078-2092`（`locate/_probe_supercell`）
- 传送：`generator/dimension_pack.py:2186-2206`（`locate/tp_last`）
- 聊天文本写死高度 66：`generator/dimension_pack.py:2136`、`:2156`、`:2176`
- 房间源码：`generator/modules/restricted_archives.py:210`、`:248`、`:252`、`:305-318`；`generator/modules/undercroft.py:677-689`

**触发条件**：玩家执行 `/function wanderers_library:locate/undercroft` 或 `locate/restricted`，然后点击聊天里的“点击直接传送”。

**机理**

`tp_last` 把玩家传送到 `(loc_x+0.5, 66.0, loc_z+0.5)`，只给缓降，不检查脚下支撑、身体两格净空和伤害方块。`loc_x = (sx*5+2)*47+23`，即 47×47 网格中心；Y=66 是 `TILE_BASE_Y(64)+2`。房间核心的放置偏移决定落点落在核心的局部坐标：

| 核心尺寸 | 放置偏移 | 落点局部坐标 |
| --- | --- | --- |
| 21×21 | `~13 ~0 ~13` | (10, 2, 10) |
| 35×35 | `~6 ~0 ~6` | (17, 2, 17) |
| 9×9 | `~19 ~0 ~19` | (4, 2, 4) |

**证据**（从已发布 `.nbt` 读出）

| 定位命令 | 目标房间 | 脚部 Y=66 | 头部 Y=67 | 命中概率 |
| --- | --- | --- | --- | --- |
| `locate/undercroft` | `rooms/uc_grand_hall_core` | `mangrove_planks`（实心） | 空气 | 100% |
| `locate/restricted` | `rooms/rest_mech_core` | `waxed_copper_block` | `redstone_block` | 1/6 |
| `locate/restricted` | `rooms/rest_guard_core` | `crimson_planks`（实心） | `red_candle`（3 支，点燃） | 1/6 |
| `locate/restricted` | `rooms/rest_prison_core` | `soul_campfire`（点燃） | 空气 | 1/6 |
| `locate/restricted` | `rooms/rest_chains_core` | 空气 | 空气 | 安全 |
| `locate/restricted` | `rooms/restricted_vault_core` | `red_carpet` | 空气 | 安全 |
| `locate/modern` | `rooms/mod_grand_hall_core` | `white_carpet` | 空气 | 安全 |

`locate/undercroft` 的目标恒为网格中心（`#uslot` 固定为 8，见 `dimension_pack.py:1222-1233`），所以 100% 落进实心方块。`locate/restricted` 的目标槽位是 `(1+rrot) mod 6`（`dimension_pack.py:1089-1095`），`rrot` 由世界种子决定，3/6 概率不安全。`locate/modern` 的目标恒为 `#mslot=8`（`dimension_pack.py:1397`），落点安全。

机关室中心柱在 y=2..22 整列实心，四邻是漏斗与红石灯，玩家被埋进红石机械柱。

**影响**：生存模式玩家窒息、灼伤或卡死，只能靠挖方块脱身。

**修复建议**

1. 为每种可定位建筑单独定义安全落点。
2. 传送前检查脚下支撑、身体两格净空和伤害方块。
3. 落点不安全时改用附近的安全位置；没有安全位置就取消传送并提示玩家。
4. `generator/verify.py` 增加落点断言，防止回归。

### H2 `wl_arriving` 标签没有清理路径，玩家可能永久失去传送门和虚空救援

**状态**：静态推断；触发路径需实机确认。

**位置**

- 加标签：`generator/dimension_pack.py:714`
- 跨维度传送：`generator/dimension_pack.py:717`
- 唯一一次清除：`generator/dimension_pack.py:745`
- 调用条件要求玩家在图书馆维度：`generator/dimension_pack.py:388`
- 传送门状态机排除该标签：`generator/dimension_pack.py:402`
- 虚空安全网排除该标签：`generator/dimension_pack.py:416`

**触发条件**：`enter_library` 先加标签再传送。玩家带着标签离开图书馆维度时标签不会被清除，路径有三条：

1. 等待期间死亡，在主世界重生（标签跨死亡保留）。
2. 被插件或命令移出图书馆维度。
3. 跨维度传送失败。

**影响**：该玩家永久不再执行 `portal/tick_player_portal`，所有传送门失效；永久不被虚空安全网接管，掉进虚空不会被救回。没有管理员介入无法恢复。

**证据**：全仓搜索 `wl_arriving` 只有 6 处（1 处 add、1 处 remove、4 处读取），没有“不在图书馆维度就清标签”的分支。

**修复建议**：在 `tick.mcfunction` 增加一条清理命令，或把加标签移到传送之后。

```mcfunction
execute as @a[tag=wl_arriving,nbt={Dimension:!"wanderers_library:library"}] run tag @s remove wl_arriving
```

### H3 返程门 8 个候选位耗尽后到达流程死循环，且图书馆内无法重新点燃

**状态**：静态推断；需要连续激活并破坏 8 次才能实机复现。

**位置**

- 门位消耗：`generator/dimension_pack.py:755`（删标签）、`:772`（`kill @s`）
- 门位销毁不恢复：`generator/dimension_pack.py:589-599`（`portal/destroy_portal`）
- 到达守卫：`generator/dimension_pack.py:732`（选门位）、`:735-736`（找不到活动门就钉住玩家并 `return 0`）
- 激活只在主世界：`generator/dimension_pack.py:372`

**机理**

原点门厅只有 8 个 `wl_way_slot` 候选位（`arms/g19_portal_n` 4 个 + `arms/g19_portal_s` 4 个）。激活时删除候选位并生成返程门；门框被破坏时 `destroy_portal` 清理光源、特效和锚点，但不恢复候选位。8 个门位全部消耗后，`finish_arrival` 找不到活动门，把玩家钉在 (23.5, 66, 10.5) 并提前返回，`wl_arriving` 标签清不掉，下一游戏刻重复同一流程。

**影响**：玩家永久卡在图书馆里，无法移动、无法离开。海洋之心激活只在主世界运行，图书馆内没有任何恢复手段，只能由管理员手动 `summon` 门位标记。

**修复建议**

1. `destroy_portal` 结束时在原位重新生成门位标记。
2. 给图书馆维度增加激活入口，让玩家可以用海洋之心重新点燃休眠门框。
3. 到达流程增加等待上限，超时后提示玩家并允许其自行离开。

### H4 `--rebuild-books` 在语料缺失或为空时清空 `overrides/books.json`

**状态**：已复现（临时副本）。

**位置**

- `generator/books.py:666-676`（目录缺失时打印 WARN 并把 `corpus` 设为空）
- `generator/books.py:686-687`（写盘）
- `.gitignore:9-10`（忽略 `books/wanderers_txt/` 与 `books/wanderers_extract_report.*`）
- `generator/verify.py:1125-1126`（`len(corpus) >= expected_source_count` 在 0>=0 时通过）

**触发条件**：`python build.py --rebuild-books`，而 `books/wanderers_txt/` 不存在或没有 `.txt` 文件。新克隆的仓库必然命中，因为 `.gitignore` 忽略该目录。

**影响**：2,301 卷书籍被空列表覆盖且没有备份，只能靠 git 恢复。verify 允许空语料回退到内置短篇，无法区分“首次构建”和“误清空”，构建照样通过并发布一个 75% 宝箱书都是短篇的包。

**修复建议**

1. 显式重建时，来源目录不存在或没有可导入的文本，立即终止构建并保留旧配置。
2. 新书库先写入临时文件，校验通过后再替换原配置。
3. 首次初始化需要使用短篇时，单独处理该场景。

### H5 11 个 override 文件静默覆盖源码，23 个已发布结构与源码不一致

**状态**：已复现（用源码重新生成并逐方块比对）。

**位置**：`generator/datapack.py:98-119`（`_apply_structure_overrides` 与 `_DERIVED_ROOM_CORES`）

**证据**

`overrides/structures/` 下有 12 个 `.nbt`，其中 11 个产生实际差异。用源码重新生成 360 个结构并与产物逐方块比对，23 个不一致：

| 类别 | 数量 | 清单 |
| --- | --- | --- |
| override 文件本身 | 11 | `hall/modern_grand_hall`、`hubs/{bookshop_salon, escher_inverted_vault, scriptorium_bindery}`、`modern/{catalog_terminal_hall, dishu_iconography_gallery, silent_study_pods, stepped_lecture_hall}`、`restricted/{chains_iron_storage, guard_quarters, prison_containment}` |
| 派生的 `rooms/*_core` | 11 | 上述 11 个键对应的核心 |
| 派生瓦片 | 1 | `tiles/escher_hub_tile` |

差异规模举例：`hall/modern_grand_hall` 源码 37,975 方块，产物 47,775 方块，996 处方块不同。

**被掩盖的源码缺陷**

1. `generator/modules/modern_wing.py:414-429` 与 `:851-876` 的 60 处椅子朝向写反。楼梯的 `facing` 是整块一侧（靠背）的方向，源码给桌子北侧的椅子 `facing="south"`（靠背朝桌子），报告厅座位全部 `facing="north"`（靠背朝屏幕）。override 文件已改成正确值。
2. `generator/modules/modern_wing.py:111-112` 给 `minecraft:heavy_weighted_pressure_plate` 写了 1.20.1 不存在的属性 `powered`（应为 `power`）。override 文件里是 `power=0`。verify 只校验方块 ID 白名单，不校验属性名，因此漏检。

**影响**

1. 针对这些模块的源码修复不会进入发布包。
2. override 是二进制文件，代码审查和 `verify.py` 都看不到差异。
3. 一旦删除 override 或重新生成这些结构，椅子朝向和非法属性会立刻出现。

**修复建议**

1. 把 override 内容回写源码，删除 override 文件。
2. 在过渡期，让构建输出“override 与源码生成结果的差异报告”，并让 verify 断言差异清单。

## 3. 中优先级问题

### M1 多人定位结果互相覆盖

**状态**：静态推断。

**位置**：`generator/dimension_pack.py:2100-2124`（搜索）、`:2186-2206`（传送）

搜索与传送共用 `wl_tmp` 上的全局假玩家 `#loc_x`、`#loc_z`、`#loc_found`、`#loc_target`。聊天按钮只调用 `locate/tp_last`，不关联发出消息时的目标。玩家甲先定位旧馆、玩家乙随后定位现代馆，甲点击自己的旧消息会被送到乙的坐标；乙搜索失败还会把 `#loc_found` 置 0，使甲的有效结果失效。

**修复建议**：查询结束后把目标坐标和成功标记保存到发起查询的玩家名下，传送函数只读取该玩家的结果。

### M2 水平传送范围不足且超出无提示

**状态**：静态推断（步长和已复算）。

**位置**：`generator/dimension_pack.py:793-802`（返程）、`:2195-2204`（定位）

两套函数都用二进制步长累加位移，最大步长 524,288，单轴最大整数位移 1,048,575 格。原版世界边界是 ±29,999,984，超出后剩余偏差被静默丢弃，函数照样打印成功消息。

**修复建议**：共用一套水平传送生成器，步长扩展到 25 位；传送后核对剩余偏差，目标不可达时不显示成功消息。

### M3 完成标记早于 `place template`，失败后永久空洞

**状态**：已复现（注入实验）。

**位置**：`generator/dimension_pack.py:1751`（`stamp_tile` 第一条命令）、`:1904`（`stamp_courtyard` 第一条命令）

`wl_tile_done` 与 `wl_court_done` 在任何 `place template` 之前创建。扫描函数看到标记就跳过生成。关键模板放置失败时，标记已经存在，缺失的建筑长期无法补全。

**修复建议**：区分“生成中”和“已完成”；记录关键模板的放置结果，全部成功后再创建完成标记。

### M4 `wl_has_ret=0` 时返程把玩家丢到主世界 (0.5, 120, 0.5)

**状态**：静态推断。

**位置**：`generator/dimension_pack.py:784-786`

`wl_has_ret` 只在 `enter_library`（`:711`）里设置，用 `locate/tp_last` 进入图书馆的玩家该值为 0。这些玩家走进图书馆返程门时会被送到主世界 (0.5, 120, 0.5)，没有缓降，没有支撑与净空检查。该点可能在空中（坠落伤害）或在山体里（窒息）。

**修复建议**：复用与定位相同的安全落点逻辑，或至少给缓降并把落点改到世界出生点上方。

### M5 远处门厅的 8 个门框永远无法点燃

**状态**：静态推断。

**位置**：`generator/dimension_pack.py:1841-1842`（1/16 网格生成门厅）、`:732`（到达流程只处理原点）、`:372`（激活只在主世界）

`#h matches 4` 的网格会生成完整的门厅，包括 8 个休眠门框和 `wl_way_slot` 标记。到达流程的选择器带 `x=23,y=66,z=23,distance=..30`，只覆盖原点门厅；激活逻辑写死在主世界。玩家走到远处门厅会看到 8 个“看起来可激活”的门框，实际一个都点不着。

**修复建议**：给图书馆维度增加激活入口，或把远处门厅换成不含门框的普通阅览厅。

### M6 每刻对所有维度的所有玩家执行视线递归

**状态**：静态推断（命令数已复算）。

**位置**：`generator/dimension_pack.py:413`（调用）、`:438-453`（`gaze_start` 与 `gaze_step`）

`execute as @a at @s anchored eyes positioned ^ ^ ^0.5 anchored feet run function books/gaze_start` 不限维度，每刻执行。`gaze_start` 2 条命令加 `gaze_step` 5 条命令 × 14 层，约 72 条命令/玩家/刻；命中书架时再加 `_fill_shelf_aligned` 的 29 条。20 名玩家约 1,440 条命令/刻（20 TPS 下每秒 28,800 条），主世界玩家也在跑。

**修复建议**：只对图书馆维度的玩家执行，或降到每 2–4 刻一次。

### M7 每刻扫描主世界所有海洋之心掉落物

**状态**：静态推断（命令数已复算）。

**位置**：`generator/dimension_pack.py:372`、`:512-534`

每个掉落的海洋之心每刻执行 `try_activate_item`（41 条命令，其中 12 次调用 `check_frame_x/z`，每次 32 条），约 425 条命令/物品/刻。门框不完整时物品不被消耗，会持续到物品自然消失（5 分钟）。

**修复建议**：先用一次粗筛（检查附近是否存在雕纹书架）再进入完整检测，或给物品加冷却标记。

### M8 生成扫描无条件创建并销毁游标实体

**状态**：静态推断（调用次数已复算）。

**位置**：`generator/dimension_pack.py:1699-1725`（25 网格 + 16 中庭）、`:1732` 与 `:1743`（`check_and_place_tile` 无条件 summon/kill）

每 5 个游戏刻为每名馆内玩家创建并销毁 41 个游标实体，即使区域已经生成。20 名玩家每秒 3,280 次 summon 加 3,280 次 kill。

**修复建议**：把 `unless entity @e[tag=wl_tile_done]` 的判定提前到 summon 之前。

### M9 迷宫瓦片 L/T 路口拱门被削窄 1–2 格

**状态**：已复现（从 `.nbt` 读出空气格范围）。

**位置**：`generator/modules/maze_tiles.py:87-98`（F1）、`:341-352`（F2）

`_carve_open` 用 9×11×2 的切片粘贴拱门，切片自带门柱。四个方向依次粘贴，后粘贴的切片在转角处把垂直方向已经切好的拱门洞覆盖成门柱。

**证据**（y=3 层空气格范围）

| 模板 | 走廊臂端 | 亭子端 | 被削格 |
| --- | --- | --- | --- |
| `maze/f1_m03` | z=18，x=20..26（7 格） | z=19，x=20..25（6 格） | x=26 |
| `maze/f1_m11` | z=18，x=20..26（7 格） | z=19，x=21..25（5 格） | x=20、x=26 |
| `maze/f1_m09` | z=18，x=20..26（7 格） | z=19，x=21..26（6 格） | x=20 |
| `maze/f1_m15` | z=18，x=20..26（7 格） | z=19，x=20..26（7 格） | 无 |

**影响**：不堵死通行，不产生虚空空洞，但违反 `generator/modules/arch_caps.py:6-7` 声明的 7 格净宽契约，走廊口多出一根 1 格宽的门柱。无限维度里每个 L/T 路口都会出现。

**修复建议**：在 `_carve_open` 里，切片建好后清掉内层的两根门柱。

### M10 容器 NBT 整体替换，丢弃 `CustomName` 与 `Lock`

**状态**：已复现。

**位置**：`generator/datapack.py:141-152`

`_apply_container_loot_tables` 用新建的 `{id, LootTable}` 整体替换方块 NBT。docstring 声称只处理“without fixed Items or LootTableSeed”，但代码没有任何条件判断。产物 180 个容器全部只剩 `{id, LootTable}`，手工编辑的 `CustomName` 与 `Lock` 会丢失。

**修复建议**：只合并 `LootTable` 键；或在 verify 里对 `CustomName`/`Lock` 丢失报错。

### M11 构建发布非原子，版本号不进产物

**状态**：静态推断。

**位置**：`generator/build.py:33`、`:52`、`:99-118`

1. 先 `rmtree(latest_dir)` 再 `os.replace`。Windows 上目录被占用时 `rmtree` 可能中途失败，留下半删的目录。
2. `generate_preview_html` 位于发布之后。预览失败时 `dist` 已更新且不回滚。`generator/preview.py:663-827` 用直接下标取标签，新增未枚举的 tier 或方向会抛 `KeyError`。
3. 同版本备份会被 `rmtree` + `copytree` 覆盖，docstring 里的“Immutable versioned backup”不成立。
4. `--version` 只用于命名备份目录和 zip，`pack.mcmeta` 的 description 不含版本。
5. 帮助文字写“default bumps patch digit only”，实际只是固定常量 `0.5.1`。

**修复建议**：旧目录先改名为 `.old`，新目录就位后再删除；预览生成移到发布之前；同版本备份已存在时拒绝覆盖；版本号写进 `pack.mcmeta`。

### M12 `verify.py` 有 11 类假阴性

**状态**：已复现（注入缺陷后 verify 仍然 PASSED）。

| 注入缺陷 | verify 结果 |
| --- | --- |
| `place template` 改成 `180 none` | PASSED |
| 删除 `structures/rooms/spiral_hub_core.nbt` | PASSED |
| 删除 `portal/overlay_s2.mcfunction` | PASSED |
| 删除 `scoreboard objectives add wl_ret_z` | PASSED |
| 注入 1.20.3+ 的 `return fail` | PASSED |
| 把 `wl_tile_done` 移到所有 `place template` 之后 | PASSED |
| 删除 `data/minecraft/tags/functions/tick.json` | PASSED |
| 删除群系标签 `has_structure/grand_reading_room.json` | PASSED |
| `start_height` 换成非法值 | PASSED |
| `biomes` 换成不存在的群系 | PASSED |
| `dimension_type` 的 `min_y` 换成字符串 | PASSED |

**缺口位置**

- 不校验 `place template` 目标：全文没有解析 `place template <id>`。
- 旋转黑名单用错记号：`generator/verify.py:796` 检查 `clockwise_180`，1.20.1 的记号是 `180`。
- 不校验函数调用链：`generator/verify.py:1054-1059` 只查两个子串。
- 不校验计分板对象是否在 `load.mcfunction` 里创建。
- 不校验 `load`/`tick` 标签与群系标签：`generator/verify.py:1061-1080` 只查方块标签。
- worldgen 与 dimension JSON 只查 4 个字段：`generator/verify.py:240-252`。
- 宏瓦片“100% flush matching”只数数量：`generator/verify.py:764-767`。
- 落点安全只查字符串：`generator/verify.py:807-809`。
- canSurvive 分支缺 `chain`、`end_rod`、门、花盆、立式告示牌与旗帜、其余蜡烛与压力板：`generator/verify.py:441-667`。

**修复建议**：按上表逐项补断言。

### M13 8 处悬空链条（canSurvive 违规）

**状态**：已复现。

**位置**：`generator/modules/restricted_archives.py:203`

`sb.set_block(cx, 5, cz + sz, "minecraft:chain", {"axis": "y", ...})` 在 y=5 放单节链条，上下都是空气。已发布结构里共 8 处：

| 结构 | 坐标 |
| --- | --- |
| `restricted/prison_containment` | (3,5,4)、(17,5,4)、(3,5,16)、(17,5,16) |
| `rooms/rest_prison_core` | (3,5,4)、(17,5,4)、(3,5,16)、(17,5,16) |

`rooms/rest_prison_core` 在运行时被 `place template` 放置，所以 4 节链条在下次邻块更新时会掉落成物品。verify 的 canSurvive 分支缺 `chain`，仍输出 `[OK]`。

**修复建议**：把链条接到天花板，或删除；verify 增加 `chain` 分支（两端至少一端是链条或稳固面）。

## 4. 低优先级问题

| 编号 | 问题 | 位置 | 状态 |
| --- | --- | --- | --- |
| L1 | 三元条件恒为假：`abs(oz0 - sign*2 - oz0)` 恒等于 2，白羊毛床位永远落在 `oz0 + sign` | `generator/modules/librarians_outpost.py:172` | 已复现 |
| L2 | 分页器把 `"` 估 4 px（实际 6）、`<`/`>` 估 5 px（实际 6）。110 px 上限留 4 px 余量，同一行出现 3 个以上双引号才会溢出 | `generator/books.py:103-118` | 静态推断 |
| L3 | 27 张书籍战利品表缺根 `type`（1.20.1 可选，默认 `generic`） | `loot_tables/books/*.json` | 需实机确认 |
| L4 | zip 不可字节复现（条目沿用源文件 mtime，Windows 写 CRLF） | `generator/build.py:37-44` | 已复现 |
| L5 | zip 打包逻辑三处重复 | `generator/build.py:37-44`、`generator/datapack.py:430-435`、`generator/resourcepack.py:722-727` | 静态 |
| L6 | 26 个结构无人引用（1.07 MB 死重）：`structures/tiles/*`（8）、`hall/*`（3）、`modern/*`（4）、`restricted/*`（4）、`undercroft/*`（5）、`caps_baked/{g_book_n, g_win_e}` | 生成器导出清单 | 已复现 |
| L7 | `caps_baked/g_book_n` 与 `g_win_e` 从不使用，导致北侧封口永远是窗、东侧永远是书架 | `generator/dimension_pack.py:961-1044` | 已复现 |
| L8 | `decode_mutf8` 无边界检查（抛裸 `IndexError`），代理对分支不校验续字节 | `generator/nbt.py:117-146` | 已复现 |
| L9 | `generator/nbt.py:180` 死代码：`elem_type if elem_type != TAG_END else TAG_END` 两分支同值 | `generator/nbt.py:180` | 已复现 |
| L10 | `from_nbt` 不支持 `palettes`（抛 `KeyError`）；强制项目白名单，报错文案说“不是 1.20.1 方块”，与事实相反 | `generator/structure.py:1049-1074` | 已复现 |
| L11 | `_rotate_entity_nbt_cw` 不旋转 `wl_side_west/east`。当前所有门厅粘贴都是 `rot_cw=0`，属潜伏问题 | `generator/structure.py:628-657` | 已复现 |
| L12 | 注释写“2,102 本书”，实际 2,301 卷 | `functions/tick.mcfunction:48`、`functions/books/fill_lectern.mcfunction:1` | 已复现 |
| L13 | `debug/give_portal_kit` 随包发布，玩家可用它直接拿到 14 个雕纹书架、16 本书和 1 颗海洋之心 | `generator/dimension_pack.py:2211-2219` | 静态 |
| L14 | `spawn_painting` 无论画作是否生成成功都 `kill @s`，玩家改造墙面后画位永久空着 | `generator/dimension_pack.py:1443` | 静态 |
| L15 | README 示例版本号过期（0.3.2，实际默认 0.5.1）；未记录 `books/extract_wanderers.py` 需要 `zstandard` 与 `beautifulsoup4` | `README.md:34-42` | 已复现 |
| L16 | 仓库以 MIT 发布，但 `overrides/books.json` 内含 2,102 篇 SCP 中文分部文章全文（CC BY-SA 3.0），数据包内没有署名文件 | `LICENSE`、`README.md:53` | 需人工确认 |
| L17 | 资源包“全屏覆盖”按字体参数推算为 720×360 px，GUI 缩放 1 时只覆盖约 37%×33% | `generator/resourcepack.py:623-641` | 需实机确认 |
| L18 | `dimension_type` 用 `effects: "minecraft:the_end"`，与“暮色虚空天空”设计可能不符 | `generator/dimension_pack.py:213` | 需实机确认 |

## 5. 已核实不是问题

| 疑似问题 | 核实结果 |
| --- | --- |
| 37 处 `run return 0/1` 是 1.20.2+ 语法 | `/return` 于 1.20（23w16a）加入，只有 `return run` 是 1.20.2+；产物未使用 `return run` |
| `execute if loaded` 不存在于 1.20.1 | 1.19.4（23w03a）加入 |
| 中文按 9 px 计宽导致约 290 万字符被截断 | unifont 步进是 `width/2+1`，16 px 字形上限正好 9 px；9 px 是保守估计，页面只会欠填不会溢出 |
| 视线射线被 `anchored feet` 拉回脚底，填错方块 | `anchored` 只改局部坐标原点，不移动位置；射线从眼睛出发，行为正确 |
| 原点门厅等待点 (23.5, 66, 10.5) 可能在虚空 | `eval_edge_h`/`eval_edge_v` 对原点四边强制开放，北臂必定生成；该点脚下是绿陶瓦 |
| 门框保护漏掉南侧门柱 | 保护体覆盖全部 14 格，但南侧余量只有 0.1 格，改坐标容易静默失效 |
| 计分板负坐标取整错误 | 1.13.1 起 `/=` 是 floorDiv、`%=` 是 floorMod；生成端与定位端一致 |
| 结构 `pos` 应为 IntArray | 1.20.1 用 List of Int，当前写法正确 |
| 模板池缺 `name` 字段 | `name` 于 1.19.3（22w44a）移除，1.20.1 不需要 |
| 产物是旧构建 | 产物 mtime 晚于全部生成器源码，且与全新构建逐文件一致 |
| `books/extract_wanderers.py` 的 `find_prefix` 二分查找遇到空 URL 的特殊条目 | 特殊条目（0xFFFE/0xFFFD）极少见，当前语料未触发 |

## 6. 建议修复顺序

1. **先修 H5**：把 override 内容回写源码并删除 override 文件。否则后续所有针对源码的修复都不会进入发布包。
2. **再修 H1、H2、H3**：定义安全落点并加传送前检查；清除游离的 `wl_arriving`；销毁返程门时恢复门位。三项都直接影响玩家安全与可用性。
3. **修 H4**：重建书库时来源缺失立即失败并保留旧配置。
4. **补 verify**：断言 `place template` 目标存在、函数调用链闭环、计分板对象已创建、`load`/`tick` 标签存在、落点方块安全、方块属性名合法、canSurvive 覆盖 `chain`。
5. **处理 M1–M13**：定位按玩家存储、传送范围提示、完成标记后置、迷宫拱门净宽、发布原子性、悬空链条。

## 7. 覆盖范围与未验证项

**已读全文**：`build.py`、`generator/nbt.py`、`generator/structure.py`、`generator/datapack.py`、`generator/books.py`、`generator/dimension_pack.py`、`generator/modules/maze_tiles.py`、`generator/modules/macro_tiles.py`、`generator/modules/corridors.py`、`generator/modules/arch_caps.py`、`books/extract_wanderers.py`、`.gitignore`、`README.md`、`.agents/rules/wanderers-library.md`。

**已读关键段**：`generator/verify.py`（校验项与产物检查部分）、`generator/resourcepack.py`（导出与字体部分）、`generator/preview.py`（标签解析部分）、`generator/modules/` 下 6 个大型建筑模块的落点与方块写入部分。

**机器全量审计**：360 个 `.nbt`（尺寸、调色板、方块坐标、方块状态、实体 NBT、jigsaw、落点方块、悬空链条）、72 个 `.mcfunction`（命令清单、调用图、版本敏感语法、`place template` 目标、计分板读写交叉引用）、52 个 JSON（解析、重复键、键集合、引用闭环）、9 个资源包文件（PNG 尺寸与 CRC、字体码位、模型链条）。

**未读**：`generator/modules/courtyards.py` 全文、`generator/modules/grand_reading_room.py` 后 700 行、`generator/preview.py` 其余部分、`generator/resourcepack.py` 其余部分、`books/wanderers_txt/` 正文（只做导入等价性比对）。

**未验证（需实机）**：

1. 窒息、灼伤与卡死的具体表现。
2. 8 次门位耗尽后的卡死。
3. 书页实际渲染宽度与分页效果。
4. 资源包全屏覆盖的实际尺寸与观感。
5. `effects: "minecraft:the_end"` 的天空观感。
6. 27 张书籍战利品表缺 `type` 的加载行为。
7. 计分板 `/=` 对负数取整方向（1 秒可测：`scoreboard players set #t wl_tmp -1` 后 `/= 47`）。
8. 多人与掉落物场景下的服务器 MSPT。

## 附录 A：复现命令

以下命令都是只读的，在工作区根目录执行。脚本写到 `%TEMP%` 后再运行，避免向工作区写入文件。

```powershell
# 1. 只读校验当前产物
python -B -c "from pathlib import Path; from generator.verify import verify_datapack; print(chr(10).join(verify_datapack(Path('datapack/wanderers_library_1_20_1'), resourcepack_dir=Path('resourcepack/wanderers_library_1_20_1'))))"

# 2. 在临时副本里重建（不改动工作区），随后手工比对哈希
$tmp = Join-Path $env:TEMP 'wl_build_check'
New-Item -ItemType Directory -Path $tmp | Out-Null
Copy-Item 'build.py' $tmp
Copy-Item 'generator' $tmp -Recurse
Copy-Item 'overrides' $tmp -Recurse
python -B (Join-Path $tmp 'build.py') --version 0.5.1
```

脚本 3、4、5 都需要从工作区根目录执行。每个脚本开头都要把当前目录加入模块搜索路径，否则 `import generator` 会失败。

```powershell
# 3. 读出可定位房间的落点方块
$py = @'
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from generator.nbt import read_nbt, unwrap

ROOT = Path("datapack/wanderers_library_1_20_1/data/wanderers_library/structures")
TARGETS = {
    "rooms/uc_grand_hall_core": (17, 2, 17),
    "rooms/rest_prison_core": (10, 2, 10),
    "rooms/rest_guard_core": (10, 2, 10),
    "rooms/rest_mech_core": (10, 2, 10),
    "rooms/rest_chains_core": (10, 2, 10),
    "rooms/restricted_vault_core": (4, 2, 4),
    "rooms/mod_grand_hall_core": (17, 2, 17),
}
for rel, (x, y, z) in TARGETS.items():
    _, root = read_nbt(ROOT / (rel + ".nbt"))
    data = unwrap(root)
    palette = data["palette"]
    blocks = {(b["pos"][0], b["pos"][1], b["pos"][2]): palette[b["state"]]["Name"] for b in data["blocks"]}
    feet = blocks.get((x, y, z), "VOID")
    head = blocks.get((x, y + 1, z), "VOID")
    print(f"{rel:32s} feet={feet:28s} head={head}")
'@
$py | Out-File -Encoding utf8 (Join-Path $env:TEMP 'check_landing.py')
python -B (Join-Path $env:TEMP 'check_landing.py')

# 4. 找出两端都没有支撑的链条
$py = @'
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from generator.nbt import read_nbt, unwrap

ROOT = Path("datapack/wanderers_library_1_20_1/data/wanderers_library/structures")
AXIS = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}
AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:structure_void"}

def solid(blocks, pos):
    state = blocks.get(pos)
    if state is None:
        return False
    name = state["Name"]
    return name not in AIR and not name.endswith("_carpet")

for path in sorted(ROOT.rglob("*.nbt")):
    _, root = read_nbt(path)
    data = unwrap(root)
    palette = data["palette"]
    blocks = {(b["pos"][0], b["pos"][1], b["pos"][2]): palette[b["state"]] for b in data["blocks"]}
    for pos, state in blocks.items():
        if state["Name"] != "minecraft:chain":
            continue
        axis = state.get("Properties", {}).get("axis", "y")
        dx, dy, dz = AXIS[axis]
        up = (pos[0] + dx, pos[1] + dy, pos[2] + dz)
        down = (pos[0] - dx, pos[1] - dy, pos[2] - dz)
        if not solid(blocks, up) and not solid(blocks, down):
            print(path.relative_to(ROOT).as_posix(), pos, "axis=" + axis)
'@
$py | Out-File -Encoding utf8 (Join-Path $env:TEMP 'check_chains.py')
python -B (Join-Path $env:TEMP 'check_chains.py')

# 5. 比对源码生成结构与已发布结构（列出不一致的键）
$py = @'
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
import generator.datapack as dp
from generator.nbt import read_nbt, unwrap

dp._apply_structure_overrides = lambda out: None
src, _ = dp.build_all_structures(apply_book_config=False)
ROOT = Path("datapack/wanderers_library_1_20_1/data/wanderers_library/structures")

def published(rel):
    _, root = read_nbt(ROOT / (rel + ".nbt"))
    data = unwrap(root)
    palette = data["palette"]
    out = {}
    for b in data["blocks"]:
        st = palette[b["state"]]
        out[(b["pos"][0], b["pos"][1], b["pos"][2])] = (st["Name"], tuple(sorted(st.get("Properties", {}).items())))
    return out

for rel, sb in sorted(src.items()):
    built = {(x, y, z): (e.name, tuple(e.props)) for (x, y, z), e in sb.iter_blocks()}
    if built != published(rel):
        print(rel, "src=%d pub=%d" % (len(built), len(published(rel))))
'@
$py | Out-File -Encoding utf8 (Join-Path $env:TEMP 'check_overrides.py')
python -B (Join-Path $env:TEMP 'check_overrides.py')
```
