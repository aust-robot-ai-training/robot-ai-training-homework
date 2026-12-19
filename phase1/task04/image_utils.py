"""Shared image helpers for the task04 command-line tools and GUI project.

OpenCV's imread/imwrite do not reliably handle non-ASCII Windows paths, so all
files are read/written through NumPy buffers with cv2.imdecode/cv2.imencode.
"""

from pathlib import Path

import cv2
import numpy as np

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def imread_unicode(path, flags=cv2.IMREAD_UNCHANGED):
    """Decode an image from a (possibly non-ASCII) path, returning a NumPy array."""
    data = np.fromfile(str(path), dtype=np.uint8)
    if data.size == 0:
        return None
    return cv2.imdecode(data, flags)


def imwrite_unicode(path, image, suffix=None):
    """Encode an image to a (possibly non-ASCII) path using OpenCV."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ext = (suffix or path.suffix or ".png").lower()
    if ext == ".jpeg":
        ext = ".jpg"
    ok, encoded = cv2.imencode(ext, image)
    if not ok:
        raise ValueError(f"无法编码图片：{path}")
    encoded.tofile(str(path))


def is_image_file(path):
    """Return True for jpg/jpeg/png files (case-insensitive)."""
    path = Path(path)
    return path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS


def iter_image_files(root):
    """Yield all candidate image files under root in deterministic order."""
    root = Path(root)
    return sorted(path for path in root.rglob("*") if is_image_file(path))


def image_channels(image):
    """Return the channel count of a decoded OpenCV array."""
    return 1 if image.ndim == 2 else image.shape[2]
