# IoTb Mars Rover Behavior Notes

Use these notes when modifying rover `.gw` behavior.

## Proven Patterns

- For beginner S2/S3 line tracking, avoid `state` when clarity matters: four mutually exclusive `if` blocks can directly call motor actions.
- For junction turns, keep a main-loop state machine. `turnMode != 0` should suppress ordinary "all white -> stop" behavior until the rover has reacquired the line.
- After a turn, use a junction lock. While `junctionLock == 1`, ignore S1/S4 as junction triggers until both side sensors have returned to white for several consecutive reads.
- Prefer `assets/examples/AI试验-最简S2S3直线循迹-无state.gw` and `assets/examples/AI试验-四路红外循迹-路口右转优先.gw` as teaching/style references.
- For inspection, read `references/extracted_gw/*/SUMMARY.md` first and then the corresponding `project.json`. This is faster and clearer than opening a `.gw` zip directly.
- The mission-source Python files in `references/mission_source_python/` are useful but not authoritative. Read them for hardware helper functions, pins, and mission semantics; avoid copying their long compiled-block control flow.

## Local Course GW Library Lessons

`references/local_gw_library_manifest.md` indexes 64 real local `.gw` projects from the smart-car course and sensor lesson folders. Use it to find examples before opening the original files.

Useful observed patterns:

- Smart-car course files cover direct motor driving, circle/turn drawing, ultrasonic obstacle avoidance, infrared remote control, and digital infrared line tracking.
- Sensor lesson files cover ultrasonic, servo, buzzer, OLED, RGB, LED, MP3, Bluetooth, voice recognition, clock, light, sound, soil moisture, gas, vibration, Hall, flame, rain, joystick, button, and matrix-related examples.
- Several local line-tracking projects use digital infrared inputs on `34/35/32/33` (`IoTb_loadDigitalOutput`) rather than analog thresholding. Choose the read style to match the actual sensor module.
- Older course car examples sometimes use direction `"1"` for apparent forward motion. Do not blindly copy that into the Mars rover generator: the current rover rule remains forward = `"0"` (`反转`) unless the user says the wiring has changed.
- Many local examples place raw motor blocks directly in the main script. For generated classroom rover projects, prefer readable self-made action blocks even when the local example does not.

## Known GeWu Pitfalls

- Custom blocks are useful for motor actions, but sensor-reading custom blocks can compile into Python functions where assigned variables are local. If a variable is set in one custom block and read in another, test the compiled MicroPython before trusting it.
- `repeat until` may look right in `project.json` but behave differently after GeWu compiles/uploads. Prefer main-loop state variables for hardware behaviors that must persist.
- Avoid hidden dependencies on non-IoTb extensions. Set `project["extensions"]` to `["IoTb"]`.

## Tuning Knobs

- Analog threshold: default `2000`.
- Straight speed: default `520`.
- Correction slow side: default `300`.
- Turn speed: default `560`.
- Junction debounce: default side sensor count `> 3`.
- Turn-clear count: default center sensors white count `> 14`.
