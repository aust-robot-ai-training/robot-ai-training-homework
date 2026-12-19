"""P09/P10 | Image catalog.

Usage:
    python phase1/task04/catalog.py INPUT_DIR OUTPUT_CSV

Scans jpg/jpeg/png files recursively, records width, height, channel count and
file size in OUTPUT_CSV, and writes decode failures to
``<output_stem>_errors.csv``.  A one-line JSON statistic is printed to stdout.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from image_utils import image_channels, imread_unicode, iter_image_files


def build_catalog(input_dir, output_csv):
    """Build the catalog CSV and error CSV; return {"success": n, "failed": m}."""
    input_dir = Path(input_dir)
    output_csv = Path(output_csv)

    if not input_dir.is_dir():
        raise FileNotFoundError(f"输入目录不存在或不是目录：{input_dir}")

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    error_csv = output_csv.with_name(output_csv.stem + "_errors.csv")

    rows = []
    errors = []
    success = 0
    failed = 0

    for path in iter_image_files(input_dir):
        relative = path.relative_to(input_dir).as_posix()
        try:
            image = imread_unicode(path)
            if image is None:
                raise ValueError("无法读取或解码图片")
            height, width = image.shape[:2]
            rows.append(
                {
                    "relative_path": relative,
                    "width": width,
                    "height": height,
                    "channels": image_channels(image),
                    "bytes": path.stat().st_size,
                }
            )
            success += 1
        except Exception as exc:  # keep processing after a bad image
            errors.append({"relative_path": relative, "error": str(exc)})
            print(f"{relative}: {exc}", file=sys.stderr)
            failed += 1

    with output_csv.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["relative_path", "width", "height", "channels", "bytes"]
        )
        writer.writeheader()
        writer.writerows(rows)

    with error_csv.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=["relative_path", "error"])
        writer.writeheader()
        writer.writerows(errors)

    return {"success": success, "failed": failed}


def main(argv=None):
    parser = argparse.ArgumentParser(description="为图片目录生成清单和错误表")
    parser.add_argument("input_dir")
    parser.add_argument("output_csv")
    args = parser.parse_args(argv)
    try:
        stats = build_catalog(args.input_dir, args.output_csv)
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    print(json.dumps(stats, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
