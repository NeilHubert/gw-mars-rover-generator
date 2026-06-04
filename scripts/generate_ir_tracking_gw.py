#!/usr/bin/env python
"""Generate a focused four-infrared line-tracking .gw project.

This is a practical attempt at a cleaner IoTb-only Mars rover line tracker.
The generated project uses GeWu "自制积木" procedures so the workspace is readable:

forever(读取红外 -> 普通循迹或转弯入轨), with motor actions as self-made blocks.
"""

from __future__ import annotations

import json
import zipfile
import argparse
from pathlib import Path


SKILL_DIR = Path(__file__).resolve().parent.parent
ROOT = Path.cwd()
TEMPLATE = SKILL_DIR / "assets" / "base_iotb_project.gw"
OUTPUT = ROOT / "AI试验-四路红外循迹-路口右转优先.gw"

# Hardware fact from the real rover: all wheels must use "反转" to move forward.
FORWARD_DIR = "0"
BACKWARD_DIR = "1"
THRESHOLD = 2000
BASE_SPEED = 520
ADJUST_SLOW = 300
TURN_SPEED = 560
DASH_TIME = 0.4
COOL_TIME = 0.3
TURN_CLEAR_NEED_MINUS_ONE = 14
JUNCTION_NEED_MINUS_ONE = 3
POST_TURN_CLEAR_NEED_MINUS_ONE = 7


def mutation_for(name: str) -> dict:
    return {
        "tagName": "mutation",
        "children": [],
        "proccode": name,
        "argumentids": "[]",
        "argumentnames": "[]",
        "argumentdefaults": "[]",
        "warp": "false",
    }


class Builder:
    def __init__(self) -> None:
        self.blocks: dict[str, dict] = {}
        self.counter = 0

    def new_id(self, prefix: str = "b") -> str:
        self.counter += 1
        return f"ai_{prefix}_{self.counter:04d}"

    def add(
        self,
        opcode: str,
        *,
        next_id=None,
        parent=None,
        inputs=None,
        fields=None,
        mutation=None,
        shadow=False,
        top_level=False,
        x=None,
        y=None,
    ) -> str:
        block_id = self.new_id(opcode.replace("_", "-"))
        block = {
            "opcode": opcode,
            "next": next_id,
            "parent": parent,
            "inputs": inputs or {},
            "fields": fields or {},
            "shadow": shadow,
            "topLevel": top_level,
        }
        if mutation is not None:
            block["mutation"] = mutation
        if top_level:
            block["x"] = x if x is not None else 80
            block["y"] = y if y is not None else 80
        self.blocks[block_id] = block
        return block_id

    def chain(self, ids: list[str]) -> str | None:
        for current, nxt in zip(ids, ids[1:]):
            self.blocks[current]["next"] = nxt
            self.blocks[nxt]["parent"] = current
        return ids[0] if ids else None

    def procedure_definition(self, name: str, first_block: str | None, x: int, y: int) -> str:
        prototype_id = self.add(
            "procedures_prototype",
            inputs={},
            fields={},
            shadow=True,
            top_level=False,
            mutation=mutation_for(name),
        )
        definition_id = self.add(
            "procedures_definition",
            inputs={"custom_block": [1, prototype_id]},
            top_level=True,
            x=x,
            y=y,
        )
        self.blocks[prototype_id]["parent"] = definition_id
        if first_block:
            self.blocks[definition_id]["next"] = first_block
            self.blocks[first_block]["parent"] = definition_id
        return definition_id

    def procedure_call(self, name: str) -> str:
        return self.add(
            "procedures_call",
            inputs={},
            fields={},
            shadow=False,
            top_level=False,
            mutation=mutation_for(name),
        )


def tail_of(b: Builder, first: str) -> str:
    current = first
    while b.blocks[current].get("next"):
        current = b.blocks[current]["next"]
    return current


def chain_roots(b: Builder, roots: list[str]) -> str | None:
    for current, nxt in zip(roots, roots[1:]):
        tail = tail_of(b, current)
        b.blocks[tail]["next"] = nxt
        b.blocks[nxt]["parent"] = tail
    return roots[0] if roots else None


VARIABLES = [
    ("S1", 0),
    ("S2", 0),
    ("S3", 0),
    ("S4", 0),
    ("state", 0),
    ("turnMode", 0),
    ("turnStage", 0),
    ("turnClearCount", 0),
    ("junctionLock", 0),
    ("junctionClearCount", 0),
    ("leftHitCount", 0),
    ("rightHitCount", 0),
]


def var_ids() -> dict[str, str]:
    return {name: f"ai_var_{name}" for name, _ in VARIABLES}


def input_num(value) -> list:
    return [1, [10, str(value)]]


def input_speed(value) -> list:
    return [1, [4, str(value)]]


def input_wait(value) -> list:
    return [1, [5, str(value)]]


def input_var(name: str, variables: dict[str, str]) -> list:
    return [3, [12, name, variables[name]], [10, ""]]


def field_var(name: str, variables: dict[str, str]) -> list:
    return [name, variables[name]]


def analog_read(b: Builder, pin: str, parent=None) -> str:
    menu = b.add(
        "IoTb_menu_ANALOG_INPUT_PIN_MENU",
        parent=None,
        fields={"ANALOG_INPUT_PIN_MENU": [pin, None]},
        shadow=True,
    )
    read = b.add(
        "IoTb_loadAnalogOutput",
        parent=parent,
        inputs={"ANALOG_INPUT_PIN": [1, menu]},
    )
    b.blocks[menu]["parent"] = read
    return read


def gt_analog_threshold(
    b: Builder, pin: str, threshold: int = THRESHOLD, parent=None
) -> str:
    read = analog_read(b, pin)
    op = b.add(
        "operator_gt",
        parent=parent,
        inputs={
            "OPERAND1": [3, read, [10, ""]],
            "OPERAND2": input_num(threshold),
        },
    )
    b.blocks[read]["parent"] = op
    return op


def eq_var(b: Builder, name: str, value, variables: dict[str, str], parent=None) -> str:
    return b.add(
        "operator_equals",
        parent=parent,
        inputs={
            "OPERAND1": input_var(name, variables),
            "OPERAND2": input_num(value),
        },
    )


def gt_var(b: Builder, name: str, value, variables: dict[str, str], parent=None) -> str:
    if isinstance(value, str):
        rhs = input_var(value, variables)
    else:
        rhs = input_num(value)
    return b.add(
        "operator_gt",
        parent=parent,
        inputs={
            "OPERAND1": input_var(name, variables),
            "OPERAND2": rhs,
        },
    )


def add_expr(b: Builder, name: str, value, variables: dict[str, str], parent=None) -> str:
    return b.add(
        "operator_add",
        parent=parent,
        inputs={
            "NUM1": input_var(name, variables),
            "NUM2": input_num(value),
        },
    )


def and2(b: Builder, left: str, right: str, parent=None) -> str:
    op = b.add(
        "operator_and",
        parent=parent,
        inputs={"OPERAND1": [2, left], "OPERAND2": [2, right]},
    )
    b.blocks[left]["parent"] = op
    b.blocks[right]["parent"] = op
    return op


def or2(b: Builder, left: str, right: str, parent=None) -> str:
    op = b.add(
        "operator_or",
        parent=parent,
        inputs={"OPERAND1": [2, left], "OPERAND2": [2, right]},
    )
    b.blocks[left]["parent"] = op
    b.blocks[right]["parent"] = op
    return op


def all_equal(b: Builder, pairs: list[tuple[str, int]], variables: dict[str, str]) -> str:
    nodes = [eq_var(b, name, value, variables) for name, value in pairs]
    while len(nodes) > 1:
        nodes = [and2(b, nodes[i], nodes[i + 1]) for i in range(0, len(nodes), 2)]
    return nodes[0]


def set_var(
    b: Builder, name: str, value_input: list, variables: dict[str, str], *, top=False
) -> str:
    return b.add(
        "data_setvariableto",
        inputs={"VALUE": value_input},
        fields={"VARIABLE": field_var(name, variables)},
        top_level=top,
    )


def set_var_from_block(
    b: Builder, name: str, reporter: str, variables: dict[str, str]
) -> str:
    setter = set_var(b, name, [3, reporter, [10, "0"]], variables)
    b.blocks[reporter]["parent"] = setter
    return setter


def increment_var(b: Builder, name: str, variables: dict[str, str]) -> str:
    return set_var_from_block(b, name, add_expr(b, name, 1, variables), variables)


def set_state_if(
    b: Builder, condition: str, state_value: int, variables: dict[str, str]
) -> str:
    setter = set_var(b, "state", input_num(state_value), variables)
    ctrl = b.add(
        "control_if",
        inputs={"CONDITION": [2, condition], "SUBSTACK": [2, setter]},
    )
    b.blocks[condition]["parent"] = ctrl
    b.blocks[setter]["parent"] = ctrl
    return ctrl


def if_block(b: Builder, condition: str, first_block: str) -> str:
    ctrl = b.add(
        "control_if",
        inputs={"CONDITION": [2, condition], "SUBSTACK": [2, first_block]},
    )
    b.blocks[condition]["parent"] = ctrl
    b.blocks[first_block]["parent"] = ctrl
    return ctrl


def repeat_until_block(b: Builder, condition: str, first_block: str) -> str:
    ctrl = b.add(
        "control_repeat_until",
        inputs={"CONDITION": [2, condition], "SUBSTACK": [2, first_block]},
    )
    b.blocks[condition]["parent"] = ctrl
    b.blocks[first_block]["parent"] = ctrl
    return ctrl


def motor_menu(b: Builder, motor: str, parent: str) -> str:
    return b.add(
        "IoTb_menu_MOTOR_MENU",
        parent=parent,
        fields={"MOTOR_MENU": [motor, None]},
        shadow=True,
    )


def direction_menu(b: Builder, direction: str, parent: str) -> str:
    return b.add(
        "IoTb_menu_DIRECTION_MENU",
        parent=parent,
        fields={"DIRECTION_MENU": [direction, None]},
        shadow=True,
    )


def motor_block(
    b: Builder,
    motor: str,
    direction: str,
    variables: dict[str, str],
    speed: int,
) -> str:
    block_id = b.add("IoTb_setMotorSpeed")
    motor_id = motor_menu(b, motor, block_id)
    direction_id = direction_menu(b, direction, block_id)
    b.blocks[block_id]["inputs"] = {
        "MOTOR": [1, motor_id],
        "DIRECTION": [1, direction_id],
        "SPEED": input_speed(speed),
    }
    return block_id


def motors_action(
    b: Builder,
    variables: dict[str, str],
    *,
    left_dir: str,
    right_dir: str,
    left_speed: int,
    right_speed: int,
) -> str:
    # A/B are left-side wheels in the existing Mars rover Python; C/D are right-side wheels.
    ids = [
        motor_block(b, "[12,21]", left_dir, variables, left_speed),
        motor_block(b, "[19,18]", left_dir, variables, left_speed),
        motor_block(b, "[2,4]", right_dir, variables, right_speed),
        motor_block(b, "[16,17]", right_dir, variables, right_speed),
    ]
    return b.chain(ids) or ids[0]


def wait_block(b: Builder, seconds: float) -> str:
    return b.add("control_wait", inputs={"DURATION": input_wait(seconds)})


def stop_action(b: Builder, variables: dict[str, str]) -> str:
    ids = [
        motor_block(b, "[12,21]", FORWARD_DIR, variables, 0),
        motor_block(b, "[19,18]", FORWARD_DIR, variables, 0),
        motor_block(b, "[2,4]", FORWARD_DIR, variables, 0),
        motor_block(b, "[16,17]", FORWARD_DIR, variables, 0),
    ]
    return b.chain(ids) or ids[0]


def rotate_action(b: Builder, variables: dict[str, str], direction: str) -> str:
    if direction == "left":
        return motors_action(
            b,
            variables,
            left_dir=BACKWARD_DIR,
            right_dir=FORWARD_DIR,
            left_speed=TURN_SPEED,
            right_speed=TURN_SPEED,
        )
    return motors_action(
        b,
        variables,
        left_dir=FORWARD_DIR,
        right_dir=BACKWARD_DIR,
        left_speed=TURN_SPEED,
        right_speed=TURN_SPEED,
    )


def action_if(
    b: Builder, variables: dict[str, str], state_value: int, action_first: str
) -> str:
    cond = eq_var(b, "state", state_value, variables)
    ctrl = b.add(
        "control_if",
        inputs={"CONDITION": [2, cond], "SUBSTACK": [2, action_first]},
    )
    b.blocks[cond]["parent"] = ctrl
    b.blocks[action_first]["parent"] = ctrl
    return ctrl


def make_setup_body(b: Builder, variables: dict[str, str]) -> str:
    setup = [
        set_var(b, name, input_num(value), variables)
        for name, value in VARIABLES
    ]
    return b.chain(setup)


def make_read_ir_body(b: Builder, variables: dict[str, str]) -> str:
    items: list[str] = []
    sensors = [
        ("S1", "34"),
        ("S2", "35"),
        ("S3", "32"),
        ("S4", "33"),
    ]
    for name, pin in sensors:
        cond = gt_analog_threshold(b, pin)
        setter = set_var(b, name, [3, cond, [10, "0"]], variables)
        b.blocks[cond]["parent"] = setter
        items.append(setter)
    return b.chain(items)


def make_decide_body(b: Builder, variables: dict[str, str]) -> str:
    lock_clear_hit = if_block(
        b,
        and2(
            b,
            eq_var(b, "junctionLock", 1, variables),
            all_equal(b, [("S1", 0), ("S4", 0)], variables),
        ),
        increment_var(b, "junctionClearCount", variables),
    )
    lock_clear_reset = if_block(
        b,
        and2(
            b,
            eq_var(b, "junctionLock", 1, variables),
            or2(b, eq_var(b, "S1", 1, variables), eq_var(b, "S4", 1, variables)),
        ),
        set_var(b, "junctionClearCount", input_num(0), variables),
    )
    unlock = if_block(
        b,
        and2(
            b,
            eq_var(b, "junctionLock", 1, variables),
            gt_var(b, "junctionClearCount", POST_TURN_CLEAR_NEED_MINUS_ONE, variables),
        ),
        chain_roots(
            b,
            [
                set_var(b, "junctionLock", input_num(0), variables),
                set_var(b, "junctionClearCount", input_num(0), variables),
            ],
        ),
    )
    reset_hits_while_locked = if_block(
        b,
        eq_var(b, "junctionLock", 1, variables),
        chain_roots(
            b,
            [
                set_var(b, "leftHitCount", input_num(0), variables),
                set_var(b, "rightHitCount", input_num(0), variables),
            ],
        ),
    )
    left_hit = if_block(
        b,
        eq_var(b, "S1", 1, variables),
        increment_var(b, "leftHitCount", variables),
    )
    left_clear = if_block(
        b,
        eq_var(b, "S1", 0, variables),
        set_var(b, "leftHitCount", input_num(0), variables),
    )
    right_hit = if_block(
        b,
        eq_var(b, "S4", 1, variables),
        increment_var(b, "rightHitCount", variables),
    )
    right_clear = if_block(
        b,
        eq_var(b, "S4", 0, variables),
        set_var(b, "rightHitCount", input_num(0), variables),
    )
    junction_checks = chain_roots(
        b,
        [
            left_hit,
            left_clear,
            right_hit,
            right_clear,
            # S1/S4 need several consecutive black reads before a junction is accepted.
            set_state_if(
                b,
                gt_var(b, "leftHitCount", JUNCTION_NEED_MINUS_ONE, variables),
                4,
                variables,
            ),
            # Right branch and crossroad both resolve to right turn because this check comes last.
            set_state_if(
                b,
                gt_var(b, "rightHitCount", JUNCTION_NEED_MINUS_ONE, variables),
                5,
                variables,
            ),
        ],
    )
    items: list[str] = [
        lock_clear_hit,
        lock_clear_reset,
        unlock,
        reset_hits_while_locked,
        set_var(b, "state", input_num(0), variables),
        set_state_if(b, all_equal(b, [("S2", 1), ("S3", 1)], variables), 1, variables),
        set_state_if(b, all_equal(b, [("S2", 1), ("S3", 0)], variables), 2, variables),
        set_state_if(b, all_equal(b, [("S2", 0), ("S3", 1)], variables), 3, variables),
        set_state_if(
            b,
            all_equal(b, [("S1", 0), ("S2", 0), ("S3", 0), ("S4", 0)], variables),
            0,
            variables,
        ),
        if_block(b, eq_var(b, "junctionLock", 0, variables), junction_checks),
    ]
    return b.chain(items)


def start_turn_sequence(b: Builder, variables: dict[str, str], direction: str) -> str:
    mode = 1 if direction == "left" else 2
    rotate_name = "左原地旋转" if direction == "left" else "右原地旋转"
    return chain_roots(
        b,
        [
            set_var(b, "turnMode", input_num(mode), variables),
            set_var(b, "turnStage", input_num(0), variables),
            set_var(b, "turnClearCount", input_num(0), variables),
            set_var(b, "junctionLock", input_num(0), variables),
            set_var(b, "junctionClearCount", input_num(0), variables),
            set_var(b, "leftHitCount", input_num(0), variables),
            set_var(b, "rightHitCount", input_num(0), variables),
            b.procedure_call("直行"),
            wait_block(b, DASH_TIME),
            b.procedure_call(rotate_name),
            wait_block(b, COOL_TIME),
        ],
    )


def finish_turn_sequence(b: Builder, variables: dict[str, str]) -> str:
    return chain_roots(
        b,
        [
            set_var(b, "turnMode", input_num(0), variables),
            set_var(b, "turnStage", input_num(0), variables),
            set_var(b, "turnClearCount", input_num(0), variables),
            set_var(b, "junctionLock", input_num(1), variables),
            set_var(b, "junctionClearCount", input_num(0), variables),
            set_var(b, "leftHitCount", input_num(0), variables),
            set_var(b, "rightHitCount", input_num(0), variables),
            set_var(b, "state", input_num(1), variables),
            b.procedure_call("直行"),
            wait_block(b, 0.15),
        ],
    )


def make_execute_body(b: Builder, variables: dict[str, str]) -> str:
    actions = [
        action_if(b, variables, 0, b.procedure_call("停止")),
        action_if(b, variables, 1, b.procedure_call("直行")),
        action_if(b, variables, 2, b.procedure_call("左侧减速纠偏")),
        action_if(b, variables, 3, b.procedure_call("右侧减速纠偏")),
        action_if(b, variables, 4, start_turn_sequence(b, variables, "left")),
        action_if(b, variables, 5, start_turn_sequence(b, variables, "right")),
    ]
    return b.chain(actions)


def turn_update_sequence(b: Builder, variables: dict[str, str], direction: str) -> str:
    if direction == "left":
        mode, first_sensor, second_sensor, rotate_name = 1, "S2", "S3", "左原地旋转"
    else:
        mode, first_sensor, second_sensor, rotate_name = 2, "S3", "S2", "右原地旋转"

    clear_hit = if_block(
        b,
        and2(
            b,
            eq_var(b, "turnStage", 0, variables),
            all_equal(b, [("S2", 0), ("S3", 0)], variables),
        ),
        increment_var(b, "turnClearCount", variables),
    )
    clear_reset = if_block(
        b,
        and2(
            b,
            eq_var(b, "turnStage", 0, variables),
            or2(b, eq_var(b, "S2", 1, variables), eq_var(b, "S3", 1, variables)),
        ),
        set_var(b, "turnClearCount", input_num(0), variables),
    )
    clear_ready = if_block(
        b,
        and2(
            b,
            eq_var(b, "turnStage", 0, variables),
            gt_var(b, "turnClearCount", TURN_CLEAR_NEED_MINUS_ONE, variables),
        ),
        set_var(b, "turnStage", input_num(1), variables),
    )
    first_seen = if_block(
        b,
        and2(
            b,
            eq_var(b, "turnStage", 1, variables),
            all_equal(b, [(first_sensor, 1), (second_sensor, 0)], variables),
        ),
        set_var(b, "turnStage", input_num(2), variables),
    )
    second_seen = if_block(
        b,
        and2(
            b,
            eq_var(b, "turnStage", 2, variables),
            eq_var(b, second_sensor, 1, variables),
        ),
        finish_turn_sequence(b, variables),
    )
    keep_turning = if_block(
        b,
        eq_var(b, "turnMode", mode, variables),
        b.procedure_call(rotate_name),
    )
    body = chain_roots(
        b,
        [
            clear_hit,
            clear_reset,
            second_seen,
            first_seen,
            clear_ready,
            keep_turning,
        ],
    )
    return if_block(b, eq_var(b, "turnMode", mode, variables), body)


def make_loop_logic_body(b: Builder, variables: dict[str, str]) -> str:
    normal = chain_roots(
        b,
        [
            make_decide_body(b, variables),
            make_execute_body(b, variables),
        ],
    )
    return chain_roots(
        b,
        [
            if_block(b, eq_var(b, "turnMode", 0, variables), normal),
            turn_update_sequence(b, variables, "left"),
            turn_update_sequence(b, variables, "right"),
        ],
    )


def build_blocks() -> tuple[dict, dict]:
    b = Builder()
    variables = var_ids()

    procedures = [
        (
            "停止",
            stop_action(b, variables),
            -760,
            920,
        ),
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
            920,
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
            920,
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
            920,
        ),
        ("左原地旋转", rotate_action(b, variables, "left"), -300, 1540),
        ("右原地旋转", rotate_action(b, variables, "right"), 400, 1540),
    ]
    for name, first, x, y in procedures:
        b.procedure_definition(name, first, x, y)

    setup = make_setup_body(b, variables)
    loop_first = chain_roots(
        b,
        [
            make_read_ir_body(b, variables),
            make_loop_logic_body(b, variables),
        ],
    )
    forever = b.add(
        "control_forever",
        inputs={"SUBSTACK": [2, loop_first]},
    )
    b.blocks[loop_first]["parent"] = forever
    main_first = chain_roots(b, [setup, forever])
    b.blocks[main_first]["topLevel"] = True
    b.blocks[main_first]["x"] = 80
    b.blocks[main_first]["y"] = -260
    return b.blocks, variables


def build_project(output: Path = OUTPUT) -> None:
    with zipfile.ZipFile(TEMPLATE, "r") as z:
        entries = {info.filename: z.read(info.filename) for info in z.infolist()}
        project = json.loads(entries["project.json"].decode("utf-8"))

    blocks, variables = build_blocks()

    stage = next(target for target in project["targets"] if target.get("isStage"))
    sprite = next(target for target in project["targets"] if not target.get("isStage"))
    stage["variables"] = {var_id: [name, value] for name, value in VARIABLES for var_id in [variables[name]]}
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
            "height": 180,
            "minimized": False,
            "text": (
                "AI试验：四路红外循迹\\n"
                "S1/S2/S3/S4 使用 AD34/AD35/AD32/AD33，默认阈值 2000。\\n"
                "规则：内侧双红外居中前进；偏左/偏右减速纠偏；左路口左转；右路口和十字路口右转。\\n"
                "硬件方向：本车前进需要四轮反转，生成器已按此修正。\\n"
                "结构：主循环直接读红外并判断，动作使用自制积木；turnMode=0 才允许四红外全白停车。"
                "进入路口后 turnMode 保持转弯状态，直到 S2/S3 按方向顺序重新入轨。"
                "转弯结束后 junctionLock 会暂时屏蔽 S1/S4，直到两侧红外连续回白。"
            ),
        }
    }
    project["extensions"] = ["IoTb"]
    project["isCodeMode"] = True
    project["peripheral"] = {"tabVisible": False, "id": "IoTb", "blocksXML": None}
    project.setdefault("meta", {})["agent"] = "AI generated four IR line tracker"

    entries["project.json"] = json.dumps(project, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for name, data in entries.items():
            z.writestr(name, data)
    print(f"Wrote: {output}")
    print(f"Blocks: {len(blocks)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a four-IR IoTb Mars rover .gw project.")
    parser.add_argument("--output", type=Path, default=OUTPUT, help="Output .gw path")
    args = parser.parse_args()
    build_project(args.output)
