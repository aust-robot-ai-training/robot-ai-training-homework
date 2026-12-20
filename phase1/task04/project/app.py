"""Tkinter user interface for the image organization and doodling workbench."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Callable

import cv2
import numpy as np
from PIL import Image, ImageTk

from document import EditorSession, ViewTransform, fit_transform
from processing import (
    apply_logo_overlay,
    channel_count,
    load_image,
    run_catalog,
    run_organize,
    run_resize,
    save_png,
)


COLOR_CHOICES = {
    "红色": ("#e63946", (54, 57, 230)),
    "蓝色": ("#2563eb", (235, 99, 37)),
    "绿色": ("#16a34a", (74, 163, 22)),
    "黑色": ("#111827", (39, 24, 17)),
    "白色": ("#f8fafc", (252, 250, 248)),
}
WIDTH_CHOICES = (2, 5, 10)


class ImageWorkbenchApp:
    """Manage image editing, transparent overlay preview, and batch operations."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("图片整理与涂鸦工作台")
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        initial_width = min(1320, max(1020, screen_width - 60))
        initial_height = min(820, max(660, screen_height - 100))
        self.root.geometry(f"{initial_width}x{initial_height}+20+20")
        self.root.minsize(1020, 640)

        self.session = EditorSession()
        self.view: ViewTransform | None = None
        self._photo_image: ImageTk.PhotoImage | None = None
        self._preview_job: str | None = None
        self._dragging = False
        self._drag_points: list[tuple[float, float]] = []
        self._drag_start_image: tuple[float, float] | None = None
        self._drag_item: int | None = None
        self.logo: np.ndarray | None = None
        self.overlay_preview: np.ndarray | None = None

        self.color_var = tk.StringVar(value="红色")
        self.width_var = tk.StringVar(value="5")
        self.tool_var = tk.StringVar(value="画笔")
        self.image_info_var = tk.StringVar(value="尚未打开图片")
        self.preview_state_var = tk.StringVar(value="预览：无图片")
        self.status_var = tk.StringVar(value="请选择一张图片开始编辑。")
        self.logo_width_var = tk.StringVar(value="120")
        self.logo_x_var = tk.StringVar(value="10")
        self.logo_y_var = tk.StringVar(value="10")

        self.batch_catalog_input = tk.StringVar()
        self.batch_catalog_output = tk.StringVar()
        self.batch_resize_input = tk.StringVar()
        self.batch_resize_output = tk.StringVar()
        self.batch_resize_edge = tk.StringVar(value="160")
        self.batch_organize_input = tk.StringVar()
        self.batch_organize_manifest = tk.StringVar()
        self.batch_organize_output = tk.StringVar()
        self.batch_result_var = tk.StringVar(value="成功 0  |  跳过 0  |  失败 0")

        self._build_ui()
        self._bind_shortcuts()
        self._draw_empty_canvas()

    def _build_ui(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        header = ttk.Frame(self.root, padding=(18, 10, 18, 5))
        header.grid(row=0, column=0, sticky="ew")
        ttk.Label(
            header,
            text="图片整理与涂鸦工作台",
            font=("Microsoft YaHei UI", 17, "bold"),
        ).pack(anchor="w")
        ttk.Label(
            header,
            text="打开图片、涂鸦与撤销、叠加透明标志，并在批处理页复用命令行功能。",
        ).pack(anchor="w", pady=(4, 0))

        self.notebook = ttk.Notebook(self.root)
        self.notebook.grid(row=1, column=0, sticky="nsew", padx=14, pady=(4, 6))
        self.editor_tab = ttk.Frame(self.notebook, padding=8)
        self.batch_tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(self.editor_tab, text="图片编辑")
        self.notebook.add(self.batch_tab, text="批处理")

        self._build_editor_tab()
        self._build_batch_tab()

        footer = ttk.Frame(self.root, padding=(18, 3, 18, 8))
        footer.grid(row=2, column=0, sticky="ew")
        ttk.Label(footer, textvariable=self.status_var).pack(side="left")

    def _build_editor_tab(self) -> None:
        self.editor_tab.columnconfigure(1, weight=1)
        self.editor_tab.rowconfigure(0, weight=1)

        toolbar = ttk.Frame(self.editor_tab, padding=(0, 0, 12, 0))
        toolbar.grid(row=0, column=0, sticky="ns")
        toolbar.columnconfigure(0, weight=1)

        file_box = ttk.LabelFrame(toolbar, text="文件", padding=7)
        file_box.grid(row=0, column=0, sticky="ew")
        file_box.columnconfigure(0, weight=1)
        ttk.Button(file_box, text="打开图片…", command=self.open_image).grid(
            row=0, column=0, sticky="ew"
        )
        ttk.Button(file_box, text="另存结果 PNG…", command=self.save_current).grid(
            row=1, column=0, sticky="ew", pady=(4, 0)
        )
        ttk.Label(
            file_box,
            textvariable=self.image_info_var,
            wraplength=210,
            justify="left",
        ).grid(row=2, column=0, sticky="w", pady=(6, 0))

        drawing_box = ttk.LabelFrame(toolbar, text="画笔", padding=7)
        drawing_box.grid(row=1, column=0, sticky="ew", pady=(6, 0))
        drawing_box.columnconfigure(1, weight=1)

        ttk.Label(drawing_box, text="工具").grid(row=0, column=0, sticky="w")
        tool_picker = ttk.Combobox(
            drawing_box,
            textvariable=self.tool_var,
            values=("画笔", "矩形框"),
            state="readonly",
            width=9,
        )
        tool_picker.grid(row=0, column=1, sticky="ew", padx=(8, 0))

        ttk.Label(drawing_box, text="颜色").grid(row=1, column=0, sticky="w", pady=(5, 0))
        color_picker = ttk.Combobox(
            drawing_box,
            textvariable=self.color_var,
            values=tuple(COLOR_CHOICES),
            state="readonly",
            width=9,
        )
        color_picker.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(5, 0))

        ttk.Label(drawing_box, text="粗细").grid(row=2, column=0, sticky="w", pady=(5, 0))
        width_picker = ttk.Combobox(
            drawing_box,
            textvariable=self.width_var,
            values=WIDTH_CHOICES,
            state="readonly",
            width=9,
        )
        width_picker.grid(row=2, column=1, sticky="ew", padx=(8, 0), pady=(5, 0))

        ttk.Button(drawing_box, text="撤销最近一笔", command=self.undo_last).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(7, 0)
        )
        ttk.Button(drawing_box, text="恢复原图", command=self.restore_original).grid(
            row=4, column=0, columnspan=2, sticky="ew", pady=(4, 0)
        )

        logo_box = ttk.LabelFrame(toolbar, text="透明标志叠加", padding=7)
        logo_box.grid(row=2, column=0, sticky="ew", pady=(6, 0))
        logo_box.columnconfigure(1, weight=1)
        ttk.Button(logo_box, text="选择带 Alpha 的 PNG…", command=self.select_logo).grid(
            row=0, column=0, columnspan=2, sticky="ew"
        )
        for row, (label, variable) in enumerate(
            (
                ("宽度", self.logo_width_var),
                ("X", self.logo_x_var),
                ("Y", self.logo_y_var),
            ),
            start=1,
        ):
            ttk.Label(logo_box, text=label).grid(
                row=row, column=0, sticky="w", pady=(4, 0)
            )
            ttk.Entry(logo_box, textvariable=variable, width=9).grid(
                row=row, column=1, sticky="ew", padx=(8, 0), pady=(4, 0)
            )
        ttk.Button(logo_box, text="预览叠加位置", command=self.preview_overlay).grid(
            row=4, column=0, columnspan=2, sticky="ew", pady=(7, 0)
        )
        ttk.Button(logo_box, text="另存叠加结果", command=self.save_overlay).grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=(4, 0)
        )

        canvas_frame = ttk.Frame(self.editor_tab)
        canvas_frame.grid(row=0, column=1, sticky="nsew")
        canvas_frame.columnconfigure(0, weight=1)
        canvas_frame.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(
            canvas_frame,
            background="#20232a",
            highlightthickness=0,
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", self._on_canvas_resize)
        self.canvas.bind("<ButtonPress-1>", self._on_mouse_down)
        self.canvas.bind("<B1-Motion>", self._on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_mouse_up)

        state_row = ttk.Frame(canvas_frame)
        state_row.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        ttk.Label(state_row, textvariable=self.preview_state_var).pack(side="left")

    def _build_batch_tab(self) -> None:
        self.batch_tab.columnconfigure(0, weight=1)
        self.batch_tab.rowconfigure(3, weight=1)

        catalog_box = ttk.LabelFrame(
            self.batch_tab, text="1. 图片目录清单", padding=10
        )
        catalog_box.grid(row=0, column=0, sticky="ew")
        catalog_box.columnconfigure(1, weight=1)
        self._add_path_row(
            catalog_box,
            0,
            "输入目录",
            self.batch_catalog_input,
            lambda: self._choose_directory(self.batch_catalog_input, "选择图片目录"),
        )
        self._add_path_row(
            catalog_box,
            1,
            "输出 CSV",
            self.batch_catalog_output,
            lambda: self._choose_save_file(
                self.batch_catalog_output, "保存图片清单", "catalog.csv"
            ),
            save=True,
        )
        ttk.Button(catalog_box, text="生成清单", command=self.run_batch_catalog).grid(
            row=2, column=0, columnspan=3, sticky="ew", pady=(8, 0)
        )

        resize_box = ttk.LabelFrame(
            self.batch_tab, text="2. 批量缩放", padding=10
        )
        resize_box.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        resize_box.columnconfigure(1, weight=1)
        self._add_path_row(
            resize_box,
            0,
            "输入目录",
            self.batch_resize_input,
            lambda: self._choose_directory(self.batch_resize_input, "选择待缩放目录"),
        )
        self._add_path_row(
            resize_box,
            1,
            "输出目录",
            self.batch_resize_output,
            lambda: self._choose_directory(
                self.batch_resize_output, "选择缩放输出目录", allow_new=True
            ),
        )
        ttk.Label(resize_box, text="最大边").grid(row=2, column=0, sticky="w", pady=(7, 0))
        ttk.Entry(resize_box, textvariable=self.batch_resize_edge).grid(
            row=2, column=1, sticky="ew", padx=(8, 0), pady=(7, 0)
        )
        ttk.Button(resize_box, text="开始缩放", command=self.run_batch_resize).grid(
            row=3, column=0, columnspan=3, sticky="ew", pady=(8, 0)
        )

        organize_box = ttk.LabelFrame(
            self.batch_tab, text="3. 按 CSV 整理图片", padding=10
        )
        organize_box.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        organize_box.columnconfigure(1, weight=1)
        self._add_path_row(
            organize_box,
            0,
            "图片根目录",
            self.batch_organize_input,
            lambda: self._choose_directory(
                self.batch_organize_input, "选择图片根目录"
            ),
        )
        self._add_path_row(
            organize_box,
            1,
            "分组清单",
            self.batch_organize_manifest,
            lambda: self._choose_open_file(
                self.batch_organize_manifest, "选择分组 CSV", "分组清单"
            ),
        )
        self._add_path_row(
            organize_box,
            2,
            "输出目录",
            self.batch_organize_output,
            lambda: self._choose_directory(
                self.batch_organize_output, "选择分组输出目录", allow_new=True
            ),
        )
        ttk.Button(organize_box, text="整理图片", command=self.run_batch_organize).grid(
            row=3, column=0, columnspan=3, sticky="ew", pady=(8, 0)
        )

        result_box = ttk.LabelFrame(self.batch_tab, text="批处理结果", padding=10)
        result_box.grid(row=3, column=0, sticky="nsew", pady=(10, 0))
        result_box.columnconfigure(0, weight=1)
        result_box.rowconfigure(1, weight=1)
        ttk.Label(
            result_box,
            textvariable=self.batch_result_var,
            font=("Consolas", 11, "bold"),
        ).grid(row=0, column=0, sticky="w")
        self.batch_log = tk.Text(result_box, height=7, state="disabled", wrap="word")
        self.batch_log.grid(row=1, column=0, sticky="nsew", pady=(8, 0))

    @staticmethod
    def _add_path_row(
        parent: ttk.LabelFrame,
        row: int,
        label: str,
        variable: tk.StringVar,
        command: Callable[[], None],
        *,
        save: bool = False,
    ) -> None:
        ttk.Label(parent, text=label).grid(
            row=row, column=0, sticky="w", pady=(6 if row else 0, 0)
        )
        ttk.Entry(parent, textvariable=variable).grid(
            row=row,
            column=1,
            sticky="ew",
            padx=(8, 8),
            pady=(6 if row else 0, 0),
        )
        ttk.Button(
            parent,
            text="保存…" if save else "浏览…",
            command=command,
        ).grid(row=row, column=2, pady=(6 if row else 0, 0))

    def _bind_shortcuts(self) -> None:
        self.root.bind("<Control-z>", lambda _event: self.undo_last())
        self.root.bind("<Control-s>", lambda _event: self.save_current())

    def _draw_empty_canvas(self) -> None:
        self.canvas.delete("all")
        width = max(1, self.canvas.winfo_width())
        height = max(1, self.canvas.winfo_height())
        self.canvas.create_text(
            width // 2,
            height // 2,
            text="打开一张 JPG 或 PNG 图片开始编辑",
            fill="#cbd5e1",
            font=("Microsoft YaHei UI", 14),
        )

    def _on_canvas_resize(self, _event: tk.Event | None = None) -> None:
        if self.session.has_image:
            if self._preview_job is not None:
                self.root.after_cancel(self._preview_job)
            self._preview_job = self.root.after(40, self._refresh_preview)
        else:
            self._draw_empty_canvas()

    def _refresh_preview(self) -> None:
        self._preview_job = None
        if not self.session.has_image or self.session.edited is None:
            self._draw_empty_canvas()
            return
        canvas_width = max(1, self.canvas.winfo_width())
        canvas_height = max(1, self.canvas.winfo_height())
        source = (
            self.overlay_preview
            if self.overlay_preview is not None
            else self.session.edited
        )
        image_height, image_width = source.shape[:2]
        self.view = fit_transform(
            image_width, image_height, canvas_width, canvas_height
        )
        if (
            self.view.display_width == image_width
            and self.view.display_height == image_height
        ):
            display_bgr = source
        else:
            display_bgr = cv2.resize(
                source,
                (self.view.display_width, self.view.display_height),
                interpolation=cv2.INTER_AREA
                if self.view.scale < 1
                else cv2.INTER_LINEAR,
            )
        rgb = cv2.cvtColor(display_bgr, cv2.COLOR_BGR2RGB)
        self._photo_image = ImageTk.PhotoImage(Image.fromarray(rgb))
        self.canvas.delete("all")
        self.canvas.create_image(
            self.view.offset_x,
            self.view.offset_y,
            anchor="nw",
            image=self._photo_image,
            tags=("main-image",),
        )

    def _open_path(self, path: str | Path) -> bool:
        try:
            self.session.load(path)
        except Exception as exc:
            messagebox.showerror("打开失败", str(exc), parent=self.root)
            return False
        self.overlay_preview = None
        width, height = self.session.dimensions
        info = (
            f"{Path(path).name}\n{width} × {height} 像素，"
            f"{self.session.original_channels} 通道"
        )
        self.image_info_var.set(info)
        self.preview_state_var.set("预览：当前编辑")
        self.status_var.set(f"已打开 {Path(path).name}")
        self.root.update_idletasks()
        self._refresh_preview()
        return True

    def open_image(self) -> None:
        path = filedialog.askopenfilename(
            parent=self.root,
            title="打开图片",
            filetypes=(
                ("支持的图片", "*.png *.PNG *.jpg *.JPG *.jpeg *.JPEG"),
                ("PNG 图片", "*.png *.PNG"),
                ("JPEG 图片", "*.jpg *.JPG *.jpeg *.JPEG"),
                ("所有文件", "*.*"),
            ),
        )
        if path:
            self._open_path(path)

    def _brush_settings(self) -> tuple[tuple[int, int, int], str, int]:
        color_hex, color_bgr = COLOR_CHOICES[self.color_var.get()]
        width = int(self.width_var.get())
        return color_bgr, color_hex, width

    def _on_mouse_down(self, event: tk.Event) -> None:
        if not self.session.has_image or self.view is None:
            return
        if not self.view.contains_canvas_point(event.x, event.y):
            return
        if self.overlay_preview is not None:
            self.overlay_preview = None
            self.preview_state_var.set("预览：当前编辑")
            self._refresh_preview()
            assert self.view is not None

        self._dragging = True
        self._drag_start_image = self.view.canvas_to_image(
            event.x, event.y, clamp=True
        )
        self._drag_points = [self._drag_start_image]
        color_bgr, color_hex, width = self._brush_settings()
        canvas_x, canvas_y = self.view.image_to_canvas(*self._drag_start_image)
        display_width = max(1, int(round(width * self.view.scale)))
        if self.tool_var.get() == "矩形框":
            self._drag_item = self.canvas.create_rectangle(
                canvas_x,
                canvas_y,
                canvas_x,
                canvas_y,
                outline=color_hex,
                width=display_width,
                tags=("temporary-stroke",),
            )
        else:
            self._drag_item = self.canvas.create_line(
                canvas_x,
                canvas_y,
                canvas_x,
                canvas_y,
                fill=color_hex,
                width=display_width,
                capstyle=tk.ROUND,
                joinstyle=tk.ROUND,
                tags=("temporary-stroke",),
            )

    def _display_point(self, image_point: tuple[float, float]) -> tuple[float, float]:
        assert self.view is not None
        return self.view.image_to_canvas(*image_point)

    def _on_mouse_drag(self, event: tk.Event) -> None:
        if not self._dragging or self.view is None:
            return
        image_point = self.view.canvas_to_image(event.x, event.y, clamp=True)
        if self.tool_var.get() == "矩形框":
            assert self._drag_start_image is not None and self._drag_item is not None
            start_x, start_y = self._display_point(self._drag_start_image)
            end_x, end_y = self._display_point(image_point)
            self.canvas.coords(self._drag_item, start_x, start_y, end_x, end_y)
        else:
            if not self._drag_points or (
                abs(image_point[0] - self._drag_points[-1][0]) >= 0.5
                or abs(image_point[1] - self._drag_points[-1][1]) >= 0.5
            ):
                self._drag_points.append(image_point)
            display_points: list[float] = []
            for point in self._drag_points:
                display_points.extend(self._display_point(point))
            if self._drag_item is not None and len(display_points) >= 4:
                self.canvas.coords(self._drag_item, *display_points)

    def _on_mouse_up(self, event: tk.Event) -> None:
        if not self._dragging or self.view is None:
            return
        self._on_mouse_drag(event)
        self._dragging = False
        if self._drag_item is not None:
            self.canvas.delete(self._drag_item)
            self._drag_item = None
        color_bgr, _color_hex, width = self._brush_settings()
        if self.tool_var.get() == "矩形框" and self._drag_start_image is not None:
            end = self.view.canvas_to_image(event.x, event.y, clamp=True)
            start_int = tuple(int(round(value)) for value in self._drag_start_image)
            end_int = tuple(int(round(value)) for value in end)
            self.session.draw_rectangle(start_int, end_int, color_bgr, width)
            self.status_var.set("已绘制矩形框")
        else:
            points = [
                (int(round(point[0])), int(round(point[1])))
                for point in self._drag_points
            ]
            self.session.draw_stroke(points, color_bgr, width)
            self.status_var.set("已完成一笔涂鸦")
        self._drag_points.clear()
        self._drag_start_image = None
        self.preview_state_var.set("预览：当前编辑")
        self._refresh_preview()

    def undo_last(self) -> None:
        self.overlay_preview = None
        if self.session.undo():
            self.preview_state_var.set("预览：已撤销最近一笔")
            self.status_var.set("已撤销最近一笔编辑")
            self._refresh_preview()
        elif self.session.has_image:
            self.status_var.set("没有可撤销的编辑")

    def restore_original(self) -> None:
        self.overlay_preview = None
        if self.session.restore_original():
            self.preview_state_var.set("预览：已恢复原图")
            self.status_var.set("已恢复原图（仍可撤销）")
            self._refresh_preview()
        elif self.session.has_image:
            self.status_var.set("当前已经是原图")

    def select_logo(self) -> None:
        if not self.session.has_image:
            messagebox.showinfo("提示", "请先打开背景图片。", parent=self.root)
            return
        path = filedialog.askopenfilename(
            parent=self.root,
            title="选择透明 PNG 标志",
            filetypes=(("PNG 图片", "*.png *.PNG"),),
        )
        if not path:
            return
        try:
            logo = load_image(path)
            channels = channel_count(logo)
            if channels != 4:
                raise ValueError("请选择一个含 Alpha 通道的四通道 PNG 标志。")
        except Exception as exc:
            messagebox.showerror("标志无效", str(exc), parent=self.root)
            return
        self.logo = logo
        width, _height = self.session.dimensions
        self.logo_width_var.set(str(max(1, min(width, int(round(width * 0.2))))))
        self.status_var.set(f"已选择标志 {Path(path).name}")
        self.preview_overlay()

    @staticmethod
    def _parse_non_negative(value: str, label: str) -> int:
        try:
            number = int(value)
        except ValueError as exc:
            raise ValueError(f"{label} 必须是非负整数。") from exc
        if number < 0:
            raise ValueError(f"{label} 必须是非负整数。")
        return number

    def preview_overlay(self) -> None:
        if not self.session.has_image or self.session.edited is None:
            messagebox.showinfo("提示", "请先打开背景图片。", parent=self.root)
            return
        if self.logo is None:
            messagebox.showinfo("提示", "请先选择透明 PNG 标志。", parent=self.root)
            return
        try:
            width = self._parse_non_negative(
                self.logo_width_var.get().strip(), "标志宽度"
            )
            if width == 0:
                raise ValueError("标志宽度必须是正整数。")
            x = self._parse_non_negative(self.logo_x_var.get().strip(), "X 坐标")
            y = self._parse_non_negative(self.logo_y_var.get().strip(), "Y 坐标")
            self.overlay_preview = apply_logo_overlay(
                self.session.edited, self.logo, width, x, y
            )
        except Exception as exc:
            messagebox.showerror("叠加失败", str(exc), parent=self.root)
            return
        self.preview_state_var.set("预览：透明标志叠加（尚未保存）")
        self.status_var.set("已按指定位置生成叠加预览，可另存为 PNG。")
        self._refresh_preview()

    def save_current(self) -> None:
        if not self.session.has_image or self.session.edited is None:
            messagebox.showinfo("提示", "当前没有可保存的图片。", parent=self.root)
            return
        output = filedialog.asksaveasfilename(
            parent=self.root,
            title="另存结果",
            defaultextension=".png",
            filetypes=(("PNG 图片", "*.png"),),
            initialfile=f"{self.session.source_path.stem}_edited.png",
        )
        if not output:
            return
        target = Path(output)
        if target.suffix.lower() != ".png":
            target = target.with_suffix(".png")
        try:
            image = (
                self.overlay_preview
                if self.overlay_preview is not None
                else self.session.edited
            )
            save_png(target, image)
        except Exception as exc:
            messagebox.showerror("保存失败", str(exc), parent=self.root)
            return
        self.status_var.set(f"已保存 {target}")

    def save_overlay(self) -> None:
        if self.overlay_preview is None:
            self.preview_overlay()
        if self.overlay_preview is not None:
            self.save_current()

    def _choose_directory(
        self,
        variable: tk.StringVar,
        title: str,
        *,
        allow_new: bool = False,
    ) -> None:
        path = filedialog.askdirectory(
            parent=self.root,
            title=title,
            mustexist=not allow_new,
        )
        if path:
            variable.set(path)

    def _choose_save_file(
        self,
        variable: tk.StringVar,
        title: str,
        initial_file: str,
    ) -> None:
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title=title,
            defaultextension=".csv",
            initialfile=initial_file,
            filetypes=(("CSV 文件", "*.csv"),),
        )
        if path:
            variable.set(path)

    def _choose_open_file(
        self,
        variable: tk.StringVar,
        title: str,
        _kind: str,
    ) -> None:
        path = filedialog.askopenfilename(
            parent=self.root,
            title=title,
            filetypes=(("CSV 文件", "*.csv"), ("所有文件", "*.*")),
        )
        if path:
            variable.set(path)

    @staticmethod
    def _required_path(value: str, label: str) -> Path:
        text = value.strip()
        if not text:
            raise ValueError(f"请填写{label}。")
        return Path(text)

    def _finish_batch(
        self,
        name: str,
        statistics: dict[str, int],
        message: str,
    ) -> None:
        success = statistics.get("success", 0)
        skipped = statistics.get("skipped", 0)
        failed = statistics.get("failed", 0)
        self.batch_result_var.set(
            f"成功 {success}  |  跳过 {skipped}  |  失败 {failed}"
        )
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.batch_log.configure(state="normal")
        self.batch_log.insert("end", f"[{timestamp}] {name}：{message}\n")
        self.batch_log.see("end")
        self.batch_log.configure(state="disabled")

    def _run_batch_action(
        self,
        name: str,
        action: Callable[[], tuple[dict[str, int], str]],
    ) -> None:
        try:
            statistics, message = action()
        except Exception as exc:
            messagebox.showerror("批处理失败", str(exc), parent=self.root)
            return
        self._finish_batch(name, statistics, message)
        self.status_var.set(f"批处理完成：{name}")

    def run_batch_catalog(self) -> None:
        def action() -> tuple[dict[str, int], str]:
            source = self._required_path(self.batch_catalog_input.get(), "输入目录")
            output = self._required_path(
                self.batch_catalog_output.get(), "输出 CSV"
            )
            stats = run_catalog(source, output)
            return stats, str(output)

        self._run_batch_action("图片清单", action)

    def run_batch_resize(self) -> None:
        def action() -> tuple[dict[str, int], str]:
            source = self._required_path(self.batch_resize_input.get(), "输入目录")
            output = self._required_path(
                self.batch_resize_output.get(), "输出目录"
            )
            try:
                max_edge = int(self.batch_resize_edge.get().strip())
            except ValueError as exc:
                raise ValueError("最大边必须是正整数。") from exc
            if max_edge <= 0:
                raise ValueError("最大边必须是正整数。")
            stats = run_resize(source, output, max_edge)
            return stats, str(output)

        self._run_batch_action("批量缩放", action)

    def run_batch_organize(self) -> None:
        def action() -> tuple[dict[str, int], str]:
            source = self._required_path(
                self.batch_organize_input.get(), "图片根目录"
            )
            manifest = self._required_path(
                self.batch_organize_manifest.get(), "分组清单"
            )
            output = self._required_path(
                self.batch_organize_output.get(), "输出目录"
            )
            stats = run_organize(source, manifest, output)
            return stats, str(output)

        self._run_batch_action("按 CSV 整理", action)

    def load_demo(self, asset_root: str | Path) -> None:
        root = Path(asset_root)
        image_path = root / "images" / "photos" / "coffee.png"
        logo_path = root / "images" / "logo.png"
        if self._open_path(image_path) and logo_path.is_file():
            self.logo = load_image(logo_path)
            self.logo_width_var.set("120")
            self.logo_x_var.set("20")
            self.logo_y_var.set("20")
            self.status_var.set("已载入演示照片与透明标志；可拖动画笔并点击“预览叠加位置”。")
