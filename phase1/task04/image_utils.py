"""Shared image helpers for the phase 1 task 4 command-line programs."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import cv2
import numpy as np


IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png"}


class ImageError(ValueError):
    """Raised when an image or image parameter is invalid."""


def read_image(path: str | Path, flags: int = cv2.IMREAD_UNCHANGED) -> np.ndarray:
    """Decode an image without losing Unicode-path or channel information."""
    source = Path(path)
    try:
        encoded = np.fromfile(source, dtype=np.uint8)
    except OSError as exc:
        raise ImageError(f"cannot read {source}: {exc}") from exc
    if encoded.size == 0:
        raise ImageError(f"cannot decode {source}: file is empty")
    image = cv2.imdecode(encoded, flags)
    if image is None:
        raise ImageError(f"cannot decode {source}: unsupported or damaged image")
    return image


def decode_image_bytes(encoded: bytes, flags: int = cv2.IMREAD_UNCHANGED) -> np.ndarray:
    """Decode in-memory image bytes and reject damaged data."""
    if not encoded:
        raise ImageError("cannot decode image: file is empty")
    array = np.frombuffer(encoded, dtype=np.uint8)
    image = cv2.imdecode(array, flags)
    if image is None:
        raise ImageError("cannot decode image: unsupported or damaged image")
    return image


def encode_image(path: str | Path, image: np.ndarray) -> np.ndarray:
    """Encode an image using the output path's extension."""
    suffix = Path(path).suffix.lower()
    if suffix not in IMAGE_SUFFIXES:
        raise ImageError(f"unsupported output image format: {suffix or '(none)'}")
    try:
        ok, encoded = cv2.imencode(suffix, image)
    except cv2.error as exc:
        raise ImageError(f"cannot encode image as {suffix}: {exc}") from exc
    if not ok:
        raise ImageError(f"cannot encode image as {suffix}")
    return encoded


def save_image(path: str | Path, image: np.ndarray) -> None:
    """Save an image, creating parent directories as needed."""
    target = Path(path)
    encoded = encode_image(target, image)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        encoded.tofile(target)
    except OSError as exc:
        raise ImageError(f"cannot write {target}: {exc}") from exc


def write_bytes_exclusive(path: str | Path, data: bytes) -> None:
    """Write a new file without ever replacing an existing target."""
    target = Path(path)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as handle:
            handle.write(data)
    except FileExistsError as exc:
        raise ImageError(f"target already exists: {target}") from exc
    except OSError as exc:
        raise ImageError(f"cannot write {target}: {exc}") from exc


def channel_count(image: np.ndarray) -> int:
    """Return the number of channels represented by an OpenCV array."""
    if image.ndim == 2:
        return 1
    if image.ndim == 3:
        return int(image.shape[2])
    raise ImageError(f"unexpected image shape: {image.shape}")


def scan_images(input_dir: str | Path) -> list[tuple[Path, Path]]:
    """Return candidate images as (absolute path, relative POSIX path) pairs."""
    root = Path(input_dir)
    if not root.is_dir():
        raise ImageError(f"input directory does not exist: {root}")

    candidates: list[tuple[Path, Path]] = []
    for path in root.rglob("*"):
        if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES:
            candidates.append((path, path.relative_to(root)))
    candidates.sort(key=lambda item: item[1].as_posix().casefold())
    return candidates


def ensure_output_directory(path: str | Path) -> Path:
    """Create and validate an output directory."""
    output = Path(path)
    try:
        output.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise ImageError(f"cannot create output directory {output}: {exc}") from exc
    if not output.is_dir():
        raise ImageError(f"output path is not a directory: {output}")
    return output


def ensure_disjoint_directories(first: str | Path, second: str | Path) -> None:
    """Reject equal, nested, or containing input/output directories."""
    left = Path(first).resolve()
    right = Path(second).resolve()
    if left == right or right.is_relative_to(left) or left.is_relative_to(right):
        raise ImageError(
            f"input and output directories must not contain each other: {first}, {second}"
        )


def convert_to_bgr(image: np.ndarray) -> np.ndarray:
    """Convert an accepted background image to a three-channel BGR array."""
    channels = channel_count(image)
    if channels == 1:
        return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    if channels == 3:
        return image.copy()
    raise ImageError(f"expected a grayscale or three-channel image, got {channels} channels")


def resize_to_max_edge(image: np.ndarray, max_edge: int) -> np.ndarray:
    """Scale an image down so its longer edge does not exceed max_edge."""
    if not isinstance(max_edge, int) or isinstance(max_edge, bool) or max_edge <= 0:
        raise ImageError("max edge must be a positive integer")
    height, width = image.shape[:2]
    longest = max(width, height)
    if longest <= max_edge:
        return image.copy()

    scale = max_edge / longest
    new_width = max(1, int(round(width * scale)))
    new_height = max(1, int(round(height * scale)))
    interpolation = cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR
    return cv2.resize(image, (new_width, new_height), interpolation=interpolation)


def normalize_preferred_suffix(suffix: str) -> str:
    """Return a lowercase suffix suitable for generated target names."""
    lowered = suffix.lower()
    if lowered not in IMAGE_SUFFIXES:
        raise ImageError(f"unsupported image extension: {suffix or '(none)'}")
    return lowered


def iter_relative_posix(paths: Iterable[Path]) -> Iterable[str]:
    """Yield POSIX-style path strings."""
    for path in paths:
        yield path.as_posix()
