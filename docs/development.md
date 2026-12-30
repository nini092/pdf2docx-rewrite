# 开发手册

## T01 文本流水线

pdfplumber 提供文字行和坐标，reflow.layout.extract 在单页内生成不可变 Line。来源键是从 1 开始的页号与从 0 开始的行号，仅在本次提取中唯一。x 和 right 从左计，top 和 bottom 从上计，单位为 PDF 点。size 是行内最大字符尺寸。当前沿用解析器页面坐标，尚未校正特殊裁切与旋转。

reflow.worker.build 按页读取并释放页面缓存，每行写一个 Word 段落，页间插入分页符。无文字页向 stderr 报页号，全文无文字则失败。Word 文档仍驻留内存。后续分栏需先分割同一基线上的文字，细化来源键，再在栏内合并段落。表格与正文必须互斥消费来源片段。

## 接口演进和验收

|任务|依赖|验收证据|
|---|---|---|
|[T01](https://github.com/nini092/pdf2docx-rewrite/issues/1) 基础管线|无|tests/test_pipeline.py 检查 ZIP 完整性、中文 w:t、来源、分页和空文档|
|[T02](https://github.com/nini092/pdf2docx-rewrite/issues/2) 作业保护|T01|tests/test_jobs.py 覆盖超时、超限、同名竞争、损坏输入和清理|
|[T03](https://github.com/nini092/pdf2docx-rewrite/issues/3) 阅读顺序与段落|T01|待实现。通栏与双栏标注对、段落边界、重复与漏字|
|[T04](https://github.com/nini092/pdf2docx-rewrite/issues/4) 原生表格|T03|待实现。检查 gridSpan、vMerge 和单元格文字|

任务的合并状态以关联 Issue 和 PR 为准。每次修改同步更新本表、CLI 用法和回归用例。提交前检查 git diff --cached，排除真实文档。PR 写明关联任务、复现命令、结果和未验证范围。合并前确认基线、受测 SHA 和两个平台的 CI 状态。

## 依赖与独立实现

本地 Python 3.11.9。直接运行依赖 pdfplumber 0.11.11 与 python-docx 1.2.0 均为 MIT。前者依赖 pdfminer.six（MIT）及 pypdfium2（封装为 BSD-3-Clause 或 Apache-2.0，PDFium 另附第三方声明）。测试使用 ReportLab 5.2.0（BSD）、pytest 9.2.0 与 Ruff 0.17.8（MIT）。版本为本次测试环境，安装范围见 pyproject.toml。分发打包前复核传递依赖和平台二进制声明。

上游 pdf2docx 0.5.13 仅为计划中的隔离对照。页面解析由 layout 承接，文档写入由 build 承接，尚未接入上游或 PyMuPDF。当前没有上游性能对比、人工 Word 编辑验证或复杂版面准确率结论。
