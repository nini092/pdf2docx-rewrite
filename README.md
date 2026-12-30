# pdf2docx-rewrite

从带文字层的中文与中英混排 PDF 重建可编辑 Word 文档。优先保留文字、阅读顺序和原生结构，允许 Word 重新分页。扫描识别、公式语义和嵌套表格暂不支持。

An independent Python implementation for text-layer PDFs. The data flow is page geometry → ordered regions → editable document structures → DOCX.

## 开发约定

仅提交自制或已授权公开的测试材料。缺陷报告请提供脱敏复现步骤、预期结构及实际结果。功能变更附回归测试，记录来源和局限。开发使用 Codex 辅助，合入前需核对测试、依赖和变更范围。

## 快速开始 / Quick start

Python 3.11+，在仓库根目录运行。Use a fresh virtual environment and an unused output path.

```sh
python -m pip install -e ".[test]"
pdf-reflow input.pdf output.docx
python -m pytest -q
ruff check reflow tests
```

当前按行输出段落，保留源页间分页。没有文字层的页面会提示页号。多栏、图片、表格和复杂旋转页面尚未还原。请使用可信 PDF。

Each extracted line becomes a paragraph. Existing files are protected by default. Use trusted text PDFs only. Columns, images and table structure are pending.

[开发手册与任务索引](docs/development.md)

## 作业限制 / Job limits

```sh
pdf-reflow input.pdf output.docx --max-bytes 50000000 --max-pages 200 --max-elements 50000 --timeout 60
```

以上为默认值，依次限制输入字节数、页数、每页对象数和子进程秒数。默认发布需要文件系统支持硬链接。显式添加 `--overwrite` 才允许原子替换。退出码 0 为成功，1 为转换失败，2 为参数解析错误。

Defaults above limit input bytes, pages, objects per page and worker seconds. Default publication requires hard links. Use `--overwrite` only to replace an existing file. These checks do not impose a hard memory limit.

[测试、故障恢复和维护流程](docs/operations.md)
