# Pixel Art Skill

用 Python 和 Pillow 在原生分辨率上绘制像素画的 Codex skill。支持透明精灵、逐像素编辑、参考图转绘、像素网格提取，以及 Godot 动画图集导出。

所有绘制在整数画布上完成，不调用 AI 生图模型或生图 API。绘图本身无需联网。

![16×16 红桃 A，12 倍最近邻预览](demo/review/heart_ace_x12.png)
![24×24 悬浮哨兵四帧动画图集，12 倍最近邻预览](demo/review/sentinel_x12.png)

## 功能

| 模式 | 用途 |
| --- | --- |
| Create | 根据文字、项目色板和尺寸，从空白画布创作 |
| Redraw | 观察照片、插画或其他尺寸的素材后，在目标网格重画 |
| Extract | 估计已有放大像素画的网格，恢复可编辑矩阵；结果需人工核对 |
| Edit | 按原尺寸加载 PNG，精确修改指定像素并检查其他区域 |

支持图层、整数几何图形、矩阵笔刷、选区、镜像、逐帧动画和色板校验。先生成原尺寸图及整数倍预览，检查后再正式导出 PNG、单行图集与帧时长 JSON。

## 安装到 Codex

下载仓库 ZIP 并解压，或克隆仓库。在仓库根目录执行以下命令。

Windows PowerShell：

```powershell
# 如果目标目录已存在，先备份旧版本，再安装。
New-Item -ItemType Directory -Force "$HOME/.codex/skills" | Out-Null
Copy-Item -Recurse ./pixel-art "$HOME/.codex/skills/pixel-art"
python -m pip install -r "$HOME/.codex/skills/pixel-art/requirements.txt"
```

macOS / Linux：

```bash
# 如果目标目录已存在，先备份旧版本，再安装。
mkdir -p ~/.codex/skills
cp -R ./pixel-art ~/.codex/skills/pixel-art
python3 -m pip install -r ~/.codex/skills/pixel-art/requirements.txt
```

以上使用默认 Codex 主目录；如配置了 `CODEX_HOME`，将目标路径改为该目录下的 `skills/pixel-art`。在 Codex 后续执行脚本所用的 Python 环境中安装依赖；使用虚拟环境时先激活它。然后开启新对话，通过 `$pixel-art` 调用。

```text
$pixel-art 绘制一个 24×24 的悬浮敌人，透明背景，最多 12 色，做四帧眨眼动画。
```

```text
$pixel-art 参考这张图片，按当前项目色板重画为 16×16 精灵，保留主要轮廓和特征。
```

```text
$pixel-art 修改这个 PNG 的眼睛颜色，保持尺寸与其他像素不变，并验证差异。
```

## 本地运行与验证

要求 Python 3.10+、Pillow 9.1+。本地已验证的具体版本见 [验证记录](VALIDATION.md)；其他版本由后续 CI 检查。

在仓库根目录运行，macOS / Linux 可将 `python` 换成 `python3`：

```bash
python -m pip install -r requirements.txt
python -B pixel-art/scripts/check.py
python -B pixel-art/scripts/examples.py .validation/demo
```

打开 `.validation/demo/review/` 中的原尺寸图和放大图。确认视觉效果后，在相同目录正式导出：

```bash
python -B pixel-art/scripts/examples.py .validation/demo --export
```

自检覆盖像素操作、非法输入拒绝、透明度和色数校验、动画图集回读、网格提取和局部编辑。规格校验不能替代目视检查。`.github/workflows/check.yml` 配置了 Python 3.10、3.12、3.13 的自动自检，上传 GitHub 后才会运行。

## 文件与示例

- [技能入口](pixel-art/SKILL.md)
- [绘图 API、独立脚本用法与 Godot 导入说明](pixel-art/references/usage.md)
- [参考图转绘、网格提取和精确编辑说明](pixel-art/references/reference.md)
- [可复现示例源码](pixel-art/scripts/examples.py)：16×16 红桃 A、24×24 四帧哨兵
- `demo/assets/`：上述示例的原生 PNG、图集与帧信息
- `demo/review/`：原尺寸及最近邻放大预览

`pixel-art/` 可单独复制安装，内部包含依赖声明和许可证。仓库示例由所附 Python 绘图代码生成。`mario/`、`reference-demo/`、草稿及本地验证输出保留在本机，通过 `.gitignore` 排除，不属于发布内容。

Godot 使用最近邻纹理过滤与整数缩放。JSON 是配套帧数据，不是 Godot 自动识别的动画资源；需由项目代码读取或手动配置。当前未进行 Godot 引擎实测。

## 贡献与许可

欢迎提交问题或改进。报告问题时附 Python/Pillow 版本、最小复现脚本、预期结果及实际结果。提交修改前运行上述自检；涉及画面时也检查原图及放大预览。参考素材应说明来源与使用权限。

本仓库发布的代码、技能说明及随附示例采用 [MIT 许可证](LICENSE)。Pillow 使用其自身许可证；用户提供的参考素材及第三方素材不因此获得 MIT 授权。
