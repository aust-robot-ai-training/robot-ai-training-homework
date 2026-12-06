def main():
    student_list = []
    while True:
        print("\n===== 学生成绩管理系统 =====")
        print("1. 添加学生")
        print("2. 查看全部学生")
        print("3. 按学号查找学生")
        print("4. 修改学生成绩")
        print("5. 删除学生")
        print("6. 成绩统计")
        print("0. 退出系统")
        choice = input("请输入功能序号：")
        if choice == "1":
            sid = input("请输入学号：").strip()
            exist_stu = None
            for s in student_list:
                if s["id"] == sid:
                    exist_stu = s
                    break
            if exist_stu is not None:
                op = input("该学号已存在，是否覆盖原有记录？(y/n): ")
                if op.lower() != "y":
                    print("取消添加")
                    continue
                else:
                    student_list.remove(exist_stu)
            name = input("请输入姓名：").strip()
            py_score = int(input("请输入Python成绩(0-100)："))
            math_score = int(input("请输入数学成绩(0-100)："))
            new_stu = {"id": sid, "name": name, "py": py_score, "math": math_score}
            student_list.append(new_stu)
            print(" 添加成功！")

        elif choice == "2":
            if len(student_list) == 0:
                print("暂无学生记录")
                continue
            sorted_stu = sorted(student_list, key=lambda x: (-(x["py"] + x["math"]), x["id"]))
            print(f"{'学号':<8}{'姓名':<8}{'Python':<8}{'数学':<8}{'总分':<8}{'平均分':<8}")
            for s in sorted_stu:
                total = s["py"] + s["math"]
                avg = total / 2
                print(f"{s['id']:<8}{s['name']:<8}{s['py']:<8}{s['math']:<8}{total:<8}{avg:.1f}")
        elif choice == "3":
            sid = input("输入要查找的学号：").strip()
            find_stu = None
            for s in student_list:
                if s["id"] == sid:
                    find_stu = s
                    break
            if find_stu is None:
                print("未找到该学生")
            else:
                total = find_stu["py"] + find_stu["math"]
                avg = total / 2
                print(f"\n学号：{find_stu['id']} 姓名：{find_stu['name']}")
                print(f"Python:{find_stu['py']} 数学:{find_stu['math']} 总分:{total} 平均分:{avg:.1f}")

        elif choice == "4":
            sid = input("输入要修改的学号：").strip()
            find_stu = None
            for s in student_list:
                if s["id"] == sid:
                    find_stu = s
                    break
            if find_stu is None:
                print(" 未找到该学生")
            else:
                new_py = int(input("输入新Python成绩："))
                new_math = int(input("输入新数学成绩："))
                find_stu["py"] = new_py
                find_stu["math"] = new_math
                print(" 修改完成")

        elif choice == "5":
            sid = input("输入要删除的学号：").strip()
            find_stu = None
            for s in student_list:
                if s["id"] == sid:
                    find_stu = s
                    break
            if find_stu is None:
                print(" 未找到该学生")
            else:
                student_list.remove(find_stu)
                print(" 删除成功")

        elif choice == "6":
            if len(student_list) == 0:
                print("暂无学生记录")
                continue
            py_all = []
            math_all = []
            fail_cnt = 0
            for s in student_list:
                py_all.append(s["py"])
                math_all.append(s["math"])
                if s["py"] < 60 or s["math"] < 60:
                    fail_cnt += 1
            avg_py = sum(py_all) / len(py_all)
            avg_math = sum(math_all) / len(math_all)
            max_py = max(py_all)
            max_math = max(math_all)
            print("===== 统计结果 =====")
            print(f"Python平均分：{avg_py:.1f}，最高分：{max_py}")
            print(f"数学平均分：{avg_math:.1f}，最高分：{max_math}")
            print(f"至少一科低于60分人数：{fail_cnt}")

        elif choice == "0":
            print(" 系统退出")
            break
        else:
            print(" 输入序号无效，请重新选择！")


if __name__ == "__main__":
    main()
