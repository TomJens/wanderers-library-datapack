"""Pure-Python Minecraft Java Edition NBT binary encoder & decoder.

Implements the official big-endian NBT specification (gzipped for .nbt structure files)
including Java Modified UTF-8 string encoding so non-ASCII text (e.g. Chinese lore books)
reads cleanly in Minecraft Java Edition 1.20.1.
"""

from __future__ import annotations

import gzip
import io
import struct
from dataclasses import dataclass
from pathlib import Path
from typing import Any, BinaryIO

TAG_END = 0
TAG_BYTE = 1
TAG_SHORT = 2
TAG_INT = 3
TAG_LONG = 4
TAG_FLOAT = 5
TAG_DOUBLE = 6
TAG_BYTE_ARRAY = 7
TAG_STRING = 8
TAG_LIST = 9
TAG_COMPOUND = 10
TAG_INT_ARRAY = 11
TAG_LONG_ARRAY = 12


@dataclass(frozen=True)
class Tag:
    tag_id: int
    value: Any


def Byte(v: int) -> Tag:
    return Tag(TAG_BYTE, int(v))


def Short(v: int) -> Tag:
    return Tag(TAG_SHORT, int(v))


def Int(v: int) -> Tag:
    return Tag(TAG_INT, int(v))


def Long(v: int) -> Tag:
    return Tag(TAG_LONG, int(v))


def Float(v: float) -> Tag:
    return Tag(TAG_FLOAT, float(v))


def Double(v: float) -> Tag:
    return Tag(TAG_DOUBLE, float(v))


def ByteArray(values: list[int] | bytes) -> Tag:
    return Tag(TAG_BYTE_ARRAY, bytes(values))


def String(v: str) -> Tag:
    return Tag(TAG_STRING, str(v))


def List(elem_type: int, items: list[Tag]) -> Tag:
    for item in items:
        if item.tag_id != elem_type:
            raise TypeError(f"List expects tag_id={elem_type}, got {item.tag_id}")
    return Tag(TAG_LIST, (elem_type, list(items)))


def Compound(fields: dict[str, Tag]) -> Tag:
    return Tag(TAG_COMPOUND, dict(fields))


def IntArray(values: list[int]) -> Tag:
    return Tag(TAG_INT_ARRAY, [int(x) for x in values])


def LongArray(values: list[int]) -> Tag:
    return Tag(TAG_LONG_ARRAY, [int(x) for x in values])


def encode_mutf8(text: str) -> bytes:
    """Encode Python str to Java Modified UTF-8 (DataOutput.writeUTF)."""
    out = bytearray()
    for ch in text:
        cp = ord(ch)
        if cp == 0:
            out.extend((0xC0, 0x80))
        elif cp <= 0x7F:
            out.append(cp)
        elif cp <= 0x7FF:
            out.append(0xC0 | ((cp >> 6) & 0x1F))
            out.append(0x80 | (cp & 0x3F))
        elif cp <= 0xFFFF:
            out.append(0xE0 | ((cp >> 12) & 0x0F))
            out.append(0x80 | ((cp >> 6) & 0x3F))
            out.append(0x80 | (cp & 0x3F))
        else:
            # Surrogate pair encoded as two 3-byte sequences in Modified UTF-8
            cp -= 0x10000
            hi = 0xD800 | (cp >> 10)
            lo = 0xDC00 | (cp & 0x3FF)
            for s in (hi, lo):
                out.append(0xE0 | ((s >> 12) & 0x0F))
                out.append(0x80 | ((s >> 6) & 0x3F))
                out.append(0x80 | (s & 0x3F))
    return bytes(out)


def decode_mutf8(raw: bytes) -> str:
    """Decode Java Modified UTF-8 bytes to Python str."""
    chars: list[int] = []
    i = 0
    n = len(raw)
    while i < n:
        b = raw[i]
        if b < 0x80:
            chars.append(b)
            i += 1
        elif (b & 0xE0) == 0xC0:
            b2 = raw[i + 1]
            chars.append(((b & 0x1F) << 6) | (b2 & 0x3F))
            i += 2
        elif (b & 0xF0) == 0xE0:
            b2 = raw[i + 1]
            b3 = raw[i + 2]
            cp = ((b & 0x0F) << 12) | ((b2 & 0x3F) << 6) | (b3 & 0x3F)
            if 0xD800 <= cp <= 0xDBFF and i + 5 < n and (raw[i + 3] & 0xF0) == 0xE0:
                b4, b5, b6 = raw[i + 3], raw[i + 4], raw[i + 5]
                lo = ((b4 & 0x0F) << 12) | ((b5 & 0x3F) << 6) | (b6 & 0x3F)
                if 0xDC00 <= lo <= 0xDFFF:
                    chars.append(0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00))
                    i += 6
                    continue
            chars.append(cp)
            i += 3
        else:
            raise ValueError(f"Invalid Modified UTF-8 byte 0x{b:02x} at offset {i}")
    return "".join(chr(c) for c in chars)


def _write_string(buf: BinaryIO, text: str) -> None:
    encoded = encode_mutf8(text)
    if len(encoded) > 0xFFFF:
        raise ValueError(f"NBT string exceeds 65535 bytes: {len(encoded)}")
    buf.write(struct.pack(">H", len(encoded)))
    buf.write(encoded)


def _write_payload(buf: BinaryIO, tag: Tag) -> None:
    tid = tag.tag_id
    val = tag.value
    if tid == TAG_BYTE:
        buf.write(struct.pack(">b", val))
    elif tid == TAG_SHORT:
        buf.write(struct.pack(">h", val))
    elif tid == TAG_INT:
        buf.write(struct.pack(">i", val))
    elif tid == TAG_LONG:
        buf.write(struct.pack(">q", val))
    elif tid == TAG_FLOAT:
        buf.write(struct.pack(">f", val))
    elif tid == TAG_DOUBLE:
        buf.write(struct.pack(">d", val))
    elif tid == TAG_BYTE_ARRAY:
        buf.write(struct.pack(">i", len(val)))
        buf.write(val)
    elif tid == TAG_STRING:
        _write_string(buf, val)
    elif tid == TAG_LIST:
        elem_type, items = val
        if not items:
            buf.write(struct.pack(">bi", elem_type if elem_type != TAG_END else TAG_END, 0))
        else:
            buf.write(struct.pack(">bi", elem_type, len(items)))
            for item in items:
                _write_payload(buf, item)
    elif tid == TAG_COMPOUND:
        for k, v in val.items():
            buf.write(struct.pack(">b", v.tag_id))
            _write_string(buf, k)
            _write_payload(buf, v)
        buf.write(b"\x00")
    elif tid == TAG_INT_ARRAY:
        buf.write(struct.pack(">i", len(val)))
        if val:
            buf.write(struct.pack(f">{len(val)}i", *val))
    elif tid == TAG_LONG_ARRAY:
        buf.write(struct.pack(">i", len(val)))
        if val:
            buf.write(struct.pack(f">{len(val)}q", *val))
    else:
        raise ValueError(f"Unknown NBT tag_id: {tid}")


def dumps_nbt(root: Tag, root_name: str = "", compress: bool = True) -> bytes:
    if root.tag_id != TAG_COMPOUND:
        raise TypeError("Root NBT tag must be TAG_Compound")
    buf = io.BytesIO()
    buf.write(struct.pack(">b", TAG_COMPOUND))
    _write_string(buf, root_name)
    _write_payload(buf, root)
    raw = buf.getvalue()
    return gzip.compress(raw, mtime=0) if compress else raw


def write_nbt(path: str | Path, root: Tag, root_name: str = "", compress: bool = True) -> None:
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(dumps_nbt(root, root_name=root_name, compress=compress))


def _read_exact(buf: BinaryIO, n: int) -> bytes:
    data = buf.read(n)
    if len(data) != n:
        raise EOFError(f"Expected {n} bytes, got {len(data)}")
    return data


def _read_string(buf: BinaryIO) -> str:
    (length,) = struct.unpack(">H", _read_exact(buf, 2))
    return decode_mutf8(_read_exact(buf, length))


def _read_payload(buf: BinaryIO, tid: int) -> Tag:
    if tid == TAG_BYTE:
        return Tag(tid, struct.unpack(">b", _read_exact(buf, 1))[0])
    if tid == TAG_SHORT:
        return Tag(tid, struct.unpack(">h", _read_exact(buf, 2))[0])
    if tid == TAG_INT:
        return Tag(tid, struct.unpack(">i", _read_exact(buf, 4))[0])
    if tid == TAG_LONG:
        return Tag(tid, struct.unpack(">q", _read_exact(buf, 8))[0])
    if tid == TAG_FLOAT:
        return Tag(tid, struct.unpack(">f", _read_exact(buf, 4))[0])
    if tid == TAG_DOUBLE:
        return Tag(tid, struct.unpack(">d", _read_exact(buf, 8))[0])
    if tid == TAG_BYTE_ARRAY:
        (length,) = struct.unpack(">i", _read_exact(buf, 4))
        return Tag(tid, _read_exact(buf, length))
    if tid == TAG_STRING:
        return Tag(tid, _read_string(buf))
    if tid == TAG_LIST:
        elem_type, length = struct.unpack(">bi", _read_exact(buf, 5))
        items = [_read_payload(buf, elem_type) for _ in range(length)]
        return Tag(tid, (elem_type, items))
    if tid == TAG_COMPOUND:
        fields: dict[str, Tag] = {}
        while True:
            (sub_tid,) = struct.unpack(">b", _read_exact(buf, 1))
            if sub_tid == TAG_END:
                break
            name = _read_string(buf)
            fields[name] = _read_payload(buf, sub_tid)
        return Tag(tid, fields)
    if tid == TAG_INT_ARRAY:
        (length,) = struct.unpack(">i", _read_exact(buf, 4))
        vals = list(struct.unpack(f">{length}i", _read_exact(buf, length * 4))) if length else []
        return Tag(tid, vals)
    if tid == TAG_LONG_ARRAY:
        (length,) = struct.unpack(">i", _read_exact(buf, 4))
        vals = list(struct.unpack(f">{length}q", _read_exact(buf, length * 8))) if length else []
        return Tag(tid, vals)
    raise ValueError(f"Unknown NBT tag_id: {tid}")


def loads_nbt(data: bytes) -> tuple[str, Tag]:
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    buf = io.BytesIO(data)
    (tid,) = struct.unpack(">b", _read_exact(buf, 1))
    if tid != TAG_COMPOUND:
        raise ValueError(f"Expected root TAG_Compound (10), got {tid}")
    root_name = _read_string(buf)
    root = _read_payload(buf, TAG_COMPOUND)
    return root_name, root


def read_nbt(path: str | Path) -> tuple[str, Tag]:
    return loads_nbt(Path(path).read_bytes())


def unwrap(tag: Tag) -> Any:
    """Convert Tag tree into plain Python structures for inspection/tests."""
    if tag.tag_id == TAG_COMPOUND:
        return {k: unwrap(v) for k, v in tag.value.items()}
    if tag.tag_id == TAG_LIST:
        _, items = tag.value
        return [unwrap(x) for x in items]
    return tag.value
