# Extracted GW Summary: AI试验-四路红外循迹-路口右转优先.gw

- extensions: `['IoTb']`
- targets: `2`
- sprite blocks: `317`
- stage variables: `S1, S2, S3, S4, state, turnMode, turnStage, turnClearCount, junctionLock, junctionClearCount, leftHitCount, rightHitCount`
- self-made blocks: `停止, 右侧减速纠偏, 右原地旋转, 左侧减速纠偏, 左原地旋转, 直行`

## Common Opcodes

- `data_setvariableto`: 71
- `operator_equals`: 58
- `control_if`: 36
- `IoTb_menu_DIRECTION_MENU`: 24
- `IoTb_menu_MOTOR_MENU`: 24
- `IoTb_setMotorSpeed`: 24
- `operator_and`: 24
- `procedures_call`: 12
- `operator_gt`: 9
- `control_wait`: 6
- `procedures_definition`: 6
- `procedures_prototype`: 6
- `operator_add`: 5
- `IoTb_loadAnalogOutput`: 4
- `IoTb_menu_ANALOG_INPUT_PIN_MENU`: 4
- `operator_or`: 3
- `control_forever`: 1

Read `project.json` for the full block graph.