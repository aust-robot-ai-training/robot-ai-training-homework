"""Image data helpers shared by the workbench UI and command-line tools."""

from __future__ import annotations

from pathlib import Path
import sys

import cv2
import numpy as np


TASK04_DIR = Path(__file__).resolve().parent.parent
if str(TASK04_DIR) not in sys.path:
    sys.path.insert(0, str(TASK04_DIR))

from catalog import generate_catalog  # noqa: E402
from image_utils import (  # noqa: E402
    ImageError,
    channel_count,
    read_image,
    save_image,
)
from organize_images import organize_images  # noqa: E402
from overlay import composite_overlay  # noqa: E402
from resize_images import resize_images  # noqa: E402


def load_original_image(
    path: str | Path,
) -> tuple[np.ndarray, np.ndarray, int]:
    """Load an image and normalize it into an editable three-channel BGR array."""
    raw = read_image(path)
    channels = channel_count(raw)
    if channels == 1:
        editable = cv2.cvtColor(raw, cv2.COLOR_GRAY2BGR)
    elif channels == 3:
        editable = raw.copy()
    elif channels == 4:
        alpha = raw[:, :, 3:4].astype(np.float32) / 255.0
        foreground = raw[:, :, :3].astype(np.float32)
        editable = np.clip(
            np.rint(foreground * alpha + 255.0 * (1.0 - alpha)),
            0,
            255,
        ).astype(np.uint8)
    else:
        raise ImageError(f"unsupported channel count: {channels}")
    return raw, editable, channels


def load_image(path: str | Path) -> np.ndarray:
    """Decode an image with its original channels and alpha information."""
    return read_image(path)


def save_png(path: str | Path, image: np.ndarray) -> None:
    """Save an image as PNG, creating parent directories."""
    save_image(path, image)


def apply_logo_overlay(
    background: np.ndarray,
    logo: np.ndarray,
    width: int,
    x: int,
    y: int,
) -> np.ndarray:
    """Reuse the P14 alpha-compositing implementation."""
    return composite_overlay(background, logo, width, x, y)


def run_catalog(input_dir: str | Path, output_csv: str | Path) -> dict[str, int]:
    """Generate the image catalog and errors CSV for the batch page."""
    return generate_catalog(input_dir, output_csv)


def run_resize(
    input_dir: str | Path,
    output_dir: str | Path,
    max_edge: int = 160,
) -> dict[str, int]:
    """Run the same resize operation exposed by resize_images.py."""
    return resize_images(input_dir, output_dir, max_edge)


def run_organize(
    input_root: str | Path,
    manifest_csv: str | Path,
    output_dir: str | Path,
) -> dict[str, int]:
    """Run the same manifest organization operation exposed by the CLI."""
    return organize_images(input_root, manifest_csv, output_dir)
