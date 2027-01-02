"""Wanderers' Library MC 1.20.1 Book Config (`overrides/books.json`),
SCP CN Corpus Importer (`books/wanderers_txt/`), Pixel-Width Paginator,
70-Page Auto-Splitter, Fixed/Random Lectern Injector & Vanilla Loot Table Compiler.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import TYPE_CHECKING, Any

from .nbt import Compound, List, String, TAG_STRING
from .structure import make_written_book_nbt

if TYPE_CHECKING:
    from .structure import StructureBuilder

NAMESPACE = "wanderers_library"
ROOT_DIR = Path(__file__).resolve().parent.parent
BOOKS_JSON_PATH = ROOT_DIR / "overrides" / "books.json"
CORPUS_TXT_DIR = ROOT_DIR / "books" / "wanderers_txt"

MAX_PAGES_PER_VOLUME = 70
MC_BOOK_MAX_PAGES = 100
SHARD_SIZE = 100
MC_PAGE_MAX_PX = 110
MC_PAGE_MAX_LINES = 14
MC_TITLE_MAX_UTF16 = 32

FALLBACK_LECTERN_TITLE = "无尽书库·待显卷轴"
FALLBACK_LECTERN_AUTHOR = "图书馆司书"
FALLBACK_LECTERN_PAGES = [
    "卷轴正文正在从被放逐者之图书馆中显现……\n\n（若通过结构方块手动摆放此建筑，稍候片刻或由数据包激活后将自动注入随机馆藏。）"
]

DEFAULT_SHORT_BOOKS: list[dict[str, Any]] = [
    {
        "id": "anonymous_borrower_card",
        "title": "无名旅人借书卡",
        "author": "前台司书",
        "pages": [
            "持卡人：已涂抹\n\n逾期未还书目：《虚空拓扑学导论》第三卷。\n备注：若在旧馆发现此人踪迹，请通知值班岗哨。"
        ],
    },
    {
        "id": "way_tide_observation",
        "title": "门径潮汐观测残页",
        "author": "星象司书",
        "pages": [
            "以海洋之心叩响雕纹书架之门，琥珀色门径便会回应潮汐。\n\n切记：归途只留于门径总枢中唯一燃起橙光的那一扇。"
        ],
    },
    {
        "id": "tea_room_recipe_memo",
        "title": "司书茶室配方备忘",
        "author": "茶室掌柜",
        "pages": [
            "发光浆果两枚、杜鹃花瓣少许，配虚空露水慢煮。\n\n注：严禁将茶杯带入禁书区铁栅以内。"
        ],
    },
]

_FORBIDDEN_WIN_CHARS = re.compile(r'[\\/:*?"<>|]')
_SPACE_RUNS = re.compile(r"[ \t]+")


def utf16_len(text: str) -> int:
    """Return Java String.length() (UTF-16 code unit count)."""
    return len(text.encode("utf-16-le")) // 2


def truncate_mc_title(base: str, suffix: str = "", limit: int = MC_TITLE_MAX_UTF16) -> str:
    """Enforce MC 1.20.1 WrittenBookItem 32 UTF-16 code-unit `title` cap."""
    candidate = f"{base}{suffix}"
    if utf16_len(candidate) <= limit:
        return candidate
    budget = limit - utf16_len(suffix) - 1  # reserve 1 unit for ellipsis "…"
    if budget <= 0:
        # Extreme fallback if suffix itself were huge
        acc: list[str] = []
        used = 0
        for ch in candidate:
            u = utf16_len(ch)
            if used + u > limit:
                break
            acc.append(ch)
            used += u
        return "".join(acc)

    trimmed: list[str] = []
    used = 0
    for ch in base:
        u = utf16_len(ch)
        if used + u > budget:
            break
        trimmed.append(ch)
        used += u
    return f"{''.join(trimmed)}…{suffix}"


def _char_px(ch: str) -> int:
    """Conservative Mojang 1.20.1 font glyph width in GUI pixels (book line max = 114 px)."""
    code = ord(ch)
    if code > 0x7E:
        return 9
    if ch == " ":
        return 4
    if ch in "!.,:;i|'":
        return 3
    if ch in 'ltI[]"':
        return 4
    if ch in "fk(){}<>*":
        return 5
    if ch in "~@":
        return 7
    return 6


def _measure_px(text: str) -> int:
    """Measure rendered pixel width ignoring `§x` formatting codes."""
    total = 0
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "§" and i + 1 < n:
            i += 2
            continue
        total += _char_px(ch)
        i += 1
    return total


def _wrap_line(raw_line: str, max_px: int = MC_PAGE_MAX_PX) -> list[str]:
    """Wrap one logical paragraph into physical MC 1.20.1 book lines (<= max_px each inside vanilla 114 px box)."""
    line = raw_line.replace("\t", "  ").rstrip()
    if not line.strip():
        return [""]

    out: list[str] = []
    # Tokenize into printable single chars OR 2-char `§x` formatting tokens so space-wrapping never splits `§x`.
    buf: list[str] = []
    px = 0
    last_space_buf_idx = -1
    i = 0
    n = len(line)

    while i < n:
        ch = line[i]
        if ch == "§" and i + 1 < n:
            buf.append(line[i : i + 2])
            i += 2
            continue
        w = _char_px(ch)
        if px + w > max_px and buf:
            # Prefer wrapping cleanly at an ASCII space inside the current line so English words don't split
            if last_space_buf_idx >= 0 and ch != " ":
                head = "".join(buf[:last_space_buf_idx]).rstrip()
                tail = buf[last_space_buf_idx + 1 :]
                while tail and tail[0] == " ":
                    tail.pop(0)
                tail_str = "".join(tail)
                tail_px = _measure_px(tail_str)
                if head and tail_px + w <= max_px:
                    out.append(head)
                    buf = tail
                    px = tail_px
                    last_space_buf_idx = max((idx for idx, tok in enumerate(buf) if tok == " "), default=-1)
                    if ch == " ":
                        last_space_buf_idx = len(buf)
                    buf.append(ch)
                    px += w
                    i += 1
                    continue

            flushed = "".join(buf).rstrip()
            if flushed:
                out.append(flushed)
            elif buf:
                out.append("".join(buf))
            buf = []
            px = 0
            last_space_buf_idx = -1
            if ch == " ":
                i += 1
                continue

        if ch == " ":
            last_space_buf_idx = len(buf)
        buf.append(ch)
        px += w
        i += 1

    if buf:
        flushed = "".join(buf).rstrip()
        if flushed:
            out.append(flushed)
    return out if out else [""]


def _text_to_physical_lines(text: str) -> list[str]:
    """Normalize text and wrap every paragraph into visual book lines, collapsing multiple blank lines."""
    clean = text.replace("\r\n", "\n").replace("\r", "\n").replace("\ufeff", "").replace("\u200b", "")
    lines_out: list[str] = []
    prev_blank = False
    for para in clean.split("\n"):
        if not para.strip():
            if lines_out and not prev_blank:
                lines_out.append("")
                prev_blank = True
            continue
        prev_blank = False
        for wrapped in _wrap_line(para):
            lines_out.append(wrapped)
    while lines_out and not lines_out[-1]:
        lines_out.pop()
    return lines_out


def _pack_lines_into_pages(lines: list[str], max_lines: int = MC_PAGE_MAX_LINES) -> list[str]:
    """Pack wrapped physical lines into MC book pages (`<= max_lines` per page, no leading blanks)."""
    pages: list[str] = []
    cur: list[str] = []
    for ln in lines:
        if not cur and not ln:
            continue
        cur.append(ln)
        if len(cur) >= max_lines:
            while cur and not cur[-1]:
                cur.pop()
            if cur:
                pages.append("\n".join(cur))
            cur = []
    while cur and not cur[-1]:
        cur.pop()
    if cur:
        pages.append("\n".join(cur))
    return pages or [" "]


def validate_book_pages(pages: Any, label: str) -> list[str]:
    """Validate hand-edited book pages against MC 1.20.1 visual line & page count constraints."""
    errs: list[str] = []
    if not isinstance(pages, list) or not pages:
        return [f"{label}: has empty or non-list pages"]
    if len(pages) > MC_BOOK_MAX_PAGES:
        errs.append(f"{label}: {len(pages)} pages exceeds MC 1.20.1 max {MC_BOOK_MAX_PAGES}")
    for pidx, page_val in enumerate(pages, start=1):
        if not isinstance(page_val, str) or not page_val:
            errs.append(f"{label} page {pidx}: must be a non-empty string")
            continue
        vis_lines = _text_to_physical_lines(page_val)
        if len(vis_lines) > MC_PAGE_MAX_LINES:
            errs.append(f"{label} page {pidx}: wraps to {len(vis_lines)} visual lines (max {MC_PAGE_MAX_LINES})")
    return errs


def _chunk_body_lines_into_volumes(
    body_lines: list[str],
    header_builder: Any,
    max_pages: int = MAX_PAGES_PER_VOLUME,
) -> list[tuple[list[str], list[str]]]:
    """Split physical `body_lines` across volumes so `(header_lines + chunk_body)` fits in `<= max_pages`."""
    volumes: list[tuple[list[str], list[str]]] = []
    idx = 0
    total_len = len(body_lines)
    vol_num = 1

    while idx < total_len or not volumes:
        while idx < total_len and not body_lines[idx]:
            idx += 1
        header_lines = header_builder(vol_num)
        max_body_lines = max(MC_PAGE_MAX_LINES, max_pages * MC_PAGE_MAX_LINES - len(header_lines))
        end_idx = min(total_len, idx + max_body_lines)

        # Prefer splitting on a nearby blank line in the final ~1.5 pages for cleaner chapter breaks
        if end_idx < total_len:
            search_floor = max(idx + max_body_lines - 21, idx + 1)
            for probe in range(end_idx, search_floor - 1, -1):
                if probe < total_len and not body_lines[probe]:
                    end_idx = probe
                    break

        chunk = list(body_lines[idx:end_idx])
        while chunk and not chunk[-1]:
            chunk.pop()
        if not chunk and idx < total_len:
            chunk = list(body_lines[idx : min(total_len, idx + max_body_lines)])
            end_idx = min(total_len, idx + max_body_lines)

        volumes.append((header_lines, chunk))
        idx = end_idx
        vol_num += 1
        if idx >= total_len:
            break

    return volumes


def split_work_into_volumes(
    full_title: str,
    author: str,
    slug: str,
    raw_text: str,
    max_pages: int = MAX_PAGES_PER_VOLUME,
) -> list[dict[str, Any]]:
    """Format one SCP Wanderers' Library work into 1+ MC 1.20.1 volumes (strictly `<= max_pages` each)."""
    raw_clean = raw_text.replace("\r\n", "\n").replace("\r", "\n").replace("\ufeff", "").replace("\u200b", "")
    raw_lines = raw_clean.split("\n")

    # Strip redundant leading title line if it matches `full_title` (we render a rich title block on Page 1)
    first_nonempty_idx = -1
    first_nonempty_text = ""
    for i, ln in enumerate(raw_lines):
        if ln.strip():
            first_nonempty_idx = i
            first_nonempty_text = ln.strip()
            break

    norm_first = _SPACE_RUNS.sub(" ", _FORBIDDEN_WIN_CHARS.sub("_", first_nonempty_text))
    norm_title = _SPACE_RUNS.sub(" ", _FORBIDDEN_WIN_CHARS.sub("_", full_title.strip()))
    if first_nonempty_idx >= 0 and (first_nonempty_text == full_title.strip() or norm_first == norm_title):
        body_raw = "\n".join(raw_lines[first_nonempty_idx + 1 :])
    else:
        body_raw = raw_clean

    body_lines = _text_to_physical_lines(body_raw)
    if not body_lines:
        body_lines = [full_title]

    single_header = _text_to_physical_lines(f"《{full_title}》\n作者：{author}") + [""]
    single_pages = _pack_lines_into_pages(single_header + body_lines)
    if len(single_pages) <= max_pages:
        return [{
            "id": slug,
            "slug": slug,
            "full_title": full_title,
            "title": truncate_mc_title(full_title),
            "author": author,
            "volume": 1,
            "total_volumes": 1,
            "pages": single_pages,
        }]

    # Multi-volume split: fixed-point iteration on `total_volumes` so Page 1 shows `(第 i/N 卷)` accurately!
    est_n = max(2, (len(single_pages) + max_pages - 1) // max_pages)
    packed_vols: list[list[str]] = []
    tried_est: set[int] = set()
    for _ in range(16):
        tried_est.add(est_n)

        def _hdr(v_num: int, n_tot: int = est_n) -> list[str]:
            return _text_to_physical_lines(f"《{full_title}》\n（第 {v_num}/{n_tot} 卷）\n作者：{author}") + [""]

        resolved_chunks = _chunk_body_lines_into_volumes(body_lines, _hdr, max_pages=max_pages)
        actual_n = len(resolved_chunks)
        if actual_n == est_n:
            candidate_pages = [_pack_lines_into_pages(h + c) for h, c in resolved_chunks]
            if all(1 <= len(p) <= max_pages for p in candidate_pages):
                packed_vols = candidate_pages
                break
        est_n = actual_n if actual_n not in tried_est else max(actual_n, est_n + 1)

    if not packed_vols:
        raise ValueError(f"Failed to split work '{full_title}' cleanly within {max_pages} pages per volume")

    total_vols = len(packed_vols)
    out: list[dict[str, Any]] = []
    for v_idx, pages in enumerate(packed_vols, start=1):
        suffix = ("（上）" if v_idx == 1 else "（下）") if total_vols == 2 else f"（卷{v_idx}）"
        out.append({
            "id": f"{slug}_v{v_idx}",
            "slug": slug,
            "full_title": full_title,
            "title": truncate_mc_title(full_title, suffix),
            "author": author,
            "volume": v_idx,
            "total_volumes": total_vols,
            "pages": pages,
        })
    return out


def parse_corpus_filename_and_text(txt_path: Path) -> tuple[str, str, str, str]:
    """Parse `<title>_<author>_<slug>[_<dup>].txt` safely even when title or author contains `_`.

    Used as a fallback when no structured `index.json` or `wanderers_extract_report.json` metadata exists.
    Returns `(full_title, author, slug, raw_text)`.
    """
    raw_text = txt_path.read_text(encoding="utf-8")
    first_nonempty = ""
    for ln in raw_text.splitlines():
        if ln.strip():
            first_nonempty = ln.strip()
            break

    stem = txt_path.stem
    if "_" not in stem:
        return (first_nonempty or stem).strip(), "佚名", stem, raw_text

    # Strip extractor's `_2`/`_3` collision suffix if it trails a non-numeric slug (e.g. `title_author_slug_2`)
    head_base, tail = stem.rsplit("_", 1)
    if tail.isdigit() and 2 <= int(tail) <= 99 and "_" in head_base:
        maybe_head, maybe_slug = head_base.rsplit("_", 1)
        if maybe_slug and not maybe_slug.isdigit() and re.fullmatch(r"[a-z0-9][a-z0-9:-]*", maybe_slug):
            head, slug = maybe_head, maybe_slug
        else:
            head, slug = head_base, tail
    else:
        head, slug = head_base, tail

    san_first = _FORBIDDEN_WIN_CHARS.sub("_", first_nonempty)
    san_first_norm = _SPACE_RUNS.sub(" ", san_first.strip())
    head_norm = _SPACE_RUNS.sub(" ", head)

    if san_first and head.startswith(san_first + "_"):
        full_title = first_nonempty
        raw_author = head[len(san_first) + 1 :]
    elif san_first_norm and head_norm.startswith(san_first_norm + "_"):
        full_title = _SPACE_RUNS.sub(" ", first_nonempty)
        raw_author = head_norm[len(san_first_norm) + 1 :]
    elif "_" in head:
        full_title, raw_author = head.split("_", 1)
    else:
        full_title, raw_author = head, "佚名"

    author = raw_author.replace("／", "/").strip() or "佚名"
    full_title = full_title.strip() or slug
    return full_title, author, slug, raw_text


def _load_corpus_metadata_index(txt_dir: Path) -> dict[str, tuple[str, str, str]]:
    """Load exact `(full_title, display_author, slug)` keyed by `.txt` filename from index.json or report."""
    out: dict[str, tuple[str, str, str]] = {}
    index_json = txt_dir / "index.json"
    if index_json.exists():
        raw_idx = json.loads(index_json.read_text(encoding="utf-8"))
        for fname, info in raw_idx.items():
            out[fname] = (
                str(info.get("title", "")).strip(),
                str(info.get("display_author", "佚名")).strip() or "佚名",
                str(info.get("slug", "")).strip(),
            )
        return out

    report_json = txt_dir.parent / "wanderers_extract_report.json"
    if report_json.exists():
        rep = json.loads(report_json.read_text(encoding="utf-8"))
        for rec in rep.get("pages", []):
            if rec.get("status") != "kept":
                continue
            fname = rec.get("output_file", "")
            if not fname:
                continue
            raw_author = str(rec.get("author", "")).strip()
            raw_tr = str(rec.get("translator", "")).strip()
            display_author = raw_author if raw_author else (f"译-{raw_tr}" if raw_tr else "佚名")
            slug = str(rec.get("base_slug", "")).removeprefix("wanderers:").strip()
            out[fname] = (str(rec.get("title", "")).strip(), display_author, slug)
    return out


def import_wanderers_corpus(
    txt_dir: Path = CORPUS_TXT_DIR,
    max_pages: int = MAX_PAGES_PER_VOLUME,
) -> tuple[int, list[dict[str, Any]]]:
    """Import and paginate all `.txt` files from `books/wanderers_txt/` using metadata sidecar when present."""
    if not txt_dir.exists():
        raise FileNotFoundError(f"Corpus directory not found: {txt_dir}")
    txt_files = sorted(txt_dir.glob("*.txt"), key=lambda p: p.name)
    meta_index = _load_corpus_metadata_index(txt_dir)
    volumes: list[dict[str, Any]] = []
    used_ids: set[str] = set()

    for txt_path in txt_files:
        meta = meta_index.get(txt_path.name)
        if meta is not None and meta[0] and meta[2]:
            full_title, author, slug = meta
            raw_text = txt_path.read_text(encoding="utf-8")
        else:
            full_title, author, slug, raw_text = parse_corpus_filename_and_text(txt_path)

        for vol in split_work_into_volumes(full_title, author, slug, raw_text, max_pages=max_pages):
            base_id = vol["id"]
            cand = base_id
            suffix = 2
            while cand in used_ids:
                cand = f"{base_id}_{suffix}"
                suffix += 1
            used_ids.add(cand)
            vol["id"] = cand
            volumes.append(vol)

    return len(txt_files), volumes


def _extract_book_fields(book_tag: Any) -> tuple[str, str, list[str]]:
    """Decode `(title, author, pages_text)` from a 1.20.1 `Book` NBT CompoundTag."""
    bval = book_tag.value
    tval = bval["tag"].value
    title = str(tval["title"].value)
    author = str(tval["author"].value)
    pages_out: list[str] = []
    pages_list = tval["pages"].value[1]
    for pt in pages_list:
        raw_page = str(pt.value)
        try:
            comp = json.loads(raw_page)
            pages_out.append(comp.get("text", "") if isinstance(comp, dict) else str(comp))
        except json.JSONDecodeError:
            pages_out.append(raw_page)
    return title, author, pages_out


_FIXED_ID_HINTS: dict[tuple[str, str], str] = {
    ("被放逐者之图书馆入馆须知", "档案馆长"): "grand_hall_welcome",
    ("被放逐者之图书馆入馆须知", "前台司书"): "reception_visitor_guide",
    ("中央穹顶大厅空间札记", "测绘司书"): "grand_hall_architecture",
    ("门径通行手记", "行者留书"): "grand_hall_way_notes",
    ("旅人茶室留言簿", "无名访客"): "grand_hall_guestbook",
    ("馆员借还书登记簿", "值班总管司书"): "outpost_circulation_register",
    ("临时拘留与惩罚登记卡", "馆员巡逻队"): "outpost_detention_card",
    ("万界星图与门径航志", "星象司书"): "orrery_star_charts",
    ("今夜沙龙讲稿：虚空书海的边界", "特邀讲者"): "salon_evening_lecture",
    ("倒悬书库重力警示", "维度测绘官"): "escher_gravity_warning",
    ("古籍修复与魔墨配方", "装订匠人"): "scriptorium_bindery_recipes",
    ("吊桥深渊观察志", "星图绘师"): "bridge_chasm_observation",
    ("螺旋塔高台手记", "高架司书"): "spiral_tower_notes",
    ("阅读中庭座位与借阅簿", "中庭司书"): "reading_atrium_register",
    ("多元宇宙几何公开课讲义", "客座讲师"): "lecture_hall_handout",
    ("馆员个人研究笔记", "驻馆学者"): "single_office_research_notes",
    ("竹亭观星记", "放逐司书"): "bamboo_pavilion_stargazing",
    ("无尽书廊路标", "巡廊司书"): "corridor_tjunction_signpost",
    ("门径走廊登记册", "司门官"): "portal_hall_registry",
    ("馆藏索引残页", "书架管理员"): "bookshelf_cap_index",
    ("秘阁拾阶录", "司书手记"): "maze_sanctuary_steps",
    ("禁书区警戒通告", "司书议会"): "restricted_entry_warning",
    ("违禁旅客收押名录", "禁书区典狱长"): "restricted_prison_roster",
    ("禁书区巡夜值守表", "守卫队长"): "restricted_guard_roster",
    ("封印机关维护手册", "机关司书"): "restricted_mechanism_manual",
    ("禁锢器械入库清单", "库房司书"): "restricted_chains_inventory",
    ("被遗忘的旧馆志", "迷途司书"): "undercroft_grand_hall_chronicle",
    ("旧馆封存纪要", "初代守馆人"): "undercroft_vault_record",
}


def _bootstrap_fixed_books(structures: dict[str, "StructureBuilder"]) -> dict[str, dict[str, Any]]:
    """Collect every existing filled lectern book from built structures + overrides in deterministic order."""
    seen: dict[tuple[str, str], dict[str, Any]] = {}
    for rel_key in sorted(structures.keys()):
        sb = structures[rel_key]
        for _, entry in sb.iter_blocks():
            if entry.name != "minecraft:lectern" or entry.nbt is None:
                continue
            nval = getattr(entry.nbt, "value", None)
            if not isinstance(nval, dict) or "Book" not in nval:
                continue
            title, author, pages = _extract_book_fields(nval["Book"])
            pair = (title, author)
            if pair not in seen:
                seen[pair] = {
                    "match_title": title,
                    "match_author": author,
                    "title": title,
                    "author": author,
                    "pages": pages,
                }

    out: dict[str, dict[str, Any]] = {}
    used_ids: set[str] = set()
    seq = 1
    for pair, item in seen.items():
        base_bid = _FIXED_ID_HINTS.get(pair)
        if not base_bid:
            base_bid = f"fixed_lectern_{seq:02d}"
            seq += 1
        bid = base_bid
        suffix = 2
        while bid in used_ids:
            bid = f"{base_bid}_{suffix}"
            suffix += 1
        used_ids.add(bid)
        out[bid] = item
    return out


def write_books_json(config: dict[str, Any], path: Path = BOOKS_JSON_PATH) -> None:
    """Atomically write `overrides/books.json`: indented settings/fixed/short_books + compact 1-line corpus."""
    path.parent.mkdir(parents=True, exist_ok=True)
    header_dict = {
        "settings": config["settings"],
        "fixed": config["fixed"],
        "short_books": config["short_books"],
    }
    pretty_top = json.dumps(header_dict, indent=2, ensure_ascii=False)
    top_body = pretty_top[:-2]
    corpus: list[dict[str, Any]] = config.get("corpus", [])
    lines: list[str] = [top_body + ",", '  "corpus": [']
    last_idx = len(corpus) - 1
    for idx, vol in enumerate(corpus):
        comma = "," if idx < last_idx else ""
        lines.append("    " + json.dumps(vol, separators=(",", ":"), ensure_ascii=False) + comma)
    lines.append("  ]")
    lines.append("}")
    tmp_path = path.with_suffix(".json.tmp")
    tmp_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp_path, path)


def prepare_books_config(
    structures: dict[str, "StructureBuilder"],
    *,
    rebuild_corpus: bool = False,
    path: Path = BOOKS_JSON_PATH,
) -> tuple[dict[str, Any], bool]:
    """Load `overrides/books.json` and return `(config, need_write)` without mutating disk."""
    existing: dict[str, Any] | None = None
    if path.exists():
        existing = json.loads(path.read_text(encoding="utf-8"))

    need_write = False
    if existing is None:
        settings = {
            "max_pages_per_volume": MAX_PAGES_PER_VOLUME,
            "corpus_source_dir": "books/wanderers_txt",
            "chest_short_weight": 25,
            "chest_corpus_weight": 75,
        }
        fixed = _bootstrap_fixed_books(structures)
        short_books = [dict(item) for item in DEFAULT_SHORT_BOOKS]
        need_write = True
    else:
        settings = dict(existing.get("settings", {}))
        settings.setdefault("max_pages_per_volume", MAX_PAGES_PER_VOLUME)
        settings.setdefault("corpus_source_dir", "books/wanderers_txt")
        settings.setdefault("chest_short_weight", 25)
        settings.setdefault("chest_corpus_weight", 75)
        fixed = dict(existing.get("fixed", {}))
        short_books = (
            list(existing["short_books"])
            if "short_books" in existing
            else [dict(item) for item in DEFAULT_SHORT_BOOKS]
        )
        # Backfill any newly added fixed lecterns in future code modules without disturbing existing entries
        existing_pairs = {
            (v.get("match_title", v.get("title")), v.get("match_author", v.get("author")))
            for v in fixed.values()
        }
        for bid, item in _bootstrap_fixed_books(structures).items():
            pair = (item["match_title"], item["match_author"])
            if pair not in existing_pairs:
                new_id = bid
                suffix = 2
                while new_id in fixed:
                    new_id = f"{bid}_{suffix}"
                    suffix += 1
                fixed[new_id] = item
                existing_pairs.add(pair)
                need_write = True

    max_pages = int(settings.get("max_pages_per_volume", MAX_PAGES_PER_VOLUME))
    corpus_dir = ROOT_DIR / str(settings.get("corpus_source_dir", "books/wanderers_txt"))
    has_existing_corpus = existing is not None and "corpus" in existing
    if rebuild_corpus:
        if not corpus_dir.exists():
            raise FileNotFoundError(
                f"Cannot rebuild books corpus: source directory not found ({corpus_dir}). "
                f"Existing {path} was left untouched."
            )
        source_count, corpus = import_wanderers_corpus(corpus_dir, max_pages=max_pages)
        if source_count == 0 or not corpus:
            raise RuntimeError(
                f"Cannot rebuild books corpus: no readable .txt sources found in {corpus_dir}. "
                f"Existing {path} was left untouched."
            )
        settings["corpus_source_count"] = source_count
        settings["corpus_volume_count"] = len(corpus)
        need_write = True
    elif not has_existing_corpus:
        if corpus_dir.exists():
            source_count, corpus = import_wanderers_corpus(corpus_dir, max_pages=max_pages)
            settings["corpus_source_count"] = source_count
            settings["corpus_volume_count"] = len(corpus)
        else:
            print(f"[WARN] Corpus directory not found ({corpus_dir}); falling back to built-in short_books.")
            corpus = []
            settings["corpus_source_count"] = 0
            settings["corpus_volume_count"] = 0
        need_write = True
    else:
        corpus = list(existing["corpus"])

    config = {
        "settings": settings,
        "fixed": fixed,
        "short_books": short_books,
        "corpus": corpus,
    }
    return config, need_write


def ensure_books_config(
    structures: dict[str, "StructureBuilder"],
    *,
    rebuild_corpus: bool = False,
    path: Path = BOOKS_JSON_PATH,
    persist: bool = True,
) -> dict[str, Any]:
    """Load `overrides/books.json`, bootstrapping or rebuilding the corpus gracefully."""
    config, need_write = prepare_books_config(structures, rebuild_corpus=rebuild_corpus, path=path)
    if persist and need_write:
        write_books_json(config, path)
    return config


def _snbt_quote(text: str) -> str:
    """Quote a Python str cleanly as a Java 1.20.1 SNBT double-quoted string."""
    out: list[str] = ['"']
    for ch in text:
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 0x20:
            continue
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def build_written_book_snbt(title: str, author: str, pages: list[str]) -> str:
    """Build exact MC 1.20.1 Item `tag` SNBT string for `minecraft:set_nbt` in loot tables."""
    safe_title = truncate_mc_title(title)
    page_items = [
        _snbt_quote(json.dumps({"text": p}, separators=(",", ":"), ensure_ascii=False))
        for p in (pages or [" "])
    ]
    return (
        f"{{title:{_snbt_quote(safe_title)},"
        f"author:{_snbt_quote(author)},"
        f"resolved:1b,"
        f"pages:[{','.join(page_items)}]}}"
    )


def _book_entry_json(book: dict[str, Any]) -> dict[str, Any]:
    return {
        "type": "minecraft:item",
        "name": "minecraft:written_book",
        "weight": int(book.get("weight", 1)),
        "functions": [
            {
                "function": "minecraft:set_nbt",
                "tag": build_written_book_snbt(book["title"], book["author"], book["pages"]),
            }
        ],
    }


def export_book_loot_tables(loot_books_dir: Path, config: dict[str, Any]) -> dict[str, Any]:
    """Compile `overrides/books.json` into pure vanilla 1.20.1 sharded loot tables."""
    loot_books_dir.mkdir(parents=True, exist_ok=True)
    corpus: list[dict[str, Any]] = config.get("corpus", [])
    short_books: list[dict[str, Any]] = config.get("short_books", [])
    settings = config.get("settings", {})
    short_weight = int(settings.get("chest_short_weight", 25))
    corpus_weight = int(settings.get("chest_corpus_weight", 75))

    shard_refs: list[dict[str, Any]] = []
    for shard_idx, start in enumerate(range(0, len(corpus), SHARD_SIZE)):
        chunk = corpus[start : start + SHARD_SIZE]
        shard_name = f"wanderers_shard_{shard_idx:02d}"
        shard_data = {
            "pools": [
                {
                    "rolls": 1,
                    "entries": [_book_entry_json(vol) for vol in chunk],
                }
            ]
        }
        (loot_books_dir / f"{shard_name}.json").write_text(
            json.dumps(shard_data, separators=(",", ":"), ensure_ascii=False),
            encoding="utf-8",
        )
        shard_refs.append({
            "type": "minecraft:loot_table",
            "name": f"{NAMESPACE}:books/{shard_name}",
            "weight": len(chunk),
        })

    # Uniform selector across all shards (or fallback cleanly to short_books when corpus is empty)
    all_entries = shard_refs if shard_refs else [
        {
            "type": "minecraft:loot_table",
            "name": f"{NAMESPACE}:books/short_books",
            "weight": 1,
        }
    ]
    (loot_books_dir / "wanderers_all.json").write_text(
        json.dumps({"pools": [{"rolls": 1, "entries": all_entries}]}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # Short books table (hand-authored atmospheric lore notes)
    short_entries = [_book_entry_json(sb) for sb in short_books]
    if not short_entries:
        short_entries = [_book_entry_json({
            "title": FALLBACK_LECTERN_TITLE,
            "author": FALLBACK_LECTERN_AUTHOR,
            "pages": FALLBACK_LECTERN_PAGES,
        })]
    short_data = {
        "pools": [
            {
                "rolls": 1,
                "entries": short_entries,
            }
        ]
    }
    (loot_books_dir / "short_books.json").write_text(
        json.dumps(short_data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # Treasure chest book mix: 25% short lore books / 75% Wanderers' Library 2,102-work corpus
    mix_data = {
        "pools": [
            {
                "rolls": 1,
                "entries": [
                    {
                        "type": "minecraft:loot_table",
                        "name": f"{NAMESPACE}:books/short_books",
                        "weight": short_weight,
                    },
                    {
                        "type": "minecraft:loot_table",
                        "name": f"{NAMESPACE}:books/wanderers_all",
                        "weight": corpus_weight,
                    },
                ],
            }
        ]
    }
    (loot_books_dir / "chest_book_mix.json").write_text(
        json.dumps(mix_data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    return {
        "shard_count": len(shard_refs),
        "corpus_volume_count": len(corpus),
        "short_book_count": len(short_books),
    }


def _has_book_slot_marker(sb: "StructureBuilder", pos: tuple[int, int, int]) -> bool:
    for ent in sb.entities:
        if tuple(ent.get("blockPos", ())) != pos:
            continue
        tags_list = ent["nbt"].value.get("Tags")
        if tags_list is not None and any(t.value == "wl_book_slot" for t in tags_list.value[1]):
            return True
    return False


def apply_books_to_structures(
    structures: dict[str, "StructureBuilder"],
    config: dict[str, Any],
) -> dict[str, int]:
    """Bind fixed books from `books.json` and tag empty-book lecterns with `wl_book_slot` markers."""
    fixed_lookup: dict[tuple[str, str], dict[str, Any]] = {}
    for item in config.get("fixed", {}).values():
        key = (
            str(item.get("match_title", item["title"])),
            str(item.get("match_author", item["author"])),
        )
        fixed_lookup[key] = item

    fixed_updated = 0
    random_slots_tagged = 0

    for sb in structures.values():
        for pos, entry in list(sb.iter_blocks()):
            if entry.name != "minecraft:lectern":
                continue
            props = entry.props_dict()
            nval = getattr(entry.nbt, "value", None) if entry.nbt is not None else None
            has_existing_book = isinstance(nval, dict) and "Book" in nval

            if has_existing_book:
                orig_title, orig_author, _ = _extract_book_fields(nval["Book"])
                cfg_item = fixed_lookup.get((orig_title, orig_author))
                if cfg_item is not None:
                    raw_pages = [str(p) for p in cfg_item.get("pages", [])]
                    new_nbt = make_written_book_nbt(
                        truncate_mc_title(str(cfg_item["title"])),
                        str(cfg_item["author"]),
                        raw_pages or [" "],
                    )
                    sb.set_block_nbt(pos, new_nbt)
                    fixed_updated += 1
            else:
                fallback_nbt = make_written_book_nbt(
                    FALLBACK_LECTERN_TITLE,
                    FALLBACK_LECTERN_AUTHOR,
                    list(FALLBACK_LECTERN_PAGES),
                )
                x, y, z = pos
                if props.get("has_book") != "true":
                    sb.set_block(x, y, z, entry.name, {**props, "has_book": "true"}, nbt=fallback_nbt)
                else:
                    sb.set_block_nbt(pos, fallback_nbt)
                if not _has_book_slot_marker(sb, pos):
                    sb.add_entity(
                        x + 0.5,
                        y + 0.5,
                        z + 0.5,
                        pos,
                        Compound({
                            "id": String("minecraft:marker"),
                            "Tags": List(TAG_STRING, [String("wl_book_slot")]),
                        }),
                    )
                random_slots_tagged += 1

    return {
        "fixed_lecterns_bound": fixed_updated,
        "random_lectern_slots": random_slots_tagged,
    }
