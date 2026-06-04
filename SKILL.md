---
name: gw-mars-rover-generator
description: Turn natural-language rover behavior requests into GeWu/格物编程 `.gw` projects for an ESP32 IoTb/物联板 mecanum-wheel Mars rover. Use when Codex or another agent must design custom rover logic, generate a new `.gw` file, inspect IoTb blocks, adapt infrared tracking/junction/mission behavior, or create classroom-friendly GeWu projects with readable self-made blocks.
---

# GeWu Mars Rover GW Generator

Use this skill to translate a user's natural-language rover request into a new `.gw` file that children can open in GeWu. The included examples and scripts are starting points, not a fixed menu of outputs.

## Default Workflow

For clear small rover requests, use this quick workflow. Read
`references/natural_language_to_gw_workflow.md` when the request is broad,
ambiguous, mission-like, batch-oriented, or involves unfamiliar hardware blocks.

Then:

1. Convert the user's request into a behavior spec: inputs, action blocks, main loop, states/modes, locks/debounce, stop conditions.
2. Choose the lightest reliable generation route:
   - Example route: only when the user asks for one of the shipped examples exactly.
   - Builder route: create or patch a small Python builder in the user's workspace for most rover behaviors.
   - Raw route: edit an extracted project folder and repack it only for tiny precise block-graph changes.
   - Mission route: use mission-source Python as hardware/intent notes, then redesign the control flow as readable `.gw`.
3. Create or patch a generator script in the user's workspace when behavior differs from the included examples.
4. Generate a `.gw` file into the user's workspace.
5. Validate the `.gw` zip, `project.json`, assets, IoTb extension, block references, and self-made block calls unless the user explicitly asks to skip validation.

Do not simply run a fixed generator unless the user's request exactly matches that generator.

## Token-Efficient Lookup

Prefer targeted lookup over reading whole examples:

- Read `references/gw_block_shapes_cheatsheet.md` before opening large extracted `project.json` files for common IoTb, variable, procedure, control, and operator shapes.
- Use `rg -n "opcode|procedure_name|pin_name"` in `references/`, `scripts/`, or prior workspace builders before opening large files.
- Treat `references/iotb_blocks_catalog.json` as a grep target, not a file to load wholesale.
- Use `references/local_gw_library_manifest.md` to find real local examples from the user's smart-car and sensor lesson folders before opening the original `.gw`.
- Read `references/codeful_app_extraction_notes.md` only when the local GeWu app bundle must be refreshed or checked.
- Open `references/extracted_gw/*/SUMMARY.md` before `project.json`; only inspect the matching example's full graph.
- Read mission-source Python only for requests involving repair, soil, obstacles, pickup, ultrasonic, servo, buzzer, OLED, or richer mission actions.

## Rover Design Mindset

The examples are maps, not fences. Start from the intended classroom behavior
and physical rover motion, then choose the smallest block model that is clear
and tunable.

- For beginner line following, prefer direct mutually exclusive `if` blocks when that makes the lesson easier.
- For junctions, persistent turns, obstacle tasks, and noisy sensors, use main-loop state machines with counters and locks.
- Keep action names readable in Chinese: `直行`, `停止`, `左侧减速纠偏`, `右侧减速纠偏`, `左原地旋转`, `右原地旋转`, `后退`, `横移`, `取货`, `放下货物`.
- Do not hide important sensor state updates inside self-made blocks unless the compiled MicroPython has been tested.
- Include tuning variables or clearly named constants in the builder when thresholds, speeds, wait times, or debounce counts may need hardware adjustment.

## Rover Quality Gate

Before generating a nontrivial `.gw`, reject and redesign the plan if:

- It relies on a long `repeat until` or blocking wait where a main-loop state should keep the rover responsive.
- It uses S1/S4 side sensors as junction triggers without debounce or a post-turn lock.
- It overwrites `state` from several unrelated conditions in an order that makes priority accidental.
- It calls motor blocks directly everywhere instead of using readable self-made action blocks.
- It assumes forward direction `"1"`; this rover's forward direction is `"0"` (`反转`).
- It imports non-IoTb extensions without a user-facing reason.

## Starting Points

Use these scripts as templates to modify:

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\generate_simple_s2s3_direct_gw.py" --output ".\AI试验-最简S2S3直线循迹-无state.gw"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\generate_simple_s2s3_line_gw.py" --output ".\AI试验-最简S2S3直线循迹.gw"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\generate_ir_tracking_gw.py" --output ".\AI试验-四路红外循迹-路口右转优先.gw"
```

- `generate_simple_s2s3_direct_gw.py`: minimal direct-condition style.
- `generate_simple_s2s3_line_gw.py`: visible `state` teaching style.
- `generate_ir_tracking_gw.py`: richer state-machine style with persistent turn modes and locks.

Raw project packaging:

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\pack_raw_gw.py" ".\raw_gw_folder" --output ".\project.gw"
```

Reading and summarizing an arbitrary `.gw`:

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\inspect_gw_project.py" ".\project.gw"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\extract_gw_project.py" ".\project.gw" ".\project_extracted"
```

Compiling `.gw` to Python with the GeWu-bundled Blockly.Python generator probe:

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\compile_gw_with_codeful_probe.py" ".\project.gw" --output ".\project.py"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\compile_gw_with_codeful_probe.py" ".\folder_with_gw" --output ".\compiled_py" --summary-json ".\compile_summary.json"
```

Indexing a local folder of `.gw` examples:

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\index_gw_library.py" ".\folder_with_gw" --json-output ".\gw_manifest.json" --md-output ".\gw_manifest.md"
```

Refreshing the local GeWu IoTb catalog when the installed software changes:

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\extract_codeful_iotb_catalog.py" --json-output "$skillDir\references\iotb_blocks_catalog.json" --md-output "$skillDir\references\iotb_blocks_catalog.md"
```

For AI-readable inspection, prefer the unpacked projects:

- `references/extracted_gw/simple_s2s3_direct/SUMMARY.md`, then `project.json`
- `references/extracted_gw/four_ir_junction/SUMMARY.md`, then `project.json`
- `references/extracted_gw/base_iotb_project/SUMMARY.md` only when changing the packaging base

The copyable `.gw` examples live in `assets/examples/`. The generator base is `assets/base_iotb_project.gw`.

## Hardware Facts

- Board: GeWu IoTb/物联板, ESP32-based.
- Infrared sensors: `S1=AD34`, `S2=AD35`, `S3=AD32`, `S4=AD33`.
- Default black-line threshold: analog value `> 2000`.
- Motor pin groups: left side `A=[12,21]`, `B=[19,18]`; right side `C=[2,4]`, `D=[16,17]`.
- Real rover direction is reversed: forward movement requires GeWu direction menu value `"0"` (`反转`) on all wheels.
- Focus on the IoTb extension only unless the user explicitly asks for other hardware.

## Design Rules

Use self-made blocks for readable motor/action groups such as `直行`, `停止`, `左侧减速纠偏`, `右侧减速纠偏`, `左原地旋转`, `右原地旋转`, `后退`, `横移`.

Keep sensor reads and cross-function state updates in the main loop unless compiled MicroPython has been tested. GeWu custom blocks compile to Python functions, and assignments inside them can become local variables.

Use direct `if` blocks for tiny mutually exclusive logic. Use `state`, `turnMode`, `turnStage`, lock variables, and counters for multi-step or noisy hardware behavior. Prefer main-loop state machines over `repeat until` for persistent rover actions.

## References

Read only what the request needs:

- `references/natural_language_to_gw_workflow.md`: required workflow for arbitrary natural-language requests.
- `references/codeful_app_extraction_notes.md`: installed GeWu 2.1.9 app path and extraction/refresh notes.
- `references/gw_block_shapes_cheatsheet.md`: compact JSON shapes for common IoTb/rover blocks.
- `references/local_gw_library_manifest.md`: compact index of 64 real local `.gw` projects from `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码` and `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明`.
- `references/local_gw_library_manifest.json`: machine-readable version of the same local project index.
- `references/iotb_blocks_catalog.md`: human-readable IoTb block catalog.
- `references/iotb_blocks_catalog.json`: full IoTb block metadata.
- `references/GW_FORMAT_NOTES.md`: `.gw` zip/project notes.
- `references/rover_behavior_notes.md`: rover behavior patterns and tuning knobs.
- `references/extracted_gw/README.md`: unpacked `.gw` example map.
- `references/mission_source_python/修桥测土壤源代码.py`: mission-source Python for bridge/soil behavior.
- `references/mission_source_python/清理障碍物取货源代码.py`: mission-source Python for obstacle clearing/pickup behavior.

Mission-source Python is useful for pin names, helper functions, and mission intent; redesign the control flow for readable `.gw` projects rather than copying it wholesale.

## Validation

After generating a `.gw`:

1. Open it as a zip and parse `project.json`.
2. Check all `next`, `parent`, and input block references.
3. Confirm assets referenced by `md5ext` exist in the zip.
4. Confirm `project["extensions"] == ["IoTb"]`.
5. Run the skill-local structural validator:

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\validate_gw_project.py" ".\project.gw"
```

`GW VALIDATION OK` means the zip, JSON, assets, block references, variables, and
self-made block calls are structurally consistent. This is not a hardware test
or a GeWu compiler/upload test.

6. Confirm the output is in the user's workspace, not in this skill folder.

For `.gw` to `.py` work, prefer `scripts/compile_gw_with_codeful_probe.py`
when the user wants GeWu code-mode style Python. It extracts the official
Blockly.Python generator from the local GeWu `app.asar` and calls
`Blockly.Python.workspaceToCode(...)` through a minimal workspace adapter. The
probe also adds `# 积木：...` comments derived from GeWu/IoTb block text and
common control/operator block labels. Keep older pure-Python/offline exporters
only as readable fallbacks or diagnostics.

## Final Response

Reply in Chinese unless the user asks otherwise. Include the generated `.gw`
path, the behavior summary, which generator/script was created or changed, and
whether validation was structural only or hardware-tested.
