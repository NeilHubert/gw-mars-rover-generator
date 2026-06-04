# GW Format Notes

这些记录来自当前工作空间里的 `.gw` 样例。

## 文件结构

`.gw` 是 ZIP 容器，里面至少包含：

- `project.json`
- Scratch/Scraino 风格资源文件，例如 `.svg` 和 `.wav`

火星车样例的 `project.json` 顶层字段包括：

- `targets`
- `monitors`
- `extensions`
- `isCodeMode`
- `peripheral`
- `meta`

`extensions` 为 `["IoTb"]`，说明它依赖格物编程的 IoTb 扩展。

## 火星车模板

两个火星车 `.gw` 主要差异集中在启动时写入 `task` 列表的字符串：

```text
0,"无任务"
0,"右转"
0,"修桥任务"
"end","end"
```

这些字符串由一串 `advanced_list_append` 积木写入全局列表变量 `task`。生成器现在就是沿着这条 append 链替换字符串。

## 已识别的任务过程

从 `procedures_prototype` 和 Python 源码中识别到的任务过程包括：

- `无任务`
- `前进任务`
- `后转`
- `左转`
- `右转`
- `前进`
- `后退`
- `加速`
- `直接后转`
- `修桥任务`
- `测土壤任务`
- `取货`
- `放下货物`

`清理障碍物` 也是过程，但在当前执行器里由 `task[0][0] == 4` 触发，不是由 `renwu == "清理障碍物"` 触发。

## 读取已有 GW 的推荐方式

优先使用结构摘要工具，而不是直接翻完整 `project.json`：

```powershell
$skillDir = "C:\Users\Admin\.codex\skills\gw-mars-rover-generator"
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\inspect_gw_project.py" ".\input.gw"
```

它会输出：

- `extensions`、`isCodeMode` 和结构验证状态。
- 各 target 的变量、列表、注释和顶层脚本预览。
- 自制积木定义、调用次数和简短 body 预览。
- IoTb 模拟/数字管脚、电机方向和速度使用情况。
- 常见 opcode 统计。

需要完整资产或精确改图时再解包：

```powershell
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\extract_gw_project.py" ".\input.gw" ".\input_extracted"
```

批量目录索引用：

```powershell
& "C:\Users\Admin\.conda\envs\codex-clean\python.exe" "$skillDir\scripts\index_gw_library.py" ".\folder_with_gw" --json-output ".\gw_manifest.json" --md-output ".\gw_manifest.md"
```
