# 图片整理与涂鸦工作台

本项目把任务 4 的图片读取、缩放、透明合成、目录清单和 CSV 整理功能接入 Tkinter 桌面应用。程序按数据状态、处理函数与界面模块拆分，并与命令行入口共用核心逻辑。

## 文件

- `main.py`：应用入口。
- `app.py`：Tkinter 页面、画布事件、预览和批处理界面。
- `document.py`：原图、编辑图、画笔状态、坐标换算与撤销记录。
- `processing.py`：命令行与 GUI 共用的图片处理接口。
- `verify.py`：无界面自测脚本。
- `sample_groups.csv`：可配合仓库素材使用的分组清单。
- `demo_preview.png`：由自测脚本生成的演示效果图。
- `demo_screenshot.png`：实际 Tkinter 工作台窗口截图。

## 安装依赖

从仓库根目录执行：

```cmd
python -m pip install numpy opencv-python pillow
```

Windows 官方 Python 安装程序默认包含 Tkinter。`inflect` 仅用于任务 4 的 `seasons.py`。

## 启动

```cmd
python phase1\task04\project\main.py
```

直接载入 `assets/images/photos/coffee.png` 和透明标志：

```cmd
python phase1\task04\project\main.py --demo
```

检查 Tkinter 窗口能否正常创建并自动关闭：

```cmd
python phase1\task04\project\main.py --smoke-test-gui
```

重新生成带演示图片的工作台截图：

```cmd
python phase1\task04\project\main.py --demo --capture-demo
```

## 图片编辑

1. 点击“打开图片”，选择 JPG 或 PNG。预览会自动适应画布，左侧显示原始尺寸和真实通道数。
2. 选择画笔/矩形框、颜色和粗细，在图片上按住左键拖动。窗口拖动事件会按显示比例和留白偏移换算回原图坐标，并按原图分辨率保存。
3. 点击“撤销最近一笔”撤销一次完整的按下到释放，也支持 `Ctrl+Z`；“恢复原图”本身可以再撤销。
4. 点击“另存结果 PNG”或按 `Ctrl+S`，输出保持原图宽高。
5. 点击“选择带 Alpha 的 PNG”，填写宽度和 X、Y 后点击“预览叠加位置”。红色/蓝色状态文字会区分当前编辑和尚未保存的叠加预览。
6. 点击“另存叠加结果”保存合成 PNG。叠加预览复用 `phase1/task04/overlay.py` 的同一混合函数。

## 批处理

“批处理”页依次提供：

- 图片目录清单：生成匹配 `catalog.csv` 和 `catalog_errors.csv`。
- 批量缩放：按最大边等比缩放，保留目录结构和 PNG Alpha，已有目标计入跳过。
- 按 CSV 整理：生成 `train/val/test`、`clean.csv` 和 `errors.csv`。

每次批处理都会在页面中显示“成功 / 跳过 / 失败”数量，并记录输出位置。可用仓库素材直接测试：

```text
输入根目录：assets/images
分组清单：phase1/task04/project/sample_groups.csv
```

输出目录应选一个新目录，避免重复运行时因目标已存在而被计为失败。

## 自测与演示素材

```cmd
python phase1\task04\project\verify.py
```

自测会在临时目录验证坐标换算、涂鸦、撤销、恢复原图、Alpha 混合、清单、缩放、分组整理，并重新生成 `demo_preview.png`。
