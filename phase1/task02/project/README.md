# 学生成绩管理系统

## 功能

- 添加、查看、按学号查找、修改和删除学生记录
- 学号以字符串保存；重复学号会提示修改现有记录
- 显示 Python、数学、总分和平均分
- 按总分降序查看，总分相同时按学号升序排列
- 统计两科平均分、最高分和低于 60 分的人数
- 所有操作完成后自动返回菜单，选择 `0` 退出
- 数据保存在当前运行进程的字典中

## 运行环境

- Windows
- Python 3.10 或更高版本
- 仅使用 Python 标准库

## 启动方式

在课程仓库根目录打开 Windows CMD，执行：

```cmd
python phase1\task02\project\main.py
```

如果在 `C:\phase1\task02` 目录，执行：

```cmd
python project\main.py
```

如果当前目录已经是 `project`，也可以执行：

```cmd
python main.py
```

## 连续演示

在课程仓库根目录执行：

```cmd
python phase1\task02\project\main.py < phase1\task02\project\demo_input.txt
```

`demo_input.txt` 会依次完成以下连续操作：

1. 添加 5 名虚构学生，其中有两名同名学生。
2. 查看全部记录和按总分排序结果。
3. 查看两科统计，数据中包含 59 分和 60 分的边界。
4. 查找 59 分学生。
5. 再次添加重复学号，并选择修改现有记录。
6. 删除第 5 名学生。
7. 再次查询已删除学生，确认返回“未找到”提示。
8. 退出程序。

连续操作的关键输入与实际运行结果见 `demo_transcript.md`。

## 运行截图

![学生成绩管理系统连续演示](student_management_demo.png)

## 自动核验

在课程仓库根目录执行：

```cmd
python phase1\task02\project\verify.py
```

脚本会检查成绩计算、排序规则、重复学号处理、59/60 分边界、统计结果和删除后查询。
