"""Headless verification for the workbench data model, image pipeline, and batch APIs."""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile

import cv2
import numpy as np


PROJECT_DIR = Path(__file__).resolve().parent
TASK04_DIR = PROJECT_DIR.parent
REPOSITORY_ROOT = PROJECT_DIR.parents[2]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from document import EditorSession, fit_transform  # noqa: E402
from processing import (  # noqa: E402
    apply_logo_overlay,
    load_original_image,
    run_catalog,
    run_organize,
    run_resize,
    save_png,
)


def verify_core() -> None:
    with tempfile.TemporaryDirectory(prefix="task04-project-") as temporary:
        root = Path(temporary)
        images = root / "images"
        nested = images / "nested"
        nested.mkdir(parents=True)

        background = np.full((240, 320, 3), (245, 245, 245), dtype=np.uint8)
        photo = np.zeros((120, 180, 3), dtype=np.uint8)
        photo[:, :, 0] = 220
        photo[:, :, 1] = 120
        photo[:, :, 2] = 30
        save_png(images / "photo.png", photo)
        save_png(nested / "square.PNG", np.full((80, 80, 3), 90, np.uint8))
        save_png(root / "background.png", background)

        logo = np.zeros((30, 60, 4), dtype=np.uint8)
        logo[:, :, :3] = (200, 100, 40)
        logo[:, :, 3] = 128
        save_png(root / "logo.png", logo)

        transform = fit_transform(320, 240, 640, 480)
        assert (transform.display_width, transform.display_height) == (320, 240)
        assert (transform.offset_x, transform.offset_y) == (160, 120)
        canvas_x, canvas_y = transform.image_to_canvas(100, 50)
        mapped_x, mapped_y = transform.canvas_to_image(canvas_x, canvas_y)
        assert abs(mapped_x - 100) < 1e-9 and abs(mapped_y - 50) < 1e-9

        session = EditorSession()
        session.load(root / "background.png")
        pristine = session.edited.copy()
        session.draw_stroke([(20, 30), (80, 90), (140, 60)], (20, 20, 220), 5)
        assert not np.array_equal(session.edited, pristine)
        session.draw_rectangle((30, 40), (110, 100), (20, 160, 20), 4)
        assert session.can_undo
        assert session.undo()
        assert session.undo()
        assert not session.undo()
        session.draw_stroke([(50, 60), (100, 120)], (20, 20, 220), 5)
        session.restore_original()
        assert np.array_equal(session.edited, pristine)

        overlaid = apply_logo_overlay(session.edited, logo, 60, 20, 20)
        assert overlaid.shape == background.shape
        assert tuple(overlaid[30, 30]) != tuple(background[30, 30])
        assert tuple(overlaid[0, 0]) == tuple(background[0, 0])

        raw, editable, channels = load_original_image(root / "logo.png")
        assert raw.shape == (30, 60, 4) and channels == 4
        assert editable.shape == (30, 60, 3)

        catalog_stats = run_catalog(images, root / "catalog.csv")
        assert catalog_stats == {"success": 2, "failed": 0}
        assert (root / "catalog_errors.csv").is_file()

        resize_stats = run_resize(images, root / "resized", 90)
        assert resize_stats == {"success": 2, "skipped": 0, "failed": 0}
        resized = cv2.imdecode(
            np.fromfile(root / "resized" / "photo.png", dtype=np.uint8),
            cv2.IMREAD_UNCHANGED,
        )
        assert resized.shape == (60, 90, 3)

        manifest = root / "groups.csv"
        manifest.write_text(
            "image_id,relative_path,group\n"
            "photo,photo.png,train\n"
            "square,nested/square.PNG,test\n",
            encoding="utf-8",
        )
        organize_stats = run_organize(images, manifest, root / "grouped")
        assert organize_stats == {"success": 2, "failed": 0}
        assert (root / "grouped" / "train" / "photo.png").is_file()
        assert (root / "grouped" / "test" / "square.png").is_file()


def write_demo_preview() -> bool:
    assets = REPOSITORY_ROOT / "assets"
    coffee = assets / "images" / "photos" / "coffee.png"
    logo_path = assets / "images" / "logo.png"
    if not coffee.is_file() or not logo_path.is_file():
        return False

    session = EditorSession()
    session.load(coffee)
    session.draw_stroke(
        [(120, 150), (185, 130), (245, 175), (315, 145), (380, 190)],
        (54, 57, 230),
        6,
    )
    session.draw_stroke(
        [(150, 285), (230, 255), (310, 290), (405, 250)],
        (235, 99, 37),
        10,
    )
    session.draw_rectangle((430, 220), (555, 325), (74, 163, 22), 5)
    logo = cv2.imdecode(
        np.fromfile(logo_path, dtype=np.uint8),
        cv2.IMREAD_UNCHANGED,
    )
    assert logo is not None
    result = apply_logo_overlay(session.edited, logo, 120, 20, 20)
    save_png(PROJECT_DIR / "demo_preview.png", result)
    return True


def main() -> int:
    verify_core()
    generated = "--no-demo" not in sys.argv[1:] and write_demo_preview()
    print("Workbench verification passed")
    if generated:
        print(f"Demo image written to {PROJECT_DIR / 'demo_preview.png'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
