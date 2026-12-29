"""Extract genuine Wanderers' Library articles from the SCP-CN ZIM archive."""

from __future__ import annotations

import csv
import json
import lzma
import os
import re
import shutil
import struct
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import zstandard
from bs4 import BeautifulSoup, Comment, NavigableString, Tag

ROOT_DIR = Path(__file__).resolve().parent
DEFAULT_ZIM_PATH = ROOT_DIR / "scp-wiki-cn_zh_2026-12-26.zim"
DEFAULT_OUT_DIR = ROOT_DIR / "wanderers_txt"
DEFAULT_REPORT_JSON = ROOT_DIR / "wanderers_extract_report.json"
DEFAULT_REPORT_CSV = ROOT_DIR / "wanderers_extract_report.csv"

WIKIDOT_PREFIX = "-/scp-wiki-cn.wikidot.com/"
WANDERERS_PREFIX = WIKIDOT_PREFIX + "wanderers:"
WDFILES_HTML_PREFIX = "-/scp-wiki-cn.wdfiles.com/local--html/wanderers:"

NON_ARTICLE_TAGS = {
    "版式",
    "组件",
    "样版",
    "中心",
    "竞赛",
    "指导",
    "指引",
    "管理",
    "画廊",
    "待删除",
    "被归档",
}

GENERIC_COLLAPSE_LABELS = {
    "显示",
    "展开",
    "打开",
    "点击查看",
    "点击展开",
    "点击显示",
    "折叠",
    "关闭",
    "隐藏",
    "收起",
    "查看",
    "显示内容",
    "展开内容",
    "show",
    "open",
    "close",
    "hide",
    "block",
    "hide block",
    "show block",
    "more",
    "更多",
    "内容",
}

BOILERPLATE_SELECTORS = (
    "script",
    "style",
    "noscript",
    "template",
    "iframe",
    "form",
    "#toc",
    ".page-rate-widget-box",
    ".creditRate",
    ".rate-box-with-credit-button",
    ".heritage-rating-module",
    "#u-credit-view",
    "#u-credit-otherwise",
    ".modalbox",
    ".info-container",
    ".licensebox",
    ".footer-wikiwalk-nav",
    ".earthworm",
    ".comments-box",
    "#thread-container",
    ".forum-thread-box",
    ".forum-mini-stat",
    ".colmod-link-top",
    ".colmod-link-end",
)

SOURCE_COLLAPSE_RE = re.compile(
    r"(显示源代码|展开源代码|Show\s*component\s*code|版式.*CSS|源代码)",
    re.IGNORECASE,
)

CSS_CODE_MARKER_RE = re.compile(
    r"(<!doctype\s*html|<html\b|<script\b|@import\s+url|:root\s*\{|--[\w-]+\s*:|sigma9|Black\s+Highlighter|quirked-up\s+CSS)",
    re.IGNORECASE,
)

CSS_DECL_RE = re.compile(
    r"(?:font-family|background(?:-color)?|margin|padding|display|border|color)\s*:",
    re.IGNORECASE,
)

BLOCK_TAGS = {
    "address",
    "article",
    "aside",
    "blockquote",
    "dd",
    "div",
    "dl",
    "dt",
    "fieldset",
    "figcaption",
    "figure",
    "footer",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "header",
    "li",
    "main",
    "nav",
    "ol",
    "p",
    "pre",
    "section",
    "table",
    "tr",
    "ul",
}


class ZimReader:
    """Minimal pure-Python ZIM 6.3 reader with bounded cluster slices."""

    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self.f = open(self.path, "rb")
        self.file_size = os.path.getsize(self.path)
        hdr = self.f.read(80)
        magic, self.maj, self.minv = struct.unpack_from("<IHH", hdr, 0)
        if magic != 0x44D495A:
            raise ValueError(f"Invalid ZIM magic: {hex(magic)}")

        self.article_cnt, self.cluster_cnt = struct.unpack_from("<II", hdr, 24)
        (
            self.url_ptr_pos,
            self.title_ptr_pos,
            self.cluster_ptr_pos,
            self.mime_list_pos,
        ) = struct.unpack_from("<QQQQ", hdr, 32)
        self.main_page, self.layout_page, self.checksum_pos = struct.unpack_from(
            "<IIQ", hdr, 64
        )

        self.f.seek(self.mime_list_pos)
        raw_mimes = self.f.read(32768)
        self.mimes: list[str] = []
        pos = 0
        while True:
            end = raw_mimes.find(b"\x00", pos)
            if end <= pos:
                break
            self.mimes.append(raw_mimes[pos:end].decode("utf-8", "replace"))
            pos = end + 1

        self.f.seek(self.url_ptr_pos)
        self.url_ptrs = struct.unpack(
            f"<{self.article_cnt}Q", self.f.read(self.article_cnt * 8)
        )

        self.f.seek(self.cluster_ptr_pos)
        self.cluster_ptrs = struct.unpack(
            f"<{self.cluster_cnt}Q", self.f.read(self.cluster_cnt * 8)
        )

        sentinel = self.checksum_pos if self.checksum_pos > 0 else self.file_size
        sorted_offsets = sorted(set(self.cluster_ptrs) | {sentinel})
        self.next_offset: dict[int, int] = {}
        for idx in range(len(sorted_offsets) - 1):
            self.next_offset[sorted_offsets[idx]] = sorted_offsets[idx + 1]

        self._cluster_cache: dict[int, tuple[int, bytes]] = {}
        self._zstd_dctx = zstandard.ZstdDecompressor()

    def close(self) -> None:
        self.f.close()

    def __enter__(self) -> "ZimReader":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def read_entry(self, idx: int) -> tuple[str, str, int | None, int | None, str, str]:
        ent_pos = self.url_ptrs[idx]
        self.f.seek(ent_pos)
        buf = self.f.read(2048)
        mime_idx = struct.unpack_from("<H", buf, 0)[0]
        ns = chr(buf[3])
        if mime_idx == 0xFFFF:
            _, target = struct.unpack_from("<II", buf, 4)
            off = 12
            p1 = self._find_null(buf, off)
            while p1 == -1:
                buf += self.f.read(2048)
                p1 = self._find_null(buf, off)
            p2 = self._find_null(buf, p1 + 1)
            while p2 == -1:
                buf += self.f.read(2048)
                p2 = self._find_null(buf, p1 + 1)
            url = buf[off:p1].decode("utf-8", "replace")
            title = buf[p1 + 1 : p2].decode("utf-8", "replace")
            return (ns, "REDIRECT", target, None, url, title)
        if mime_idx in (0xFFFE, 0xFFFD):
            return (ns, "SPECIAL", None, None, "", "")

        _, cnum, bnum = struct.unpack_from("<III", buf, 4)
        off = 16
        p1 = self._find_null(buf, off)
        while p1 == -1:
            buf += self.f.read(2048)
            p1 = self._find_null(buf, off)
        p2 = self._find_null(buf, p1 + 1)
        while p2 == -1:
            buf += self.f.read(2048)
            p2 = self._find_null(buf, p1 + 1)
        url = buf[off:p1].decode("utf-8", "replace")
        title = buf[p1 + 1 : p2].decode("utf-8", "replace")
        mime = self.mimes[mime_idx] if mime_idx < len(self.mimes) else f"mime_{mime_idx}"
        return (ns, mime, cnum, bnum, url, title)

    @staticmethod
    def _find_null(buf: bytes, start: int) -> int:
        return buf.find(b"\x00", start)

    def find_prefix(self, target_ns: str, prefix: str) -> int:
        lo, hi = 0, self.article_cnt
        key = (target_ns, prefix)
        while lo < hi:
            mid = (lo + hi) // 2
            entry = self.read_entry(mid)
            if (entry[0], entry[4]) < key:
                lo = mid + 1
            else:
                hi = mid
        return lo

    def _load_cluster(self, cnum: int) -> tuple[int, bytes]:
        if cnum in self._cluster_cache:
            return self._cluster_cache[cnum]
        start = self.cluster_ptrs[cnum]
        end = self.next_offset[start]
        self.f.seek(start)
        raw = self.f.read(end - start)
        info = raw[0]
        comp = info & 0x0F
        extended = (info >> 4) & 0x01
        payload = raw[1:]
        if comp in (0, 1):
            data = payload
        elif comp == 4:
            data = lzma.decompress(payload)
        elif comp == 5:
            dobj = self._zstd_dctx.decompressobj()
            data = dobj.decompress(payload)
        else:
            raise ValueError(f"Unsupported compression {comp} in cluster {cnum}")

        if len(self._cluster_cache) >= 64:
            self._cluster_cache.clear()
        val = (extended, data)
        self._cluster_cache[cnum] = val
        return val

    def read_blob(self, cnum: int, bnum: int) -> bytes:
        extended, data = self._load_cluster(cnum)
        fmt = "<Q" if extended else "<I"
        sz = 8 if extended else 4
        start = struct.unpack_from(fmt, data, bnum * sz)[0]
        end = struct.unpack_from(fmt, data, (bnum + 1) * sz)[0]
        return data[start:end]


def subpage_sort_key(slug: str) -> tuple[int, int, str]:
    """Order base page before /offset/N and numeric pageK_limit/M."""
    if "/" not in slug:
        return (-1, 0, slug)
    off_m = re.search(r"/offset/(\d+)", slug)
    page_m = re.search(r"/page(\d+)_limit/\d+", slug)
    off_num = int(off_m.group(1)) if off_m else 0
    page_num = int(page_m.group(1)) if page_m else 0
    return (off_num, page_num, slug)


def clean_collapsible_label(raw: str) -> str:
    label = raw.replace("\xa0", " ").strip()
    label = re.sub(r"^(?:\[\s*[+\-]\s*\]|[+\-▶►▸▾●•])\s*", "", label)
    label = re.sub(r"\s+", " ", label).strip()
    return label


def is_css_or_app_code(raw_code: str) -> bool:
    compact = re.sub(r"\s+", " ", raw_code).strip()
    if not compact:
        return True
    if CSS_CODE_MARKER_RE.search(compact):
        return True
    if len(CSS_DECL_RE.findall(compact)) >= 3 and "{" in compact and "}" in compact:
        return True
    return False


def has_html_app_code(raw_code: str) -> bool:
    if len(raw_code) <= 2000:
        return False
    compact = re.sub(r"\s+", "", raw_code).lower()
    return "<!doctypehtml" in compact or ("<html" in compact and "<script" in compact)


def prepare_tabs_and_collapsibles(soup: BeautifulSoup, root: Tag) -> None:
    """Normalize .yui-navset tabs, .collapsible-block toggles, and footnotes in-place."""
    # Process .yui-navset innermost-first so nested tabs are preserved cleanly.
    navsets = list(root.select(".yui-navset"))
    for navset in reversed(navsets):
        nav = navset.find("ul", class_="yui-nav", recursive=False)
        if nav is None:
            # Sometimes wrapped inside a div
            for child in navset.find_all("ul", class_="yui-nav"):
                if child.find_parent(class_="yui-navset") is navset:
                    nav = child
                    break
        content = navset.find("div", class_="yui-content", recursive=False)
        if content is None:
            for child in navset.find_all("div", class_="yui-content"):
                if child.find_parent(class_="yui-navset") is navset:
                    content = child
                    break

        titles: list[str] = []
        if nav is not None:
            titles = [
                re.sub(r"\s+", " ", li.get_text(" ", strip=True))
                for li in nav.find_all("li", recursive=False)
            ]
            nav.decompose()

        if content is not None:
            panels = [c for c in content.find_all(recursive=False) if isinstance(c, Tag)]
            for idx, panel in enumerate(panels):
                title = titles[idx] if idx < len(titles) else ""
                if title:
                    hdr = soup.new_tag("p")
                    hdr.string = f"【{title}】"
                    panel.insert_before(hdr)

    # Process .collapsible-block innermost-first.
    collapsibles = list(root.select(".collapsible-block"))
    for col in reversed(collapsibles):
        folded = col.find("div", class_="collapsible-block-folded", recursive=False)
        if folded is None:
            folded = col.select_one(".collapsible-block-folded")
        unfolded_link = col.select_one(".collapsible-block-unfolded-link")
        content = col.select_one(".collapsible-block-content")

        fold_label = ""
        if folded is not None:
            fold_label = clean_collapsible_label(folded.get_text(" ", strip=True))

        if unfolded_link is not None:
            unfolded_link.decompose()

        has_content = content is not None and bool(
            re.sub(r"\s+", "", content.get_text())
        )
        if not has_content:
            col.decompose()
            continue

        if folded is not None:
            if len(fold_label) >= 2 and fold_label.lower() not in GENERIC_COLLAPSE_LABELS:
                hdr = soup.new_tag("p")
                hdr.string = f"【{fold_label}】"
                folded.replace_with(hdr)
            else:
                folded.decompose()

        unfolded = col.select_one(".collapsible-block-unfolded")
        if unfolded is not None and "style" in unfolded.attrs:
            del unfolded.attrs["style"]

    # Normalize footnote markers and footnote footer.
    for sup in root.select("sup.footnoteref"):
        txt = sup.get_text(strip=True)
        if txt:
            sup.string = f"[{txt}]"

    for ff in root.select(".footnotes-footer"):
        title_el = ff.select_one(".title")
        if title_el is not None:
            title_el.name = "p"
            title_el.string = "【注释】"
        for item in ff.select(".footnote-footer"):
            # Convert leading <a>N</a>. text -> [N] text
            first_a = item.find("a", recursive=False)
            if first_a is not None:
                num = first_a.get_text(strip=True)
                nxt = first_a.next_sibling
                if isinstance(nxt, NavigableString):
                    s = str(nxt).lstrip()
                    if s.startswith("."):
                        nxt.replace_with(s[1:].lstrip())
                first_a.replace_with(NavigableString(f"[{num}] "))


def _append_inline(chunks: list[str], piece: str) -> None:
    if piece:
        chunks.append(piece)


def _node_to_chunks(node: Any, in_pre: bool = False) -> list[str]:
    if isinstance(node, Comment):
        return []
    if isinstance(node, NavigableString):
        text = str(node).replace("\xa0", " ")
        if in_pre:
            return [text]
        collapsed = re.sub(r"[ \t\r\n\f\v]+", " ", text)
        return [collapsed]

    if not isinstance(node, Tag):
        return []

    name = node.name.lower()
    if name in ("script", "style", "noscript", "template"):
        return []
    if name == "br":
        return ["\n"]
    if name == "hr":
        return ["\n\n---\n\n"]
    if name == "rp":
        return [node.get_text()]
    if name == "rt":
        txt = node.get_text(strip=True)
        # If sibling <rp> isn't present, wrap ruby annotation cleanly
        if node.parent and not node.parent.find("rp"):
            return [f"({txt})"] if txt else []
        return [txt]

    if name == "tr":
        cells = []
        for cell in node.find_all(["th", "td"], recursive=False):
            c_txt = serialize_node(cell).strip()
            c_txt = re.sub(r"\n+", " ", c_txt)
            if c_txt:
                cells.append(c_txt)
        if not cells:
            return []
        return ["\n", " | ".join(cells), "\n"]

    child_in_pre = in_pre or (name == "pre")
    parts: list[str] = []
    for child in node.children:
        for ch in _node_to_chunks(child, in_pre=child_in_pre):
            _append_inline(parts, ch)

    inner = "".join(parts)
    if name in BLOCK_TAGS:
        stripped = inner.strip(" \t")
        if not stripped:
            return []
        sep = "\n\n" if name in ("p", "blockquote", "h1", "h2", "h3", "h4", "h5", "h6", "table") else "\n"
        return [sep, stripped, sep]
    return [inner]


def serialize_node(root: Tag) -> str:
    raw = "".join(_node_to_chunks(root))
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in raw.splitlines()]
    text = "\n".join(lines)
    text = re.sub(r"(?:\n\s*---\s*){2,}(?=\n|$)", "\n\n---", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


CREDIT_NOISE_RE = re.compile(
    r"(?:我的作者页|该作者的更多作品|该作者的其他作品|更多作品|作者页|人事页|人事档案|进入|查看|见此|原文|发布日期|发布时间|图片来源|图源|如果您喜欢|如果喜欢|欢迎来|灵感来源|永远感激|感谢|遵守CC|CC-BY|哈哈|喵喵|评分|讨论区|注\s*[：:]|备注|https?://|[|。！!；;])"
)
CREDIT_BAD_TOKEN_RE = re.compile(
    r"(讨论区|评分|虐待|提示|协议|作品|见此|此处|这里|在此|链接|图片|版权|简介|说明|无标题)"
)


def clean_username(raw: str) -> str:
    name = raw.strip().lstrip("*").strip()
    if not name or name.lower() == "(user deleted)":
        return ""
    return name


def dedup_join_authors(names: list[str]) -> str:
    seen: set[str] = set()
    ordered: list[str] = []
    for raw in names:
        cleaned = re.sub(r"\s+", " ", raw).strip()
        if not cleaned:
            continue
        key = cleaned.lower()
        if key not in seen:
            seen.add(key)
            ordered.append(cleaned)
    return "/".join(ordered)


def _split_credit_names(raw_segment: str) -> list[str]:
    seg = raw_segment.replace("\xa0", " ").replace("\u200e", "").strip()
    seg = re.sub(r"does not match any existing user name.*$", "", seg, flags=re.IGNORECASE).strip()
    m_cut = CREDIT_NOISE_RE.search(seg)
    if m_cut:
        seg = seg[: m_cut.start()].strip()
    parts = re.split(r"[、&＆]|\s+和\s+|\s*\+\s*|[,，/]", seg)
    out: list[str] = []
    for p in parts:
        p = p.strip(" \t\"'“”‘’()（）[]【】<>《》:：-—")
        if p.startswith("#"):
            p = p[1:].strip()
        p = re.sub(r"\s+", " ", p).strip()
        if not p or len(p) > 45:
            continue
        if CREDIT_BAD_TOKEN_RE.search(p):
            continue
        if p.lower() in ("(user deleted)", "user deleted", "none", "n/a", "未知", "佚名"):
            continue
        out.append(p)
    return out


def extract_credit_view_info(soup: BeautifulSoup) -> tuple[list[str], list[str]]:
    """Extract explicit author/translator hints from #u-credit-view before stripping it."""
    cv = soup.select_one("#u-credit-view")
    if cv is None:
        return ([], [])
    cv_copy = BeautifulSoup(str(cv), "lxml")
    for rem in cv_copy.select(
        ".page-rate-widget-box, .creditRate, .rate-box-with-credit-button, .creditBottomRate, script, style"
    ):
        rem.decompose()
    for br in cv_copy.find_all("br"):
        br.replace_with(NavigableString("\n"))
    for blk in cv_copy.find_all(["p", "div", "li"]):
        blk.append(NavigableString("\n"))

    raw_text = cv_copy.get_text(" ", strip=False)
    authors: list[str] = []
    translators: list[str] = []

    for line in raw_text.splitlines():
        line = re.sub(r"[ \t\u200e]+", " ", line).strip()
        if not line:
            continue

        # Check translator label
        m_tr = re.search(r"(?:译者|翻译)\s*[：:]\s*(.+)$", line)
        if m_tr:
            translators.extend(_split_credit_names(m_tr.group(1)))

        # Check author label (stop before translator/date/image fields on the same line)
        line_for_au = re.split(r"(?:译者|翻译)\s*[：:]", line, maxsplit=1)[0]
        m_au = re.search(r"(?:原作者|作者|Author)\s*[：:]\s*(.+)$", line_for_au, re.IGNORECASE)
        if m_au:
            authors.extend(_split_credit_names(m_au.group(1)))
            continue

        m_by = re.search(r"(?:^|[\s|【「《])By\s+(.+)$", line_for_au)
        if m_by:
            authors.extend(_split_credit_names(m_by.group(1)))

    return (authors, translators)


def load_index_author_map(zr: ZimReader, slug: str) -> dict[str, str]:
    """Parse wanderers:the-index-cn or wanderers:the-index into {base_slug: raw_author}."""
    idx = zr.find_prefix("C", WIKIDOT_PREFIX + slug)
    if idx >= zr.article_cnt:
        return {}
    entry = zr.read_entry(idx)
    if entry[4] != WIKIDOT_PREFIX + slug or not entry[1].startswith("text/html"):
        return {}
    raw_html = zr.read_blob(entry[2], entry[3]).decode("utf-8", "replace")
    soup = BeautifulSoup(raw_html, "lxml")
    mapping: dict[str, str] = {}
    for a in soup.select("#page-content a.book"):
        href = unquote(a.get("__wb_orig_href") or a.get("href") or "").lstrip("/")
        au = a.select_one("span.author")
        author = au.get_text(" ", strip=True) if au else ""
        if href and author:
            mapping[href] = author
    return mapping


def load_attribution_map(zr: ZimReader, slug: str) -> dict[str, list[str]]:
    """Parse attribution-metadata or attribution-metadata-translation into {base_slug: [user, ...]}."""
    idx = zr.find_prefix("C", WIKIDOT_PREFIX + slug)
    if idx >= zr.article_cnt:
        return {}
    entry = zr.read_entry(idx)
    if entry[4] != WIKIDOT_PREFIX + slug or not entry[1].startswith("text/html"):
        return {}
    raw_html = zr.read_blob(entry[2], entry[3]).decode("utf-8", "replace")
    soup = BeautifulSoup(raw_html, "lxml")
    mapping: dict[str, list[str]] = defaultdict(list)
    for tr in soup.select("#page-content tr"):
        tds = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
        if len(tds) >= 3 and tds[0].startswith("wanderers:"):
            mapping[tds[0]].append(tds[1])
    return dict(mapping)


def resolve_attribution(
    base_slug: str,
    tags: list[str],
    credit_authors: list[str],
    credit_translators: list[str],
    cn_index_map: dict[str, str],
    tr_index_map: dict[str, str],
    att_cn_map: dict[str, list[str]],
    att_tr_map: dict[str, list[str]],
) -> tuple[str, str, str, str]:
    """Resolve (is_original, author, translator, author_source) for a base page."""
    is_original = (
        "原创"
        if ("原创" in tags or base_slug in cn_index_map or base_slug in att_cn_map)
        else "翻译"
    )

    if is_original == "原创":
        raw_idx = cn_index_map.get(base_slug, "")
        idx_u = clean_username(raw_idx)
        att_list = [clean_username(x) for x in att_cn_map.get(base_slug, []) if clean_username(x)]

        if att_list:
            if (
                "合著" in tags
                and len(att_list) == 1
                and idx_u
                and idx_u.lower() != att_list[0].lower()
            ):
                authors = [idx_u, att_list[0]]
                source = "the-index-cn+attribution-metadata"
            else:
                authors = att_list
                source = "attribution-metadata"
        elif idx_u:
            authors = [idx_u]
            source = "the-index-cn"
        elif credit_authors:
            authors = credit_authors
            source = "credit-view"
        else:
            authors = []
            source = "user_deleted" if raw_idx.strip().lower() == "(user deleted)" else "unknown"
        translators: list[str] = []
    else:
        raw_idx_t = tr_index_map.get(base_slug, "")
        idx_t = clean_username(raw_idx_t)
        att_t = [clean_username(x) for x in att_tr_map.get(base_slug, []) if clean_username(x)]

        if att_t:
            translators = att_t
            source = "attribution-metadata-translation"
        elif idx_t:
            translators = [idx_t]
            source = "the-index"
        elif credit_translators:
            translators = credit_translators
            source = "credit-view"
        else:
            translators = []
            source = "user_deleted" if raw_idx_t.strip().lower() == "(user deleted)" else "unknown"

        authors = list(credit_authors) if credit_authors else []
        if authors:
            source = "credit-view" if source in ("unknown", "user_deleted", "credit-view") else f"{source}+credit-view"

    return (
        is_original,
        dedup_join_authors(authors),
        dedup_join_authors(translators),
        source,
    )


def extract_page_metrics_and_text(
    raw_html: str, zim_title: str
) -> dict[str, Any]:
    soup = BeautifulSoup(raw_html, "lxml")
    pt_el = soup.select_one("#page-title")
    title = pt_el.get_text(" ", strip=True) if pt_el else ""
    if not title:
        title = re.sub(r"\s*-\s*(SCP基金会|被放逐者之图书馆)\s*$", "", zim_title).strip()

    tags = [a.get_text(strip=True) for a in soup.select(".page-tags a")]
    credit_authors, credit_translators = extract_credit_view_info(soup)
    pc = soup.select_one("#page-content")
    if pc is None:
        return {
            "title": title,
            "tags": tags,
            "credit_authors": credit_authors,
            "credit_translators": credit_translators,
            "text": "",
            "non_ws_chars": 0,
            "non_link_chars": 0,
            "link_count": 0,
            "has_html_app_code": False,
        }

    # Inspect .code blocks BEFORE decomposing so raw source highlights stay intact.
    html_app_flag = False
    code_to_remove: list[Tag] = []
    for code_el in pc.select(".code"):
        raw_code = code_el.get_text()
        if has_html_app_code(raw_code):
            html_app_flag = True
            code_to_remove.append(code_el)
        elif is_css_or_app_code(raw_code):
            code_to_remove.append(code_el)

    for col in pc.select(".collapsible-block"):
        folded = col.select_one(".collapsible-block-folded")
        if folded and SOURCE_COLLAPSE_RE.search(folded.get_text(" ", strip=True)):
            if col.select_one(".code") is not None:
                code_to_remove.append(col)

    for el in code_to_remove:
        if el.parent is not None:
            el.decompose()

    for sel in BOILERPLATE_SELECTORS:
        for el in pc.select(sel):
            el.decompose()

    prepare_tabs_and_collapsibles(soup, pc)

    # Measure link vs non-link prose to spot pure TOC/index pages
    link_chars = sum(len(re.sub(r"\s+", "", a.get_text())) for a in pc.find_all("a"))
    link_count = len(pc.find_all("a"))

    text = serialize_node(pc)
    non_ws = len(re.sub(r"\s+", "", text))
    non_link_chars = max(0, non_ws - link_chars)

    return {
        "title": title,
        "tags": tags,
        "credit_authors": credit_authors,
        "credit_translators": credit_translators,
        "text": text,
        "non_ws_chars": non_ws,
        "non_link_chars": non_link_chars,
        "link_count": link_count,
        "has_html_app_code": html_app_flag,
    }


def extract_text_from_wdfiles_iframes(blobs: list[str]) -> tuple[bool, str]:
    """Inspect wdfiles local--html blobs; reject interactive/canvas apps, extract pure text-toggle prose."""
    texts: list[str] = []
    total_non_ws = 0
    for html_blob in blobs:
        bs = BeautifulSoup(html_blob, "lxml")
        if bs.find("canvas") is not None:
            return (True, "")
        for sc in bs.find_all("script"):
            st = sc.get_text() or ""
            if "requestAnimationFrame" in st:
                return (True, "")
        for rem in bs.select("script, style, noscript, template, input, button, select, textarea, iframe"):
            rem.decompose()

        body = bs.body if bs.body is not None else bs

        # Paired Classical/Vernacular toggle pattern (biography-of-youmodu, qidanji)
        classical_nodes = body.select(".classical, .c")
        trans_nodes = body.select(".translation, .v")
        if classical_nodes and trans_nodes:
            c_parts = [serialize_node(n) for n in classical_nodes]
            v_parts = [serialize_node(n) for n in trans_nodes]
            c_txt = "\n\n".join(p for p in c_parts if p)
            v_txt = "\n\n".join(p for p in v_parts if p)
            combined = ""
            if c_txt:
                combined += f"【文言版】\n\n{c_txt}"
            if v_txt:
                combined += ("\n\n" if combined else "") + f"【白话版】\n\n{v_txt}"
            combined = combined.strip()
            total_non_ws += len(re.sub(r"\s+", "", combined))
            if combined:
                texts.append(combined)
            continue

        # Touch-switch / line-span pattern (three-poems-of-the-day-at-today)
        for sp in body.select("span.touch-switch, span.static-line"):
            sp.name = "p"

        txt = serialize_node(body)
        total_non_ws += len(re.sub(r"\s+", "", txt))
        if txt:
            texts.append(txt)

    if total_non_ws < 150:
        return (True, "")
    return (False, "\n\n---\n\n".join(texts))


def strip_adult_gate_notice(text: str) -> str:
    cleaned = re.sub(
        r"成人内容|本文包含成人内容[，,]?可能并不适合所有读者[。.]?|如果你已年满\s*18\s*周岁并愿意阅读相关内容[，,]?点击(?:\s*这里)+\s*继续[。.]?",
        "",
        text,
    )
    return re.sub(r"\s+", "", cleaned)


def make_safe_filename(
    title: str,
    author: str,
    translator: str,
    base_slug: str,
    max_len: int = 150,
) -> str:
    slug_part = base_slug
    if slug_part.startswith("wanderers:"):
        slug_part = slug_part[len("wanderers:") :]
    slug_part = slug_part.replace(":", "-").replace("/", "-")
    slug_part = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", slug_part).strip(" .")
    if not slug_part:
        slug_part = "untitled"

    raw_author = author if author else (f"译-{translator}" if translator else "佚名")
    # Use full-width slash in filenames for co-authors so Windows paths remain valid
    safe_author = raw_author.replace("/", "／")
    safe_author = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", safe_author)
    safe_author = re.sub(r"\s+", " ", safe_author).strip(" .")
    if not safe_author:
        safe_author = "佚名"
    if len(safe_author) > 50:
        safe_author = safe_author[:50].rstrip(" .／") or "佚名"

    safe_title = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", title)
    safe_title = re.sub(r"\s+", " ", safe_title).strip(" .")
    if not safe_title:
        safe_title = "untitled"

    # Reserve length for _{author}_{slug}.txt
    budget = max_len - len(safe_author) - len(slug_part) - 6
    if budget < 8:
        max_au = max(6, max_len - len(slug_part) - 14)
        if len(safe_author) > max_au:
            safe_author = safe_author[:max_au].rstrip(" .／") or "佚名"
        budget = max_len - len(safe_author) - len(slug_part) - 6
    if budget < 8:
        slug_part = slug_part[: max(8, max_len - len(safe_author) - 14)]
        budget = max_len - len(safe_author) - len(slug_part) - 6
    if len(safe_title) > budget:
        safe_title = safe_title[:budget].rstrip(" .")
    return f"{safe_title}_{safe_author}_{slug_part}.txt"


def extract_all(
    zim_path: Path = DEFAULT_ZIM_PATH,
    out_dir: Path = DEFAULT_OUT_DIR,
    report_json: Path = DEFAULT_REPORT_JSON,
    report_csv: Path = DEFAULT_REPORT_CSV,
) -> dict[str, Any]:
    if not zim_path.exists():
        raise FileNotFoundError(f"ZIM archive not found: {zim_path}")

    staging_dir = out_dir.parent / f"{out_dir.name}.staging"
    if staging_dir.exists():
        shutil.rmtree(staging_dir)
    staging_dir.mkdir(parents=True, exist_ok=True)
    index_entries: dict[str, dict[str, Any]] = {}

    try:
        with ZimReader(zim_path) as zr:
            # 0. Load sitewide index & attribution override tables
            cn_index_map = load_index_author_map(zr, "wanderers:the-index-cn")
            tr_index_map = load_index_author_map(zr, "wanderers:the-index")
            att_cn_map = load_attribution_map(zr, "attribution-metadata")
            att_tr_map = load_attribution_map(zr, "attribution-metadata-translation")

            # 1. Collect all wanderers: HTML pages grouped by base slug
            groups: dict[str, list[tuple[str, tuple[Any, ...]]]] = defaultdict(list)
            total_wanderers_entries = 0
            redirect_entries = 0
            ws = zr.find_prefix("C", WANDERERS_PREFIX)
            i = ws
            while i < zr.article_cnt:
                entry = zr.read_entry(i)
                url = entry[4]
                if not url.startswith(WANDERERS_PREFIX):
                    break
                total_wanderers_entries += 1
                if entry[1].startswith("text/html"):
                    slug = url[len(WIKIDOT_PREFIX) :]
                    base_slug = slug.split("/")[0]
                    groups[base_slug].append((slug, entry))
                elif entry[1] == "REDIRECT":
                    redirect_entries += 1
                i += 1

            # 2. Preload wdfiles local--html/wanderers: blobs
            wd_blobs: dict[str, list[str]] = defaultdict(list)
            j = zr.find_prefix("C", WDFILES_HTML_PREFIX)
            while j < zr.article_cnt:
                entry = zr.read_entry(j)
                url = entry[4]
                if not url.startswith(WDFILES_HTML_PREFIX):
                    break
                if entry[1].startswith("text/html") and entry[2] is not None and entry[3] is not None:
                    rest = url[len(WDFILES_HTML_PREFIX) :]
                    w_slug = "wanderers:" + rest.split("/")[0]
                    blob_html = zr.read_blob(entry[2], entry[3]).decode("utf-8", "replace")
                    wd_blobs[w_slug].append(blob_html)
                j += 1

            records: list[dict[str, Any]] = []
            status_counts: Counter[str] = Counter()
            reason_counts: Counter[str] = Counter()
            used_filenames: set[str] = set()
            total_subpages_processed = 0

            for base_slug in sorted(groups.keys()):
                items = sorted(groups[base_slug], key=lambda item: subpage_sort_key(item[0]))
                total_subpages_processed += max(0, len(items) - 1)
                try:
                    page_results: list[tuple[str, dict[str, Any]]] = []
                    for s_slug, entry in items:
                        raw_html = zr.read_blob(entry[2], entry[3]).decode("utf-8", "replace")
                        res = extract_page_metrics_and_text(raw_html, entry[5])
                        page_results.append((s_slug, res))

                    base_res = page_results[0][1]
                    title = base_res["title"] or base_slug
                    tags = base_res["tags"]
                    is_original, author, translator, author_source = resolve_attribution(
                        base_slug=base_slug,
                        tags=tags,
                        credit_authors=base_res["credit_authors"],
                        credit_translators=base_res["credit_translators"],
                        cn_index_map=cn_index_map,
                        tr_index_map=tr_index_map,
                        att_cn_map=att_cn_map,
                        att_tr_map=att_tr_map,
                    )
                    ifr_blobs = wd_blobs.get(base_slug, [])
                    ifr_count = len(ifr_blobs)

                    # Deduplicate identical subpage bodies (e.g. /offset/0 == base)
                    merged_bodies: list[str] = []
                    seen_bodies: set[str] = set()
                    merged_subpages: list[str] = []
                    any_html_app_code = False
                    total_link_count = 0
                    total_non_link_chars = 0

                    for s_slug, res in page_results:
                        any_html_app_code = any_html_app_code or res["has_html_app_code"]
                        total_link_count += res["link_count"]
                        total_non_link_chars += res["non_link_chars"]
                        body = res["text"]
                        if body and body.strip("- \n\t"):
                            norm = re.sub(r"\s+", "", body)
                            if norm and norm not in seen_bodies:
                                seen_bodies.add(norm)
                                merged_bodies.append(body)
                        if "/" in s_slug:
                            merged_subpages.append(s_slug)

                    static_text = "\n\n---\n\n".join(merged_bodies).strip()
                    static_text = re.sub(r"(?:\n\s*---\s*){2,}(?=\n|$)", "\n\n---", static_text)
                    static_text = re.sub(r"\n{3,}", "\n\n", static_text)
                    static_non_ws = len(re.sub(r"\s+", "", static_text))

                    status = "kept"
                    reason = "article"
                    final_text = static_text

                    # Rule A: Non-article URLs and tags
                    if (
                        base_slug == "wanderers:_template"
                        or base_slug.startswith("wanderers:component:")
                        or base_slug.startswith("wanderers:shelf:")
                    ):
                        status = "skipped_non_article"
                        reason = "system_component_or_shelf_url"
                    elif any(t in NON_ARTICLE_TAGS for t in tags):
                        matched = sorted(t for t in tags if t in NON_ARTICLE_TAGS)
                        status = "skipped_non_article"
                        reason = "non_article_tag:" + ",".join(matched)
                    # Rule D1: Adult age-gate stub only
                    elif (
                        "掩藏页" in tags or "本文包含成人内容，可能并不适合所有读者" in static_text
                    ) and len(strip_adult_gate_notice(static_text)) < 80:
                        status = "skipped_empty"
                        reason = "adult_gate_stub_only"
                    # Rule C1: Embedded HTML/JS interactive app in .code with minimal prose
                    elif any_html_app_code and static_non_ws < 200:
                        status = "skipped_interactive"
                        reason = "interactive_html_app_code_dominant"
                    # Rule C2: wdfiles local--html embeds with minimal static prose
                    elif ifr_count > 0 and static_non_ws < 150:
                        is_interactive, ifr_text = extract_text_from_wdfiles_iframes(ifr_blobs)
                        if is_interactive:
                            status = "skipped_interactive"
                            reason = "interactive_iframe_minimal_text"
                        else:
                            # Keep clean static header (dropping switch hint) + recovered iframe prose
                            cleaned_intro = re.sub(
                                r"点击各段落可切换文言/白话版本", "", static_text
                            ).strip()
                            if len(re.sub(r"\s+", "", cleaned_intro)) >= 10:
                                final_text = f"{cleaned_intro}\n\n---\n\n{ifr_text}"
                            else:
                                final_text = ifr_text
                            reason = "article_text_recovered_from_iframe"
                    # Rule A2: Link-directory / TOC-only stub
                    elif (
                        total_non_link_chars < 80
                        and total_link_count >= 5
                        and static_non_ws < 350
                    ):
                        status = "skipped_non_article"
                        reason = "link_index_or_toc_stub"
                    # Rule D2: Empty / image-only stub
                    elif static_non_ws < 15:
                        status = "skipped_empty"
                        reason = "empty_or_image_only"

                    final_chars = len(re.sub(r"\s+", "", final_text)) if status == "kept" else static_non_ws
                    out_file = ""

                    if status == "kept":
                        fname = make_safe_filename(title, author, translator, base_slug)
                        if fname in used_filenames:
                            stem, ext = os.path.splitext(fname)
                            n = 2
                            while f"{stem}_{n}{ext}" in used_filenames:
                                n += 1
                            fname = f"{stem}_{n}{ext}"
                        used_filenames.add(fname)
                        out_path = staging_dir / fname
                        content = f"{title}\n\n{final_text}\n"
                        out_path.write_text(content, encoding="utf-8", newline="\n")
                        out_file = fname
                        display_author = author if author else (f"译-{translator}" if translator else "佚名")
                        index_entries[fname] = {
                            "base_slug": base_slug,
                            "slug": base_slug.removeprefix("wanderers:"),
                            "title": title,
                            "author": author,
                            "translator": translator,
                            "display_author": display_author,
                            "is_original": is_original,
                        }
                except Exception as exc:
                    title = base_slug
                    is_original = False
                    author = ""
                    translator = ""
                    author_source = "error"
                    status = "error"
                    reason = f"exception:{type(exc).__name__}:{exc}"
                    tags = []
                    final_chars = 0
                    ifr_count = 0
                    merged_subpages = []
                    out_file = ""
                    print(f"[WARN] Failed extracting {base_slug}: {exc}")

                status_counts[status] += 1
                reason_counts[reason] += 1
                records.append(
                    {
                        "base_slug": base_slug,
                        "title": title,
                        "is_original": is_original,
                        "author": author,
                        "translator": translator,
                        "author_source": author_source,
                        "status": status,
                        "reason": reason,
                        "tags": tags,
                        "char_count": final_chars,
                        "iframe_count": ifr_count,
                        "merged_subpages": merged_subpages,
                        "output_file": out_file,
                    }
                )

        (staging_dir / "index.json").write_text(
            json.dumps(index_entries, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    except Exception:
        shutil.rmtree(staging_dir, ignore_errors=True)
        raise

    # Atomic swap of staging_dir -> out_dir only after full extraction succeeds!
    backup_dir = out_dir.parent / f"{out_dir.name}.old"
    if backup_dir.exists():
        shutil.rmtree(backup_dir)
    if out_dir.exists():
        os.replace(out_dir, backup_dir)
    os.replace(staging_dir, out_dir)
    if backup_dir.exists():
        shutil.rmtree(backup_dir, ignore_errors=True)

    kept_records = [r for r in records if r["status"] == "kept"]
    author_stats = {
        "kept_total": len(kept_records),
        "with_author": sum(1 for r in kept_records if r["author"]),
        "with_translator_only": sum(
            1 for r in kept_records if not r["author"] and r["translator"]
        ),
        "multi_author": sum(1 for r in kept_records if "/" in r["author"]),
        "anonymous_or_deleted": sum(
            1 for r in kept_records if not r["author"] and not r["translator"]
        ),
        "by_is_original": dict(Counter(r["is_original"] for r in kept_records)),
        "by_author_source": dict(
            Counter(r["author_source"] for r in kept_records).most_common()
        ),
    }

    summary = {
        "zim_path": str(zim_path),
        "out_dir": str(out_dir),
        "total_wanderers_entries": total_wanderers_entries,
        "redirect_entries": redirect_entries,
        "base_pages": len(records),
        "subpages_merged_count": total_subpages_processed,
        "status_counts": dict(status_counts),
        "reason_counts": dict(reason_counts.most_common()),
        "author_stats": author_stats,
    }

    tmp_json = report_json.with_suffix(".json.tmp")
    tmp_json.write_text(
        json.dumps({"summary": summary, "pages": records}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    os.replace(tmp_json, report_json)

    tmp_csv = report_csv.with_suffix(".csv.tmp")
    with open(tmp_csv, "w", encoding="utf-8-sig", newline="") as cf:
        writer = csv.DictWriter(
            cf,
            fieldnames=[
                "base_slug",
                "title",
                "is_original",
                "author",
                "translator",
                "author_source",
                "status",
                "reason",
                "tags",
                "char_count",
                "iframe_count",
                "merged_subpages",
                "output_file",
            ],
        )
        writer.writeheader()
        for r in records:
            row = dict(r)
            row["tags"] = "|".join(r["tags"])
            row["merged_subpages"] = "|".join(r["merged_subpages"])
            writer.writerow(row)
    os.replace(tmp_csv, report_csv)

    return summary


if __name__ == "__main__":
    summary = extract_all()
    print(json.dumps(summary, ensure_ascii=False, indent=2))
