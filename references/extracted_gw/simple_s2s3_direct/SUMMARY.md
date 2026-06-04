# Extracted GW Summary: AI试验-最简S2S3直线循迹-无state.gw

- extensions: `['IoTb']`
- targets: `2`
- sprite blocks: `87`
- stage variables: `S2, S3`
- self-made blocks: `停止, 右侧减速纠偏, 左侧减速纠偏, 直行`

## Common Opcodes

- `IoTb_menu_DIRECTION_MENU`: 16
- `IoTb_menu_MOTOR_MENU`: 16
- `IoTb_setMotorSpeed`: 16
- `operator_equals`: 8
- `control_if`: 4
- `data_setvariableto`: 4
- `operator_and`: 4
- `procedures_call`: 4
- `procedures_definition`: 4
- `procedures_prototype`: 4
- `IoTb_loadAnalogOutput`: 2
- `IoTb_menu_ANALOG_INPUT_PIN_MENU`: 2
- `operator_gt`: 2
- `control_forever`: 1

Read `project.json` for the full block graph.