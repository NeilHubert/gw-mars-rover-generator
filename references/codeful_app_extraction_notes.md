# GeWu / 格物编程 Local App Extraction Notes

Use these notes when the skill needs to verify whether an IoTb block, menu, or
Python generator exists in the locally installed GeWu app.

## Installed App

Detected local app:

- Display name: `格物编程`
- Version: `2.1.9`
- Install folder: `C:\Program Files (x86)\codeful-desktop`
- Electron bundle: `C:\Program Files (x86)\codeful-desktop\resources\app.asar`
- Main block/runtime bundle: `1.bundle.js` inside `app.asar`

The app also includes:

- `plugin\codeful_serial.exe`
- `libraries\Arduino\...`
- `Python36\...`
- `stage\...` media assets

## What Is Worth Extracting

Extract or refresh only durable, AI-useful material:

- IoTb/物联板 block catalog: opcodes, display text, argument names, menus, block types.
- Python generator coverage and snippets for hardware-sensitive blocks.
- Extension id/name and packaging expectations.
- Small GUI/import clues if a future `.gw` import probe is built.

Do not bulk-copy the full `app.asar`, large GUI bundle, or stage media library into
the skill. Keep extracted references compact and source-attributed.

## Refresh The IoTb Catalog

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\extract_codeful_iotb_catalog.py" `
  --json-output "$skillDir\references\iotb_blocks_catalog.json" `
  --md-output "$skillDir\references\iotb_blocks_catalog.md"
```

The extractor is heuristic because GeWu ships webpacked JavaScript. Review the
diff after refreshing. Keep the curated catalog if the extractor recovers an
extra commented/hidden block or misses a field.

## Direct Bundle Inspection

When debugging one block:

1. Grep the curated catalog first.
2. If unclear, search `1.bundle.js` inside `app.asar` using the extractor helper
   or a short ASAR reader script.
3. Look for both:
   - `opcode: '...'` under `IoTbBlock.getInfo()`
   - `Blockly.Python['IoTb_...']` generator implementation

Important verified generator facts from the local app:

- `IoTb_setMotorSpeed` clamps speed to `0..1023`, parses the motor menu as a two-pin JSON array, initializes both PWM pins at `20000`, and computes duty as `1023 - speed`.
- Direction `"1"` sets the first pin to `1023 - speed` and second pin to `1023`; direction `"0"` does the reverse. The Mars rover wiring still means practical forward movement uses `"0"` on all wheels.
- `IoTb_loadAnalogOutput` creates an ADC on the selected pin, uses `machine.ADC.ATTN_11DB`, and returns `adc.read()`.

## Python Code Generation Pipeline

The installed GeWu app already contains the real Python compiler used by code
mode. The important UI call in `1.bundle.js` is:

```text
this.ScratchBlocks.Python.workspaceToCode(this.workspace)
```

Observed pipeline:

1. `.gw` loads as a Scratch/GeWu `project.json`.
2. The Scratch VM/runtime owns targets, blocks, variables, and extensions.
3. The GUI receives `workspaceUpdate`, converts XML with
   `ScratchBlocks.Xml.textToDom(...)`, then loads it into the Blockly workspace
   with `ScratchBlocks.Xml.clearWorkspaceAndLoadFromXml(...)`.
4. Code mode calls `ScratchBlocks.Python.workspaceToCode(workspace)`.
5. Blockly dispatches each opcode to its `Blockly.Python[...]` generator, while
   `definitions_` accumulates imports and hardware initialization.
6. `Blockly.Python.finish(code)` emits imports/definitions plus the main body
   for the CodeMirror panel.

This is the preferred future route for exact `.gw` to `.py` export: load a
project through the local GeWu/ScratchBlocks runtime and call the shipped
generator. The current offline exporter is useful as a lightweight readable
fallback, but it can differ from GeWu's code mode on imports, variable name
cleanup, dynamic extension setup, and hardware initialization snippets.

Implemented probe:

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\compile_gw_with_codeful_probe.py" ".\project.gw" --output ".\project.py"
```

The probe does not launch the full elevated GeWu executable. Instead, it
extracts the bundled Python generator source from `1.bundle.js`, initializes a
minimal `Blockly.Python` runtime in headless Chrome/Edge, adapts
`.gw/project.json` blocks to the Blockly generator API, and calls
`Blockly.Python.workspaceToCode(workspace)`. It also inserts `# 积木：...`
comments using GeWu/IoTb block text and common control/operator labels. On
2026-05-20 it successfully compiled all 45 `.gw` projects from the user's
`新版物联板传感器说明` material set with no unsupported opcodes and Python syntax
checks passing for all outputs.

Known screenshot-matching generators:

- `control_forever` emits a `while True:` loop.
- `control_wait` adds `import time` and emits `time.sleep(...)`.
- `IoTb_setServoAngle` adds `import servo` and emits
  `servo.servo_write_angle(pin, angle)`.

## Future GUI Probe

The current skill validates `.gw` structurally but does not launch GeWu or run a
compiler/import probe. If this becomes necessary, base it on a small extracted
GUI subset rather than the full `app.asar`, mirroring the Scraino probe approach.
