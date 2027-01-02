# 被放逐者之图书馆 v0.5.1 代码审查报告

**构建和项目自带校验通过，但仍有 3 个高优先级问题和 3 个中优先级问题。** 建议先保护书库，再修复传送落点和返程门耗尽问题。

| 项目 | 审查基线 |
| --- | --- |
| 审查日期 | 2027-01-02 |
| 分支与提交 | `main` · `2fd9b6c` |
| 目标环境 | Minecraft Java 版 1.20.1，纯原版数据包和配套资源包 |
| 构建环境 | Windows，Python 3.13.2，独立工作副本 |
| 审查范围 | 传送、定位、地图生成、书库导入、构建与校验 |

**验证边界：** 本次检查了源码、生成命令和结构文件，并用 Python 模拟部分逻辑。没有启动 Minecraft 客户端或服务器。下文标明了哪些结果已经复现，哪些风险仍需实机确认。建议的回归测试尚未执行。

## 1. 问题清单

| 编号 | 优先级 | 触发条件 | 主要影响 | 证据 |
| --- | --- | --- | --- | --- |
| 01 | 高 | 定位目标建筑的中心有障碍物 | 玩家可能窒息或受伤 | 坐标模拟、生成结构检查 |
| 02 | 高 | 缺少原始文本时显式重建书库 | 现有 2,301 卷书籍可能被空列表覆盖 | 内存复现，拦截写入 |
| 03 | 高 | 原点的 8 个返程门位先后激活并损坏 | 新进入的玩家可能一直停在等待点 | 门位和到达状态代码检查 |
| 04 | 中 | 两名玩家先后定位，再点击旧消息 | 后一次查询覆盖前一名玩家的目的地 | 计分板读写检查 |
| 05 | 中 | 水平单轴坐标绝对值超过 1,048,575 | 返程或定位传送偏离目标 | 生成命令步长计算 |
| 06 | 中 | 放置模板失败或生成流程中断 | 后续扫描跳过未完成的建筑 | 完成标记写入顺序检查 |

## 2. 高优先级问题

### 01｜定位传送可能把玩家送入实心方块

**位置：** [dimension_pack.py:2078–2092](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/dimension_pack.py#L2078-L2092>)、[dimension_pack.py:2186–2206](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/dimension_pack.py#L2186-L2206>)、[restricted_archives.py:304–318](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/modules/restricted_archives.py#L304-L318>)。

定位函数把建筑水平中心和固定高度 `Y=66` 当作落点。传送函数给予缓降效果，但没有检查脚下是否有支撑，也没有检查玩家身体所在位置是否有障碍物。

本次构建生成的结构文件显示，同一落点规则在不同建筑中会得到不同结果：

| 建筑 | 脚部方块（Y=66） | 头部方块（Y=67） | 判断 |
| --- | --- | --- | --- |
| 现代馆大阅览厅 | 白色地毯 | 空气 | 未发现实心方块阻挡 |
| 旧馆中央大厅 | 红树木板 | 空气 | 脚部空间被占用 |
| 禁书区关押室 | 灵魂营火 | 空气 | 营火点燃时可能受伤 |
| 禁书区守卫休息室 | 绯红木板 | 红色蜡烛 | 脚部空间被占用 |
| 禁书区机关室 | 涂蜡铜块 | 红石块 | 两格均为实心方块，有窒息风险 |

**复现线索：** 用世界种子 `5` 模拟原版有符号计分板运算。从原点查询 `/function wanderers_library:locate/restricted` 时，首个匹配区域为 `(-1, 0)`，房间编号为 `2`。传送落点 `(-117.5, 66, 70.5)` 位于机关室中央机械柱内。

**建议修复：** 每种建筑单独定义安全落点。等待目标区域生成完成后，检查支撑、两格净空和伤害方块。若落点不安全，改用附近的安全位置。若没有安全位置，取消传送并提示玩家。

**回归测试：** 在测试存档中检查上述种子和全部可定位建筑。分别测试目标区块已经加载、尚未加载和落点被玩家改造的情况。

### 02｜缺少原始文本时，重建书库会覆盖现有书籍

**位置：** [books.py:663–687](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/books.py#L663-L687>)、[books.py:465–496](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/books.py#L465-L496>)、[.gitignore:7–11](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/.gitignore#L7-L11>)、[verify.py:1109–1127](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/verify.py#L1109-L1127>)。

Git 不跟踪 `books/wanderers_txt/`。新克隆的仓库可能包含完整的 [books.json](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/overrides/books.json>)，但不包含原始文本。

若此时执行 `python build.py --rebuild-books`，程序会打印警告，把书库和计数清零，再写回配置。目录存在但没有 `.txt` 文件时，导入函数也会返回空列表。现有校验允许空书库回退到内置短篇，无法区分首次构建和误清空已有书库。

**内存复现结果：** 将导入来源指向不存在的目录，并拦截配置写入函数。原书库有 2,301 卷，待写入书库为 0 卷。测试没有改写原配置。

**建议修复：** 显式重建时，若来源不存在或没有可导入的文本，立即终止构建并保留旧配置。先把新书库写入临时文件，校验通过后再替换原配置。首次初始化需要使用短篇时，单独处理该场景。

**回归测试：** 在临时副本中分别测试目录缺失、空目录、文本解析失败和正常重建。前三种情况必须保留原配置内容。

### 03｜原点返程门位耗尽后，玩家可能无法完成到达流程

**位置：** [dimension_pack.py:589–598](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/dimension_pack.py#L589-L598>)、[dimension_pack.py:721–773](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/dimension_pack.py#L721-L773>)、[verify.py:1325–1331](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/verify.py#L1325-L1331>)。

原点传送门厅有 8 个候选门位。激活时，程序移除 `wl_way_slot` 标签，创建返程门，再删除候选门位实体。门框损坏时，销毁函数清理光源、特效和传送门锚点，但不恢复候选门位。

如果 8 个门位先后激活并损坏，到达函数将找不到活动返程门，也找不到可激活的门位。函数会把玩家送回等待点并提前返回。玩家的 `wl_arriving` 标签无法清除，下一游戏刻会重复这一流程。

**建议修复：** 永久保留门位及朝向信息，用独立状态标记活动门。门框损坏时恢复候选状态。到达流程必须设置等待上限，并为旧存档中已经耗尽的门位提供恢复办法。

**回归测试：** 在测试存档中连续激活并破坏返程门 8 次。第 9 次进入时，检查玩家能否正常离开等待点并返回主世界。

## 3. 中优先级问题

### 04｜多人定位结果互相覆盖

**位置：** [dimension_pack.py:2100–2124](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/dimension_pack.py#L2100-L2124>)、[dimension_pack.py:2186–2206](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/dimension_pack.py#L2186-L2206>)。

搜索和传送共用全局计分板记录 `#loc_x`、`#loc_z`、`#loc_found` 和 `#loc_target`。聊天按钮只调用 `locate/tp_last`，没有关联发出消息时的目标。

例如，玩家甲先定位旧馆。玩家乙随后定位现代馆。若玩家甲此时点击自己的旧消息，传送函数会读取玩家乙的坐标。若玩家乙搜索失败，还可能使玩家甲的有效结果失效。

**建议修复：** 搜索过程可继续使用临时变量。查询结束后，把目标坐标和成功标记保存到发起查询的玩家名下。传送函数只读取该玩家的结果，并明确旧消息是否仍然有效。

**回归测试：** 两名玩家交错查询不同区域并按相反顺序点击传送。再测试其中一人搜索失败的情况。

### 05｜返程和定位传送的水平坐标范围不足

**位置：** [dimension_pack.py:776–808](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/dimension_pack.py#L776-L808>)、[dimension_pack.py:2195–2205](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/dimension_pack.py#L2195-L2205>)。

两套函数都从原点出发，按二进制步长累加位移。生成命令的最大步长为 `524,288`，最小为 `1`，每个步长在每个方向最多使用一次。单轴最大整数位移为 `2²⁰ − 1 = 1,048,575` 格。

| 目标整数坐标 | 可达到的整数坐标 | 剩余偏差（格） |
| ---: | ---: | ---: |
| 500,000 | 500,000 | 0 |
| 1,000,000 | 1,000,000 | 0 |
| 1,200,000 | 1,048,575 | 151,425 |
| 2,000,000 | 1,048,575 | 951,425 |

上述计算不含方块中心的 `0.5` 偏移。负坐标存在相同限制。当前实现覆盖了注释所称的正负 100 万格，但未覆盖原版世界的全部合法坐标。超出范围后，函数没有报告剩余偏差。

**建议修复：** 共用一套水平传送命令生成器，将步长扩展到 25 位。传送前检查世界边界，传送后核对剩余偏差。若目标不可达，不要显示成功消息。

**回归测试：** 分别检查 X、Z 轴的正负坐标，覆盖 `1,048,575`、`1,048,576`、`1,200,000` 和接近世界边界的位置。

### 06｜结构生成失败后，完成标记阻止重试

**位置：** [dimension_pack.py:1728–1760](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/dimension_pack.py#L1728-L1760>)、[dimension_pack.py:1849–1870](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/dimension_pack.py#L1849-L1870>)、[dimension_pack.py:1900–1906](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/dimension_pack.py#L1900-L1906>)。

建筑网格和中庭在执行模板放置命令之前，就分别创建 `wl_tile_done` 和 `wl_court_done`。后续扫描看到这些标记便跳过生成。如果关键模板放置失败，已创建的完成标记可能让缺失的建筑长期无法补全。

**建议修复：** 区分“生成中”和“已完成”。记录关键模板的放置结果，全部成功后再创建完成标记。若中庭按设计保留虚空，也要将其标为正常完成。重试时只补缺失的部分，避免覆盖玩家改造或重复生成实体。

**回归测试：** 在隔离测试包中模拟一个关键模板放置失败。恢复模板后重新扫描，检查缺失部分是否补齐，以及门位、容器和装饰实体是否重复生成。

## 4. 性能与可维护性

### 4.1 地图扫描和书架视线检测

[dimension_pack.py:381–385](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/dimension_pack.py#L381-L385>) 每 5 个游戏刻为每名馆内玩家调用一次区域扫描。[扫描函数](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/dimension_pack.py#L1679-L1744>) 每次检查 25 个建筑网格和 16 个中庭。即使区域已经生成，检查函数仍会先创建临时游标实体。

按每秒 20 个游戏刻估算，每名馆内玩家每秒触发 `4 × (25 + 16) = 164` 次游标创建及相应清理。

| 馆内玩家数 | 每秒创建游标次数 | 每秒清理游标次数 |
| ---: | ---: | ---: |
| 1 | 164 | 164 |
| 5 | 820 | 820 |
| 10 | 1,640 | 1,640 |
| 20 | 3,280 | 3,280 |

[书架视线检测](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/dimension_pack.py#L413>) 还会在每个游戏刻对所有维度的在线玩家执行。这些数字是根据代码计算的调用次数，不是服务器性能实测结果。

建议缓存玩家所在网格，为尚未加载的区域保留重试队列。玩家跨越网格边界时优先扫描新增区域。先测量静止、移动和多人重叠探索时的每刻耗时，再决定是否降低视线检测频率。

### 4.2 模块职责

| 模块 | 保留的设计 | 建议改进 |
| --- | --- | --- |
| [build.py](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/build.py>) | 先暂存、校验，再发布 | 为发布阶段中途失败增加回滚，避免目录与压缩包版本不一致 |
| [structure.py](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/structure.py>) | 统一管理方块、旋转、实体和结构序列化 | 为旋转后的实体朝向和坐标增加回归测试 |
| [nbt.py](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/nbt.py>) | 用标准库读写 Minecraft 二进制标签格式，处理 Java 字符编码 | 保留独立模块，补充特殊字符读写往返测试 |
| [books.py](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/books.py>) | 分页、分卷和战利品表分片 | 分离导入、校验和写回，优先保护原数据 |
| [dimension_pack.py](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/dimension_pack.py>) | 统一生成原版命令 | 将 2,220 行生成逻辑按功能拆分，复用坐标与传送逻辑 |
| [verify.py](<file:///E:/Antigravity Workspace/Wanderers‘ Library MC Mod/generator/verify.py>) | 结构和引用检查覆盖较广 | 补充状态变化、执行顺序和落点测试，避免仅检查命令字符串 |

维度生成代码可按以下职责拆分，保留现有数据包输出路径和玩家命令：

```text
generator/dimension/
├── __init__.py
├── bootstrap.py       # 维度注册、初始化、游戏刻调度
├── portal.py          # 门框检测、激活与门位管理
├── teleport.py        # 跨维度传送与安全落点
├── worldgen.py        # 网格生成与连通性
├── zones.py           # 禁书区、旧馆、现代馆
├── courtyards.py      # 中庭与连接桥
├── locate.py          # 区域定位与玩家查询结果
└── interactions.py    # 书架、讲台与画作
```

## 5. 验证记录

审查在独立副本中执行 `python -B -X utf8 build.py`，退出码为 `0`。下表记录构建器报告的结果，不代表 Minecraft 实机验收。

| 检查项 | 结果 |
| --- | --- |
| 数据包格式 | 通过，`pack_format = 15` |
| 结构模板池与引用 | 通过，10 个模板池 |
| 拼图结构连接与碰撞 | 通过，8 个连接点同时拼接的模拟未发现包围盒冲突 |
| 双层楼梯踏步与净空 | 通过 |
| 方块支撑、植物基底与水体 | 通过项目自带检查 |
| 书库与讲台 | 通过，2,102 篇作品、2,301 卷书籍、36 个随机讲台标记 |
| 战利品表与容器 | 通过，33 个战利品表、180 个箱子或木桶实例 |
| 网格模板与候选门位 | 通过，8 个大型网格模板、8 个候选门位 |
| 数据包、资源包和离线预览 | 隔离构建成功，未覆盖正式发布包 |
| 客户端、服务器及多人联机 | 未执行 |

## 6. 建议修复顺序

1. **保护书库（02）。** 导入失败时保留原配置，并让构建明确失败。
2. **保障传送安全（01、03、05）。** 检查落点，恢复候选门位，补全远距离坐标范围。
3. **隔离多人查询结果（04）。** 按玩家保存定位坐标和有效状态。
4. **允许生成失败后重试（06）。** 仅在关键模板放置成功后记录完成状态。
5. **补充回归测试，再优化和拆分模块。** 优先覆盖上述六个场景，并用实机数据评估扫描开销。
