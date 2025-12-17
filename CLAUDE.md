# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

**Note**: This project uses [bd (beads)](https://github.com/steveyegge/beads)
for issue tracking. Use `bd` commands instead of markdown TODOs.
See AGENTS.md for workflow details.

## 项目概述

PDF 处理工具项目，用于从《崔玉涛育儿百科》等扫描版 PDF 中提取章节并转换为 Markdown。

## 常用命令

```bash
# 设置环境
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt

# 使用 PDF 工具
python src/pdf_utils.py <pdf_path> --info                    # 查看 PDF 信息
python src/pdf_utils.py <pdf_path> --extract 10 20 out.pdf   # 提取第10-20页
```

## 核心工作流

### PDF 转 Markdown（推荐方式）

1. **提取章节 PDF** - 使用 `extract_pages()` 提取指定页码范围
2. **转换为图片** - 使用 `pdf_to_images()` 将 PDF 页面转为 PNG
3. **用 Claude 读取图片** - 使用 `Read` 工具直接读取 PNG 文件，Claude 的多模态能力可以准确识别中文内容
4. **生成 Markdown** - 根据图片内容手动编写或修正 Markdown

**注意：不要使用 tesseract OCR**，直接用 Claude 读取 PNG 图片效果更好。

## 代码架构

```
src/pdf_utils.py     # PDF 处理工具
├── get_pdf_info()      - 获取 PDF 元数据
├── extract_pages()     - 提取指定页码范围
├── pdf_to_images()     - PDF 转 PNG 图片
└── pdf_to_markdown()   - 扫描版 PDF 转 Markdown（OCR，不推荐）

data/                # 原始 PDF 文件（不上传 GitHub）
output/chapters/     # 提取的章节（MD、PDF）
output/images/       # 按章节组织的页面图片
```

## 注意事项

- 优先使用 Claude 的多模态能力读取图片，比 OCR 准确度更高
- 大型 PDF 文件存放在 `data/` 目录，已在 `.gitignore` 中排除
- 图片按章节组织在 `output/images/<chapter_name>/` 目录下

<!-- OPENSPEC:START -->
## OpenSpec 使用说明

当请求涉及以下内容时，请始终打开 `@/openspec/AGENTS.md`：
- 提及规划或提案（如：提案、规格、变更、计划等词语）
- 引入新功能、破坏性变更、架构调整或重大性能/安全工作
- 请求含糊不清，需要在编码前查阅权威规格

请保留此管理块，以便 'openspec update' 可以刷新说明。
<!-- OPENSPEC:END -->
