"""学生成绩管理系统核心功能核验脚本。"""

from main import (
    add_student,
    calculate_statistics,
    delete_student,
    sorted_students,
    student_average,
    student_total,
)


def build_students():
    """构造题目要求的 5 名演示学生。"""
    records = {}
    add_student(records, "A001", "张三", 90, 80)
    add_student(records, "A002", "李四", 85, 85)
    add_student(records, "A003", "李四", 59, 75)
    add_student(records, "A004", "王五", 60, 92)
    add_student(records, "A005", "赵六", 70, 50)
    return records


def main():
    records = build_students()
    assert len(records) == 5

    assert not add_student(records, "A002", "重复学号", 0, 0)
    assert records["A002"]["name"] == "李四"

    ordered_ids = [student["id"] for student in sorted_students(records)]
    assert ordered_ids == ["A001", "A002", "A004", "A003", "A005"]

    assert student_total(records["A003"]) == 134
    assert student_average(records["A003"]) == 67
    assert records["A003"]["python"] == 59
    assert records["A004"]["python"] == 60

    statistics = calculate_statistics(records)
    assert statistics["python_average"] == 72.8
    assert statistics["math_average"] == 76.4
    assert statistics["python_max"] == 90
    assert statistics["math_max"] == 92
    assert statistics["python_below_60"] == 1
    assert statistics["math_below_60"] == 1
    assert statistics["students_below_60"] == 2

    assert "A005" in records
    assert delete_student(records, "A005")
    assert "A005" not in records
    assert not delete_student(records, "A005")
    print("全部核验通过：5 名学生，重名、同分、59/60 分边界、修改冲突和删除均符合要求。")


if __name__ == "__main__":
    main()
