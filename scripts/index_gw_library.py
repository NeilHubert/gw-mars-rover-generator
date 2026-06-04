#!/usr/bin/env python
"""Build a compact index for a folder tree of GeWu .gw projects."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from inspect_gw_project import inspect_project
from validate_gw_project import load_project


def find_gw_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_file() and path.suffix.lower() == ".gw":
            files.append(path)
        elif path.is_dir():
            files.extend(sorted(path.rglob("*.gw")))
    return sorted(dict.fromkeys(p.resolve() for p in files), key=lambda p: str(p).lower())


def compact_item(path: Path) -> dict:
    project, zip_names = load_project(path)
    summary = inspect_project(project, zip_names)
    stage_vars: list[str] = []
    lists: list[str] = []
    comments: list[str] = []
    for target in summary["targets"]:
        stage_vars.extend(target.get("variables") or [])
        lists.extend(target.get("lists") or [])
        comments.extend(target.get("comments") or [])
    return {
        "path": str(path),
        "name": path.name,
        "size": path.stat().st_size,
        "extensions": summary.get("extensions"),
        "valid": not summary.get("validation_errors"),
        "validation_errors": summary.get("validation_errors"),
        "validation_warnings": summary.get("validation_warnings"),
        "variables": sorted(set(stage_vars)),
        "lists": sorted(set(lists)),
        "procedures": sorted(summary.get("procedures", {}).keys()),
        "hardware": summary.get("hardware"),
        "common_opcodes": summary.get("common_opcodes", [])[:12],
        "comments": [" ".join(text.split())[:240] for text in comments[:2]],
    }


def write_markdown(items: list[dict], output: Path) -> None:
    opcode_counter: Counter[str] = Counter()
    for item in items:
        for opcode, count in item.get("common_opcodes", []):
            opcode_counter[opcode] += count

    lines = [
        "# Local GW Library Manifest",
        "",
        "This index was generated from local `.gw` files. It stores paths and compact structural summaries, not copies of the original projects.",
        "",
        f"- projects: `{len(items)}`",
        f"- valid structurally: `{sum(1 for item in items if item['valid'])}`",
        "",
        "## Common Opcodes Across Library",
        "",
    ]
    for opcode, count in opcode_counter.most_common(30):
        lines.append(f"- `{opcode}`: {count}")

    lines.extend(["", "## Projects", ""])
    for item in items:
        hardware = item.get("hardware") or {}
        pins = []
        for key, label in [
            ("analog_pins", "A"),
            ("digital_input_pins", "DI"),
            ("digital_output_pins", "DO"),
        ]:
            values = hardware.get(key) or {}
            if values:
                pins.append(f"{label}: " + ", ".join(values.keys()))
        procedures = ", ".join(item.get("procedures") or []) or "(none)"
        variables = ", ".join(item.get("variables") or []) or "(none)"
        lines.append(f"### {item['name']}")
        lines.append(f"- path: `{item['path']}`")
        lines.append(f"- valid: `{item['valid']}`")
        lines.append(f"- extensions: `{item.get('extensions')}`")
        lines.append(f"- pins: `{'; '.join(pins) if pins else '(none)'}`")
        lines.append(f"- variables: `{variables}`")
        lines.append(f"- self-made blocks: `{procedures}`")
        if item.get("comments"):
            lines.append(f"- comments: {item['comments'][0]}")
        if item.get("validation_errors"):
            for error in item["validation_errors"][:3]:
                lines.append(f"- validation error: {error}")
        lines.append("")

    output.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Index local GeWu .gw files.")
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--json-output", type=Path)
    parser.add_argument("--md-output", type=Path)
    args = parser.parse_args()

    files = find_gw_files(args.paths)
    items = []
    failures = []
    for path in files:
        try:
            items.append(compact_item(path))
        except Exception as exc:
            failures.append({"path": str(path), "error": str(exc)})

    manifest = {"projects": items, "failures": failures}
    if args.json_output:
        args.json_output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.md_output:
        write_markdown(items, args.md_output)

    print(f"Indexed {len(items)} .gw projects; failures: {len(failures)}")
    if failures:
        for failure in failures[:10]:
            print(f"- FAIL {failure['path']}: {failure['error']}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
