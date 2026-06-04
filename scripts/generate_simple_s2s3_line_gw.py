#!/usr/bin/env python
"""Generate the simplest S2/S3 infrared line-tracking .gw project.

This classroom version intentionally keeps sensor reading and state decisions in
the main loop, while motor actions are self-made blocks. That shows why
functions make the program readable without triggering GeWu's MicroPython local
variable pitfall inside custom blocks.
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
    action_if,
    all_equal,
    gt_analog_threshold,
    input_num,
    motors_action,
    set_state_if,
    set_var,
    stop_action,
)


OUTPUT = ROOT / "AI试验-最简S2S3直线循迹.gw"

VARIABLES = [
    ("S2", 0),
    ("S3", 0),
    ("state", 0),
]


def var_ids() -> dict[str, str]:
    return {name: f"ai_simple_var_{name}" for name, _ in VARIABLES}


def read_middle_ir(b: Builder, variables: dict[str, str]) -> str:
    items: list[str] = []
    for name, pin in [("S2", "35"), ("S3", "32")]:
        cond = gt_analog_threshold(b, pin)
        setter = set_var(b, name, [3, cond, [10, "0"]], variables)
        b.blocks[cond]["parent"] = setter
        items.append(setter)
    return b.chain(items)


def decide_state(b: Builder, variables: dict[str, str]) -> str:
    items = [
        set_var(b, "state", input_num(0), variables),
        set_state_if(b, all_equal(b, [("S2", 1), ("S3", 1)], variables), 1, variables),
        set_state_if(b, all_equal(b, [("S2", 1), ("S3", 0)], variables), 2, variables),
        set_state_if(b, all_equal(b, [("S2", 0), ("S3", 1)], variables), 3, variables),
        set_state_if(b, all_equal(b, [("S2", 0), ("S3", 0)], variables), 0, variables),
    ]
    return b.chain(items)


def execute_action(b: Builder, variables: dict[str, str]) -> str:
    items = [
        action_if(b, variables, 0, b.procedure_call("停止")),
        action_if(b, variables, 1, b.procedure_call("直行")),
        action_if(b, variables, 2, b.procedure_call("左侧减速纠偏")),
        action_if(b, variables, 3, b.procedure_call("右侧减速纠偏")),
    ]
    return b.chain(items)


def chain_roots(b: Builder, roots: list[str]) -> str:
    for current, nxt in zip(roots, roots[1:]):
        tail = current
        while b.blocks[tail].get("next"):
            tail = b.blocks[tail]["next"]
        b.blocks[tail]["next"] = nxt
        b.blocks[nxt]["parent"] = tail
    return roots[0]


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
            decide_state(b, variables),
            execute_action(b, variables),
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
                "AI试验：最简 S2/S3 直线循迹\\n"
                "只读取 S2=AD35、S3=AD32，默认阈值 2000。\\n"
                "S2/S3 都白色就停止；都黑色就直行；单侧黑色就减速纠偏。\\n"
                "自制积木只负责动作：停止、直行、左侧减速纠偏、右侧减速纠偏。"
            ),
        }
    }
    project["extensions"] = ["IoTb"]
    project["isCodeMode"] = True
    project["peripheral"] = {"tabVisible": False, "id": "IoTb", "blocksXML": None}
    project.setdefault("meta", {})["agent"] = "AI generated simple S2/S3 line tracker"

    entries["project.json"] = json.dumps(project, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for name, data in entries.items():
            z.writestr(name, data)
    print(f"Wrote: {output}")
    print(f"Blocks: {len(blocks)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a state-based S2/S3 IoTb line tracker .gw project.")
    parser.add_argument("--output", type=Path, default=OUTPUT, help="Output .gw path")
    args = parser.parse_args()
    build_project(args.output)
