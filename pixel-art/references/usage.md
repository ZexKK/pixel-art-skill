# 使用 pixel-art

在新对话中调用 `$pixel-art 按当前项目色板绘制一个 24×24 的悬浮敌人，做四帧待机动画`。安装目录为用户主目录下的 `.codex/skills/pixel-art`。迁移到另一台机器时复制整个技能目录。

## 运行

使用 Python 3.10+ 和 Pillow 9.1+。需要逐像素复现几何算法时固定同一版本。可在项目虚拟环境运行 `python -m pip install -r <技能目录>/requirements.txt` 安装依赖。无需联网绘图。

PowerShell 在项目美术工作目录执行以下命令。先激活已安装依赖的 Python 环境；若设置了 CODEX_HOME，将 $skill 改为该目录下的 skills/pixel-art。

```powershell
$skill = "$HOME/.codex/skills/pixel-art"
$py = "python"
& $py -B "$skill/scripts/check.py"
& $py -B "$skill/scripts/examples.py" ./demo
```

打开 demo/review 下两种尺寸的 PNG。检查并修改绘图源码后重新运行上一条命令，再次看图。只有确认画面后才执行以下命令。

```powershell
& $py -B "$skill/scripts/examples.py" ./demo --export
```

## 新资产

将 scripts/pixel_art.py 复制到项目的美术源码目录，在同目录创建绘图脚本。可以一并复制 examples.py 作为模板。以如下代码作为脚本起点，运行时工作目录决定 art 输出位置。

```python
import sys
from pixel_art import Canvas, Sprite

canvas = Canvas(8, 8, {"k": "#141327", "c": "#60eadc"})
canvas.polygon([(3, 0), (6, 3), (3, 6), (0, 3)], "k")
canvas.layer("core")
canvas.stamp(2, 2, [".c.", "ccc", ".c."])
gem = Sprite("gem", canvas, limit=2)
gem.capture()
print(gem.build("art", scale=16, export="--export" in sys.argv))
```

- 左上为 (0, 0)，向右和向下递增。矩形和选区用 (左, 上, 右, 下)，包含端点。浮点坐标和越界操作报错。
- 色板键为单字符，值为 #RRGGBB。保留点号表示透明。stamp(x, y, rows) 跳过点号，pixel(x, y, ".") 或 erase(x, y) 擦除。read(x, y) 返回当前层 RGBA，render().getpixel((x, y)) 读取合成像素。
- layer(name) 创建或切换图层，先创建的在下方，初始层为 base。绘图只影响当前层。line(start, end, key)、rect(bounds, key)、circle(x, y, radius, key)、polygon(points, key) 均为整数绘图，后三者可传 solid=False 只画轮廓。fill(x, y, key) 四邻域同色填充。
- select(bounds) 返回独立选区。paste(x, y, selection) 默认跳过透明像素，replace=True 连透明一起覆盖。mirror(bounds) 原地左右翻转，vertical=True 上下翻转。移动时先选取，再用 rect(bounds, ".") 清除原位，最后粘贴。
- capture(ms) 保存当前合成快照，默认 100 毫秒。继续修改后再次捕获。调整源代码中捕获顺序和时长即可重排或删除帧。每个动作使用独立的小写英文标识，可含数字和下划线。
- limit 限制每帧及整套动画的可见颜色总数，透明不计。默认每帧必须同时有透明和不透明像素。仅完全不透明的用途可传 transparent=False 放宽背景要求。半透明和带隐藏 RGB 的透明像素始终拒绝。单独验图可用 validate(image, canvas.size, canvas.palette, limit)。
- build 的 scale 为正整数。导出比对两张审查图的像素，不能证明人或模型已经看图。输出目录中同名文件会被覆盖，缩减帧数时请使用干净目录避免残留旧帧。

## Godot 交付

只把 assets 中所需的 PNG 放入游戏资源目录。review 带 .gdignore，保存原尺寸对照和放大图。美术源码与草稿也应放在运行资源目录外。

静态纹理使用原图。动画可选独立帧或单行图集。Sprite2D 使用图集时将 hframes 设为帧数、vframes 设为 1，frame 从 0 开始。使用最近邻纹理过滤和整数缩放。JSON 是配套数据，需要由项目代码读取或手工配置动画。region 依次为左、上、宽、高，单位为像素。duration_ms 为显示毫秒数。样例按 1350、70、90、70 毫秒循环，等时播放会丢失眨眼节奏。
