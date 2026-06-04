#!/usr/bin/env python
"""Inspect a GeWu .gw project and print an AI-readable summary."""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from validate_gw_project import load_project, validate_project


def literal_value(input_value: Any) -> str | None:
    if isinstance(input_value, list):
        for part in input_value[1:]:
            if isinstance(part, list) and len(part) >= 2:
                return str(part[1])
    return None


def field_value(block: dict[str, Any], field_name: str) -> str | None:
    value = (block.get("fields") or {}).get(field_name)
    if isinstance(value, list) and value:
        return str(value[0])
    return None


def referenced_block_id(input_value: Any) -> str | None:
    if isinstance(input_value, list) and len(input_value) > 1 and isinstance(input_value[1], str):
        return input_value[1]
    return None


def describe_block(block_id: str, blocks: dict[str, Any]) -> str:
    block = blocks.get(block_id, {})
    opcode = block.get("opcode", "(missing)")
    if opcode == "procedures_call":
        return f"call {((block.get('mutation') or {}).get('proccode') or '?')}"
    if opcode == "procedures_definition":
        proto_id = referenced_block_id((block.get("inputs") or {}).get("custom_block"))
        proto = blocks.get(proto_id or "", {})
        return f"define {((proto.get('mutation') or {}).get('proccode') or '?')}"
    if opcode == "data_setvariableto":
        variable = field_value(block, "VARIABLE") or "?"
        value = literal_value((block.get("inputs") or {}).get("VALUE")) or "..."
        return f"set {variable} = {value}"
    if opcode == "control_if":
        return "if"
    if opcode == "control_forever":
        return "forever"
    if opcode == "IoTb_setMotorSpeed":
        return "motor"
    if opcode and opcode.startswith("IoTb_"):
        return opcode
    return str(opcode)


def chain_preview(first: str | None, blocks: dict[str, Any], limit: int = 16) -> list[str]:
    preview: list[str] = []
    current = first
    seen: set[str] = set()
    while current and current in blocks and current not in seen and len(preview) < limit:
        seen.add(current)
        preview.append(describe_block(current, blocks))
        current = blocks[current].get("next")
    if current and len(preview) >= limit:
        preview.append("...")
    return preview


def inspect_project(project: dict[str, Any], zip_names: set[str]) -> dict[str, Any]:
    errors, warnings, validation = validate_project(project, zip_names, strict_iotb=False)
    targets = project.get("targets", []) or []
    all_opcodes: Counter[str] = Counter()
    procedures: dict[str, dict[str, Any]] = {}
    procedure_calls: Counter[str] = Counter()
    hardware = {
        "analog_pins": Counter(),
        "digital_input_pins": Counter(),
        "digital_output_pins": Counter(),
        "motors": [],
    }
    target_summaries = []

    for target in targets:
        blocks = target.get("blocks", {}) or {}
        opcodes = Counter(block.get("opcode", "") for block in blocks.values())
        all_opcodes.update(opcodes)

        variables = [value[0] for value in (target.get("variables", {}) or {}).values()]
        lists = [value[0] for value in (target.get("lists", {}) or {}).values()]
        comments = [comment.get("text", "") for comment in (target.get("comments", {}) or {}).values() if comment.get("text")]

        roots = []
        for block_id, block in blocks.items():
            if block.get("topLevel"):
                roots.append(
                    {
                        "id": block_id,
                        "x": block.get("x"),
                        "y": block.get("y"),
                        "preview": chain_preview(block_id, blocks),
                    }
                )

        for block_id, block in blocks.items():
            opcode = block.get("opcode")
            if opcode == "procedures_prototype":
                name = (block.get("mutation") or {}).get("proccode")
                if name:
                    procedures.setdefault(name, {"definitions": 0, "calls": 0, "previews": []})
            elif opcode == "procedures_definition":
                proto_id = referenced_block_id((block.get("inputs") or {}).get("custom_block"))
                proto = blocks.get(proto_id or "", {})
                name = (proto.get("mutation") or {}).get("proccode")
                if name:
                    procedures.setdefault(name, {"definitions": 0, "calls": 0, "previews": []})
                    procedures[name]["definitions"] += 1
                    procedures[name]["previews"].append(chain_preview(block.get("next"), blocks, limit=10))
            elif opcode == "procedures_call":
                name = (block.get("mutation") or {}).get("proccode")
                if name:
                    procedure_calls[name] += 1

            if opcode in {"IoTb_menu_ANALOG_INPUT_PIN_MENU", "IoTb_menu_DIGITAL_INPUT_PIN_MENU", "IoTb_menu_DIGITAL_OUTPUT_PIN_MENU"}:
                field_name = opcode.removeprefix("IoTb_menu_")
                pin = field_value(block, field_name)
                if pin:
                    if "ANALOG" in opcode:
                        hardware["analog_pins"][pin] += 1
                    elif "INPUT" in opcode:
                        hardware["digital_input_pins"][pin] += 1
                    else:
                        hardware["digital_output_pins"][pin] += 1

            if opcode == "IoTb_setMotorSpeed":
                inputs = block.get("inputs") or {}
                motor_id = referenced_block_id(inputs.get("MOTOR"))
                direction_id = referenced_block_id(inputs.get("DIRECTION"))
                motor = field_value(blocks.get(motor_id or "", {}), "MOTOR_MENU")
                direction = field_value(blocks.get(direction_id or "", {}), "DIRECTION_MENU")
                speed = literal_value(inputs.get("SPEED"))
                hardware["motors"].append({"motor": motor, "direction": direction, "speed": speed})

        target_summaries.append(
            {
                "name": target.get("name"),
                "isStage": target.get("isStage"),
                "blocks": len(blocks),
                "variables": variables,
                "lists": lists,
                "comments": comments,
                "roots": sorted(roots, key=lambda item: ((item.get("y") is None, item.get("y")), (item.get("x") is None, item.get("x")))),
                "common_opcodes": opcodes.most_common(20),
            }
        )

    for name, count in procedure_calls.items():
        procedures.setdefault(name, {"definitions": 0, "calls": 0, "previews": []})
        procedures[name]["calls"] = count

    return {
        "extensions": project.get("extensions"),
        "isCodeMode": project.get("isCodeMode"),
        "peripheral": project.get("peripheral"),
        "validation_errors": errors,
        "validation_warnings": warnings,
        "validation_summary": validation,
        "targets": target_summaries,
        "procedures": dict(sorted(procedures.items())),
        "hardware": {
            "analog_pins": dict(hardware["analog_pins"]),
            "digital_input_pins": dict(hardware["digital_input_pins"]),
            "digital_output_pins": dict(hardware["digital_output_pins"]),
            "motors": hardware["motors"],
        },
        "common_opcodes": all_opcodes.most_common(30),
    }


def render_markdown(path: Path, summary: dict[str, Any]) -> str:
    lines = [
        f"# GW Inspection: {path.name}",
        "",
        f"- extensions: `{summary.get('extensions')}`",
        f"- isCodeMode: `{summary.get('isCodeMode')}`",
        f"- validation: `{'OK' if not summary['validation_errors'] else 'FAIL'}`",
    ]
    if summary["validation_errors"]:
        lines.append("")
        lines.append("## Validation Errors")
        for error in summary["validation_errors"]:
            lines.append(f"- {error}")
    if summary["validation_warnings"]:
        lines.append("")
        lines.append("## Validation Warnings")
        for warning in summary["validation_warnings"]:
            lines.append(f"- {warning}")

    lines.extend(["", "## Hardware Usage", ""])
    hardware = summary["hardware"]
    for key, label in [
        ("analog_pins", "analog pins"),
        ("digital_input_pins", "digital input pins"),
        ("digital_output_pins", "digital output pins"),
    ]:
        values = hardware.get(key) or {}
        lines.append(f"- {label}: `{', '.join(f'{k} ({v})' for k, v in values.items()) if values else '(none)'}`")
    motors = hardware.get("motors") or []
    if motors:
        lines.append("- motors:")
        for item in motors[:24]:
            lines.append(f"  - `{item.get('motor')}` direction `{item.get('direction')}` speed `{item.get('speed')}`")
        if len(motors) > 24:
            lines.append(f"  - ... {len(motors) - 24} more")
    else:
        lines.append("- motors: `(none)`")

    lines.extend(["", "## Self-Made Blocks", ""])
    if summary["procedures"]:
        for name, info in summary["procedures"].items():
            lines.append(f"- `{name}`: definitions `{info['definitions']}`, calls `{info['calls']}`")
            for preview in info.get("previews", [])[:1]:
                if preview:
                    lines.append(f"  - body: {' -> '.join(preview)}")
    else:
        lines.append("- `(none)`")

    lines.extend(["", "## Targets", ""])
    for target in summary["targets"]:
        lines.append(f"### {target.get('name') or '(unnamed)'}")
        lines.append(f"- stage: `{target.get('isStage')}`")
        lines.append(f"- blocks: `{target.get('blocks')}`")
        lines.append(f"- variables: `{', '.join(target.get('variables') or []) if target.get('variables') else '(none)'}`")
        lines.append(f"- lists: `{', '.join(target.get('lists') or []) if target.get('lists') else '(none)'}`")
        if target.get("comments"):
            lines.append("- comments:")
            for text in target["comments"][:3]:
                compact = " ".join(text.split())
                lines.append(f"  - {compact[:240]}")
        if target.get("roots"):
            lines.append("- top-level scripts:")
            for root in target["roots"][:8]:
                lines.append(f"  - `({root.get('x')}, {root.get('y')})`: {' -> '.join(root.get('preview') or [])}")

    lines.extend(["", "## Common Opcodes", ""])
    for opcode, count in summary["common_opcodes"]:
        lines.append(f"- `{opcode}`: {count}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Inspect a .gw package and print an AI-readable summary.")
    parser.add_argument("gw", type=Path)
    parser.add_argument("--json", dest="json_path", type=Path, help="Optional JSON summary output path")
    args = parser.parse_args()

    project, zip_names = load_project(args.gw)
    summary = inspect_project(project, zip_names)
    if args.json_path:
        args.json_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(render_markdown(args.gw, summary))
    return 1 if summary["validation_errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
