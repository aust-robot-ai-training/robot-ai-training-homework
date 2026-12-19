# 任务 4 · 图片整理与涂鸦工作台

本目录是任务 4 的综合项目（GUI）。它把本次图片练习中的读取、缩放、透明合成、目录清单和按 CSV 整理接入一个 Tkinter 桌面应用，并与 `phase1/task04/` 下的命令行程序共用同一套处理函数。

## 运行的 Python 环境

在作业根目录的 Windows CMD 中执行：

```cmd
python -m pip install numpy opencv-python-headless pillow inflect
python phase1\task04\project\main.py
```

说明：

- 命令行图片程序使用 `numpy` 与 `opencv-python-headless`；
- `seasons.py` 使用 `inflect`；
- GUI 使用标准库 `tkinter` 与 `pillow` 的 `ImageTk` 显示预览；
- 如果系统安装的是 `opencv-python`（而不是 headless），同样可以使用。

## 功能

### 1. 图片编辑页

- **打开图片**：通过文件对话框选择 jpg/jpeg/png；界面显示原始尺寸、通道数；大图按比例适应窗口预览，保存结果始终基于原图分辨率。
- **画笔**：按住鼠标左键连续绘制；支持黑色、红色、蓝色、绿色，以及细/中/粗三档粗细；可选「矩形框工具」。一次按下到释放算一笔。
- **撤销 / 恢复原图**：撤销最近一笔完整笔画；恢复原图会清空当前编辑和撤销栈。
- **另存 PNG**：将当前编辑结果以 PNG 保存。

### 2. 透明标志叠加

- 选择带 alpha 通道的 PNG 标志；
- 输入目标宽度、X、Y，点击「预览叠加」可在画布预览（不修改当前编辑图）；
- 「保存叠加 PNG」复用 `phase1/task04/overlay.py` 中的 `blend_overlay` 函数合成并保存；
- 「清除叠加预览」回到当前编辑图。

### 3. 批处理页

- **生成图片清单**：调用 `catalog.build_catalog`，显示成功/失败数量，并生成清单与错误 CSV；
- **批量缩放**：调用 `resize_images.resize_directory`，显示成功/跳过/失败数量；
- **按 CSV 整理图片**：调用 `organize_images.organize_images`，显示成功/失败数量。

默认路径指向仓库内的 `assets/images` 和 `artifacts/`，可在界面中自由修改。

## 演示步骤（用到的素材都在仓库 `assets/`）

1. `python phase1\task04\project\main.py` 启动界面。
2. 点击「打开图片」，选择 `assets/images/photos/coffee.png`，查看原始尺寸为 600×400、3 通道，预览已缩放适应窗口。
3. 选择红色/粗画笔，在画布上按住左键画一笔；再选择蓝色或矩形工具画一笔；点击「撤销」验证只撤销最后一笔。
4. 点击「选择透明 PNG 标志」，打开 `assets/images/logo.png`；宽度 120、X 20、Y 20，点击「预览叠加」查看效果，然后「保存叠加 PNG」。
5. 点击「恢复原图」后再「另存 PNG」，可保存编辑前的原分辨率图像。
6. 切到「批处理」页，输入目录保持 `assets/images`，最大边 160，点击「① 生成图片清单」「② 批量缩放」；分组清单选择 `assets/groups.csv`，点击「③ 按 CSV 整理图片」。结果栏会显示成功/跳过/失败数量。
7. 也可直接用命令行复现：

```cmd
python phase1\task04\overlay.py assets\images\photos\coffee.png assets\images\logo.png artifacts\overlay.png --width 120 --x 20 --y 20
python phase1\task04\certificate.py assets\templates\certificate.png Ada artifacts\Ada.png --title "Python Image Lab"
python phase1\task04\catalog.py assets\images artifacts\catalog.csv
python phase1\task04\resize_images.py assets\images artifacts\resized --max-edge 160
python phase1\task04\organize_images.py assets\images assets\groups.csv artifacts\grouped
```

## 模块结构

| 文件 | 职责 |
|---|---|
| `project/main.py` | Tkinter 界面（编辑页、透明叠加、批处理页） |
| `project/workbench.py` | `BrushState` 画笔状态、`ImageDocument` 原图/编辑图/撤销栈与绘制操作 |
| `../image_utils.py` | 非 ASCII 路径图片读写、通道数、候选图片遍历 |
| `../overlay.py` | `blend_overlay` 透明混合函数（GUI 与命令行共用） |
| `../catalog.py` | `build_catalog` 图片清单函数（GUI 与命令行共用） |
| `../resize_images.py` | `resize_directory` 批量缩放函数（GUI 与命令行共用） |
| `../organize_images.py` | `organize_images` 按 CSV 整理函数（GUI 与命令行共用） |
| `../certificate.py` | `CertificateImage` 纪念图片类 |
| `../seasons/seasons.py` | 生日到分钟数的英文表达 |
| `../jar/jar.py` | `Jar` 饼干罐类 |

## 演示材料

`project/demo/` 中包含：

| 文件 | 说明 |
|---|---|
| `gui_demo.png` | 工作台打开 `coffee.png` 并画了一笔红色线条、一个蓝色矩形后的界面截图 |
| `overlay_demo.png` | 命令行 P14 叠加示例输出（`coffee.png` + `logo.png`） |
| `certificate_demo.png` | 命令行 P17 纪念图片示例输出 |
| `catalog_demo.csv` / `catalog_demo_errors.csv` | 命令行目录清单示例输出 |

说明：GUI 的演示截图只使用了仓库素材；无需额外网络资源。
