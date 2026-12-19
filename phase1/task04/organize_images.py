"""Organize valid images into train/val/test according to a CSV manifest.

Usage:
    python phase1/task04/organize_images.py INPUT_ROOT MANIFEST_CSV OUTPUT_DIR

Outputs clean.csv and errors.csv in OUTPUT_DIR.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import sys
from pathlib import Path

from image_utils import imread_unicode

VALID_GROUPS = {"train", "val", "test"}
ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]+$")
REQUIRED_COLUMNS = {"image_id", "relative_path", "group"}


def _paths_overlap(first, second):
    return (
        first == second
        or first.is_relative_to(second)
        or second.is_relative_to(first)
    )


def organize_images(input_root, manifest_csv, output_dir):
    input_dir = Path(input_root)
    manifest = Path(manifest_csv)
    output = Path(output_dir)

    if not input_dir.is_dir():
        raise FileNotFoundError(f"输入目录不存在或不是目录：{input_dir}")
    if not manifest.is_file():
        raise FileNotFoundError(f"清单 CSV 不存在：{manifest}")

    input_abs = input_dir.resolve()
    output_abs = output.resolve()
    if _paths_overlap(input_abs, output_abs):
        raise ValueError("输入目录和输出目录不能相同，也不能互相包含")

    with manifest.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not REQUIRED_COLUMNS.issubset(set(reader.fieldnames)):
            raise ValueError("清单缺少必要列：image_id, relative_path, group")

        output_abs.mkdir(parents=True, exist_ok=True)
        clean = []
        errors = []
        seen_ids = set()
        success = 0
        failed = 0

        for row in reader:
            line_number = reader.line_num
            image_id = (row.get("image_id") or "").strip()
            relative = (row.get("relative_path") or "").strip()
            group = (row.get("group") or "").strip()
            try:
                if not ID_PATTERN.fullmatch(image_id):
                    raise ValueError("image_id 格式无效")
                key = image_id.lower()
                if key in seen_ids:
                    raise ValueError("重复的 image_id")
                # Register valid-form IDs on first sight, even if later fields fail.
                seen_ids.add(key)

                if group not in VALID_GROUPS:
                    raise ValueError(f"分组值无效：{group}")
                if not relative:
                    raise ValueError("缺少 relative_path")

                relative_path = Path(relative)
                if relative_path.is_absolute():
                    raise ValueError("relative_path 必须是相对路径")

                source = (input_abs / relative_path).resolve()
                if not source.is_relative_to(input_abs) or source == input_abs:
                    raise ValueError("relative_path 超出输入目录")
                if not source.is_file():
                    raise ValueError("图片文件不存在")

                image = imread_unicode(source)
                if image is None:
                    raise ValueError("图片损坏或无法解码")

                destination = output_abs / group / (key + source.suffix.lower())
                if destination.exists():
                    raise ValueError("目标文件已存在")

                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, destination)
                clean.append(
                    {
                        "image_id": image_id,
                        "relative_path": destination.relative_to(output_abs).as_posix(),
                        "group": group,
                    }
                )
                success += 1
            except Exception as exc:
                errors.append(
                    {"line": line_number, "image_id": image_id, "error": str(exc)}
                )
                failed += 1

    with (output_abs / "clean.csv").open(
        "w", newline="", encoding="utf-8-sig"
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=["image_id", "relative_path", "group"])
        writer.writeheader()
        writer.writerows(clean)

    with (output_abs / "errors.csv").open(
        "w", newline="", encoding="utf-8-sig"
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=["line", "image_id", "error"])
        writer.writeheader()
        writer.writerows(errors)

    return {"success": success, "failed": failed}


def main(argv=None):
    parser = argparse.ArgumentParser(description="按 CSV 清单整理图片")
    parser.add_argument("input_root")
    parser.add_argument("manifest_csv")
    parser.add_argument("output_dir")
    args = parser.parse_args(argv)
    try:
        stats = organize_images(args.input_root, args.manifest_csv, args.output_dir)
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    print(json.dumps(stats, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
