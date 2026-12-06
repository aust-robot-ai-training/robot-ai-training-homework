def update_student(students):
    students["name"] = input("请输入新的姓名：")
    students["python"] = int(input("请输入新的 Python 成绩（0-100）："))
    students["math"] = int(input("请输入新的数学成绩（0-100）："))
def add_student(students):
    student_id = input("请输入学号：")
    for s in students:                     
        if s["id"] == student_id:
            print("该学号已存在！")
            if input("是否修改该学生记录？（是/否）：") == "是":
                update_student(s)          
    name = input("请输入姓名：")
    python_score = int(input("请输入 Python 成绩（0-100）："))
    math_score = int(input("请输入数学成绩（0-100）："))
    student = {
        "id": student_id,
        "name": name,
        "python": python_score,
        "math": math_score
    }
    students.append(student)
    print("学生添加成功！")


def view_all(students):
    if not students:
        print("暂无学生记录")
        return
    print("学号\t姓名\tPython\t数学\t总分\t平均分")
    for student in students:
        total = student["python"] + student["math"]
        average = total / 2
        print(f"{student['id']}\t{student['name']}\t{student['python']}\t{student['math']}\t{total}\t{average:.2f}")


def search_student(students):
    student_id = input("请输入要查找的学号：")
    for student in students:
        if student["id"] == student_id:
            print(f"学号: {student['id']}, 姓名: {student['name']}, Python: {student['python']}, 数学: {student['math']}")
            return
    print("未找到该学生记录。")


def modify_or_delete(students):
    student_id = input("请输入要修改/删除的学号：")
    for student in students:
        if student["id"] == student_id:
            action = input("请输入操作（修改/删除）：")
            if action == "修改":
                student["id"] = input("请输入新的学号：")
                student["name"] = input("请输入新的姓名：")
                student["python"] = int(input("请输入新的 Python 成绩（0-100）："))
                student["math"] = int(input("请输入新的数学成绩（0-100）："))
                print("学生信息修改成功！")
            elif action == "删除":
                students.remove(student)
                print("学生记录已删除！")
            return
    print("未找到该学生记录。")


def sort_key(student):
    total = student["python"] + student["math"]
    return (-total, student["id"])
def view_sorted(students):
    if not students:
        print("暂无学生记录")
        return
    sorted_students = sorted(students, key=sort_key)
    print("学号\t姓名\tPython\t数学\t总分\t平均分")
    for student in sorted_students:
        total = student["python"] + student["math"]
        average = total / 2
        print(f"{student['id']}\t{student['name']}\t{student['python']}\t{student['math']}\t{total}\t{average:.2f}")


def statistics(students):
    if not students:
        print("暂无学生记录")
        return
    python_scores = [student["python"] for student in students]
    math_scores = [student["math"] for student in students]
    python_avg = sum(python_scores) / len(python_scores)
    math_avg = sum(math_scores) / len(math_scores)
    python_max = max(python_scores)
    math_max = max(math_scores)
    python_below_60 = sum(1 for score in python_scores if score < 60)
    math_below_60 = sum(1 for score in math_scores if score < 60)
    print(f"Python 平均分: {python_avg:.2f}, 最高分: {python_max}, 低于 60 分人数: {python_below_60}")
    print(f"数学 平均分: {math_avg:.2f}, 最高分: {math_max}, 低于 60 分人数: {math_below_60}")


def main():
    students = []
    while True:
        print("1. 添加学生")
        print("2. 查看全部")
        print("3. 按学号查找")
        print("4. 修改 / 删除")
        print("5. 按总分降序查看")
        print("6. 统计")
        print("7. 退出")
        choice = input("请选择功能（1-7）：")

        if choice == "1":
            add_student(students)
        elif choice == "2":
            view_all(students)
        elif choice == "3":
            search_student(students)
        elif choice == "4":
            modify_or_delete(students)
        elif choice == "5":
            view_sorted(students)
        elif choice == "6":
            statistics(students)
        elif choice == "7":
            break
        else:
            print("无效的选择，请重新输入。")


if __name__ == "__main__":
    main()
