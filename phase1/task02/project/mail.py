student_list=[]
def is_valid_score(s:str) -> bool:
    """校验成绩:是整数,并且0<=分数<=100"""
    if not s.isdigit():
        return False
    num=int(s)
    return 0<=num<=100
def add_student():
    sid=input("请输入学号:").strip()
    exist=None
    for st in student_list:
        if st["sid"]==sid:
            exit=st
            break
    if exist is not None:
        print(f"学号{sid}已存在!当前记录:{exist}")
        op=input("是否修改这条记录?y/n:").strip().lower()
        if op !="y":
            print("放弃添加/修改,返回菜单")
            return
        name=input("请输入姓名:").strip()
        while True:
            s_py=input("请输入python成绩:").strip()
            if is_valid_score(s_py):
                py_score=int(s_py)
                break
            print("成绩无效!必须是0~100的整数,请重新输入")
            new_st={
                "sid":sid,
                "name":name,
                "py":py_score,
                "math":math_score
            }
            if exist is not None:
                idx=student_list.index(exist)
                student_list[idx]=new_st
                print("修改成功")
            else:
                student_list.append(new_st)
                print("添加成功")
def show_all():
    if len(student_list)==0:
        print("暂无学生记录")
        return 
    sorted_st=sorted(
        student_list,
        key=lambda x:(-(x["py"]+x["math"]),x["sid"])
    )
    print(f"{'学号':<8}{'姓名':<6}{'python':<6}{'数学':<6}{'总分':<6}{'平均值':<8}")
    for s in sorted_st:
        total=s["py"]+s["math"]
        avg=total/2
        print(f"{s['sid']:<8}{s['name']:<6}{s['py']:<6}{s['math']:<6}{total:<6}{avg:.2f}")
def find_by_id():
    sid=input("输入要查找的学号:").strip()
    for s in student_list:
        if s["sid"]==sid:
            print("查到:",s)
            return s
        print("未找到该学号")
        return None
def modify_student():
    st=find_by_id()
    if st is None:
        return
    print("请输入新信息,直接回车保留原值")
    name=input(f"姓名(原:{st['name']}):").strip()
    if name:
        st["name"]=name
    while True:
        s_py=input(f"python成绩(原:{st['py']}):").strip()
        if not s_py:
            break
        if is_valid_score(s_py):
            st["py"]=int(s_py)
            break
        print("成绩无效,重新输入")
    while True:
        s_math=input(f"数学成绩(原:{st['math']}):").strip()
        if not s_math:
            break
        if is_valid_score(s_math):
            st["math"]=int(s_math)
            break
        print("成绩无效,重新输入")
    print("修改完成")
def delete_student():
    st=find_by_id()
    if st is None:
        return 
    confirm=input("确认删除?y/n:").strip().lower()
    if confirm=="y":
        student_list.remove(st)
        print("已删除")
    else:
        print("取消删除")
def stat_info():
    if len(student_list)==0:
        print("暂无学生记录")
        return
    all_py=[s["py"]for s in student_list]
    all_math=[s["math"]for s in student_list]
    all_total=[s["py"]+s["math"]for s in student_list]
    avg_py=sum(all_py)/len(all_py if x<60)
    cnt_fail_py=sum(1 for x in all_)

        