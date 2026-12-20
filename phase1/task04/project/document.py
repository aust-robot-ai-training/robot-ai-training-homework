"""Editable image state, coordinate transforms, and undo history."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

from processing import load_original_image


@dataclass(frozen=True)
class ViewTransform:
    """Map image coordinates and canvas display coordinates in both directions."""

    image_width: int
    image_height: int
    canvas_width: int
    canvas_height: int
    scale: float
    offset_x: int
    offset_y: int
    display_width: int
    display_height: int

    def image_to_canvas(self, x: float, y: float) -> tuple[float, float]:
        return self.offset_x + x * self.scale, self.offset_y + y * self.scale

    def canvas_to_image(
        self, x: float, y: float, *, clamp: bool = False
    ) -> tuple[float, float]:
        image_x = (x - self.offset_x) / self.scale
        image_y = (y - self.offset_y) / self.scale
        if clamp:
            image_x = min(max(0.0, image_x), max(0, self.image_width - 1))
            image_y = min(max(0.0, image_y), max(0, self.image_height - 1))
        return image_x, image_y

    def contains_canvas_point(self, x: float, y: float, margin: float = 1.0) -> bool:
        return (
            self.offset_x - margin <= x <= self.offset_x + self.display_width + margin
            and self.offset_y - margin <= y <= self.offset_y + self.display_height + margin
        )


def fit_transform(
    image_width: int,
    image_height: int,
    canvas_width: int,
    canvas_height: int,
) -> ViewTransform:
    """Fit an image inside a canvas without enlarging small images."""
    available_width = max(1, canvas_width)
    available_height = max(1, canvas_height)
    scale = min(
        available_width / image_width,
        available_height / image_height,
        1.0,
    )
    display_width = max(1, int(round(image_width * scale)))
    display_height = max(1, int(round(image_height * scale)))
    offset_x = max(0, (available_width - display_width) // 2)
    offset_y = max(0, (available_height - display_height) // 2)
    return ViewTransform(
        image_width=image_width,
        image_height=image_height,
        canvas_width=available_width,
        canvas_height=available_height,
        scale=scale,
        offset_x=offset_x,
        offset_y=offset_y,
        display_width=display_width,
        display_height=display_height,
    )


class EditorSession:
    """Own the original image, edited image, brush settings, and undo stack."""

    def __init__(self, history_limit: int = 30) -> None:
        self.history_limit = history_limit
        self.source_path: Path | None = None
        self.original_raw: np.ndarray | None = None
        self.original: np.ndarray | None = None
        self.edited: np.ndarray | None = None
        self.original_channels = 0
        self.undo_stack: list[np.ndarray] = []
        self.brush_color_bgr: tuple[int, int, int] = (54, 57, 230)
        self.brush_width = 5
        self.tool = "pen"

    @property
    def has_image(self) -> bool:
        return self.edited is not None

    @property
    def dimensions(self) -> tuple[int, int]:
        if self.edited is None:
            return 0, 0
        height, width = self.edited.shape[:2]
        return width, height

    @property
    def can_undo(self) -> bool:
        return bool(self.undo_stack)

    def load(self, path: str | Path) -> np.ndarray:
        raw, editable, channels = load_original_image(path)
        self.source_path = Path(path)
        self.original_raw = raw
        self.original = editable
        self.edited = editable.copy()
        self.original_channels = channels
        self.undo_stack.clear()
        return self.edited

    def _remember(self, edit: str) -> None:
        if self.edited is None:
            raise ValueError("no image is loaded")
        self.undo_stack.append(self.edited.copy())
        if len(self.undo_stack) > self.history_limit:
            del self.undo_stack[0]
        if edit:
            self._last_edit = edit

    def draw_stroke(
        self,
        points: list[tuple[int, int]],
        color_bgr: tuple[int, int, int],
        width: int,
    ) -> None:
        if not points:
            return
        self._remember("pen")
        assert self.edited is not None
        if len(points) == 1:
            cv2.circle(
                self.edited,
                points[0],
                max(1, width // 2),
                color_bgr,
                -1,
                cv2.LINE_AA,
            )
            return
        for start, end in zip(points, points[1:]):
            cv2.line(self.edited, start, end, color_bgr, width, cv2.LINE_AA)
        radius = max(1, width // 2)
        cv2.circle(self.edited, points[0], radius, color_bgr, -1, cv2.LINE_AA)
        cv2.circle(self.edited, points[-1], radius, color_bgr, -1, cv2.LINE_AA)

    def draw_rectangle(
        self,
        start: tuple[int, int],
        end: tuple[int, int],
        color_bgr: tuple[int, int, int],
        width: int,
    ) -> None:
        self._remember("rectangle")
        assert self.edited is not None
        cv2.rectangle(self.edited, start, end, color_bgr, width, cv2.LINE_AA)

    def undo(self) -> bool:
        if not self.undo_stack:
            return False
        self.edited = self.undo_stack.pop()
        return True

    def restore_original(self) -> bool:
        if self.edited is None or self.original is None:
            return False
        if np.array_equal(self.edited, self.original):
            return False
        self._remember("restore")
        self.edited = self.original.copy()
        return True
