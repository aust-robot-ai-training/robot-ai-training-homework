# 第一阶段任务 4：图片文件与面向对象

## 题目入口

- `catalog.py`：图片目录清单。
- `resize_images.py`：批量等比缩放与另存。
- `organize_images.py`：按 CSV 分组清单整理图片。
- `overlay.py`：透明 PNG 标志叠加。
- `seasons/seasons.py`：用英文单词描述年龄分钟数。
- `jar/jar.py`：固定容量饼干罐。
- `certificate.py`：学习纪念图片。
- `image_utils.py`：各图片程序共用的路径、解码、编码和目录安全工具。
- `project/main.py`：图片整理与涂鸦桌面应用。

## 依赖

```cmd
python -m pip install numpy opencv-python inflect pillow
```

## 命令行示例

```cmd
python phase1/task04/catalog.py assets/images artifacts/catalog.csv
python phase1/task04/resize_images.py assets/images artifacts/resized --max-edge 160
python phase1/task04/organize_images.py assets/images assets/groups.csv artifacts/grouped
python phase1/task04/overlay.py assets/images/photos/coffee.png assets/images/logo.png artifacts/overlay.png --width 120 --x 20 --y 20
python phase1/task04/certificate.py assets/templates/certificate.png Ada artifacts/Ada.png
python phase1/task04/seasons/seasons.py
```

桌面应用启动方式、操作说明和自测方式见 `project/README.md`。
