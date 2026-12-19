"""P14 | Transparent logo overlay.

Usage:
    python phase1/task04/overlay.py BACKGROUND LOGO OUTPUT --width W --x X --y Y

The logo must be a four-channel PNG with alpha.  The output is always a
three-channel PNG.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2
import numpy as np

from image_utils import imread_unicode, imwrite_unicode


def _validate_coordinate(value, label):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"--{label} 必须是非负整数")


def blend_overlay(background, logo, width, x=10, y=10):
    """Blend logo onto background at (x, y) using the logo's alpha channel.

    background: grayscale (H,W) or BGR (H,W,3) uint8/array
    logo: BGRA (H,W,4) uint8/array
    Returns a three-channel BGR uint8 array.
    """
    if isinstance(width, bool) or not isinstance(width, int) or width <= 0:
        raise ValueError("--width 必须是正整数")
    _validate_coordinate(x, "x")
    _validate_coordinate(y, "y")

    if background is None:
        raise ValueError("背景图片无法读取")
    if logo is None:
        raise ValueError("标志图片无法读取")

    if background.ndim == 2:
        canvas = cv2.cvtColor(background, cv2.COLOR_GRAY2BGR).astype(np.float64)
    elif background.ndim == 3 and background.shape[2] == 3:
        canvas = background.astype(np.float64)
    elif background.ndim == 3 and background.shape[2] == 4:
        raise ValueError("背景必须是不带 alpha 的灰度或三通道图片")
    else:
        raise ValueError("背景必须是灰度或三通道图片")

    if logo.ndim != 3 or logo.shape[2] != 4:
        raise ValueError("标志 PNG 必须包含 alpha 通道（四通道）")

    bg_h, bg_w = background.shape[:2]
    logo_h, logo_w = logo.shape[:2]
    if logo_w <= 0 or logo_h <= 0:
        raise ValueError("标志尺寸无效")

    new_width = width
    new_height = max(1, int(round(logo_h * new_width / logo_w)))
    if x + new_width > bg_w or y + new_height > bg_h:
        raise ValueError(
            f"标志位置超出背景范围：x={x}, y={y}, 宽={new_width}, 高={new_height}, "
            f"背景={bg_w}x{bg_h}"
        )

    interpolation = cv2.INTER_AREA if new_width < logo_w else cv2.INTER_LINEAR
    resized = cv2.resize(logo, (new_width, new_height), interpolation=interpolation)

    fg = resized[:, :, :3].astype(np.float64)
    alpha = resized[:, :, 3:4].astype(np.float64) / 255.0
    region = canvas[y : y + new_height, x : x + new_width]
    region[:] = fg * alpha + region * (1.0 - alpha)

    result = np.clip(np.rint(canvas), 0, 255).astype(np.uint8)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description="透明标志叠加到背景图片")
    parser.add_argument("background")
    parser.add_argument("logo")
    parser.add_argument("output")
    parser.add_argument("--width", type=int, required=True)
    parser.add_argument("--x", type=int, default=10)
    parser.add_argument("--y", type=int, default=10)
    args = parser.parse_args(argv)

    try:
        background_path = Path(args.background)
        logo_path = Path(args.logo)
        if not background_path.is_file():
            raise FileNotFoundError(f"背景图片不存在：{background_path}")
        if not logo_path.is_file():
            raise FileNotFoundError(f"标志图片不存在：{logo_path}")
        background = imread_unicode(background_path, cv2.IMREAD_UNCHANGED)
        logo = imread_unicode(logo_path, cv2.IMREAD_UNCHANGED)
        result = blend_overlay(background, logo, args.width, args.x, args.y)
        imwrite_unicode(args.output, result, ".png")
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
