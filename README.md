# Wanderers' Library — 被放逐者之图书馆 (Minecraft 1.20.1 Datapack)

纯原版 **Minecraft Java Edition 1.20.1** 数据包（零 Mod）与配套资源包，基于 SCP 基金会 / 蛇之手设定中的**被放逐者之图书馆（The Wanderers' Library）**，以独立虚空维度形式构建无限延伸、随世界种子动态生成的双层图书馆迷宫。

## 核心特性

- **纯原版 1.20.1（`pack_format: 15`，零 Mod）**：所有结构由 Python 程序化生成并通过内置完整性校验。
- **独立虚空维度（`wanderers_library:library`）**：幽暗虚空天穹搭配彩绘玻璃窗，支持无限延伸生成。
- **1:1 橙色“道路”传送门**：
  - 主世界用 **4×5 雕纹书架**搭成传送门框架，每格雕纹书架内放入**至少 1 本书**，向门框内丢入 **1 个海洋之心** 即可激活橙色传送门。
  - 复刻下界传送门的 4 秒充能、屏幕扭曲、橙色无缝动态门帘、全屏橙色漩涡覆盖（需配套资源包）、纯橙色粒子与舒缓音效。
  - 进入维度后落在传送门厅的随机一扇门前，系统会自动点亮一扇全雕纹书架橙色传送门用于返回主世界。
- **世界种子驱动的双层混合网格/迷宫布局**：
  - 自动读取存档真实 `/seed`，不同世界拥有独立布局，同一存档确定性复现。
  - 一层与二层独立生成连通骨架（约 50% 工整网格 + 50% 蜿蜒迷宫与埃舍尔式 S 弯），无断头虚空与错位。
- **丰富的建筑与中庭变体**：
  - **9 种普通区中型枢纽**：旋转楼梯/吊桥/非欧阅读平台、阅读中庭、图书馆前台、抄写与装订工坊、星象与地图室、茶室与旅人休息区、书店沙龙区等。
  - **10 种悬浮植物中庭**：古代温室、发光真菌深渊、古典回廊花园三大风格，兼具可步行探索与纯景观类型。
  - **禁书区（The Restricted Archives，约占 4% 面积）**：黑石、铁栏杆、锁链与红地毯风格，通过“风格过渡检查站走廊”与普通区无缝衔接，内含违禁旅客关押区、守卫休息室、机关室、铁栏杆与锁链储存室等结构。

## 玩家安装指南

1. 前往本仓库右侧 [**Releases**](https://github.com/TomJens/wanderers-library-datapack/releases) 页面下载最新版本的两个压缩包：
   - `wanderers_library_1.20.1_datapack_0.X.X.zip`（数据包）
   - `wanderers_library_1.20.1_resourcepack.zip`（配套资源包，用于橙色传送门无缝材质与全屏扭曲动画）
2. 将数据包 zip 放入存档目录：`.minecraft/saves/<你的存档>/datapacks/`。
3. 将资源包 zip 放入：`.minecraft/resourcepacks/`，并在游戏设置中启用。
4. 进入存档（若已打开存档，请重启或执行 `/reload`）。

## 开发者构建指南

本仓库仅托管源码与文档；数据包、资源包与离线预览由 Python 脚本一键构建并校验。

**环境要求**：Python 3.10+（仅使用标准库，无需额外 pip 依赖）。

```bash
# 构建并校验数据包（输出最新覆盖版 + 版本备份版）
python build.py --version 0.3.2

# 若修改了纹理、模型或字体，附加 --update-rp 同步重建资源包
python build.py --version 0.3.2 --update-rp
```

构建产物将生成在本地（已被 `.gitignore` 忽略）：
- `datapack/wanderers_library_1_20_1/` 与 `dist/wanderers_library_1.20.1_datapack.zip`
- `datapack/wanderers_library_1_20_1_<version>/` 与 `dist/wanderers_library_1.20.1_datapack_<version>.zip`
- `dist/wanderers_library_1.20.1_resourcepack.zip`
- `preview/index.html`（离线结构预览器）

## 许可协议与版权署名

本项目采用**代码与内容分离的双许可**方式，请按文件类型遵守对应协议：

| 范围 | 适用协议 | 说明 |
| :--- | :--- | :--- |
| 原创程序代码与构建脚本（`build.py`、`generator/`、`preview/` 等） | [MIT License](LICENSE) | 仅适用于本项目的原创代码与工具，**不覆盖**下列 CC BY-SA 3.0 内容。 |
| “被放逐者之图书馆”衍生设定、建筑文案、结构模板与内置书库正文（`overrides/books.json`、生成的 `data/wanderers_library/loot_tables/books/`） | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | 源自被放逐者之图书馆（The Wanderers' Library）与 SCP 基金会社区，任何二次分发与改编须保留署名并以相同方式共享（ShareAlike）。 |

- **内置典籍来源与完整署名说明**：详见 [ATTRIBUTION.md](ATTRIBUTION.md)。
- **二次分发提醒**：若将本数据包收录进整合包或进行二次修改发布，请同时保留数据包内的 `LICENSE` 与 `ATTRIBUTION.md`，并对 CC BY-SA 3.0 内容继续采用相同协议发布。
