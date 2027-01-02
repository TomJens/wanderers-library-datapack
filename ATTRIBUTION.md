# 版权署名与内容来源声明（Attribution & Notice）

本项目《被放逐者之图书馆（Wanderers' Library）》Minecraft 1.20.1 数据包包含两类不同授权的内容：

1. **原创程序代码与构建工具**（`build.py`、`generator/` 等）：采用 **MIT License**（见 `LICENSE`）。
2. **世界观衍生内容与内置典籍正文**：采用 **知识共享 署名-相同方式共享 3.0 未本地化版本（CC BY-SA 3.0）** 协议授权。
   - 协议全文：https://creativecommons.org/licenses/by-sa/3.0/
   - 协议摘要（中文）：https://creativecommons.org/licenses/by-sa/3.0/deed.zh-hans

---

## 一、世界观设定来源

“被放逐者之图书馆（The Wanderers' Library）”及“蛇之手（Serpent's Hand）”等世界观设定源自 SCP 基金会社区及其姊妹站：

- 被放逐者之图书馆中文分部：https://wanderers-library-cn.wikidot.com/
- The Wanderers' Library（英文主站）：https://wanderers-library.wikidot.com/
- SCP 基金会中文分部：https://scp-wiki-cn.wikidot.com/

---

## 二、内置书库正文来源（2,102 篇作品 / 2,301 卷）

本项目的 `overrides/books.json` 及数据包编译产物 `data/wanderers_library/loot_tables/books/` 收录了来自 **被放逐者之图书馆中文分部** 的 2,102 篇公开文学作品正文，用于在游戏内讲台、雕纹书架与战利品箱中生成可读成书。

- **原作者与译者署名**：
  - 每篇作品的**原标题（`full_title`）**、**作者/译者（`author`）**及**原站页面标识（`slug`）**均完整保留在 `overrides/books.json` 的 `corpus` 数组中，对应原文页面通常位于 `https://wanderers-library-cn.wikidot.com/<slug>`。
  - 游戏内每本成书的第 1 页均印有作品标题与原作者/译者署名。
- **对原作所做的技术性修改说明**：
  - 为适配 Minecraft Java 1.20.1 成书（`written_book`）的显示与 NBT 限制，构建脚本仅对纯文本进行了自动换行、按每卷最多 70 页分卷（如《标题 (1/2)》）以及超过 32 UTF-16 字符标题的截断处理，未对作品文学内容作实质性篡改。
- **版权归属**：所有收录作品的著作权归各自原作者与译者所有，本项目不对其主张 MIT 授权或专有权利。

---

## 三、移除与更正联系

如任何原作者、译者或站点管理员发现某篇作品的署名有误、译者信息缺失，或希望从内置书库中移除特定篇目，请通过本仓库的 GitHub Issues 联系维护者，我们将尽快核实并更正或移除。
