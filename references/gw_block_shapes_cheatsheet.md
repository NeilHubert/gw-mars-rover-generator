# GW Block Shapes Cheatsheet

Use this file before opening large `project.json` examples. The shapes below are
the stable patterns used by the skill generators and extracted IoTb rover
projects.

## Basic Block Contract

Each block in a target's `blocks` map uses Scratch 3 style fields:

- `opcode`: block type, such as `IoTb_setMotorSpeed` or `control_if`
- `next`: next stack block id or `null`
- `parent`: containing/previous block id or `null`
- `inputs`: input name to Scratch input array
- `fields`: field name to `[value, id]`
- `shadow`: boolean
- `topLevel`: boolean; top-level blocks also need `x` and `y`

All referenced block ids in `next`, `parent`, and block-valued inputs must exist
in the same target's `blocks` map.

## Literals And Variables

Number literal:

```json
[1, [10, "2000"]]
```

Speed literal used by IoTb motor blocks:

```json
[1, [4, "520"]]
```

Wait-duration literal:

```json
[1, [5, "0.4"]]
```

Variable reporter input:

```json
[3, [12, "state", "ai_var_state"], [10, ""]]
```

Variable setter:

```json
{
  "opcode": "data_setvariableto",
  "inputs": {"VALUE": [1, [10, "0"]]},
  "fields": {"VARIABLE": ["state", "ai_var_state"]}
}
```

The variable id must exist in `stage["variables"]` or the current target's
`variables`. Current rover generators keep classroom variables on the stage.

## IoTb Analog Read

Analog pin menu shadow:

```json
{
  "opcode": "IoTb_menu_ANALOG_INPUT_PIN_MENU",
  "fields": {"ANALOG_INPUT_PIN_MENU": ["35", null]},
  "shadow": true
}
```

Analog reporter:

```json
{
  "opcode": "IoTb_loadAnalogOutput",
  "inputs": {"ANALOG_INPUT_PIN": [1, "pin_menu_block_id"]}
}
```

Threshold comparison for black-line detection:

```json
{
  "opcode": "operator_gt",
  "inputs": {
    "OPERAND1": [3, "analog_read_block_id", [10, ""]],
    "OPERAND2": [1, [10, "2000"]]
  }
}
```

Use `S1=AD34`, `S2=AD35`, `S3=AD32`, `S4=AD33` unless the physical wiring has
changed.

## IoTb Digital Read

Some local course line-tracking and obstacle examples use digital sensor modules
on the same ESP32 pins instead of analog thresholding.

Digital input pin menu shadow:

```json
{
  "opcode": "IoTb_menu_DIGITAL_INPUT_PIN_MENU",
  "fields": {"DIGITAL_INPUT_PIN_MENU": ["34", null]},
  "shadow": true
}
```

Digital read reporter:

```json
{
  "opcode": "IoTb_loadDigitalOutput",
  "inputs": {"DIGITAL_INPUT_PIN": [1, "pin_menu_block_id"]}
}
```

Digital output pin menu shadow:

```json
{
  "opcode": "IoTb_menu_DIGITAL_OUTPUT_PIN_MENU",
  "fields": {"DIGITAL_OUTPUT_PIN_MENU": ["23", null]},
  "shadow": true
}
```

Digital output command:

```json
{
  "opcode": "IoTb_setDigitalOutput",
  "inputs": {
    "DIGITAL_OUTPUT_PIN": [1, "pin_menu_block_id"],
    "LEVEL": [1, "level_menu_block_id"]
  }
}
```

Use analog read plus threshold for analog reflective sensors. Use digital read
for modules that already output `0/1`.

## IoTb Motor Action

Motor menu shadow:

```json
{
  "opcode": "IoTb_menu_MOTOR_MENU",
  "fields": {"MOTOR_MENU": ["[12,21]", null]},
  "shadow": true
}
```

Direction menu shadow:

```json
{
  "opcode": "IoTb_menu_DIRECTION_MENU",
  "fields": {"DIRECTION_MENU": ["0", null]},
  "shadow": true
}
```

Motor speed block:

```json
{
  "opcode": "IoTb_setMotorSpeed",
  "inputs": {
    "MOTOR": [1, "motor_menu_block_id"],
    "DIRECTION": [1, "direction_menu_block_id"],
    "SPEED": [1, [4, "520"]]
  }
}
```

Mars rover motor groups:

- left side: `"[12,21]"`, `"[19,18]"`
- right side: `"[2,4]"`, `"[16,17]"`
- real rover forward: direction `"0"` (`反转`) on all wheels
- reverse: direction `"1"` (`正转`) on all wheels
- in-place rotate: left side and right side use opposite directions

## Procedures / 自制积木

Prototype mutation:

```json
{
  "tagName": "mutation",
  "children": [],
  "proccode": "直行",
  "argumentids": "[]",
  "argumentnames": "[]",
  "argumentdefaults": "[]",
  "warp": "false"
}
```

Definition:

```json
{
  "opcode": "procedures_definition",
  "inputs": {"custom_block": [1, "prototype_block_id"]},
  "topLevel": true,
  "x": -300,
  "y": 620
}
```

Call:

```json
{
  "opcode": "procedures_call",
  "mutation": {"proccode": "直行", "argumentids": "[]", "argumentnames": "[]", "argumentdefaults": "[]", "warp": "false"}
}
```

Use self-made blocks primarily for motor/action groups. Keep sensor reads and
state mutation in the main loop unless uploaded MicroPython has been tested.

## Control And Operators

`control_forever` with stack input:

```json
{"opcode": "control_forever", "inputs": {"SUBSTACK": [2, "first_stack_block_id"]}}
```

`control_if`:

```json
{
  "opcode": "control_if",
  "inputs": {
    "CONDITION": [2, "condition_block_id"],
    "SUBSTACK": [2, "first_stack_block_id"]
  }
}
```

Common operators:

- `operator_equals`: `OPERAND1`, `OPERAND2`
- `operator_gt`: `OPERAND1`, `OPERAND2`
- `operator_and`: `OPERAND1`, `OPERAND2`
- `operator_or`: `OPERAND1`, `OPERAND2`
- `operator_add`: `NUM1`, `NUM2`

## Packaging Checklist

Before packing:

- Keep `project["extensions"] == ["IoTb"]`.
- Keep `project["peripheral"]` aligned with IoTb: `{"tabVisible": false, "id": "IoTb", "blocksXML": null}`.
- Ensure every `md5ext` in `costumes` and `sounds` exists in the `.gw` zip.
- Ensure all block references resolve in the same target.
- Run `scripts/validate_gw_project.py` on the output package.
