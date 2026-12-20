"""Generate a metadata catalog and an error table for a directory of images."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys

from image_utils import ImageError, channel_count, read_image, scan_images


CATALOG_COLUMNS = ["relative_path", "width", "height", "channels", "bytes"]
ERROR_COLUMNS = ["relative_path", "error"]


def error_table_path(catalog_path: str | Path) -> Path:
    """Return the matching *_errors.csv path for a catalog CSV."""
    output = Path(catalog_path)
    return output.with_name(f"{output.stem}_errors.csv")


def generate_catalog(
    input_dir: str | Path,
    output_csv: str | Path,
) -> dict[str, int]:
    """Scan input_dir, write both CSV tables, and return success/failure counts."""
    candidates = scan_images(input_dir)
    output = Path(output_csv)
    errors_path = error_table_path(output)
    valid_rows: list[dict[str, object]] = []
    error_rows: list[dict[str, str]] = []

    for path, relative in candidates:
        relative_name = relative.as_posix()
        try:
            image = read_image(path)
            height, width = image.shape[:2]
            valid_rows.append(
                {
                    "relative_path": relative_name,
                    "width": width,
                    "height": height,
                    "channels": channel_count(image),
                    "bytes": path.stat().st_size,
                }
            )
        except (ImageError, OSError, ValueError) as exc:
            error_rows.append({"relative_path": relative_name, "error": str(exc)})
            print(f"{relative_name}: {exc}", file=sys.stderr)

    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(handle, fieldnames=CATALOG_COLUMNS)
            writer.writeheader()
            writer.writerows(valid_rows)
        with errors_path.open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(handle, fieldnames=ERROR_COLUMNS)
            writer.writeheader()
            writer.writerows(error_rows)
    except OSError as exc:
        raise ImageError(f"cannot write catalog output: {exc}") from exc

    return {"success": len(valid_rows), "failed": len(error_rows)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a catalog of readable images.")
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_csv", type=Path)
    args = parser.parse_args(argv)

    try:
        statistics = generate_catalog(args.input_dir, args.output_csv)
    except ImageError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(statistics, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
