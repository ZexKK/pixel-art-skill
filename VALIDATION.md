# 发布前验证记录

日期：2026-12-17。环境：Windows、Python 3.12.14、Pillow 13.0.0。

## 已验证

- `python -B pixel-art/scripts/check.py` 通过：整数像素操作、错误输入拒绝、透明度和色板约束、预览匹配、图集与独立帧一致、帧时长、网格恢复及局部编辑。
- 使用 `examples.py` 在独立目录重建示例，目视检查原尺寸及 12 倍预览后正式导出。红桃 A 为 16×16、6 色；哨兵为四帧 24×24、共 9 色，图集为 96×24。
- 重建的示例 PNG 与随仓库发布的示例按 RGBA 像素比对一致，帧 JSON 一致。
- 发布文件中的 Markdown 本地链接有效，核心 skill 自包含链接有效；许可证随独立 skill 一同分发。
- 将发布内容打包、解压，再把 skill 复制到隔离的 `.codex/skills/pixel-art` 路径；从其他工作目录执行其中的自检及示例构建通过。
- 发布包不含 `mario/`、`reference-demo/`、草稿、缓存及本地验证目录；Git 忽略规则已检查。选定文本文件未发现本机绝对路径或常见凭据标记。
- `python -m pip check` 通过。依赖声明与当前已安装的 Pillow 版本相容。

## 验证范围与限制

- `skill-creator` 的 `quick_validate.py` 因当前环境缺少 PyYAML 未能执行，临时安装又受本机代理连接失败阻断。已单独核查技能命名、必需 frontmatter 字段、MIT 声明及资源链接。
- 本次隔离安装使用当前已有的 Python/Pillow，没有验证从网络新装依赖，也没有更改用户已安装的 skill。
- Python 3.10、3.13 和最低 Pillow 版本未在本机执行。GitHub Actions 配置尚未运行，不能据此宣称这些环境已经通过。
- 未进行 Codex 新对话触发测试、模型创作能力评估或 Godot 引擎实测。
- 图像已逐帧目视检查，未进行实时动画播放检查。

本次未初始化项目根目录的 Git 仓库，也未创建远程仓库或上传 GitHub。
