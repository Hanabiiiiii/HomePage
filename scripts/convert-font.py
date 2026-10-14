#!/usr/bin/env python3
"""Repack a TrueType/OpenType font into a WOFF 1.0 file.

WOFF 1.0 is the same font data with every table compressed with zlib,
so the glyphs, metrics and hinting are preserved bit for bit while the
file on the wire gets roughly 2x smaller. Every modern browser reads
WOFF; no font tooling (fontTools etc.) is required.

Usage (from the project root):

    python scripts/convert-font.py SOURCE.ttf DEST.woff

The script refuses to write a result it cannot verify: after building
the WOFF it decodes it back according to the specification and checks
that every table is byte identical to the source.
"""

from __future__ import annotations

import struct
import sys
import zlib
from pathlib import Path

WOFF_HEADER = ">4sIIHHIHHIIIII"
SFNT_ENTRY = ">4sIII"
WOFF_ENTRY = ">4sIIII"


def parse_sfnt(data: bytes):
    if len(data) < 12:
        raise ValueError("file is too small to be a font")

    flavor, num_tables = struct.unpack(">IH", data[:6])

    tables = []
    offset = 12

    for _ in range(num_tables):
        tag, checksum, table_offset, length = struct.unpack(
            SFNT_ENTRY, data[offset:offset + 16]
        )
        tables.append((tag, checksum, table_offset, length))
        offset += 16

    return flavor, tables


def table_bytes(data: bytes, offset: int, length: int) -> bytes:
    raw = data[offset:offset + length]

    if len(raw) != length:
        raise ValueError("table is truncated")

    return raw


def sfnt_checksum(raw: bytes) -> int:
    """The sfnt table checksum: sum of big endian uint32, wraps at 32 bits."""

    padded = raw + b"\x00" * ((-len(raw)) % 4)
    total = 0

    for index in range(0, len(padded), 4):
        (word,) = struct.unpack(">I", padded[index:index + 4])
        total = (total + word) & 0xFFFFFFFF

    return total


def build_woff(data: bytes) -> bytes:
    flavor, tables = parse_sfnt(data)

    # WOFF requires directory entries sorted by tag.
    ordered = sorted(tables, key=lambda item: item[0])

    if len({item[0] for item in ordered}) != len(ordered):
        raise ValueError("duplicate table tags")

    body = bytearray()
    directory = bytearray()
    data_offset = 44 + 20 * len(ordered)

    for tag, checksum, table_offset, length in ordered:
        raw = table_bytes(data, table_offset, length)

        compressed = zlib.compress(raw, 9)

        # The spec allows storing a table uncompressed when that is smaller.
        stored = compressed if len(compressed) < len(raw) else raw

        directory += struct.pack(
            WOFF_ENTRY, tag, data_offset + len(body), len(stored), length, checksum
        )

        body += stored
        body += b"\x00" * ((-len(stored)) % 4)

    total_sfnt_size = (
        12 + 16 * len(ordered)
        + sum((length + 3) // 4 * 4 for _, _, _, length in ordered)
    )

    major = minor = 0

    for tag, _checksum, table_offset, length in ordered:
        if tag == b"head":
            head = table_bytes(data, table_offset, length)
            major, minor = struct.unpack(">HH", head[4:8])

    header = struct.pack(
        WOFF_HEADER,
        b"wOFF",
        flavor,
        data_offset + len(body),
        len(ordered),
        0,
        total_sfnt_size,
        major,
        minor,
        0,
        0,
        0,
        0,
        0,
    )

    assert len(header) == 44

    return bytes(header + directory + body)


def verify(source: bytes, woff: bytes) -> None:
    """Decode the WOFF the way a browser must and compare every table."""

    (
        signature,
        flavor,
        length,
        num_tables,
        reserved,
        total_sfnt_size,
        _major,
        _minor,
        meta_offset,
        meta_length,
        _meta_orig,
        priv_offset,
        priv_length,
    ) = struct.unpack(WOFF_HEADER, woff[:44])

    if signature != b"wOFF":
        raise ValueError("bad WOFF signature")

    if length != len(woff):
        raise ValueError("header length does not match the file size")

    if reserved != 0 or meta_offset != 0 or meta_length != 0:
        raise ValueError("unexpected optional WOFF sections")

    if priv_offset != 0 or priv_length != 0:
        raise ValueError("unexpected private data section")

    source_flavor, source_tables = parse_sfnt(source)

    if flavor != source_flavor:
        raise ValueError("flavor mismatch")

    expected = {
        tag: table_bytes(source, offset, table_length)
        for tag, checksum, offset, table_length in source_tables
    }

    if total_sfnt_size != (
        12 + 16 * len(source_tables)
        + sum((length + 3) // 4 * 4 for _, _, _, length in source_tables)
    ):
        raise ValueError("totalSfntSize mismatch")

    if num_tables != len(expected):
        raise ValueError("table count mismatch")

    entries = []
    offset = 44

    for _ in range(num_tables):
        entries.append(struct.unpack(WOFF_ENTRY, woff[offset:offset + 20]))
        offset += 20

    tags = [entry[0] for entry in entries]

    if tags != sorted(tags):
        raise ValueError("directory is not sorted by tag")

    for tag, table_offset, comp_length, orig_length, checksum in entries:
        stored = woff[table_offset:table_offset + comp_length]

        if len(stored) != comp_length:
            raise ValueError(f"table {tag!r} is truncated")

        raw = zlib.decompress(stored) if comp_length < orig_length else stored

        if len(raw) != orig_length:
            raise ValueError(f"table {tag!r} has the wrong length")

        if raw != expected[tag]:
            raise ValueError(f"table {tag!r} content differs")

        # The stored checksum must describe the uncompressed table data.
        # head is checksummed as if checkSumAdjustment were zero.
        checked = raw[:8] + b"\x00\x00\x00\x00" + raw[12:] if tag == b"head" else raw

        if sfnt_checksum(checked) != checksum:
            raise ValueError(f"table {tag!r} checksum mismatch")


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2

    source_path = Path(argv[1])
    target_path = Path(argv[2])

    source = source_path.read_bytes()
    woff = build_woff(source)

    verify(source, woff)

    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_bytes(woff)

    print(
        "{source}: {before:.0f}KB -> {after:.0f}KB ({ratio:.0f}%), verified".format(
            source=source_path.name,
            before=len(source) / 1024,
            after=len(woff) / 1024,
            ratio=len(woff) / len(source) * 100,
        )
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
