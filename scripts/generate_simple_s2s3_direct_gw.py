#!/usr/bin/env python
"""Generate a direct-if S2/S3 infrared line-tracking .gw project.

This version does not use a state variable. It samples S2/S3 once per loop, then
directly calls the matching self-made action block.
"""

from __future__ import annotations

import json
import zipfile
import argparse
from pathlib import Path

from generate_ir_tracking_gw import (
    ADJUST_SLOW,
    BASE_SPEED,
    FORWARD_DIR,
    ROOT,
    TEMPLATE,
    Builder,
    all_equal,
    gt_analog_threshold,
    if_block,
    input_num,
    motors_action,
    set_var,
    stop_action,
)


OUTPUT = ROOT / "AI试验-最简S2S3直线循迹-无state.gw"

VARIABLES = [
    ("S2", 0),
    ("S3", 0),
]


def var_ids() -> dict[str, str]:
    return {name: f"ai_direct_var_{name}" for name, _ in VARIABLES}


def chain_roots(b: Builder, roots: list[str]) -> str:
    for current, nxt in zip(roots, roots[1:]):
        tail = current
        while b.blocks[tail].get("next"):
            tail = b.blocks[tail]["next"]
        b.blocks[tail]["next"] = nxt
        b.blocks[nxt]["parent"] = tail
    return roots[0]


def read_middle_ir(b: Builder, variables: dict[str, str]) -> str:
    items: list[str] = []
    for name, pin in [("S2", "35"), ("S3", "32")]:
        cond = gt_analog_threshold(b, pin)
        setter = set_var(b, name, [3, cond, [10, "0"]], variables)
        b.blocks[cond]["parent"] = setter
        items.append(setter)
    return b.chain(items)


def direct_actions(b: Builder, variables: dict[str, str]) -> str:
    items = [
        if_block(
            b,
            all_equal(b, [("S2", 0), ("S3", 0)], variables),
            b.procedure_call("停止"),
        ),
        if_block(
            b,
            all_equal(b, [("S2", 1), ("S3", 1)], variables),
            b.procedure_call("直行"),
        ),
        if_block(
            b,
            all_equal(b, [("S2", 1), ("S3", 0)], variables),
            b.procedure_call("左侧减速纠偏"),
        ),
        if_block(
            b,
            all_equal(b, [("S2", 0), ("S3", 1)], variables),
            b.procedure_call("右侧减速纠偏"),
        ),
    ]
    return b.chain(items)


def build_blocks() -> tuple[dict, dict]:
    b = Builder()
    variables = var_ids()

    procedures = [
        ("停止", stop_action(b, variables), -760, 620),
        (
            "直行",
            motors_action(
                b,
                variables,
                left_dir=FORWARD_DIR,
                right_dir=FORWARD_DIR,
                left_speed=BASE_SPEED,
                right_speed=BASE_SPEED,
            ),
            -300,
            620,
        ),
        (
            "左侧减速纠偏",
            motors_action(
                b,
                variables,
                left_dir=FORWARD_DIR,
                right_dir=FORWARD_DIR,
                left_speed=ADJUST_SLOW,
                right_speed=BASE_SPEED,
            ),
            180,
            620,
        ),
        (
            "右侧减速纠偏",
            motors_action(
                b,
                variables,
                left_dir=FORWARD_DIR,
                right_dir=FORWARD_DIR,
                left_speed=BASE_SPEED,
                right_speed=ADJUST_SLOW,
            ),
            760,
            620,
        ),
    ]
    for name, first, x, y in procedures:
        b.procedure_definition(name, first, x, y)

    setup = b.chain([set_var(b, name, input_num(value), variables) for name, value in VARIABLES])
    loop_first = chain_roots(
        b,
        [
            read_middle_ir(b, variables),
            direct_actions(b, variables),
        ],
    )
    forever = b.add("control_forever", inputs={"SUBSTACK": [2, loop_first]})
    b.blocks[loop_first]["parent"] = forever
    main_first = chain_roots(b, [setup, forever])
    b.blocks[main_first]["topLevel"] = True
    b.blocks[main_first]["x"] = 80
    b.blocks[main_first]["y"] = -220
    return b.blocks, variables


def build_project(output: Path = OUTPUT) -> None:
    with zipfile.ZipFile(TEMPLATE, "r") as z:
        entries = {info.filename: z.read(info.filename) for info in z.infolist()}
        project = json.loads(entries["project.json"].decode("utf-8"))

    blocks, variables = build_blocks()
    stage = next(target for target in project["targets"] if target.get("isStage"))
    sprite = next(target for target in project["targets"] if not target.get("isStage"))

    stage["variables"] = {
        var_id: [name, value] for name, value in VARIABLES for var_id in [variables[name]]
    }
    stage["lists"] = {}
    sprite["blocks"] = blocks
    sprite["variables"] = {}
    sprite["lists"] = {}
    sprite["comments"] = {
        "ai_note": {
            "blockId": None,
            "x": 40,
            "y": -180,
            "width": 520,
            "height": 150,
            "minimized": False,
            "text": (
                "AI试验：最简 S2/S3 直线循迹（无 state 版）\\n"
                "只读取 S2=AD35、S3=AD32，默认阈值 2000。\\n"
                "读完 S2/S3 后，直接用四个如果调用动作自制积木。\\n"
                "这个版本更短；有复杂任务时，再引入 state 会更方便。"
            ),
        }
    }
    project["extensions"] = ["IoTb"]
    project["isCodeMode"] = True
    project["peripheral"] = {"tabVisible": False, "id": "IoTb", "blocksXML": None}
    project.setdefault("meta", {})["agent"] = "AI generated direct-if S2/S3 line tracker"

    entries["project.json"] = json.dumps(project, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for name, data in entries.items():
            z.writestr(name, data)
    print(f"Wrote: {output}")
    print(f"Blocks: {len(blocks)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a direct-if S2/S3 IoTb line tracker .gw project.")
    parser.add_argument("--output", type=Path, default=OUTPUT, help="Output .gw path")
    args = parser.parse_args()
    build_project(args.output)
