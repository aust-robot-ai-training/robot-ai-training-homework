"""图片整理与涂鸦工作台 — Tkinter desktop application.

Run from the repository root:
    python phase1/task04/project/main.py
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK04_DIR = HERE.parent
REPO_ROOT = HERE.parents[2]
if str(TASK04_DIR) not in sys.path:
    sys.path.append(str(TASK04_DIR))

import cv2
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk

from catalog import build_catalog
from image_utils import imread_unicode, imwrite_unicode
from organize_images import organize_images
from overlay import blend_overlay
from resize_images import resize_directory
from workbench import BrushState, ImageDocument


class ImageWorkbenchApp:
    def __init__(self, root):
        self.root = root
        self.root.title("图片整理与涂鸦工作台")
        self.root.geometry("1180x820")

        self.doc = ImageDocument()
        self.brush = BrushState()
        self._photo = None
        self._scale = 1.0
        self._offset = (0, 0)
        self._preview_mode = None  # overlay preview array, or None
        self._overlay_logo = None
        self._overlay_logo_name = ""
        self._drawing = False
        self._stroke_start = None
        self._stroke_last = None
        self._stroke_snapshot = None

        self._build_ui()
        self._update_status()

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=6, pady=6)

        self.editor_tab = ttk.Frame(self.notebook)
        self.batch_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.editor_tab, text="图片编辑")
        self.notebook.add(self.batch_tab, text="批处理")

        self.editor_tab.columnconfigure(0, weight=1)
        self.editor_tab.rowconfigure(1, weight=1)

        toolbar = ttk.Frame(self.editor_tab, padding=4)
        toolbar.grid(row=0, column=0, columnspan=2, sticky="ew")
        ttk.Button(toolbar, text="打开图片", command=self.open_image).pack(side="left", padx=2)
        ttk.Button(toolbar, text="撤销", command=self.undo).pack(side="left", padx=2)
        ttk.Button(toolbar, text="恢复原图", command=self.reset_original).pack(side="left", padx=2)
        ttk.Button(toolbar, text="另存 PNG", command=self.save_png).pack(side="left", padx=2)

        canvas_frame = ttk.Frame(self.editor_tab)
        canvas_frame.grid(row=1, column=0, sticky="nsew", padx=(4, 0), pady=4)
        canvas_frame.columnconfigure(0, weight=1)
        canvas_frame.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(canvas_frame, bg="#e6e6e6", highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Button-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        right = ttk.Frame(self.editor_tab, padding=6, width=280)
        right.grid(row=1, column=1, sticky="ns", padx=4, pady=4)
        right.grid_propagate(False)

        brush_box = ttk.LabelFrame(right, text="画笔", padding=6)
        brush_box.pack(fill="x", pady=(0, 6))
        ttk.Label(brush_box, text="颜色").grid(row=0, column=0, sticky="w", pady=2)
        self.color_var = tk.StringVar(value=self.brush.color_name)
        color_combo = ttk.Combobox(
            brush_box,
            textvariable=self.color_var,
            values=list(BrushState.COLORS.keys()),
            state="readonly",
            width=12,
        )
        color_combo.grid(row=0, column=1, sticky="ew", pady=2)
        color_combo.bind("<<ComboboxSelected>>", self._on_brush_change)

        ttk.Label(brush_box, text="粗细").grid(row=1, column=0, sticky="w", pady=2)
        self.thickness_var = tk.StringVar(value=self.brush.thickness_name)
        thickness_combo = ttk.Combobox(
            brush_box,
            textvariable=self.thickness_var,
            values=list(BrushState.THICKNESSES.keys()),
            state="readonly",
            width=12,
        )
        thickness_combo.grid(row=1, column=1, sticky="ew", pady=2)
        thickness_combo.bind("<<ComboboxSelected>>", self._on_brush_change)

        self.rectangle_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            brush_box,
            text="矩形框工具",
            variable=self.rectangle_var,
            command=self._on_brush_change,
        ).grid(row=2, column=0, columnspan=2, sticky="w", pady=(4, 0))
        brush_box.columnconfigure(1, weight=1)

        overlay_box = ttk.LabelFrame(right, text="透明标志叠加 (P14)", padding=6)
        overlay_box.pack(fill="x", pady=(0, 6))
        ttk.Button(overlay_box, text="选择透明 PNG 标志", command=self.choose_overlay_logo).grid(
            row=0, column=0, columnspan=2, sticky="ew", pady=2
        )
        self.logo_label = ttk.Label(overlay_box, text="未选择标志", foreground="#555")
        self.logo_label.grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 4))

        self.overlay_width_var = tk.StringVar(value="120")
        self.overlay_x_var = tk.StringVar(value="20")
        self.overlay_y_var = tk.StringVar(value="20")
        for row, (label, var) in enumerate(
            [
                ("宽度", self.overlay_width_var),
                ("X", self.overlay_x_var),
                ("Y", self.overlay_y_var),
            ],
            start=2,
        ):
            ttk.Label(overlay_box, text=label).grid(row=row, column=0, sticky="w", pady=1)
            ttk.Entry(overlay_box, textvariable=var, width=12).grid(
                row=row, column=1, sticky="ew", pady=1
            )
        ttk.Button(overlay_box, text="预览叠加", command=self.preview_overlay).grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=(4, 1)
        )
        ttk.Button(overlay_box, text="保存叠加 PNG", command=self.save_overlay).grid(
            row=6, column=0, columnspan=2, sticky="ew", pady=1
        )
        ttk.Button(overlay_box, text="清除叠加预览", command=self.clear_overlay_preview).grid(
            row=7, column=0, columnspan=2, sticky="ew", pady=1
        )
        overlay_box.columnconfigure(1, weight=1)

        hint = ttk.Label(
            right,
            text="提示：按住鼠标左键连续绘制。\n一次按下到释放算一笔，可逐步撤销。\n保存结果保持原图分辨率。",
            foreground="#555",
            justify="left",
        )
        hint.pack(fill="x", pady=6)

        self.status_var = tk.StringVar(value="")
        ttk.Label(self.editor_tab, textvariable=self.status_var).grid(
            row=2, column=0, columnspan=2, sticky="w", padx=8, pady=(0, 4)
        )

        # Batch tab
        self._build_batch_tab()

    def _build_batch_tab(self):
        frame = self.batch_tab
        frame.columnconfigure(1, weight=1)

        self.batch_input_var = tk.StringVar(value=str(REPO_ROOT / "assets" / "images"))
        self.batch_catalog_var = tk.StringVar(value=str(REPO_ROOT / "artifacts" / "catalog.csv"))
        self.batch_resize_var = tk.StringVar(value=str(REPO_ROOT / "artifacts" / "resized"))
        self.batch_manifest_var = tk.StringVar(value=str(REPO_ROOT / "assets" / "groups.csv"))
        self.batch_organize_var = tk.StringVar(value=str(REPO_ROOT / "artifacts" / "grouped"))
        self.batch_max_edge_var = tk.StringVar(value="160")

        def add_path_row(row, label, var, button_text=None, command=None):
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", padx=6, pady=4)
            entry = ttk.Entry(frame, textvariable=var)
            entry.grid(row=row, column=1, sticky="ew", padx=4, pady=4)
            if button_text:
                ttk.Button(frame, text=button_text, command=command).grid(
                    row=row, column=2, sticky="ew", padx=6, pady=4
                )

        add_path_row(0, "输入图片目录", self.batch_input_var, "浏览", self._browse_batch_input)
        add_path_row(1, "清单 CSV 输出", self.batch_catalog_var, "浏览", lambda: self._browse_save(self.batch_catalog_var, [("CSV", "*.csv")]))
        ttk.Button(frame, text="① 生成图片清单", command=self._run_batch_catalog).grid(
            row=2, column=0, columnspan=3, sticky="ew", padx=6, pady=4
        )
        add_path_row(3, "缩放输出目录", self.batch_resize_var, "浏览", self._browse_batch_resize_out)
        ttk.Label(frame, text="最大边").grid(row=4, column=0, sticky="w", padx=6, pady=4)
        ttk.Entry(frame, textvariable=self.batch_max_edge_var, width=12).grid(
            row=4, column=1, sticky="w", padx=4, pady=4
        )
        ttk.Button(frame, text="② 批量缩放", command=self._run_batch_resize).grid(
            row=5, column=0, columnspan=3, sticky="ew", padx=6, pady=4
        )
        add_path_row(6, "分组清单 CSV", self.batch_manifest_var, "浏览", self._browse_batch_manifest)
        add_path_row(7, "整理输出目录", self.batch_organize_var, "浏览", self._browse_batch_organize_out)
        ttk.Button(frame, text="③ 按 CSV 整理图片", command=self._run_batch_organize).grid(
            row=8, column=0, columnspan=3, sticky="ew", padx=6, pady=4
        )
        ttk.Label(frame, text="批处理结果").grid(row=9, column=0, sticky="w", padx=6, pady=(10, 2))
        self.batch_log = tk.Text(frame, height=12, state="disabled")
        self.batch_log.grid(row=10, column=0, columnspan=3, sticky="nsew", padx=6, pady=4)
        frame.rowconfigure(10, weight=1)

    def _log_batch(self, text):
        self.batch_log.configure(state="normal")
        self.batch_log.insert("end", text + "\n")
        self.batch_log.see("end")
        self.batch_log.configure(state="disabled")

    def _browse_batch_input(self):
        path = filedialog.askdirectory(title="选择输入图片目录")
        if path:
            self.batch_input_var.set(path)

    def _browse_save(self, variable, filetypes):
        path = filedialog.asksaveasfilename(title="选择保存位置", filetypes=filetypes)
        if path:
            variable.set(path)

    def _browse_batch_resize_out(self):
        path = filedialog.askdirectory(title="选择缩放输出目录")
        if path:
            self.batch_resize_var.set(path)

    def _browse_batch_manifest(self):
        path = filedialog.askopenfilename(title="选择分组清单 CSV", filetypes=[("CSV", "*.csv")])
        if path:
            self.batch_manifest_var.set(path)

    def _browse_batch_organize_out(self):
        path = filedialog.askdirectory(title="选择整理输出目录")
        if path:
            self.batch_organize_var.set(path)

    def _run_batch_catalog(self):
        try:
            stats = build_catalog(self.batch_input_var.get().strip(), self.batch_catalog_var.get().strip())
            self._log_batch(f"图片清单：成功 {stats['success']}，失败 {stats['failed']}")
        except Exception as exc:
            self._log_batch(f"图片清单失败：{exc}")
            messagebox.showerror("批处理错误", str(exc))

    def _run_batch_resize(self):
        try:
            max_edge = int(self.batch_max_edge_var.get().strip())
            stats = resize_directory(
                self.batch_input_var.get().strip(),
                self.batch_resize_var.get().strip(),
                max_edge,
            )
            self._log_batch(
                f"批量缩放：成功 {stats['success']}，跳过 {stats['skipped']}，失败 {stats['failed']}"
            )
        except Exception as exc:
            self._log_batch(f"批量缩放失败：{exc}")
            messagebox.showerror("批处理错误", str(exc))

    def _run_batch_organize(self):
        try:
            stats = organize_images(
                self.batch_input_var.get().strip(),
                self.batch_manifest_var.get().strip(),
                self.batch_organize_var.get().strip(),
            )
            self._log_batch(f"按 CSV 整理：成功 {stats['success']}，失败 {stats['failed']}")
        except Exception as exc:
            self._log_batch(f"按 CSV 整理失败：{exc}")
            messagebox.showerror("批处理错误", str(exc))

    # ------------------------------------------------------------- actions
    def _on_brush_change(self, _event=None):
        self.brush.color_name = self.color_var.get()
        self.brush.thickness_name = self.thickness_var.get()
        self.brush.rectangle = bool(self.rectangle_var.get())

    def _describe_image(self):
        if self.doc.edited is None:
            return "未打开图片。请点击「打开图片」。"
        w, h = self.doc.original_size
        cw, ch = self.doc.edited.shape[1], self.doc.edited.shape[0]
        name = Path(self.doc.path).name if self.doc.path else ""
        return (
            f"图片: {name} | 原始尺寸: {w}×{h} | 通道: {self.doc.original_channels} "
            f"| 当前: {cw}×{ch} | 撤销步数: {len(self.doc.undo_stack)}"
        )

    def _update_status(self):
        self.status_var.set(self._describe_image())

    def _on_canvas_configure(self, _event=None):
        self.root.after_idle(self.render_preview)

    def render_preview(self):
        if self.doc.edited is None:
            return
        image = self._preview_mode if self._preview_mode is not None else self.doc.edited
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        canvas_w = max(1, self.canvas.winfo_width())
        canvas_h = max(1, self.canvas.winfo_height())
        h, w = rgb.shape[:2]
        scale = min(canvas_w / w, canvas_h / h)
        if scale <= 0:
            return
        new_w = max(1, int(round(w * scale)))
        new_h = max(1, int(round(h * scale)))
        interpolation = cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR
        resized = cv2.resize(rgb, (new_w, new_h), interpolation=interpolation)
        self._photo = ImageTk.PhotoImage(Image.fromarray(resized))
        offset_x = (canvas_w - new_w) // 2
        offset_y = (canvas_h - new_h) // 2
        self._scale = scale
        self._offset = (offset_x, offset_y)
        self.canvas.delete("all")
        self.canvas.create_image(offset_x, offset_y, anchor="nw", image=self._photo)

    def _canvas_to_image(self, cx, cy):
        if self.doc.edited is None:
            return None
        x = (cx - self._offset[0]) / self._scale
        y = (cy - self._offset[1]) / self._scale
        h, w = self.doc.edited.shape[:2]
        x = int(max(0, min(w - 1, round(x))))
        y = int(max(0, min(h - 1, round(y))))
        return (x, y)

    def open_image(self):
        path = filedialog.askopenfilename(
            title="打开图片", filetypes=[("图片", "*.png *.jpg *.jpeg *.PNG *.JPG *.JPEG")]
        )
        if not path:
            return
        try:
            self.doc.load(path)
        except Exception as exc:
            messagebox.showerror("打开失败", str(exc))
            return
        self._preview_mode = None
        self._update_status()
        self.render_preview()

    def undo(self):
        self._preview_mode = None
        if self.doc.undo():
            self._update_status()
            self.render_preview()
        else:
            messagebox.showinfo("撤销", "没有可撤销的笔画。")

    def reset_original(self):
        if self.doc.original is None:
            return
        self.doc.reset()
        self._preview_mode = None
        self._update_status()
        self.render_preview()

    def save_png(self):
        if self.doc.edited is None:
            messagebox.showinfo("保存", "请先打开图片。")
            return
        path = filedialog.asksaveasfilename(
            title="另存 PNG", defaultextension=".png", filetypes=[("PNG", "*.png")]
        )
        if not path:
            return
        try:
            self.doc.save_png(path)
        except Exception as exc:
            messagebox.showerror("保存失败", str(exc))

    def on_mouse_down(self, event):
        if not self.doc.has_image:
            return
        point = self._canvas_to_image(event.x, event.y)
        if point is None:
            return
        self._preview_mode = None
        self._on_brush_change()
        self._stroke_snapshot = self.doc.snapshot()
        self._stroke_start = point
        self._stroke_last = point
        self._drawing = True

    def on_mouse_move(self, event):
        if not self._drawing or self.doc.edited is None or self._stroke_snapshot is None:
            return
        point = self._canvas_to_image(event.x, event.y)
        if point is None:
            return
        if self.brush.rectangle:
            self.doc.edited = self._stroke_snapshot.copy()
            self.doc.draw_rectangle(
                self._stroke_start, point, self.brush.color, self.brush.thickness
            )
        else:
            if point != self._stroke_last:
                self.doc.draw_line(
                    self._stroke_last, point, self.brush.color, self.brush.thickness
                )
                self._stroke_last = point
        self.render_preview()

    def on_mouse_up(self, event):
        if not self._drawing or self._stroke_snapshot is None or self.doc.edited is None:
            return
        point = self._canvas_to_image(event.x, event.y)
        if point is None:
            point = self._stroke_last
        if self.brush.rectangle:
            self.doc.edited = self._stroke_snapshot.copy()
            self.doc.draw_rectangle(
                self._stroke_start, point, self.brush.color, self.brush.thickness
            )
        else:
            if point != self._stroke_last:
                self.doc.draw_line(
                    self._stroke_last, point, self.brush.color, self.brush.thickness
                )
            elif self._stroke_start == self._stroke_last:
                self.doc.draw_dot(
                    self._stroke_start, self.brush.color, self.brush.thickness
                )
        self.doc.commit_stroke(self._stroke_snapshot)
        self._drawing = False
        self._stroke_start = None
        self._stroke_last = None
        self._stroke_snapshot = None
        self._update_status()
        self.render_preview()

    def choose_overlay_logo(self):
        path = filedialog.askopenfilename(
            title="选择透明 PNG 标志", filetypes=[("PNG", "*.png")]
        )
        if not path:
            return
        image = imread_unicode(path, cv2.IMREAD_UNCHANGED)
        if image is None or image.ndim != 3 or image.shape[2] != 4:
            messagebox.showerror("标志错误", "请选择带 alpha 通道的 PNG 图片。")
            return
        self._overlay_logo = image
        self._overlay_logo_name = path
        self.logo_label.config(text=Path(path).name)

    def _overlay_values(self):
        try:
            width = int(self.overlay_width_var.get().strip())
            x = int(self.overlay_x_var.get().strip())
            y = int(self.overlay_y_var.get().strip())
        except ValueError as exc:
            raise ValueError("宽度、X、Y 必须是整数") from exc
        return width, x, y

    def preview_overlay(self):
        if self.doc.edited is None or self._overlay_logo is None:
            messagebox.showinfo("叠加预览", "请先打开图片并选择透明标志。")
            return
        try:
            width, x, y = self._overlay_values()
            self._preview_mode = blend_overlay(self.doc.edited, self._overlay_logo, width, x, y)
            self.render_preview()
            self.status_var.set("叠加预览中（尚未写入编辑图）")
        except Exception as exc:
            messagebox.showerror("叠加失败", str(exc))

    def save_overlay(self):
        if self.doc.edited is None or self._overlay_logo is None:
            messagebox.showinfo("保存叠加", "请先打开图片并选择透明标志。")
            return
        try:
            width, x, y = self._overlay_values()
            result = blend_overlay(self.doc.edited, self._overlay_logo, width, x, y)
            path = filedialog.asksaveasfilename(
                title="保存叠加 PNG", defaultextension=".png", filetypes=[("PNG", "*.png")]
            )
            if not path:
                return
            imwrite_unicode(path, result, ".png")
            messagebox.showinfo("保存成功", f"已保存：{path}")
        except Exception as exc:
            messagebox.showerror("保存叠加失败", str(exc))

    def clear_overlay_preview(self):
        self._preview_mode = None
        self._update_status()
        self.render_preview()


def main():
    root = tk.Tk()
    ImageWorkbenchApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
