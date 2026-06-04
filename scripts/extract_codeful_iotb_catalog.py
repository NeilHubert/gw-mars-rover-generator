#!/usr/bin/env python
"""Extract a compact IoTb block catalog from the local GeWu app.asar.

This is a refresh tool for `references/iotb_blocks_catalog.*`. The parser is
heuristic because the installed Electron bundle is webpacked JavaScript, but it
is good enough to recover block opcodes, display text, block type, common
arguments, menus, and Python generator coverage for the IoTb/物联板 extension.
"""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from pathlib import Path
from typing import Any


DEFAULT_ASAR = Path(r"C:\Program Files (x86)\codeful-desktop\resources\app.asar")


def read_asar_header(asar: Path) -> tuple[dict[str, Any], int]:
    with asar.open("rb") as f:
        prefix = f.read(16)
        if len(prefix) != 16:
            raise ValueError("ASAR header is too short")
        _header_size_1, header_size, _header_size_2, json_size = struct.unpack("<IIII", prefix)
        header = json.loads(f.read(json_size).decode("utf-8"))
    payload_start = 16 + ((json_size + 3) // 4 * 4)
    if payload_start > 16 + header_size:
        raise ValueError("Computed ASAR payload start exceeds header size")
    return header, payload_start


def read_asar_file(asar: Path, header: dict[str, Any], payload_start: int, path: str) -> str:
    node = header
    for part in path.split("/"):
        node = node["files"][part]
    with asar.open("rb") as f:
        f.seek(payload_start + int(node["offset"]))
        return f.read(int(node["size"])).decode("utf-8", errors="replace")


def strip_js_comments(text: str) -> str:
    out: list[str] = []
    i = 0
    quote: str | None = None
    while i < len(text):
        ch = text[i]
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if quote:
            out.append(ch)
            if ch == "\\" and i + 1 < len(text):
                out.append(text[i + 1])
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in {"'", '"', "`"}:
            quote = ch
            out.append(ch)
            i += 1
            continue
        if ch == "/" and nxt == "/":
            while i < len(text) and text[i] not in "\r\n":
                i += 1
            continue
        if ch == "/" and nxt == "*":
            i += 2
            while i + 1 < len(text) and not (text[i] == "*" and text[i + 1] == "/"):
                i += 1
            i += 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def find_matching(text: str, start: int, open_char: str, close_char: str) -> int:
    depth = 0
    quote: str | None = None
    i = start
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == "\\":
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in {"'", '"', "`"}:
            quote = ch
        elif ch == open_char:
            depth += 1
        elif ch == close_char:
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise ValueError(f"No matching {close_char!r} found")


def unquote_js(value: str | None) -> str:
    if not value:
        return ""
    value = value.strip()
    if len(value) >= 2 and value[0] in {"'", '"', "`"} and value[-1] == value[0]:
        return value[1:-1].encode("utf-8").decode("unicode_escape")
    return value


def extract_object_blocks(array_text: str) -> list[tuple[str | None, str]]:
    items: list[tuple[str | None, str]] = []
    category: str | None = None
    i = 0
    while i < len(array_text):
        ch = array_text[i]
        if ch in {"'", '"'}:
            end = i + 1
            while end < len(array_text):
                if array_text[end] == "\\":
                    end += 2
                    continue
                if array_text[end] == ch:
                    break
                end += 1
            token = array_text[i + 1 : end]
            if token.startswith("###"):
                category = token.lstrip("#").strip()
            i = end + 1
            continue
        if ch == "{":
            try:
                end = find_matching(array_text, i, "{", "}")
            except ValueError:
                break
            items.append((category, array_text[i : end + 1]))
            i = end + 1
            continue
        i += 1
    return items


def parse_arguments(obj_text: str) -> dict[str, dict[str, str]]:
    args: dict[str, dict[str, str]] = {}
    arguments_match = re.search(r"arguments:\s*\{", obj_text)
    if not arguments_match:
        return args
    start = obj_text.find("{", arguments_match.start())
    try:
        end = find_matching(obj_text, start, "{", "}")
    except ValueError:
        return args
    body = obj_text[start + 1 : end]
    for match in re.finditer(r"([A-Z][A-Z0-9_]*):\s*\{", body):
        name = match.group(1)
        obj_start = body.find("{", match.start())
        try:
            obj_end = find_matching(body, obj_start, "{", "}")
        except ValueError:
            continue
        arg_text = body[obj_start : obj_end + 1]
        type_match = re.search(r"type:\s*ArgumentType\.([A-Za-z0-9_]+)", arg_text)
        menu_match = re.search(r"menu:\s*'([^']+)'", arg_text)
        default_match = re.search(r"defaultValue:\s*([^,\n}]+)", arg_text)
        args[name] = {
            "type": type_match.group(1) if type_match else "",
            "menu": menu_match.group(1) if menu_match else "",
            "default": unquote_js(default_match.group(1) if default_match else None),
        }
    return args


def parse_blocks(bundle: str) -> tuple[list[dict[str, Any]], set[str]]:
    python_generators = set(re.findall(r"Blockly\.Python\['IoTb_([A-Za-z0-9_]+)'\]", bundle))
    raw_info_idx = bundle.find("id: IoTbBlock.EXTENSION_ID")
    if raw_info_idx < 0:
        raise ValueError("Could not locate IoTbBlock.getInfo() in bundle")
    raw_end = bundle.find("class MarsRover", raw_info_idx)
    if raw_end < 0:
        raw_end = bundle.find("Blockly.Python['IoTb_menu", raw_info_idx)
    if raw_end < 0:
        raw_end = min(len(bundle), raw_info_idx + 10_000_000)
    # The installed bundle stores source modules as escaped text. Regex over the
    # bounded IoTbBlock region is more reliable than pretending this is JSON.
    block_array = bundle[raw_info_idx:raw_end].replace("\\n", "\n")
    commented_or_hidden = {
        "setVariable",
        "getVariableName",
        "changeVariableToString",
        "setVariableGlobal",
        "jsonLoadsValue",
        "getDictionaryValue",
    }
    blocks: list[dict[str, Any]] = []
    matches = list(re.finditer(r"opcode:\s*'([^']+)'", block_array))
    for index, match in enumerate(matches):
        op = match.group(1)
        if op in commented_or_hidden:
            continue
        next_start = matches[index + 1].start() if index + 1 < len(matches) else len(block_array)
        obj_text = block_array[match.start() : next_start]
        text = re.search(r"text:\s*'((?:\\'|[^'])*)'", obj_text)
        block_type = re.search(r"blockType:\s*BlockType\.([A-Za-z0-9_]+)", obj_text)
        category_matches = re.findall(r"'###([^']+)'", block_array[max(0, match.start() - 5000) : match.start()])
        category = category_matches[-1].strip() if category_matches else ""
        blocks.append(
            {
                "category": category,
                "opcode": op,
                "fullOpcode": f"IoTb_{op}",
                "text": unquote_js(f"'{text.group(1)}'") if text else "",
                "blockType": block_type.group(1) if block_type else "",
                "arguments": parse_arguments(obj_text),
                "hasPythonGenerator": op in python_generators,
            }
        )
    return blocks, python_generators


def write_markdown(catalog: dict[str, Any], output: Path) -> None:
    ext = catalog["extensions"][0]
    lines = [
        "# IoTb / 物联板 Block Catalog",
        "",
        f"Source: local GeWu `{catalog['source']}`",
        "",
        "This catalog is extracted from the installed GeWu/codeful desktop bundle.",
        "",
        "## 物联板",
        "",
        f"- id: `{ext['extensionId']}`",
        f"- class: `{ext['className']}`",
        f"- blocks: `{len(ext['blocks'])}`",
        "",
        "| Category | Opcode | Text | Type | Python |",
        "|---|---|---|---|---|",
    ]
    for block in ext["blocks"]:
        lines.append(
            f"| {block['category']} | `{block['fullOpcode']}` | {block['text']} | {block['blockType']} | {'yes' if block['hasPythonGenerator'] else 'no'} |"
        )
    lines.append("")
    output.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Extract IoTb block catalog from GeWu/codeful app.asar.")
    parser.add_argument("--asar", type=Path, default=DEFAULT_ASAR)
    parser.add_argument("--json-output", type=Path)
    parser.add_argument("--md-output", type=Path)
    args = parser.parse_args()

    header, payload_start = read_asar_header(args.asar)
    bundle = read_asar_file(args.asar, header, payload_start, "1.bundle.js")
    blocks, python_generators = parse_blocks(bundle)
    catalog = {
        "source": str(args.asar),
        "focus": "IoTb / 物联板 only.",
        "extensions": [
            {
                "className": "IoTbBlock",
                "extensionId": "IoTb",
                "extensionName": "物联板",
                "blocks": blocks,
                "pythonGeneratorCount": len(python_generators),
            }
        ],
    }

    if args.json_output:
        args.json_output.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.md_output:
        write_markdown(catalog, args.md_output)
    print(f"Extracted {len(blocks)} IoTb blocks; Python generators: {len(python_generators)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
