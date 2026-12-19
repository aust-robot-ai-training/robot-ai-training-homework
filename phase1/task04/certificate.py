"""P17 | Certificate drawing with the CertificateImage class.

Usage:
    python phase1/task04/certificate.py BACKGROUND NAME OUTPUT --title TITLE
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2
import numpy as np

from image_utils import imread_unicode, imwrite_unicode


class CertificateImage:
    """Manage a certificate background, title, name, and output path."""

    def __init__(self, background, title, name, output):
        self.background = str(background)
        self.title = str(title)
        self.name = str(name)
        self.output = str(output)

    def render(self):
        """Return the rendered certificate as a three-channel BGR array."""
        background = imread_unicode(self.background, cv2.IMREAD_UNCHANGED)
        if background is None:
            raise ValueError(f"无法读取背景图片：{self.background}")

        if background.ndim == 2:
            image = cv2.cvtColor(background, cv2.COLOR_GRAY2BGR)
        elif background.ndim == 3 and background.shape[2] == 3:
            image = background.copy()
        elif background.ndim == 3 and background.shape[2] == 4:
            image = cv2.cvtColor(background, cv2.COLOR_BGRA2BGR)
        else:
            raise ValueError("背景图片必须是灰度、三通道或带 alpha 的图片")

        height, width = image.shape[:2]
        if height < 2 or width < 2:
            raise ValueError("背景图片尺寸过小")

        title = (self.title or "").strip()
        name = (self.name or "").strip()
        if not title:
            raise ValueError("标题不能为空")
        if not name:
            raise ValueError("姓名不能为空")
        if len(title) > 60:
            raise ValueError("标题长度不能超过 60 个字符")
        if len(name) > 30:
            raise ValueError("姓名长度不能超过 30 个字符")

        margin = max(4, min(height, width) // 40)
        border_thickness = max(1, min(height, width) // 200)
        cv2.rectangle(
            image,
            (margin, margin),
            (width - margin - 1, height - margin - 1),
            (90, 120, 160),
            border_thickness,
        )

        font = cv2.FONT_HERSHEY_SIMPLEX
        base_color = (30, 30, 30)
        max_text_width = int(width * 0.8)

        def draw_centered(text, center_y, max_height, color):
            scale = min(2.5, width / 500.0)
            thickness = max(1, round(min(height, width) / 250))
            while True:
                (text_w, text_h), baseline = cv2.getTextSize(
                    text, font, scale, thickness
                )
                if (
                    text_w <= max_text_width
                    and text_h + baseline <= max_height
                ) or scale <= 0.2:
                    break
                scale *= 0.9
                thickness = max(1, thickness)
            x = max(0, (width - text_w) // 2)
            total_h = text_h + baseline
            top = max(0, min(height - total_h, center_y - total_h // 2))
            cv2.putText(
                image,
                text,
                (x, top + text_h),
                font,
                scale,
                color,
                thickness,
                cv2.LINE_AA,
            )

        draw_centered(title, int(height * 0.36), int(height * 0.26), base_color)
        draw_centered(name, int(height * 0.64), int(height * 0.26), (20, 60, 120))
        return image

    def save(self):
        """Render, save as PNG, and return the output path."""
        image = self.render()
        imwrite_unicode(self.output, image, ".png")
        return self.output


def main(argv=None):
    parser = argparse.ArgumentParser(description="生成学习纪念图片")
    parser.add_argument("background")
    parser.add_argument("name")
    parser.add_argument("output")
    parser.add_argument("--title", default="AI Group Certificate")
    args = parser.parse_args(argv)
    try:
        background = Path(args.background)
        if not background.is_file():
            raise FileNotFoundError(f"背景图片不存在：{background}")
        certificate = CertificateImage(background, args.title, args.name, args.output)
        certificate.save()
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
