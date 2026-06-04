#!/usr/bin/env python
"""Compile GeWu `.gw` projects with the Python generator shipped in GeWu.

This is a lightweight "factory compiler probe": it extracts the bundled
Blockly.Python generator source from the local GeWu/codeful `app.asar`, builds a
small workspace adapter for `.gw/project.json`, and calls
`Blockly.Python.workspaceToCode(workspace)` in a headless Chromium context.

It avoids launching the full GeWu executable, which may require elevation on
this machine. The per-opcode Python generator functions still come from the
installed GeWu bundle.
"""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import zipfile
from pathlib import Path
from typing import Any


DEFAULT_ASAR = Path(r"C:\Program Files (x86)\codeful-desktop\resources\app.asar")
CHROMIUM_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]

PYTHON_START_MARKER = (
    "// CONCATENATED MODULE: ./node_modules/scratch-gui/src/lib/"
    "scratch-blocks-modify/generators/python/motion.js"
)
PYTHON_END_MARKER = (
    "// CONCATENATED MODULE: ./node_modules/scratch-gui/src/lib/"
    "scratch-blocks-modify/generators/arduino/operators.js"
)
GUI_MODULE = "./node_modules/scratch-gui/src/components/gui/gui.jsx"
CATALOG_PATH = Path(__file__).resolve().parents[1] / "references" / "iotb_blocks_catalog.json"

BASIC_BLOCK_LABELS = {
    "control_wait": "等待 [DURATION] 秒",
    "control_repeat": "重复执行 [TIMES] 次",
    "control_forever": "重复执行",
    "control_if": "如果 [CONDITION] 那么",
    "control_if_else": "如果 [CONDITION] 那么，否则",
    "control_wait_until": "等待直到 [CONDITION]",
    "control_repeat_until": "重复执行直到 [CONDITION]",
    "control_stop_while": "跳出循环",
    "data_setvariableto": "将变量 [VARIABLE] 设为 [VALUE]",
    "data_changevariableby": "将变量 [VARIABLE] 增加 [VALUE]",
    "data_showvariable": "显示变量 [VARIABLE]",
    "data_hidevariable": "隐藏变量 [VARIABLE]",
    "operator_add": "[NUM1] + [NUM2]",
    "operator_subtract": "[NUM1] - [NUM2]",
    "operator_multiply": "[NUM1] * [NUM2]",
    "operator_divide": "[NUM1] / [NUM2]",
    "operator_gt": "[OPERAND1] > [OPERAND2]",
    "operator_lt": "[OPERAND1] < [OPERAND2]",
    "operator_equals": "[OPERAND1] = [OPERAND2]",
    "operator_and": "[OPERAND1] 且 [OPERAND2]",
    "operator_or": "[OPERAND1] 或 [OPERAND2]",
    "operator_not": "[OPERAND] 不成立",
    "operator_join": "连接 [STRING1] 和 [STRING2]",
    "operator_mod": "[NUM1] 除以 [NUM2] 的余数",
    "operator_mapping": "映射 [VALUE]",
    "math_number": "[NUM]",
    "math_integer": "[NUM]",
    "math_uint10_number": "[NUM]",
    "math_positive_number": "[NUM]",
    "math_whole_number": "[NUM]",
    "math_half_angle": "[NUM]",
    "text": "[TEXT]",
    "matrix_custom": "点阵图案",
    "procedures_definition": "定义自制积木",
    "procedures_call": "调用自制积木",
}


def read_asar_header(asar: Path) -> tuple[dict[str, Any], int]:
    with asar.open("rb") as f:
        prefix = f.read(16)
        if len(prefix) != 16:
            raise ValueError("ASAR header is too short")
        _header_size_1, _header_size, _header_size_2, json_size = struct.unpack("<IIII", prefix)
        header = json.loads(f.read(json_size).decode("utf-8"))
    payload_start = 16 + ((json_size + 3) // 4 * 4)
    return header, payload_start


def read_asar_file(asar: Path, header: dict[str, Any], payload_start: int, path: str) -> str:
    node = header
    for part in path.split("/"):
        node = node["files"][part]
    with asar.open("rb") as f:
        f.seek(payload_start + int(node["offset"]))
        return f.read(int(node["size"])).decode("utf-8", errors="replace")


def extract_js_string(text: str, start: int) -> str:
    eval_start = text.find('eval("', start)
    if eval_start < 0:
        raise ValueError("Could not locate webpack eval() source for gui.jsx")
    i = eval_start + len('eval("')
    raw: list[str] = []
    escaped = False
    while i < len(text):
        ch = text[i]
        if escaped:
            raw.append("\\" + ch)
            escaped = False
        elif ch == "\\":
            escaped = True
        elif ch == '"':
            break
        else:
            raw.append(ch)
        i += 1
    return json.loads('"' + "".join(raw) + '"')


def extract_codeful_python_generator(asar: Path) -> str:
    header, payload_start = read_asar_header(asar)
    bundle = read_asar_file(asar, header, payload_start, "1.bundle.js")
    module_start = bundle.find(f'"{GUI_MODULE}"')
    if module_start < 0:
        raise ValueError(f"Could not locate {GUI_MODULE} in 1.bundle.js")
    gui_source = extract_js_string(bundle, module_start)
    start = gui_source.find(PYTHON_START_MARKER)
    end = gui_source.find(PYTHON_END_MARKER)
    if start < 0 or end < 0 or end <= start:
        raise ValueError("Could not isolate bundled Python generator source")
    source = gui_source[start:end]
    # The concatenated generator source keeps one webpack external import for
    # `common.js`. The probe supplies a compact compatible `common` object.
    source = re.sub(
        r"// EXTERNAL MODULE: .*?generators/common\.js\r?\n"
        r"var common = __webpack_require__\([^\n]+\);\r?\n",
        "",
        source,
    )
    return source


def load_gw_project(path: Path) -> dict[str, Any]:
    with zipfile.ZipFile(path, "r") as z:
        return json.loads(z.read("project.json").decode("utf-8"))


def load_block_label_map() -> dict[str, str]:
    labels = dict(BASIC_BLOCK_LABELS)
    if CATALOG_PATH.exists():
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        for ext in catalog.get("extensions", []):
            for block in ext.get("blocks", []):
                text = block.get("text")
                if not text:
                    continue
                full_opcode = block.get("fullOpcode")
                opcode = block.get("opcode")
                if full_opcode:
                    labels[full_opcode] = text
                if opcode:
                    labels[opcode] = text
    return labels


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


PROBE_RUNTIME_JS = r"""
(() => {
  const common = {
    regQuotationMarks: /^['"]|['"]$/g,
    replaceQuotationMarks: value => String(value ?? '').replace(/^['"]|['"]$/g, ''),
    colorHexToRGB: value => {
      const hex = String(value || '#000000').replace('#', '');
      const n = parseInt(hex.length === 3 ? hex.split('').map(c => c + c).join('') : hex, 16);
      const r = (n >> 16) & 255;
      const g = (n >> 8) & 255;
      const b = n & 255;
      return '[' + r + ',' + g + ',' + b + ']';
    },
    ToModbusCRC16: value => String(value ?? ''),
    pinyin: {getFullChars: value => String(value ?? '').replace(/\W+/g, '_') || 'func'}
  };

  class Names {
    constructor() {}
    reset() {}
    setVariableMap(variableMap) {
      this.variableMap = variableMap || {};
    }
    getName(id, _type) {
      const raw = this.variableMap && this.variableMap[id] ? this.variableMap[id] : id;
      return this.safeName(raw);
    }
    getDistinctName(name, _type) {
      return this.safeName(name);
    }
    safeName(value) {
      let name = String(value ?? 'var').trim() || 'var';
      name = name.replace(/[^\w\u4e00-\u9fff]/g, '_');
      if (/^\d/.test(name)) name = '_' + name;
      return name;
    }
  }
  Names.DEVELOPER_VARIABLE_TYPE = 'developer';

  class Generator {
    constructor(name) {
      this.name_ = name;
      this.INDENT = '  ';
      this.COMMENT_WRAP = 60;
      this.RESERVED_WORDS_ = '';
      this.ORDER_OVERRIDES = [];
      this.FUNCTION_NAME_PLACEHOLDER_ = '%%CODEFUL_FUNCTION_NAME%%';
    }
    addReservedWords(words) {
      this.RESERVED_WORDS_ += (this.RESERVED_WORDS_ ? ',' : '') + words;
    }
    workspaceToCode(workspace) {
      let code = [];
      this.init(workspace);
      const blocks = workspace.getTopBlocks(true);
      for (const block of blocks) {
        let line = this.blockToCode(block);
        if (Array.isArray(line)) line = line[0];
        if (line) {
          if (block.outputConnection && this.scrubNakedValue) line = this.scrubNakedValue(line);
          code.push(line);
        }
      }
      let joined = code.join('\n');
      joined = this.finish(joined);
      joined = joined.replace(/^\s+\n/, '').replace(/\n\s+$/, '\n').replace(/[ \t]+\n/g, '\n');
      return joined;
    }
    blockToCode(block) {
      if (!block) return '';
      let generator = this[block.type];
      if (!generator && block.type && block.type.includes('_menu_')) {
        return [block.firstFieldValue(), this.ORDER_ATOMIC];
      }
      if (!generator) {
        block.workspace.recordUnsupported(block.type);
        return '# TODO_UNSUPPORTED(' + JSON.stringify(block.type) + ')\n';
      }
      let code = generator.call(block, block);
      if (Array.isArray(code)) return code;
      if (code === null || code === undefined) return '';
      let fullCode = this.scrub_ ? this.scrub_(block, String(code)) : String(code);
      if (fullCode.trim() && block.workspace && block.workspace.commentForBlock) {
        const comment = block.workspace.commentForBlock(block);
        if (comment) fullCode = comment + '\n' + fullCode;
      }
      return fullCode;
    }
    valueToCode(block, name, _order) {
      const target = block.targetForInput(name);
      if (!target) return block.literalForInput(name);
      const code = this.blockToCode(target);
      return Array.isArray(code) ? String(code[0]) : String(code);
    }
    statementToCode(block, name) {
      const target = block.targetForInput(name);
      if (!target) return '';
      const code = this.blockToCode(target);
      return this.prefixLines(Array.isArray(code) ? String(code[0]) : String(code), this.INDENT);
    }
    prefixLines(text, prefix) {
      if (!text) return '';
      return String(text)
        .split('\n')
        .map((line, index, arr) => (!line && index === arr.length - 1) ? line : prefix + line)
        .join('\n');
    }
    allNestedComments() {
      return '';
    }
    addLoopTrap(branch) {
      return branch;
    }
    provideFunction_(desiredName, codeLines) {
      const name = String(desiredName || 'generated_function').replace(/\W+/g, '_');
      const body = Array.isArray(codeLines) ? codeLines.join('\n') : String(codeLines);
      this.definitions_[name] = body.replace(new RegExp(this.FUNCTION_NAME_PLACEHOLDER_, 'g'), name);
      return name;
    }
  }

  const Blockly = {
    Generator,
    Names,
    Variables: {
      NAME_TYPE: 'variable',
      allDeveloperVariables: () => []
    },
    utils: {wrap: value => value || ''},
    INPUT_VALUE: 1,
    isNumber: value => /^-?\d+(\.\d+)?$/.test(String(value))
  };

  function literalAtom(atom) {
    if (Array.isArray(atom) && atom.length >= 2) {
      const kind = atom[0];
      const value = String(atom[1]);
      if ([4, 5, 6, 7, 8].includes(kind)) return value;
      if (kind === 9 || kind === 10 || kind === 11) return Blockly.Python.quote_(value);
      if (kind === 12) return value;
    }
    if (typeof atom === 'number') return String(atom);
    if (typeof atom === 'boolean') return atom ? 'True' : 'False';
    if (atom === null || atom === undefined) return 'None';
    return Blockly.Python.quote_(String(atom));
  }

  class ProbeBlock {
    constructor(id, data, workspace) {
      this.id = id;
      this.type = data.opcode;
      this.data = data;
      this.workspace = workspace;
      this.inputList = [];
      if (this.type === 'matrix_custom') {
        this.inputList = [{fieldRow: [{matrix_: this.getFieldValue('MATRIX_CUSTOM')}]}];
      }
      this.outputConnection = null;
      this.nextConnection = {
        targetBlock: () => data.next ? workspace.blocks[data.next] : null
      };
    }
    firstFieldValue() {
      const fields = this.data.fields || {};
      const first = Object.keys(fields)[0];
      return first ? String(fields[first][0]) : '';
    }
    getFieldValue(name) {
      const fields = this.data.fields || {};
      if (fields[name]) return String(fields[name][0]);
      const first = Object.keys(fields)[0];
      return first ? String(fields[first][0]) : '';
    }
    getField(name) {
      return {
        text_: this.getFieldValue(name),
        getText: () => this.getFieldValue(name)
      };
    }
    getInput(name) {
      return {connection: {targetBlock: () => this.targetForInput(name)}};
    }
    getInputTargetBlock(name) {
      return this.targetForInput(name);
    }
    getCommentText() {
      return '';
    }
    targetForInput(name) {
      const input = (this.data.inputs || {})[name];
      const id = this.inputBlockId(input);
      return id ? this.workspace.blocks[id] : null;
    }
    literalForInput(name) {
      const input = (this.data.inputs || {})[name];
      if (Array.isArray(input)) {
        for (let i = 1; i < input.length; i++) {
          const item = input[i];
          if (Array.isArray(item)) return literalAtom(item);
        }
      }
      return '';
    }
    inputBlockId(input) {
      if (!Array.isArray(input)) return null;
      for (let i = 1; i < input.length; i++) {
        if (typeof input[i] === 'string' && this.workspace.blocks[input[i]]) return input[i];
      }
      return null;
    }
  }

  class ProbeWorkspace {
    constructor(project) {
      this.project = project;
      this.options = {oneBasedIndex: true};
      this.blocks = {};
      this.variableMap = {};
      this.unsupported = {};
      for (const target of project.targets || []) {
        for (const [id, variable] of Object.entries(target.variables || {})) {
          this.variableMap[id] = Array.isArray(variable) ? variable[0] : id;
        }
      }
      for (const target of project.targets || []) {
        for (const [id, block] of Object.entries(target.blocks || {})) {
          this.blocks[id] = new ProbeBlock(id, block, this);
        }
      }
    }
    getVariableMap() {
      return this.variableMap;
    }
    getTopBlocks(ordered) {
      const tops = Object.values(this.blocks).filter(block => block.data.topLevel && !block.data.parent);
      if (ordered) {
        tops.sort((a, b) => (a.data.y || 0) - (b.data.y || 0) || (a.data.x || 0) - (b.data.x || 0));
      }
      return tops;
    }
    recordUnsupported(opcode) {
      this.unsupported[opcode] = (this.unsupported[opcode] || 0) + 1;
    }
    commentForBlock(block) {
      if (block.data.shadow || block.type.includes('_menu_')) return '';
      let template = window.__codefulProbe.labels[block.type] || block.type;
      template = template.replace(/\[([A-Z0-9_]+)\]/g, (_match, name) => {
        const value = block.describeInputOrField(name);
        return value === '' ? '[' + name + ']' : value;
      });
      return '# 积木：' + template;
    }
  }

  ProbeBlock.prototype.describeInputOrField = function(name) {
    const fields = this.data.fields || {};
    if (fields[name]) return String(fields[name][0]);
    const target = this.targetForInput(name);
    if (target) {
      const fieldValue = target.firstFieldValue();
      if (fieldValue !== '') return fieldValue;
      return window.__codefulProbe.labels[target.type] || target.type;
    }
    return this.literalForInput(name);
  };

  window.__codefulProbe = {Blockly, common, ProbeWorkspace, labels: {}};
})();
"""


def build_runtime_js(generator_source: str, label_map: dict[str, str]) -> str:
    return (
        PROBE_RUNTIME_JS
        + "\n"
        + "window.__codefulProbe.labels = "
        + json.dumps(label_map, ensure_ascii=False)
        + ";\n"
        + "var common = window.__codefulProbe.common;\n"
        + generator_source
        + "\n"
        + r"""
(() => {
  const {Blockly, ProbeWorkspace} = window.__codefulProbe;
  python(Blockly);
  window.__compileGwProjectWithCodeful = project => {
    const workspace = new ProbeWorkspace(project);
    let code = '';
    let error = null;
    try {
      code = Blockly.Python.workspaceToCode(workspace);
    } catch (e) {
      error = e && e.stack ? e.stack : String(e);
    }
    return {code, unsupported: workspace.unsupported, error};
  };
})();
"""
    )


class ProbeRunner:
    def __init__(self, runtime_js: str) -> None:
        self.runtime_js = runtime_js
        self.playwright: Any = None
        self.browser: Any = None
        self.page: Any = None

    def __enter__(self) -> "ProbeRunner":
        from playwright.sync_api import sync_playwright

        self.playwright = sync_playwright().start()
        launch_kwargs: dict[str, Any] = {"headless": True}
        for candidate in CHROMIUM_CANDIDATES:
            if candidate.exists():
                launch_kwargs["executable_path"] = str(candidate)
                break
        self.browser = self.playwright.chromium.launch(**launch_kwargs)
        self.page = self.browser.new_page()
        self.page.goto("about:blank")
        self.page.evaluate(self.runtime_js)
        return self

    def __exit__(self, _exc_type: Any, _exc: Any, _tb: Any) -> None:
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()

    def compile_project(self, project: dict[str, Any]) -> dict[str, Any]:
        return self.page.evaluate("project => window.__compileGwProjectWithCodeful(project)", project)


def iter_gw_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted(path.rglob("*.gw"))


def output_path_for(source: Path, input_root: Path, output: Path) -> Path:
    if input_root.is_file():
        return output if output.suffix.lower() == ".py" else output / (source.stem + ".py")
    rel = source.relative_to(input_root).with_suffix(".py")
    return output / rel


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Compile .gw with GeWu's bundled Blockly.Python generator probe.")
    parser.add_argument("input", type=Path, help=".gw file or directory containing .gw files")
    parser.add_argument("--output", type=Path, help="Output .py file or directory")
    parser.add_argument("--asar", type=Path, default=DEFAULT_ASAR)
    parser.add_argument("--summary-json", type=Path)
    args = parser.parse_args()

    if not args.input.exists():
        raise SystemExit(f"Input not found: {args.input}")
    if not args.asar.exists():
        raise SystemExit(f"GeWu app.asar not found: {args.asar}")

    generator_source = extract_codeful_python_generator(args.asar)
    runtime_js = build_runtime_js(generator_source, load_block_label_map())
    files = iter_gw_files(args.input)
    if not files:
        raise SystemExit(f"No .gw files found under: {args.input}")

    rows: list[dict[str, Any]] = []
    with ProbeRunner(runtime_js) as runner:
        for gw_path in files:
            project = load_gw_project(gw_path)
            result = runner.compile_project(project)
            out_path = None
            if args.output:
                out_path = output_path_for(gw_path, args.input, args.output)
                header = (
                    "# Generated by compile_gw_with_codeful_probe.py using the GeWu-bundled Blockly.Python generator.\n"
                    f"# Source: {gw_path}\n\n"
                )
                write_text(out_path, header + (result.get("code") or ""))
            rows.append(
                {
                    "source": str(gw_path),
                    "output": str(out_path) if out_path else None,
                    "error": result.get("error"),
                    "unsupported": result.get("unsupported") or {},
                    "code_length": len(result.get("code") or ""),
                }
            )
            status = "ERROR" if result.get("error") else "OK"
            print(f"{status} {gw_path}")
            if result.get("unsupported"):
                print(f"  unsupported: {result['unsupported']}")
            if result.get("error"):
                print(f"  error: {result['error'].splitlines()[0]}")

    if args.summary_json:
        write_text(args.summary_json, json.dumps(rows, ensure_ascii=False, indent=2))
    return 1 if any(row["error"] for row in rows) else 0


if __name__ == "__main__":
    raise SystemExit(main())
