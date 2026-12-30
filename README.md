# pdf2docx-rewrite

从带文字层的中文与中英混排 PDF 重建可编辑 Word 文档。优先保留文字、阅读顺序和原生结构，允许 Word 重新分页。扫描识别、公式语义和嵌套表格暂不支持。

An independent Python implementation for text-layer PDFs. The data flow is page geometry → ordered regions → editable document structures → DOCX.

## 开发约定

仅提交自制或已授权公开的测试材料。缺陷报告请提供脱敏复现步骤、预期结构及实际结果。功能变更附回归测试，记录来源和局限。开发使用 Codex 辅助，合入前需核对测试、依赖和变更范围。
