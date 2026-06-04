# Natural Language to GW Workflow

Use this workflow when a user describes an arbitrary rover behavior in natural language.

## Goal

Produce a new `.gw` file that children can open in GeWu, not merely select one of the shipped examples. The shipped generators and extracted examples are starting points and style references.

## Steps

1. Restate the requested rover behavior as a short behavior spec.
2. Identify hardware inputs: infrared sensors, ultrasonic sensor, soil sensor, servo, buzzer, OLED, serial, or other IoTb blocks.
3. Identify motor actions and name them as self-made blocks, such as `直行`, `停止`, `左侧减速纠偏`, `右原地旋转`, `后退`, `横移`.
4. Decide the control shape:
   - Direct `if` actions for very small mutually exclusive logic.
   - `state` for multi-step sequences.
   - `turnMode`-style persistent modes for behaviors that must continue across main-loop ticks.
   - Lock/debounce counters for noisy sensors or post-action cooldowns.
5. Choose the closest generator as a starting point:
   - `generate_simple_s2s3_direct_gw.py` for minimal direct-condition logic.
   - `generate_simple_s2s3_line_gw.py` when a teaching example needs a visible `state`.
   - `generate_ir_tracking_gw.py` for persistent modes, turns, debounce, locks, and richer missions.
6. For hardware patterns not covered by the included generators, check
   `references/local_gw_library_manifest.md` for matching real local examples
   before inventing block shapes.
7. Create or patch a generator script in the user's workspace. Import or copy helper patterns from the skill scripts; do not write a `.gw` by hand unless the change is tiny and fully validated.
8. Generate the `.gw` into the user's workspace.
9. Validate zip structure, `project.json`, IoTb extension, asset presence, and block references.
10. In the final response, report the generated `.gw`, summarize behavior, and state what was structurally validated.

## When The User Provides An Existing `.gw`

If the task is to read, explain, modify, or debug an existing `.gw`, start by
inspecting it instead of guessing from file names:

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\inspect_gw_project.py" ".\input.gw"
```

Use the inspection summary to identify:

- IoTb extension and validation status.
- Stage variables/lists and self-made blocks.
- Analog/digital pins and motor direction/speed usage.
- Top-level scripts and procedure bodies.
- Comments embedded in the project.

Then extract only when you need the full `project.json` or assets:

```powershell
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\extract_gw_project.py" ".\input.gw" ".\input_extracted"
```

For modifications, preserve the original project as a source reference, write a
new generated `.gw` to the user's workspace, and validate the new file.

## Behavior Spec Template

Before coding, the agent should internally fill this:

```text
Inputs:
- S1/S2/S3/S4 pins and thresholds:
- Other sensors:

Self-made motor/action blocks:
- ...

Main loop:
1. Read sensors:
2. Update debounce/locks/modes:
3. Choose action:

States/modes:
- 0:
- 1:

Safety:
- Stop condition:
- Timeout or lock release:
```

## Important Constraints

- Keep sensor reads and cross-function state assignments in the main loop unless the compiled MicroPython has been tested.
- Use self-made blocks mostly for motor/action groups, not for sensor state mutation.
- Prefer main-loop state machines over `repeat until` for hardware behaviors that must persist.
- Always preserve the real rover direction rule: forward uses GeWu direction value `"0"` (`反转`).
- Do not import unrelated non-IoTb extensions unless the user explicitly asks.

## Mission Source Python

Read `references/mission_source_python/*.py` when a request involves repair, soil testing, obstacle clearing, pickup, servo, ultrasonic, or richer mission behavior. Treat those files as hardware and mission references; redesign the control flow for readability and robustness.
