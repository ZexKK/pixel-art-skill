# 验证记录 / Validation record

更新日期：2026-12-17。项目已公开发布至 [ZexKK/pixel-art-skill](https://github.com/ZexKK/pixel-art-skill)。本次复验环境：Windows、Python 3.12.15、Pillow 13.0.0，使用仓库内隔离虚拟环境，未修改用户已安装的 skill。

Updated 2026-12-17. Local checks passed on Windows / Python 3.12.15 / Pillow 13.0.0 in an isolated environment. File checks do not establish visual quality, adoption, or Godot engine compatibility.

## 已验证

- `python -B pixel-art/scripts/check.py` 通过：整数像素操作、错误输入拒绝、透明度和色板约束、预览匹配、图集与独立帧一致、帧时长、网格恢复及局部编辑。
- 初次发布时使用 `examples.py` 在独立目录重建示例，目视检查原尺寸及 12 倍预览后正式导出。红桃 A 为 16×16、6 色；哨兵为四帧 24×24、共 9 色，图集为 96×24。本次未改绘图源码或示例像素。
- 重建的示例 PNG 与随仓库发布的示例按 RGBA 像素比对一致，帧 JSON 一致。
- 本次新增 `python -B scripts/check_repository.py`：自动重建并比对 11 个发布示例文件，检查 Markdown 本地链接、skill 资源不越出独立安装目录，以及两份许可证一致。
- 发布文件中的 Markdown 本地链接有效，核心 skill 自包含链接有效；许可证随独立 skill 一同分发。
- 将发布内容打包、解压，再把 skill 复制到隔离的 `.codex/skills/pixel-art` 路径；从其他工作目录执行其中的自检及示例构建通过。
- 发布包不含 `mario/`、`reference-demo/`、草稿、缓存及本地验证目录；Git 忽略规则已检查。选定文本文件未发现本机绝对路径或常见凭据标记。
- 本次从网络安装 `requirements.txt` 声明的依赖成功，`python -m pip check` 通过。
- 本次在隔离环境安装 PyYAML 后，`skill-creator/scripts/quick_validate.py` 验证 skill 元数据通过。
- 本次实际执行 README 的 PowerShell 安装命令，`CODEX_HOME` 使用含空格的隔离路径；首次复制和依赖安装成功，重复安装被阻止，从另一工作目录运行已安装 skill 的自检通过。macOS / Linux 安装命令尚未在本机执行。

## GitHub Actions

初次发布提交 `bf39f7fee13f6eb3540403533027c6ca28d10c45` 的 [CI 运行](https://github.com/ZexKK/pixel-art-skill/actions/runs/49900243842) 已核实成功：Linux 上 Python 3.10、3.12、3.13 的依赖安装、自检和示例预览构建均通过。这次运行没有包含后续新增的仓库检查或跨系统矩阵。

扩展后的 CI 配置检查 Linux / Python 3.10、3.12、3.13，Windows 和 macOS / Python 3.12，以及 Linux / Python 3.10 / Pillow 9.1.0 的最低依赖组合，并运行依赖检查、自检、示例构建和仓库检查。具体通过情况以 [Actions 最新运行](https://github.com/ZexKK/pixel-art-skill/actions/workflows/check.yml) 为准，配置本身不等于验证通过。

The initial linked CI run passed on Linux with Python 3.10, 3.12, and 3.13. The expanded workflow adds Windows/macOS, the minimum Pillow dependency, and repository checks. Consult the latest run for its actual results.

## 验证范围与限制

- Python 3.10、3.13 和最低 Pillow 版本未在本机执行，已核实的远程 CI 范围见上文。
- Markdown 检查只核实本地目标和安装边界，不联网验证文档中的外部链接。
- 未进行 Codex 新对话触发测试、模型创作能力评估或 Godot 引擎实测。
- 图像已逐帧目视检查，未进行实时动画播放检查。

Codex conversation triggering and creative quality, Godot engine import/playback, real-time animation review, extraction accuracy on arbitrary references, and unlisted dependency combinations have not been verified. The artwork is unchanged from the initial visual review.
