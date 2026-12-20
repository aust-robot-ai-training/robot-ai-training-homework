"""Application entry point for the image organization and doodling workbench."""

from __future__ import annotations

from pathlib import Path
import sys
import tkinter as tk

from PIL import ImageGrab

from app import ImageWorkbenchApp


def repository_root() -> Path:
    return Path(__file__).resolve().parents[3]


def capture_window(root: tk.Tk, output: Path) -> None:
    """Save a deterministic screenshot of the current Tk window."""
    root.update_idletasks()
    root.update()
    output.parent.mkdir(parents=True, exist_ok=True)
    ImageGrab.grab(window=root.winfo_id()).save(output)
    print(f"Screenshot written to {output}")
    root.destroy()


def main(argv: list[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    root = tk.Tk()
    app = ImageWorkbenchApp(root)
    capture_mode = "--capture-demo" in arguments

    if capture_mode:
        capture_width = min(1280, root.winfo_screenwidth() - 40)
        capture_height = min(740, root.winfo_screenheight() - 20)
        root.geometry(f"{capture_width}x{capture_height}+0+0")
        root.update_idletasks()

    if "--demo" in arguments:
        asset_root = repository_root() / "assets"
        if (asset_root / "images" / "photos" / "coffee.png").is_file():
            app.load_demo(asset_root)

    if capture_mode:
        if app.session.has_image:
            app.root.after(
                900,
                lambda: capture_window(root, Path(__file__).with_name("demo_screenshot.png")),
            )
        root.mainloop()
        return 0

    if "--smoke-test-gui" in arguments:
        root.after(700, root.destroy)
        root.mainloop()
        print("GUI smoke test passed")
        return 0

    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
