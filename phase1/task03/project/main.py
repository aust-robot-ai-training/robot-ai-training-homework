"""Tkinter GPA calculator with Pandas CSV import and export."""

from __future__ import annotations

from math import isfinite
from pathlib import Path
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import pandas as pd

from gpa import Course, calculate_summary


CSV_COLUMNS = ["course", "credit", "score"]
RULE_TEXT = (
    "绩点规则：90–100→4.0；80–89→3.0；70–79→2.0；"
    "60–69→1.0；0–59→0"
)


class GPAApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("绩点计算器")
        self.root.minsize(980, 620)
        self.courses: list[Course] = []

        self.course_var = tk.StringVar()
        self.credit_var = tk.StringVar()
        self.score_var = tk.StringVar()
        self.import_mode = tk.StringVar(value="replace")
        self.total_credit_var = tk.StringVar(value="待录入")
        self.average_var = tk.StringVar(value="待录入")
        self.gpa_var = tk.StringVar(value="待录入")

        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        header = ttk.Frame(self.root, padding=(18, 16, 18, 8))
        header.grid(row=0, column=0, sticky="ew")
        ttk.Label(
            header,
            text="课程绩点计算器",
            font=("Microsoft YaHei UI", 18, "bold"),
        ).pack(anchor="w")
        ttk.Label(header, text=RULE_TEXT).pack(anchor="w", pady=(6, 0))

        content = ttk.Frame(self.root, padding=(18, 8))
        content.grid(row=1, column=0, sticky="nsew")
        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=2)
        content.rowconfigure(0, weight=1)

        table_frame = ttk.LabelFrame(content, text="课程列表", padding=10)
        table_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            table_frame,
            columns=("course", "credit", "score", "point"),
            show="headings",
            selectmode="browse",
        )
        headings = {
            "course": "课程名称",
            "credit": "学分",
            "score": "百分制成绩",
            "point": "绩点",
        }
        widths = {"course": 260, "credit": 100, "score": 120, "point": 90}
        for column, heading in headings.items():
            self.tree.heading(column, text=heading)
            self.tree.column(column, width=widths[column], anchor="center")
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self._load_selection)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview,
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        side = ttk.Frame(content)
        side.grid(row=0, column=1, sticky="nsew")
        side.columnconfigure(0, weight=1)

        form = ttk.LabelFrame(side, text="课程录入", padding=12)
        form.grid(row=0, column=0, sticky="ew")
        form.columnconfigure(1, weight=1)

        labels = (
            ("课程名称", self.course_var),
            ("学分", self.credit_var),
            ("百分制成绩", self.score_var),
        )
        for row, (text, variable) in enumerate(labels):
            ttk.Label(form, text=text).grid(
                row=row,
                column=0,
                sticky="w",
                pady=5,
            )
            ttk.Entry(form, textvariable=variable).grid(
                row=row,
                column=1,
                sticky="ew",
                padx=(10, 0),
                pady=5,
            )

        buttons = ttk.Frame(form)
        buttons.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        for text, command in (
            ("添加", self._add_course),
            ("修改选中", self._update_course),
            ("删除选中", self._delete_course),
        ):
            ttk.Button(buttons, text=text, command=command).pack(
                side="left",
                padx=(0, 8),
            )

        summary = ttk.LabelFrame(side, text="计算结果", padding=12)
        summary.grid(row=1, column=0, sticky="ew", pady=(12, 0))
        summary.columnconfigure(1, weight=1)
        for row, (label, variable) in enumerate(
            (
                ("总学分", self.total_credit_var),
                ("加权平均分", self.average_var),
                ("GPA", self.gpa_var),
            )
        ):
            ttk.Label(summary, text=label).grid(
                row=row,
                column=0,
                sticky="w",
                pady=4,
            )
            ttk.Label(
                summary,
                textvariable=variable,
                font=("Consolas", 12, "bold"),
            ).grid(row=row, column=1, sticky="e")
        ttk.Button(
            summary,
            text="重新计算",
            command=self._refresh,
        ).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(10, 0))

        csv_frame = ttk.LabelFrame(side, text="CSV 导入/导出", padding=12)
        csv_frame.grid(row=2, column=0, sticky="ew", pady=(12, 0))
        ttk.Label(csv_frame, text="导入方式").grid(
            row=0,
            column=0,
            sticky="w",
        )
        mode_frame = ttk.Frame(csv_frame)
        mode_frame.grid(row=0, column=1, sticky="e")
        ttk.Radiobutton(
            mode_frame,
            text="替换",
            value="replace",
            variable=self.import_mode,
        ).pack(side="left")
        ttk.Radiobutton(
            mode_frame,
            text="追加",
            value="append",
            variable=self.import_mode,
        ).pack(side="left", padx=(8, 0))
        ttk.Button(
            csv_frame,
            text="导入 CSV",
            command=self._import_csv,
        ).grid(row=1, column=0, sticky="ew", pady=(12, 0), padx=(0, 6))
        ttk.Button(
            csv_frame,
            text="导出 CSV",
            command=self._export_csv,
        ).grid(row=1, column=1, sticky="ew", pady=(12, 0), padx=(6, 0))

        footer = ttk.Frame(self.root, padding=(18, 8, 18, 16))
        footer.grid(row=2, column=0, sticky="ew")
        ttk.Label(
            footer,
            text="CSV 列名必须为 course,credit,score；导入失败不会改动现有记录。",
        ).pack(anchor="w")

    def _read_form(self) -> Course:
        try:
            credit = float(self.credit_var.get().strip())
        except ValueError as exc:
            raise ValueError("学分必须是数字") from exc
        try:
            score = float(self.score_var.get().strip())
        except ValueError as exc:
            raise ValueError("成绩必须是数字") from exc
        return Course(self.course_var.get(), credit, score)

    def _selected_index(self) -> int | None:
        selected = self.tree.selection()
        return int(selected[0]) if selected else None

    def _add_course(self) -> None:
        try:
            course = self._read_form()
        except ValueError as exc:
            messagebox.showerror("输入错误", str(exc), parent=self.root)
            return
        self.courses.append(course)
        self._refresh(len(self.courses) - 1)

    def _update_course(self) -> None:
        index = self._selected_index()
        if index is None:
            messagebox.showinfo("提示", "请先选择要修改的课程", parent=self.root)
            return
        try:
            course = self._read_form()
        except ValueError as exc:
            messagebox.showerror("输入错误", str(exc), parent=self.root)
            return
        self.courses[index] = course
        self._refresh(index)

    def _delete_course(self) -> None:
        index = self._selected_index()
        if index is None:
            messagebox.showinfo("提示", "请先选择要删除的课程", parent=self.root)
            return
        del self.courses[index]
        self._refresh()

    def _load_selection(self, _event: tk.Event | None = None) -> None:
        index = self._selected_index()
        if index is None:
            return
        course = self.courses[index]
        self.course_var.set(course.name)
        self.credit_var.set(f"{course.credit:g}")
        self.score_var.set(f"{course.score:g}")

    def _refresh(self, selected_index: int | None = None) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        for index, course in enumerate(self.courses):
            self.tree.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    course.name,
                    f"{course.credit:g}",
                    f"{course.score:g}",
                    f"{course.grade_point:.1f}",
                ),
            )
        if selected_index is not None and 0 <= selected_index < len(self.courses):
            self.tree.selection_set(str(selected_index))
            self.tree.focus(str(selected_index))

        summary = calculate_summary(self.courses)
        if self.courses:
            self.total_credit_var.set(f"{summary['total_credits']:.2f}")
            self.average_var.set(f"{summary['weighted_average']:.2f}")
            self.gpa_var.set(f"{summary['gpa']:.2f}")
        else:
            self.total_credit_var.set("待录入")
            self.average_var.set("待录入")
            self.gpa_var.set("待录入")

    @staticmethod
    def _parse_csv(path: str) -> list[Course]:
        try:
            frame = pd.read_csv(path, encoding="utf-8-sig")
        except Exception as exc:
            raise ValueError(f"{Path(path).name}：无法读取 CSV：{exc}") from exc

        missing = [column for column in CSV_COLUMNS if column not in frame.columns]
        if missing:
            raise ValueError(
                f"{Path(path).name}：缺少列 {', '.join(missing)}"
            )

        courses: list[Course] = []
        for position, row in frame.iterrows():
            line_number = int(position) + 2
            try:
                name_value = row["course"]
                if pd.isna(name_value) or not isinstance(name_value, str):
                    raise ValueError("课程名称必须是非空文字")
                if not name_value.strip():
                    raise ValueError("课程名称不能为空")

                credit_value = row["credit"]
                score_value = row["score"]
                if pd.isna(credit_value) or pd.isna(score_value):
                    raise ValueError("学分和成绩不能为空")

                credit = float(credit_value)
                score = float(score_value)
                if not isfinite(credit):
                    raise ValueError("学分必须是有限正数")
                if not isfinite(score):
                    raise ValueError("成绩必须是有限数值")
                courses.append(Course(name_value, credit, score))
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"{Path(path).name} 第 {line_number} 行：{exc}"
                ) from exc
        return courses

    def _import_csv(self) -> None:
        path = filedialog.askopenfilename(
            parent=self.root,
            title="导入课程 CSV",
            filetypes=(("CSV 文件", "*.csv"), ("所有文件", "*.*")),
        )
        if not path:
            return
        try:
            imported = self._parse_csv(path)
            updated = (
                imported
                if self.import_mode.get() == "replace"
                else self.courses + imported
            )
        except ValueError as exc:
            messagebox.showerror("导入失败", str(exc), parent=self.root)
            return

        self.courses = updated
        self._refresh()
        messagebox.showinfo(
            "导入成功",
            f"已导入 {len(imported)} 门课程",
            parent=self.root,
        )

    def _export_csv(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="导出课程 CSV",
            defaultextension=".csv",
            filetypes=(("CSV 文件", "*.csv"),),
            initialfile="courses_export.csv",
        )
        if not path:
            return

        frame = pd.DataFrame(
            [
                {
                    "course": course.name,
                    "credit": course.credit,
                    "score": course.score,
                }
                for course in self.courses
            ],
            columns=CSV_COLUMNS,
        )
        try:
            frame.to_csv(path, index=False, encoding="utf-8-sig")
        except OSError as exc:
            messagebox.showerror(
                "导出失败",
                f"{Path(path).name}：{exc}",
                parent=self.root,
            )
            return
        messagebox.showinfo("导出成功", f"已保存到：\n{path}", parent=self.root)


def main() -> None:
    root = tk.Tk()
    app = GPAApp(root)
    if "--demo" in sys.argv[1:]:
        app.courses = [
            Course("示例课程一", 3, 90),
            Course("示例课程二", 2, 80),
        ]
        app._refresh()
    root.mainloop()


if __name__ == "__main__":
    main()
