"""Batch resize images, preserve aspect ratio and channel count.

Usage:
    python phase1/task04/resize_images.py INPUT_DIR OUTPUT_DIR --max-edge M
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import cv2

from image_utils import imread_unicode, imwrite_unicode, iter_image_files


def resize_image_to_max_edge(image, max_edge):
    """Return image resized so its longest edge is at most max_edge."""
    height, width = image.shape[:2]
    longest = max(width, height)
    if longest <= max_edge:
        return image.copy()
    scale = max_edge / longest
    new_width = max(1, int(round(width * scale)))
    new_height = max(1, int(round(height * scale)))
    interpolation = cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR
    return cv2.resize(image, (new_width, new_height), interpolation=interpolation)


def _paths_overlap(first, second):
    return (
        first == second
        or first.is_relative_to(second)
        or second.is_relative_to(first)
    )


def resize_directory(input_dir, output_dir, max_edge=160):
    """Resize all candidate images preserving relative paths and extensions."""
    if isinstance(max_edge, bool) or not isinstance(max_edge, int) or max_edge <= 0:
        raise ValueError("--max-edge 必须是正整数")

    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    if not input_dir.is_dir():
        raise FileNotFoundError(f"输入目录不存在或不是目录：{input_dir}")

    input_abs = input_dir.resolve()
    output_abs = output_dir.resolve()
    if _paths_overlap(input_abs, output_abs):
        raise ValueError("输入目录和输出目录不能相同，也不能互相包含")

    output_abs.mkdir(parents=True, exist_ok=True)
    stats = {"success": 0, "skipped": 0, "failed": 0}

    for path in iter_image_files(input_abs):
        relative = path.relative_to(input_abs)
        destination = output_abs / relative
        try:
            image = imread_unicode(path)
            if image is None:
                raise ValueError("无法读取或解码图片")
            if destination.exists():
                stats["skipped"] += 1
                continue
            resized = resize_image_to_max_edge(image, max_edge)
            imwrite_unicode(destination, resized)
            stats["success"] += 1
        except Exception as exc:
            print(f"{relative.as_posix()}: {exc}", file=sys.stderr)
            stats["failed"] += 1

    return stats


def main(argv=None):
    parser = argparse.ArgumentParser(description="批量缩放图片并另存")
    parser.add_argument("input_dir")
    parser.add_argument("output_dir")
    parser.add_argument("--max-edge", type=int, default=160)
    args = parser.parse_args(argv)
    try:
        stats = resize_directory(args.input_dir, args.output_dir, args.max_edge)
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    print(json.dumps(stats, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
