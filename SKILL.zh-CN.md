---
name: gw-mars-rover-generator
description: 将自然语言描述的小车行为需求转换成 ESP32 IoTb/物联板麦克纳姆轮火星车可打开的格物编程 `.gw` 项目。适用于需要设计自定义火星车逻辑、生成新的 `.gw` 文件、查看 IoTb 积木、改造红外循迹/路口/任务行为、制作带清晰自制积木的课堂项目。
---

# 格物火星车 GW 生成器

本 skill 的目标是：把用户用自然语言提出的小车运行需求，转换成孩子能在格物编程中打开和调试的 `.gw` 文件。内置示例和脚本只是起点，不是固定菜单。

## 默认流程

遇到清楚的小型火星车需求，直接走这个快速流程。需求比较宽、模糊、像完整任务、批量生成，或涉及不熟悉的硬件积木时，再先读：

`references/natural_language_to_gw_workflow.md`

然后执行：

1. 把用户需求整理成行为规格：输入、动作自制积木、主循环、状态/模式、锁定/防抖、停止条件。
2. 选择最轻且可靠的生成路线：
   - 示例路线：只有用户刚好要求内置示例时才直接生成。
   - Builder 路线：多数自定义火星车行为，在用户工作区新建或修改小型 Python builder。
   - Raw 路线：只有很小、很精确的积木图修改，才编辑展开目录并重新打包。
   - Mission 路线：任务源码只当硬件和意图参考，再重写成清晰的 `.gw` 控制流程。
3. 如果需求不同于内置示例，就在用户工作区新建或修改生成脚本。
4. 生成 `.gw` 到用户工作区。
5. 验证 `.gw` zip、`project.json`、资源文件、IoTb 扩展、block 引用和自制积木调用；除非用户明确要求跳过验证。

除非用户需求刚好等于某个内置示例，否则不要只运行固定脚本了事。

## 省 token 查表方式

优先精准查找，不要一上来读完整大文件：

- 常见 IoTb、变量、自制积木、控制和运算积木形状，先看 `references/gw_block_shapes_cheatsheet.md`。
- 用 `rg -n "opcode|自制积木名|pin_name"` 在 `references/`、`scripts/` 或用户工作区已有 builder 中定位，再打开附近内容。
- `references/iotb_blocks_catalog.json` 当作可 grep 的机器目录，不要整本读入。
- 查找真实本地例程时，先看 `references/local_gw_library_manifest.md`，再决定是否打开原始 `.gw`。
- 只有需要刷新或核对本机格物软件包时，才读 `references/codeful_app_extraction_notes.md`。
- 先看 `references/extracted_gw/*/SUMMARY.md`，确认匹配后再看对应 `project.json`。
- 只有涉及修桥、土壤、障碍物、取货、超声波、舵机、蜂鸣器、OLED 或复杂任务时才读 mission-source Python。

## 火星车设计心法

示例是地图，不是围栏。先从课堂上希望小车呈现的行为和真实运动出发，再选最小、清楚、可调的积木模型。

- 入门直线循迹：直接互斥 `如果` 比 `state` 更清楚时，就用直接条件。
- 路口、持续转弯、障碍任务、抖动传感器：用主循环状态机、计数器和锁变量。
- 动作名保持中文可读：`直行`、`停止`、`左侧减速纠偏`、`右侧减速纠偏`、`左原地旋转`、`右原地旋转`、`后退`、`横移`、`取货`、`放下货物`。
- 除非已经测试过编译后的 MicroPython，不要把关键传感器状态更新藏进自制积木。
- 阈值、速度、等待时间、防抖次数可能需要实车调参时，在 builder 中保留清楚的常量或变量。

## 火星车质量门

生成非平凡 `.gw` 前，如果计划出现这些情况，要重设方案：

- 用很长的 `repeat until` 或阻塞等待代替应由主循环状态维持的动作。
- S1/S4 作为路口触发，却没有防抖或转弯后的锁定。
- 多个无关条件随意覆盖 `state`，导致优先级靠积木顺序偶然成立。
- 到处直接放电机积木，而不是用可读的动作自制积木。
- 假设前进方向是 `"1"`；这台车前进方向应是 `"0"`（反转）。
- 没有用户理由就引入非 IoTb 扩展。

## 起点材料

这些脚本是可修改的模板：

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\generate_simple_s2s3_direct_gw.py" --output ".\AI试验-最简S2S3直线循迹-无state.gw"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\generate_simple_s2s3_line_gw.py" --output ".\AI试验-最简S2S3直线循迹.gw"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\generate_ir_tracking_gw.py" --output ".\AI试验-四路红外循迹-路口右转优先.gw"
```

- `generate_simple_s2s3_direct_gw.py`：最小直接条件风格。
- `generate_simple_s2s3_line_gw.py`：带 `state` 的教学风格。
- `generate_ir_tracking_gw.py`：更完整的状态机风格，含持续转弯模式和锁定。

Raw 项目打包：

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\pack_raw_gw.py" ".\raw_gw_folder" --output ".\project.gw"
```

读取和摘要任意 `.gw`：

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\inspect_gw_project.py" ".\project.gw"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\extract_gw_project.py" ".\project.gw" ".\project_extracted"
```

索引某个本地 `.gw` 例程目录：

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\index_gw_library.py" ".\folder_with_gw" --json-output ".\gw_manifest.json" --md-output ".\gw_manifest.md"
```

格物软件更新后刷新 IoTb 目录：

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\extract_codeful_iotb_catalog.py" --json-output "$skillDir\references\iotb_blocks_catalog.json" --md-output "$skillDir\references\iotb_blocks_catalog.md"
```

AI 阅读时优先看展开版：

- `references/extracted_gw/simple_s2s3_direct/SUMMARY.md`，再看 `project.json`
- `references/extracted_gw/four_ir_junction/SUMMARY.md`，再看 `project.json`
- 修改打包基底时再看 `references/extracted_gw/base_iotb_project/SUMMARY.md`

可复制的 `.gw` 示例在 `assets/examples/`。生成器基底是 `assets/base_iotb_project.gw`。

## 硬件事实

- 主控：格物 IoTb/物联板，ESP32。
- 红外：`S1=AD34`，`S2=AD35`，`S3=AD32`，`S4=AD33`。
- 默认黑线阈值：模拟量 `> 2000`。
- 电机引脚组：左侧 `A=[12,21]`、`B=[19,18]`；右侧 `C=[2,4]`、`D=[16,17]`。
- 实车电机方向接反：前进需要所有轮子使用格物方向值 `"0"`，即 `反转`。
- 除非用户明确要求，只关注 IoTb/物联板。

## 设计规则

用自制积木封装可读动作组，例如 `直行`、`停止`、`左侧减速纠偏`、`右侧减速纠偏`、`左原地旋转`、`右原地旋转`、`后退`、`横移`。

传感器读取和跨函数状态更新尽量放主循环。格物自制积木会编译成 Python 函数，函数内部赋值可能变成本地变量。

极小的互斥逻辑用直接 `如果`。多步骤或有抖动的硬件行为用 `state`、`turnMode`、`turnStage`、锁变量和计数器。持续动作优先用主循环状态机，不要依赖 `repeat until`。

## 参考资料

按需求读取：

- `references/natural_language_to_gw_workflow.md`：任意自然语言需求的必读流程。
- `references/codeful_app_extraction_notes.md`：本机格物编程 2.1.9 安装位置和扒取/刷新说明。
- `references/gw_block_shapes_cheatsheet.md`：常见 IoTb/火星车积木 JSON 形状速查。
- `references/local_gw_library_manifest.md`：从 `C:\Users\Admin\Desktop\智能车四轮\程序和PPT\代码` 与 `C:\Users\Admin\Desktop\智能车四轮\新版物联板传感器说明` 生成的 64 个真实本地 `.gw` 项目索引。
- `references/local_gw_library_manifest.json`：同一索引的机器可读版本。
- `references/iotb_blocks_catalog.md`：IoTb 积木目录。
- `references/iotb_blocks_catalog.json`：完整 IoTb 积木元数据。
- `references/GW_FORMAT_NOTES.md`：`.gw` zip/project 结构笔记。
- `references/rover_behavior_notes.md`：火星车行为模式和调参点。
- `references/extracted_gw/README.md`：展开后的 `.gw` 示例索引。
- `references/mission_source_python/修桥测土壤源代码.py`：修桥测土壤任务源码参考。
- `references/mission_source_python/清理障碍物取货源代码.py`：清障取货任务源码参考。

任务源码适合查引脚、辅助函数和任务意图；控制流程要重新设计成清晰可靠的 `.gw`。

## 验证

生成 `.gw` 后：

1. 当作 zip 打开，解析 `project.json`。
2. 检查所有 `next`、`parent` 和输入 block 引用。
3. 确认所有 `md5ext` 资源都在 zip 内。
4. 确认 `project["extensions"]` 是 `["IoTb"]`。
5. 运行 skill 内置结构验证器：

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\validate_gw_project.py" ".\project.gw"
```

`GW VALIDATION OK` 表示 zip、JSON、资源、block 引用、变量和自制积木调用在结构上自洽。这不是硬件测试，也不是格物编译/上传测试。

6. 确认输出在用户工作区，而不是 skill 文件夹。

## 最终回复

默认用中文回复。说明生成的 `.gw` 路径、行为摘要、新建或修改的生成脚本，以及验证是结构验证还是已经上车测试。
