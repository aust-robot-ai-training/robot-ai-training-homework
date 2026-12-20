"""Batch-resize images while preserving relative paths and image formats."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from image_utils import (
    ImageError,
    ensure_disjoint_directories,
    ensure_output_directory,
    read_image,
    resize_to_max_edge,
    save_image,
    scan_images,
)


def positive_integer(value: str) -> int:
    """Parse a positive CLI integer."""
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a positive integer") from exc
    if number <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def resize_images(
    input_dir: str | Path,
    output_dir: str | Path,
    max_edge: int = 160,
) -> dict[str, int]:
    """Resize all readable images and return success/skipped/failed counts."""
    if not isinstance(max_edge, int) or isinstance(max_edge, bool) or max_edge <= 0:
        raise ImageError("max edge must be a positive integer")

    source_root = Path(input_dir)
    candidates = scan_images(source_root)
    ensure_disjoint_directories(source_root, output_dir)
    target_root = ensure_output_directory(output_dir)

    statistics = {"success": 0, "skipped": 0, "failed": 0}
    for source, relative in candidates:
        target = target_root / relative
        if target.exists():
            statistics["skipped"] += 1
            continue
        try:
            image = read_image(source)
            resized = resize_to_max_edge(image, max_edge)
            save_image(target, resized)
            statistics["success"] += 1
        except (ImageError, OSError, ValueError) as exc:
            statistics["failed"] += 1
            print(f"{relative.as_posix()}: {exc}", file=sys.stderr)
    return statistics


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Resize a directory of images.")
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--max-edge", type=positive_integer, default=160)
    args = parser.parse_args(argv)

    try:
        statistics = resize_images(args.input_dir, args.output_dir, args.max_edge)
    except ImageError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(statistics, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
