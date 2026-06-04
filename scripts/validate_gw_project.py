#!/usr/bin/env python
"""Validate a GeWu/格物编程 .gw project package.

This is a structural validator for AI-generated IoTb rover projects. It does
not prove the uploaded MicroPython behavior on hardware, but it catches the
common packaging and block-graph mistakes before a child opens the file in
GeWu.
"""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path
from typing import Any


BLOCK_REF_INPUT_TYPES = {2, 3}
SHADOW_OR_OBSCURED_INPUT_TYPES = {1, 3}


def load_project(gw_path: Path) -> tuple[dict[str, Any], set[str]]:
    with zipfile.ZipFile(gw_path, "r") as z:
        names = set(z.namelist())
        if "project.json" not in names:
            raise ValueError("missing project.json")
        project = json.loads(z.read("project.json").decode("utf-8"))
    return project, names


def asset_names_for_target(target: dict[str, Any]) -> list[str]:
    names: list[str] = []
    for key in ("costumes", "sounds"):
        for item in target.get(key, []) or []:
            md5ext = item.get("md5ext")
            if md5ext:
                names.append(md5ext)
    return names


def iter_blocks(project: dict[str, Any]):
    for target in project.get("targets", []) or []:
        target_name = target.get("name") or "(unnamed target)"
        for block_id, block in (target.get("blocks", {}) or {}).items():
            yield target_name, block_id, block, target


def input_refs(value: Any) -> list[str]:
    refs: list[str] = []
    if not isinstance(value, list) or not value:
        return refs
    input_type = value[0]
    if input_type in BLOCK_REF_INPUT_TYPES and len(value) > 1 and isinstance(value[1], str):
        refs.append(value[1])
    if input_type in SHADOW_OR_OBSCURED_INPUT_TYPES and len(value) > 2 and isinstance(value[2], str):
        refs.append(value[2])
    return refs


def variable_ids(project: dict[str, Any]) -> set[str]:
    ids: set[str] = set()
    for target in project.get("targets", []) or []:
        ids.update((target.get("variables", {}) or {}).keys())
        ids.update((target.get("lists", {}) or {}).keys())
    return ids


def validate_project(project: dict[str, Any], zip_names: set[str], *, strict_iotb: bool) -> tuple[list[str], list[str], dict[str, Any]]:
    errors: list[str] = []
    warnings: list[str] = []

    targets = project.get("targets")
    if not isinstance(targets, list) or not targets:
        errors.append("project.targets must be a non-empty list")
        targets = []

    stage_targets = [target for target in targets if target.get("isStage")]
    sprite_targets = [target for target in targets if not target.get("isStage")]
    if len(stage_targets) != 1:
        errors.append(f"expected exactly one stage target, found {len(stage_targets)}")
    if not sprite_targets:
        errors.append("expected at least one sprite/device target")

    extensions = project.get("extensions")
    if strict_iotb and extensions != ["IoTb"]:
        errors.append(f'project.extensions must be ["IoTb"], found {extensions!r}')

    if project.get("peripheral", {}).get("id") not in (None, "IoTb"):
        warnings.append(f'project.peripheral.id is {project.get("peripheral", {}).get("id")!r}, not "IoTb"')

    for target in targets:
        for asset in asset_names_for_target(target):
            if asset not in zip_names:
                errors.append(f"missing asset referenced by {target.get('name')}: {asset}")

    known_variable_ids = variable_ids(project)
    block_count = 0
    procedure_names: list[str] = []
    opcode_counts: dict[str, int] = {}

    for target_name, block_id, block, target in iter_blocks(project):
        blocks = target.get("blocks", {}) or {}
        block_count += 1
        opcode = block.get("opcode")
        opcode_counts[opcode] = opcode_counts.get(opcode, 0) + 1

        next_id = block.get("next")
        if next_id is not None and next_id not in blocks:
            errors.append(f"{target_name}:{block_id}.next references missing block {next_id}")

        parent_id = block.get("parent")
        if parent_id is not None and parent_id not in blocks:
            errors.append(f"{target_name}:{block_id}.parent references missing block {parent_id}")

        if block.get("topLevel"):
            if parent_id is not None:
                errors.append(f"{target_name}:{block_id} is topLevel but has parent {parent_id}")
            if "x" not in block or "y" not in block:
                errors.append(f"{target_name}:{block_id} is topLevel but lacks x/y coordinates")

        for input_name, input_value in (block.get("inputs", {}) or {}).items():
            for ref in input_refs(input_value):
                if ref not in blocks:
                    errors.append(f"{target_name}:{block_id}.inputs.{input_name} references missing block {ref}")

        for field_name, field_value in (block.get("fields", {}) or {}).items():
            if field_name in {"VARIABLE", "LIST"} and isinstance(field_value, list) and len(field_value) > 1:
                if field_value[1] not in known_variable_ids:
                    errors.append(f"{target_name}:{block_id}.fields.{field_name} references missing variable/list id {field_value[1]}")

        if opcode == "procedures_prototype":
            mutation = block.get("mutation") or {}
            name = mutation.get("proccode")
            if name:
                procedure_names.append(name)
            else:
                errors.append(f"{target_name}:{block_id} procedures_prototype lacks mutation.proccode")

        if opcode == "procedures_call":
            mutation = block.get("mutation") or {}
            if not mutation.get("proccode"):
                errors.append(f"{target_name}:{block_id} procedures_call lacks mutation.proccode")

    prototypes = set(procedure_names)
    for target_name, block_id, block, _target in iter_blocks(project):
        if block.get("opcode") == "procedures_call":
            name = (block.get("mutation") or {}).get("proccode")
            if name and name not in prototypes:
                errors.append(f"{target_name}:{block_id} calls missing self-made block {name!r}")

    summary = {
        "targets": len(targets),
        "sprite_targets": len(sprite_targets),
        "blocks": block_count,
        "extensions": extensions,
        "procedures": sorted(prototypes),
        "common_opcodes": sorted(opcode_counts.items(), key=lambda item: (-item[1], item[0]))[:20],
    }
    return errors, warnings, summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a GeWu .gw project structurally.")
    parser.add_argument("gw", type=Path, help="Path to the .gw zip package")
    parser.add_argument("--allow-non-iotb", action="store_true", help='Do not require project.extensions == ["IoTb"]')
    parser.add_argument("--summary-json", type=Path, help="Optional path to write a compact validation summary JSON")
    args = parser.parse_args()

    try:
        project, zip_names = load_project(args.gw)
        errors, warnings, summary = validate_project(project, zip_names, strict_iotb=not args.allow_non_iotb)
    except Exception as exc:
        print(f"GW VALIDATION FAIL: {exc}", file=sys.stderr)
        return 1

    if args.summary_json:
        args.summary_json.write_text(
            json.dumps({"errors": errors, "warnings": warnings, "summary": summary}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    if errors:
        print("GW VALIDATION FAIL")
        for error in errors:
            print(f"- ERROR: {error}")
        for warning in warnings:
            print(f"- WARN: {warning}")
        return 1

    print("GW VALIDATION OK")
    print(f"- targets: {summary['targets']} ({summary['sprite_targets']} sprite/device)")
    print(f"- blocks: {summary['blocks']}")
    print(f"- extensions: {summary['extensions']}")
    if summary["procedures"]:
        print(f"- self-made blocks: {', '.join(summary['procedures'])}")
    for warning in warnings:
        print(f"- WARN: {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
