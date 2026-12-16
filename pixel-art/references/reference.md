# 参考图工具

将 scripts/pixel_art.py 和 scripts/reference.py 放入项目美术源码目录。以下示例使用同目录下的 Python 脚本，工作目录内的 palette.json 为项目色板，格式如 `{"K":"#181630","W":"#fff4d7","R":"#d62549"}`。根据素材补齐颜色。点号保留给透明像素。

## 转绘与提取的界限

先看原图。若要把一张 24×24 的精灵重画为 16×16，使用 Redraw。先确定目标外框与眼睛等关键位置，合并窄色带，以矩阵或几何操作在空白 Canvas 重建，检查 1× 轮廓和对比。普通图片缩小后只能用作视觉参考，不传入 extract。已有原尺寸 PNG 只需局部改动时用 Edit。

## Extract

```python
import json
from pathlib import Path
from reference import extract, matrix, RedrawRequired

palette = json.loads(Path("palette.json").read_text(encoding="utf-8"))
try:
    canvas, grid = extract("reference.png", palette)
except RedrawRequired as reason:
    raise SystemExit(f"{reason}，停止采样，按 Redraw 工作流重新绘制。")

print(grid)
snapshot = {"grid": grid, **matrix(canvas)}
with Path("native.json").open("x", encoding="utf-8") as file:
    json.dump(snapshot, file, ensure_ascii=False, indent=2)
```

只在首次采样时写快照。人工对照后可直接修改 native.json 中的 rows。后续构建使用下方代码，避免覆盖修订。

```python
import json
from pathlib import Path
from pixel_art import Canvas, Sprite

data = json.loads(Path("native.json").read_text(encoding="utf-8"))
canvas = Canvas(*data["grid"]["size"], data["palette"])
canvas.stamp(0, 0, data["rows"])
```

- crop=(左, 上, 右, 下) 按纠正 EXIF 方向后的原图坐标，右下不含，区别于 Canvas 的闭区间。先去掉界面、文字和整格外边距。自动识别无法区分整格留白与画布本身。工具仅取完整格，检查 discarded_margins 指示的左上右下丢弃量，不能切掉主体。
- 默认搜索 2 至 64 倍的等距正方形网格，可调 max_scale。先检查水平和垂直的重复边缘，必要时通过插值斜率变化定位格心。origin 是完整首格在原图的左上坐标。alignment 是周期集中度，不是正确率。estimated 恒为真。interpolated 表示采用了格心推断分支。
- 对格心取通道中位数，忽略透明样本，按透明度阈值与多数决定前景。可见像素用 RGB 最近色量化到项目色板。quantized_cells 仅计被映射到不同 RGB 的可见格。JPEG 有纯色底时可传 background="#00ff00", tolerance=30，按通道最大色差去底。避免误删主体同色区域。
- 检查斜线、细小高光和轮廓附近的错色。不要把所有单像素都当成噪点。JPEG 块、重复图案、非整数缩放、混合倍率和少量边缘都可能误导检测。即使分数高也要看图。无法确定时切换 Redraw。若有可信原图，用相同尺寸和模式下的 RGBA 字节逐像素比较。

## Edit

```python
import json
from pathlib import Path
from pixel_art import Canvas, Sprite

palette = json.loads(Path("palette.json").read_text(encoding="utf-8"))
canvas = Canvas.from_png("original.png", palette)
before = canvas.render()
edits = {(3, 2): "R", (4, 2): "."}
for point, key in edits.items():
    canvas.pixel(*point, key)
after = canvas.render()
for y in range(after.height):
    for x in range(after.width):
        point = (x, y)
        expected = canvas.palette[edits[point]] if point in edits else before.getpixel(point)
        if after.getpixel(point) != expected:
            raise ValueError(f"Unexpected pixel at {point}")
```

不传 palette 时自动为原色分配单字符键，可通过 canvas.palette 查看。生产时优先明确传入包含原色及新增颜色的色板。加载只接受单帧 PNG，透明必须为 (0,0,0,0)。半透明、隐藏 RGB 或原色超出色板时会拒绝，避免静默改变像素。需要保留特殊透明度时应先扩展验证规则。动画分帧处理。

## 导出与验证

在选定模式产生 canvas 后使用同一流程。limit 取项目上限。

```python
import sys
from pixel_art import Sprite

sprite = Sprite("result", canvas, limit=16)
sprite.capture()
print(sprite.build("output", scale=12, export="--export" in sys.argv))
```

先生成并目视检查两种尺寸，修订后重看，再带 --export 运行。review/result_validation.json 记录帧与图集尺寸、实际可见色数、透明像素数量、色板和透明度检查、预览倍率及写盘回读后的 PNG SHA-256。报告只证明对应哈希的导出通过规格校验，不证明视觉质量、网格推断或原图一致性。
