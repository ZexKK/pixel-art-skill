# 贡献指南 / Contributing

欢迎使用中文或英文提交问题、使用反馈和 PR。项目目前处于早期阶段，由 [ZexKK](https://github.com/ZexKK) 维护；尚无固定发布周期或响应时间承诺。

Issues and pull requests in Chinese or English are welcome. This is an early-stage project maintained by ZexKK, with no fixed release schedule or response-time commitment.

## 报告问题 / Report a bug

在 [Issues](https://github.com/ZexKK/pixel-art-skill/issues) 搜索已有报告，再使用问题模板。请附操作系统、Python/Pillow 版本、使用模式、最小复现代码、预期与实际结果。涉及画面时提供原尺寸 PNG、预览和必要的输入素材，并说明来源与使用权限。请勿上传密钥、私人项目文件或无权分享的素材。

Search existing issues, then use the bug report template. Include your OS, Python/Pillow versions, mode, minimal reproduction, and expected/actual results. For visual problems, include native PNGs and previews, plus references you have permission to share and their source/license. Remove credentials and private project data.

## 提交修改 / Submit a change

从当前 `main` 创建分支。说明修改解决的问题、行为变化和实际执行的验证。安装项目依赖后，在仓库根目录运行：

Branch from current `main`. Explain the problem, resulting behavior, and checks you actually ran. After installing dependencies, run from the repository root:

```bash
python -m pip install -r requirements.txt
python -B pixel-art/scripts/check.py
python -B scripts/check_repository.py
```

修改画面时，先生成预览并实际检查原尺寸与放大图，确认后再导出：

For artwork changes, generate previews, inspect both native and enlarged images, and export only after visual approval:

```bash
python -B pixel-art/scripts/examples.py .validation/demo
# Inspect .validation/demo/review/ before exporting.
python -B pixel-art/scripts/examples.py .validation/demo --export
```

若有意更新随仓库分发的示例，请同步更新 `demo/assets/`、`demo/review/` 和示例源码，再运行仓库检查。像素比对失败可能是 Pillow 版本差异；先记录版本和检查差异，不要直接覆盖基准。核心 skill 必须保持可独立复制安装，不可引用 `pixel-art/` 之外的资源。面向用户的说明同时更新中英文 README。新增依赖时同步依赖声明与 CI，保留最低版本验证。

If changing the published examples intentionally, update their source, `demo/assets/`, and `demo/review/`, then rerun the repository check. A pixel mismatch may reflect a Pillow version difference: record versions and inspect the diff before replacing fixtures. Keep `pixel-art/` self-contained. Update both READMEs for user-facing changes. Update dependency declarations and CI when adding dependencies, including minimum-version coverage.

## 范围与许可 / Scope and licensing

本项目聚焦原生分辨率、整数像素操作和可复现输出。AI 生图 API、普通图片自动缩小后直接作为成品不属于当前工作流。参考图的网格恢复结果需要人工核对；请区分文件检查、视觉检查和 Godot 引擎实测。

The project focuses on native-resolution integer pixel operations and reproducible outputs. Image-generation APIs and delivering downscaled ordinary images are outside the current workflow. Extraction needs review. Distinguish file checks, visual review, and actual Godot engine testing.

提交代码、说明或素材时，请确保有权以本项目的 MIT 许可分发，第三方内容需注明来源和授权。提交贡献即表示同意按项目 [MIT 许可证](LICENSE) 分发该贡献。

Ensure you can distribute your contribution under this project's [MIT license](LICENSE); identify third-party sources and permissions. Contributions are accepted under that license.
