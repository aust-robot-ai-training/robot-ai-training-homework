"""学生成绩管理系统。

运行方式：
    python phase1/task02/project/main.py
"""


def student_total(student):
    """返回一名学生的总分。"""
    return student["python"] + student["math"]


def student_average(student):
    """返回一名学生的平均分。"""
    return student_total(student) / 2


def sorted_students(records):
    """按总分降序排列；总分相同时按学号升序排列。"""
    return sorted(records.values(), key=lambda student: (-student_total(student), student["id"]))


def print_students(records, title="学生成绩"):
    """以表格形式显示学生记录。"""
    if not records:
        print("暂无学生记录")
        return

    print(f"\n{title}")
    print("-" * 64)
    print(f"{'学号':<12}{'姓名':<12}{'Python':>8}{'数学':>8}{'总分':>8}{'平均分':>10}")
    print("-" * 64)
    for student in records.values():
        print(
            f"{student['id']:<12}{student['name']:<12}"
            f"{student['python']:>8}{student['math']:>8}"
            f"{student_total(student):>8}{student_average(student):>10.2f}"
        )
    print("-" * 64)


def print_sorted_students(records):
    """按题目规定的顺序显示学生记录。"""
    if not records:
        print("暂无学生记录")
        return

    ordered_records = {student["id"]: student for student in sorted_students(records)}
    print_students(ordered_records, "按总分降序排列（总分相同按学号升序）")


def read_text(prompt):
    """读取非空字符串。"""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("输入不能为空，请重新输入。")


def read_student_id(prompt="学号："):
    """读取不含空白字符的字符串学号。"""
    while True:
        student_id = input(prompt).strip()
        if not student_id:
            print("学号不能为空。")
        elif any(character.isspace() for character in student_id):
            print("学号中不能包含空格。")
        else:
            return student_id


def read_score(prompt, default=None):
    """读取 0 到 100 的整数成绩；菜单修改时允许回车保留原值。"""
    while True:
        text = input(prompt).strip()
        if not text and default is not None:
            return default
        if not text.isdigit():
            print("成绩必须是 0 到 100 之间的整数。")
            continue

        score = int(text)
        if 0 <= score <= 100:
            return score
        print("成绩必须位于 0 到 100 之间。")


def add_student(records, student_id, name, python_score, math_score):
    """添加一条记录；学号重复时不覆盖原记录并返回 False。"""
    if student_id in records:
        return False

    records[student_id] = {
        "id": student_id,
        "name": name,
        "python": python_score,
        "math": math_score,
    }
    return True


def update_student(records, student_id, name, python_score, math_score):
    """修改已有记录；学号不存在时返回 False。"""
    if student_id not in records:
        return False

    records[student_id]["name"] = name
    records[student_id]["python"] = python_score
    records[student_id]["math"] = math_score
    return True


def delete_student(records, student_id):
    """删除已有记录；学号不存在时返回 False。"""
    if student_id not in records:
        return False

    del records[student_id]
    return True


def calculate_statistics(records):
    """计算两科平均分、最高分以及低于 60 分的人数。"""
    if not records:
        return None

    students = list(records.values())
    python_scores = [student["python"] for student in students]
    math_scores = [student["math"] for student in students]

    return {
        "python_average": sum(python_scores) / len(python_scores),
        "math_average": sum(math_scores) / len(math_scores),
        "python_max": max(python_scores),
        "math_max": max(math_scores),
        "python_below_60": sum(score < 60 for score in python_scores),
        "math_below_60": sum(score < 60 for score in math_scores),
        "students_below_60": sum(
            student["python"] < 60 or student["math"] < 60 for student in students
        ),
    }


def print_statistics(records):
    """显示成绩统计结果。"""
    statistics = calculate_statistics(records)
    if statistics is None:
        print("暂无学生记录")
        return

    print("\n成绩统计")
    print("-" * 48)
    print(
        f"Python：平均分 {statistics['python_average']:.2f}，"
        f"最高分 {statistics['python_max']}，"
        f"低于 60 分 {statistics['python_below_60']} 人"
    )
    print(
        f"数学：  平均分 {statistics['math_average']:.2f}，"
        f"最高分 {statistics['math_max']}，"
        f"低于 60 分 {statistics['math_below_60']} 人"
    )
    print(f"至少一科低于 60 分的学生：{statistics['students_below_60']} 人")
    print("-" * 48)


def modify_student_by_id(records, student_id):
    """按学号修改记录，回车可保留当前字段。"""
    student = records[student_id]
    print(f"正在修改学号 {student_id} 的学生记录。")

    name = input(f"姓名 [{student['name']}]（回车保持不变）：").strip()
    if not name:
        name = student["name"]

    python_score = read_score(
        f"Python 成绩 [{student['python']}]（回车保持不变）：",
        student["python"],
    )
    math_score = read_score(
        f"数学成绩 [{student['math']}]（回车保持不变）：",
        student["math"],
    )

    update_student(records, student_id, name, python_score, math_score)
    print(f"已修改学号 {student_id} 的学生记录。")


def handle_add(records):
    """处理菜单中的添加学生操作。"""
    student_id = read_student_id("\n请输入学号：")
    if student_id in records:
        print(f"学号 {student_id} 已存在。")
        print_students({student_id: records[student_id]}, "现有记录")
        choice = input("是否修改这条现有记录？(y/n)：").strip().lower()
        if choice in {"y", "yes", "是"}:
            modify_student_by_id(records, student_id)
        else:
            print("未添加新记录。")
        return

    name = read_text("请输入姓名：")
    python_score = read_score("请输入 Python 成绩（0-100）：")
    math_score = read_score("请输入数学成绩（0-100）：")
    add_student(records, student_id, name, python_score, math_score)
    print(f"已添加学生 {name}。")


def handle_find(records):
    """处理按学号查询。"""
    if not records:
        print("暂无学生记录")
        return

    student_id = read_student_id("\n请输入要查找的学号：")
    student = records.get(student_id)
    if student is None:
        print(f"未找到学号 {student_id} 的学生记录。")
        return

    print_students({student_id: student}, "查询结果")


def handle_modify(records):
    """处理按学号修改。"""
    if not records:
        print("暂无学生记录")
        return

    student_id = read_student_id("\n请输入要修改的学号：")
    if student_id not in records:
        print(f"未找到学号 {student_id} 的学生记录。")
        return
    modify_student_by_id(records, student_id)


def handle_delete(records):
    """处理按学号删除。"""
    if not records:
        print("暂无学生记录")
        return

    student_id = read_student_id("\n请输入要删除的学号：")
    if student_id not in records:
        print(f"未找到学号 {student_id} 的学生记录。")
        return

    student = records[student_id]
    choice = input(f"确定删除 {student['name']}（{student_id}）吗？(y/n)：").strip().lower()
    if choice in {"y", "yes", "是"}:
        delete_student(records, student_id)
        print(f"已删除学号 {student_id} 的学生记录。")
    else:
        print("已取消删除。")


def print_menu():
    """显示主菜单。"""
    print("\n" + "=" * 36)
    print("        学生成绩管理系统")
    print("=" * 36)
    print("1. 添加学生")
    print("2. 查看全部学生")
    print("3. 按学号查找")
    print("4. 修改学生")
    print("5. 删除学生")
    print("6. 按总分降序查看")
    print("7. 成绩统计")
    print("0. 退出")
    print("=" * 36)


def main():
    """程序入口。"""
    records = {}
    while True:
        print_menu()
        choice = input("请选择操作：").strip()

        if choice == "1":
            handle_add(records)
        elif choice == "2":
            print_students(records)
        elif choice == "3":
            handle_find(records)
        elif choice == "4":
            handle_modify(records)
        elif choice == "5":
            handle_delete(records)
        elif choice == "6":
            print_sorted_students(records)
        elif choice == "7":
            print_statistics(records)
        elif choice == "0":
            print("感谢使用，程序已退出。")
            break
        else:
            print("无效选项，请输入 0 到 7 之间的数字。")


if __name__ == "__main__":
    main()
