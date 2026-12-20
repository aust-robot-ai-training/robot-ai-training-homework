"""Render a centered title and name on a certificate background."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

import cv2
import numpy as np

from image_utils import ImageError, channel_count, read_image, save_image


def _background_to_bgr(background: np.ndarray) -> np.ndarray:
    """Normalize grayscale, BGR, or alpha PNG backgrounds to three channels."""
    channels = channel_count(background)
    if channels == 1:
        return cv2.cvtColor(background, cv2.COLOR_GRAY2BGR)
    if channels == 3:
        return background.copy()
    if channels == 4:
        alpha = background[:, :, 3:4].astype(np.float32) / 255.0
        foreground = background[:, :, :3].astype(np.float32)
        return np.clip(
            np.rint(foreground * alpha + 255.0 * (1.0 - alpha)),
            0,
            255,
        ).astype(np.uint8)
    raise ImageError(f"unsupported background channel count: {channels}")


def _validate_text(value: str, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ImageError(f"{label} must not be empty")
    if any(ord(character) < 32 or ord(character) > 126 for character in value):
        raise ImageError(f"{label} must contain printable ASCII characters")
    return value


class CertificateImage:
    """Manage certificate inputs and produce a rendered three-channel image."""

    def __init__(
        self,
        background: str | Path,
        title: str,
        name: str,
        output: str | Path,
    ) -> None:
        self.background = Path(background)
        self.title = _validate_text(title, "title")
        self.name = _validate_text(name, "name")
        self.output = Path(output)

    @staticmethod
    def _fit_text(
        image_width: int,
        image_height: int,
        text: str,
        preferred_scale: float,
        max_width_ratio: float,
        max_height_ratio: float,
        thickness: int,
    ) -> tuple[float, tuple[int, int], int]:
        max_width = max(1, int(image_width * max_width_ratio))
        max_height = max(1, int(image_height * max_height_ratio))
        (base_width, _base_height), _baseline = cv2.getTextSize(
            text, cv2.FONT_HERSHEY_SIMPLEX, 1.0, thickness
        )
        scale = min(preferred_scale, max_width / max(1, base_width))
        if scale <= 0:
            raise ImageError("text cannot fit within the background width")
        (width, height), descent = cv2.getTextSize(
            text, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness
        )
        if width > image_width:
            raise ImageError("text cannot fit within the background width")
        total_height = height + descent
        if total_height > max_height:
            scale *= max(0.05, max_height / total_height)
            (width, height), descent = cv2.getTextSize(
                text, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness
            )
        if width > image_width or height + descent > max_height:
            raise ImageError("text cannot fit within the background")
        return scale, (width, height), descent

    @staticmethod
    def _draw_centered(
        image: np.ndarray,
        text: str,
        center_y: int,
        scale: float,
        thickness: int,
        color: tuple[int, int, int],
        text_size: tuple[int, int],
        descent: int,
    ) -> None:
        image_height, image_width = image.shape[:2]
        width, height = text_size
        total_height = height + descent
        top = max(4, min(image_height - total_height - 4, center_y - total_height // 2))
        baseline_y = top + height
        start_x = max(0, (image_width - width) // 2)
        cv2.putText(
            image,
            text,
            (start_x, baseline_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            scale,
            color,
            thickness,
            cv2.LINE_AA,
        )

    def render(self) -> np.ndarray:
        """Return the certificate as a rendered three-channel NumPy array."""
        background = _background_to_bgr(read_image(self.background))
        if background.ndim != 3 or background.shape[2] != 3:
            raise ImageError("certificate background must become a three-channel image")

        height, width = background.shape[:2]
        title_thickness = max(1, round(width / 420))
        name_thickness = max(1, round(width / 320))
        title_preferred = min(1.55, width / 820)
        name_preferred = min(1.65, width / 720)

        title_scale, title_size, title_descent = self._fit_text(
            width,
            height,
            self.title,
            title_preferred,
            max_width_ratio=0.78,
            max_height_ratio=0.18,
            thickness=title_thickness,
        )
        name_scale, name_size, name_descent = self._fit_text(
            width,
            height,
            self.name,
            name_preferred,
            max_width_ratio=0.58,
            max_height_ratio=0.16,
            thickness=name_thickness,
        )

        dark_navy = (47, 44, 45)
        self._draw_centered(
            background,
            self.title,
            int(height * 0.36),
            title_scale,
            title_thickness,
            dark_navy,
            title_size,
            title_descent,
        )
        self._draw_centered(
            background,
            self.name,
            int(height * 0.63),
            name_scale,
            name_thickness,
            dark_navy,
            name_size,
            name_descent,
        )
        return background

    def save(self) -> Path:
        """Save the rendered certificate as a PNG and return the output path."""
        if self.output.suffix.lower() != ".png":
            raise ImageError("certificate output must be a PNG file")
        save_image(self.output, self.render())
        return self.output


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render a learning certificate PNG.")
    parser.add_argument("background", type=Path)
    parser.add_argument("name")
    parser.add_argument("output", type=Path)
    parser.add_argument("--title", default="AI Group Certificate")
    args = parser.parse_args(argv)

    try:
        certificate = CertificateImage(
            args.background, args.title, args.name, args.output
        )
        certificate.save()
    except ImageError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
