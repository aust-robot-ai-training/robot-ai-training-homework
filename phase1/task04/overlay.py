"""Composite a scaled transparent PNG logo onto a background image."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

import cv2
import numpy as np

from image_utils import ImageError, channel_count, convert_to_bgr, read_image, save_image


def _scaled_logo(logo: np.ndarray, width: int) -> np.ndarray:
    """Validate and proportionally resize an RGBA logo to the requested width."""
    if channel_count(logo) != 4:
        raise ImageError("logo must be a PNG image with an alpha channel (4 channels)")
    if not isinstance(width, int) or isinstance(width, bool) or width <= 0:
        raise ImageError("logo width must be a positive integer")

    height, original_width = logo.shape[:2]
    new_height = max(1, int(round(height * width / original_width)))
    scale = width / original_width
    interpolation = cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR
    return cv2.resize(logo, (width, new_height), interpolation=interpolation)


def composite_overlay(
    background: np.ndarray,
    logo: np.ndarray,
    width: int,
    x: int = 10,
    y: int = 10,
) -> np.ndarray:
    """Return a three-channel image with the alpha logo blended at (x, y)."""
    canvas = convert_to_bgr(background)
    scaled = _scaled_logo(logo, width)

    if not isinstance(x, int) or isinstance(x, bool) or x < 0:
        raise ImageError("x must be a non-negative integer")
    if not isinstance(y, int) or isinstance(y, bool) or y < 0:
        raise ImageError("y must be a non-negative integer")

    canvas_height, canvas_width = canvas.shape[:2]
    logo_height, logo_width = scaled.shape[:2]
    if x + logo_width > canvas_width or y + logo_height > canvas_height:
        raise ImageError(
            "logo position is out of bounds: "
            f"logo box ({x}, {y}) to ({x + logo_width - 1}, {y + logo_height - 1}) "
            f"does not fit in {canvas_width}x{canvas_height}"
        )

    region = canvas[y : y + logo_height, x : x + logo_width]
    foreground = scaled[:, :, :3].astype(np.float32)
    alpha = scaled[:, :, 3:4].astype(np.float32) / 255.0
    blended = foreground * alpha + region.astype(np.float32) * (1.0 - alpha)
    region[...] = np.clip(np.rint(blended), 0, 255).astype(np.uint8)
    return canvas


def positive_integer(value: str) -> int:
    """Parse a positive integer option."""
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a positive integer") from exc
    if number <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def non_negative_integer(value: str) -> int:
    """Parse a non-negative integer option."""
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a non-negative integer") from exc
    if number < 0:
        raise argparse.ArgumentTypeError("must be a non-negative integer")
    return number


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Overlay a transparent PNG logo.")
    parser.add_argument("background", type=Path)
    parser.add_argument("logo", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--width", required=True, type=positive_integer)
    parser.add_argument("--x", default=10, type=non_negative_integer)
    parser.add_argument("--y", default=10, type=non_negative_integer)
    args = parser.parse_args(argv)

    try:
        if args.output.suffix.lower() != ".png":
            raise ImageError("output must be a PNG file")
        background = read_image(args.background)
        logo = read_image(args.logo)
        result = composite_overlay(background, logo, args.width, args.x, args.y)
        save_image(args.output, result)
    except ImageError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
