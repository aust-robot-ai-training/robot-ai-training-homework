"""Copy images into train, val, and test directories from a CSV manifest."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import sys

from image_utils import (
    IMAGE_SUFFIXES,
    ImageError,
    decode_image_bytes,
    ensure_disjoint_directories,
    ensure_output_directory,
    write_bytes_exclusive,
)


REQUIRED_COLUMNS = {"image_id", "relative_path", "group"}
VALID_GROUPS = {"train", "val", "test"}
IMAGE_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]+$")
CLEAN_COLUMNS = ["image_id", "relative_path", "group"]
ERROR_COLUMNS = ["line", "image_id", "error"]


def _manifest_path_is_safe(raw_path: str) -> bool:
    """Reject absolute paths and parent traversal before resolving a file."""
    if not raw_path or not raw_path.strip():
        return False
    windows_path = PureWindowsPath(raw_path)
    if windows_path.drive or windows_path.is_absolute():
        return False
    normalized = raw_path.replace("\\", "/")
    posix_path = PurePosixPath(normalized)
    if posix_path.is_absolute():
        return False
    return ".." not in posix_path.parts


def organize_images(
    input_root: str | Path,
    manifest_csv: str | Path,
    output_dir: str | Path,
) -> dict[str, int]:
    """Process a manifest in order and return success/failed record counts."""
    root = Path(input_root)
    if not root.is_dir():
        raise ImageError(f"input directory does not exist: {root}")
    ensure_disjoint_directories(root, output_dir)

    manifest = Path(manifest_csv)
    if not manifest.is_file():
        raise ImageError(f"manifest does not exist: {manifest}")

    try:
        with manifest.open("r", newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            columns = set(reader.fieldnames or [])
            missing = sorted(REQUIRED_COLUMNS - columns)
            if missing:
                raise ImageError(
                    f"manifest is missing required columns: {', '.join(missing)}"
                )

            output_root = ensure_output_directory(output_dir)
            clean_rows: list[dict[str, str]] = []
            error_rows: list[dict[str, str]] = []
            registered_ids: set[str] = set()
            root_resolved = root.resolve()

            def record_error(line: int, image_id: str, message: str) -> None:
                error_rows.append(
                    {"line": str(line), "image_id": image_id, "error": message}
                )

            for row in reader:
                line_number = reader.line_num
                image_id = row.get("image_id") or ""
                raw_relative_path = row.get("relative_path") or ""
                group = row.get("group") or ""

                if not IMAGE_ID_PATTERN.fullmatch(image_id):
                    record_error(line_number, image_id, "invalid image_id")
                    continue

                normalized_id = image_id.casefold()
                if normalized_id in registered_ids:
                    record_error(line_number, image_id, "duplicate image_id")
                    continue
                # A syntactically valid ID is registered at its first appearance,
                # even when another field in that row is invalid.
                registered_ids.add(normalized_id)

                if group not in VALID_GROUPS:
                    record_error(
                        line_number,
                        image_id,
                        f"invalid group {group!r}; expected train, val, or test",
                    )
                    continue
                if not _manifest_path_is_safe(raw_relative_path):
                    record_error(
                        line_number,
                        image_id,
                        "invalid relative_path: must stay inside the input directory",
                    )
                    continue

                relative_path = Path(raw_relative_path.replace("\\", "/"))
                source = (root / relative_path).resolve()
                if not source.is_relative_to(root_resolved):
                    record_error(
                        line_number,
                        image_id,
                        "invalid relative_path: path escapes the input directory",
                    )
                    continue
                if not source.is_file():
                    record_error(
                        line_number,
                        image_id,
                        f"missing image: {raw_relative_path}",
                    )
                    continue

                try:
                    suffix = source.suffix.lower()
                    if suffix not in IMAGE_SUFFIXES:
                        raise ImageError(
                            f"unsupported image extension: {source.suffix or '(none)'}"
                        )
                    source_bytes = source.read_bytes()
                    decode_image_bytes(source_bytes)
                except (ImageError, OSError) as exc:
                    record_error(line_number, image_id, f"unreadable image: {exc}")
                    continue

                target = output_root / group / f"{image_id}{suffix}"
                if target.exists():
                    record_error(
                        line_number,
                        image_id,
                        f"target already exists: {target.relative_to(output_root).as_posix()}",
                    )
                    continue
                try:
                    write_bytes_exclusive(target, source_bytes)
                except ImageError as exc:
                    record_error(line_number, image_id, str(exc))
                    continue

                clean_rows.append(
                    {
                        "image_id": image_id,
                        "relative_path": target.relative_to(output_root).as_posix(),
                        "group": group,
                    }
                )

            with (output_root / "clean.csv").open(
                "w", newline="", encoding="utf-8-sig"
            ) as handle:
                writer = csv.DictWriter(handle, fieldnames=CLEAN_COLUMNS)
                writer.writeheader()
                writer.writerows(clean_rows)
            with (output_root / "errors.csv").open(
                "w", newline="", encoding="utf-8-sig"
            ) as handle:
                writer = csv.DictWriter(handle, fieldnames=ERROR_COLUMNS)
                writer.writeheader()
                writer.writerows(error_rows)
    except ImageError:
        raise
    except (OSError, csv.Error, UnicodeError) as exc:
        raise ImageError(f"cannot process manifest: {exc}") from exc

    return {"success": len(clean_rows), "failed": len(error_rows)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Organize images using a CSV manifest.")
    parser.add_argument("input_root", type=Path)
    parser.add_argument("manifest_csv", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args(argv)

    try:
        statistics = organize_images(args.input_root, args.manifest_csv, args.output_dir)
    except ImageError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(statistics, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
