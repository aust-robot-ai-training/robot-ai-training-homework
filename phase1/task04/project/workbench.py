"""Data and editing-state classes for the image workbench GUI."""

from __future__ import annotations

import cv2

from image_utils import image_channels, imread_unicode, imwrite_unicode


class BrushState:
    """Current brush color, thickness, and tool selection."""

    COLORS = {
        "黑色": (0, 0, 0),
        "红色": (0, 0, 255),
        "蓝色": (255, 0, 0),
        "绿色": (0, 160, 0),
    }
    THICKNESSES = {
        "细": 2,
        "中": 5,
        "粗": 10,
    }

    def __init__(self):
        self.color_name = "红色"
        self.thickness_name = "中"
        self.rectangle = False

    @property
    def color(self):
        return self.COLORS.get(self.color_name, self.COLORS["红色"])

    @property
    def thickness(self):
        return self.THICKNESSES.get(self.thickness_name, self.THICKNESSES["中"])


class ImageDocument:
    """Hold original/edited images and per-stroke undo snapshots."""

    def __init__(self):
        self.path = None
        self.original = None
        self.edited = None
        self.undo_stack = []
        self.original_size = (0, 0)
        self.original_channels = 0

    @property
    def has_image(self):
        return self.edited is not None

    def load(self, path):
        image = imread_unicode(path, cv2.IMREAD_UNCHANGED)
        if image is None:
            raise ValueError(f"无法读取图片：{path}")
        if image.ndim == 2:
            bgr = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        elif image.ndim == 3 and image.shape[2] == 4:
            bgr = image[:, :, :3].copy()
        elif image.ndim == 3 and image.shape[2] == 3:
            bgr = image.copy()
        else:
            raise ValueError("不支持的图片通道格式")

        self.path = str(path)
        self.original_channels = image_channels(image)
        self.original_size = (image.shape[1], image.shape[0])
        self.original = bgr
        self.edited = bgr.copy()
        self.undo_stack = []

    def reset(self):
        if self.original is not None:
            self.edited = self.original.copy()
            self.undo_stack = []

    def undo(self):
        if not self.undo_stack:
            return False
        self.edited = self.undo_stack.pop()
        return True

    def snapshot(self):
        return None if self.edited is None else self.edited.copy()

    def commit_stroke(self, snapshot):
        if snapshot is not None:
            self.undo_stack.append(snapshot)

    def draw_line(self, start, end, color, thickness):
        if self.edited is None:
            return
        cv2.line(self.edited, start, end, color, thickness, cv2.LINE_AA)

    def draw_dot(self, point, color, thickness):
        if self.edited is None:
            return
        radius = max(1, thickness // 2)
        cv2.circle(self.edited, point, radius, color, -1, cv2.LINE_AA)

    def draw_rectangle(self, start, end, color, thickness):
        if self.edited is None:
            return
        cv2.rectangle(self.edited, start, end, color, thickness, cv2.LINE_AA)

    def save_png(self, path):
        if self.edited is None:
            raise ValueError("没有可保存的图片")
        imwrite_unicode(path, self.edited, ".png")
