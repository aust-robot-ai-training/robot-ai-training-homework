"""Self-checks for task03."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import subprocess
import sys


TASK_DIR = Path(__file__).resolve().parent


def run_script(relative_path: str, stdin: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(TASK_DIR / relative_path), *args],
        input=stdin,
        text=True,
        capture_output=True,
        check=False,
    )


def check(name: str, condition: bool, detail: str = "") -> None:
    if not condition:
        raise AssertionError(f"{name} failed. {detail}")
    print(f"PASS {name}")


def main() -> None:
    fuel = run_script("fuel/fuel.py", "1/0\nthree/four\n3/2\n1/2\n")
    check(
        "fuel",
        fuel.returncode == 0 and fuel.stdout.rstrip().endswith("50%"),
        fuel.stdout,
    )

    grocery = run_script(
        "grocery/grocery.py",
        "milk\nMilk\napple\nsweet potato\n",
    )
    check(
        "grocery",
        grocery.stdout == "1 APPLE\n2 MILK\n1 SWEET POTATO\n",
        grocery.stdout,
    )

    figlet = run_script("figlet/figlet.py", "Hi\n", "-f", "standard")
    check("figlet", figlet.returncode == 0 and "_   _" in figlet.stdout)

    adieu = run_script("adieu/adieu.py", "Ada\nLin\nSam\n")
    check(
        "adieu",
        adieu.stdout.strip() == "Adieu, adieu, to Ada, Lin, and Sam",
        adieu.stdout,
    )

    professor_path = TASK_DIR / "professor" / "professor.py"
    spec = importlib.util.spec_from_file_location("professor", professor_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load professor.py")
    professor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(professor)
    for level, lower, upper in ((1, 0, 9), (2, 10, 99), (3, 100, 999)):
        value = professor.generate_integer(level)
        check(f"professor level {level}", lower <= value <= upper)
    try:
        professor.generate_integer(4)
    except ValueError:
        check("professor invalid level", True)
    else:
        check("professor invalid level", False)

    project_dir = TASK_DIR / "project"
    sys.path.insert(0, str(project_dir))
    from gpa import Course, calculate_summary

    summary = calculate_summary(
        [Course("课程一", 3, 90), Course("课程二", 2, 80)]
    )
    check(
        "GPA",
        summary
        == {
            "total_credits": 5.0,
            "weighted_average": 86.0,
            "gpa": 3.6,
        },
        str(summary),
    )

    print("All task03 checks passed.")


if __name__ == "__main__":
    main()
