#!/usr/bin/env python
"""Pack a raw GeWu project folder into a .gw zip.

Use this for precise one-off edits where a prepared folder already contains a
valid `project.json` plus every asset referenced by `md5ext`.
"""

from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

from validate_gw_project import load_project, validate_project


def iter_files(folder: Path):
    for path in sorted(folder.rglob("*")):
        if path.is_file():
            yield path


def pack_folder(raw_dir: Path, output: Path) -> None:
    if not raw_dir.is_dir():
        raise ValueError(f"raw project folder does not exist: {raw_dir}")
    if not (raw_dir / "project.json").is_file():
        raise ValueError("raw project folder must contain project.json")

    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for path in iter_files(raw_dir):
            z.write(path, path.relative_to(raw_dir).as_posix())


def main() -> int:
    parser = argparse.ArgumentParser(description="Pack a raw GeWu project folder into a .gw file.")
    parser.add_argument("raw_dir", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--skip-validation", action="store_true")
    args = parser.parse_args()

    try:
        pack_folder(args.raw_dir, args.output)
        if not args.skip_validation:
            project, zip_names = load_project(args.output)
            errors, warnings, summary = validate_project(project, zip_names, strict_iotb=True)
            if errors:
                print("Packed, but validation failed:")
                for error in errors:
                    print(f"- ERROR: {error}")
                for warning in warnings:
                    print(f"- WARN: {warning}")
                return 1
            print("GW PACK OK")
            print(f"- wrote: {args.output}")
            print(f"- blocks: {summary['blocks']}")
            for warning in warnings:
                print(f"- WARN: {warning}")
        else:
            print(f"Wrote: {args.output}")
    except Exception as exc:
        print(f"GW PACK FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
