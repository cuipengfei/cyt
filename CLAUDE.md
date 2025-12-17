# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

**Note**: This project uses [bd (beads)](https://github.com/steveyegge/beads)
for issue tracking. Use `bd` commands instead of markdown TODOs.
See AGENTS.md for workflow details.

**会话结束协议**: 完成工作后必须：
1. `git status` - 检查修改
2. `git add <files>` - 暂存代码
3. `bd sync --from-main` - 同步 beads 更新
4. `git commit -m "..."` - 提交修改
详见 AGENTS.md 的"Landing the Plane"章节。

## 项目概述

《崔玉涛育儿百科》内容提取与可视化项目：
1. 从扫描版 PDF 提取章节内容
2. 转换为 Markdown 格式
3. 生成精美的可视化海报（HTML → PNG）

## 常用命令

```bash
# 设置环境
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
playwright install chromium   # 安装 Playwright 浏览器（海报生成必需）

# PDF 工具
python src/pdf_utils.py <pdf_path> --info                    # 查看 PDF 信息
python src/pdf_utils.py <pdf_path> --extract 10 20 out.pdf   # 提取第10-20页

# 海报生成
python src/html_to_png.py                      # 生成 chapter_14 的所有海报 PNG

# Emoji 渲染依赖（WSL/Linux）
sudo apt-get install fonts-noto-color-emoji   # 安装 emoji 字体
fc-cache -fv                                   # 刷新字体缓存
```

## 核心工作流

### 工作流 1：PDF 转 Markdown

1. **提取章节 PDF** - 使用 `extract_pages()` 提取指定页码范围
2. **转换为图片** - 使用 `pdf_to_images()` 将 PDF 页面转为 PNG
3. **用 Claude 读取图片** - 使用 `Read` 工具直接读取 PNG 文件，Claude 的多模态能力可以准确识别中文内容
4. **生成 Markdown** - 根据图片内容编写 Markdown

**注意：不要使用 tesseract OCR**，直接用 Claude 读取 PNG 图片效果更好。

### 工作流 2：Markdown 转海报（完整流程）

以第 14 章为模板，为其他章节创建海报：

#### 步骤 1：创建目录结构
```
output/posters/chapter_XX/
├── styles/
│   └── base.css           # 复制 chapter_14 的 base.css
├── poster_01_主题名.html
├── poster_02_主题名.html
└── ...
```

#### 步骤 2：设计 HTML 海报

每张海报应包含：
- **固定结构**：`<link rel="stylesheet" href="styles/base.css">` 引入基础样式
- **poster-container**：1080px 宽度，min-height 1920px
- **poster-bg**：背景层（渐变、装饰元素）
- **content-layer**：内容层（标题、卡片、列表）

**布局差异化原则**：每张海报应有独特布局，避免千篇一律：
- 时间轴布局（垂直里程碑）
- 仪表盘/网格布局
- 蜿蜒路径布局（左右交替）
- 圆形/盘子布局
- 漫画分镜布局
- 相册/拍立得布局
- 积木/砌体布局
- 浮云/不对称布局

**Emoji 使用**：用 `:nth-child()` 选择器为列表项设置不同的 emoji 图标，避免重复。

#### 步骤 3：生成 PNG

修改 `src/html_to_png.py` 中的路径指向新章节目录，然后运行：
```bash
python src/html_to_png.py
```

脚本会自动截取 `.poster-container` 元素的完整高度。

## 代码架构

```
src/
├── pdf_utils.py        # PDF 处理工具
│   ├── get_pdf_info()     - 获取 PDF 元数据
│   ├── extract_pages()    - 提取指定页码范围
│   ├── pdf_to_images()    - PDF 转 PNG 图片
│   └── pdf_to_markdown()  - 扫描版 PDF 转 Markdown（OCR，不推荐）
│
└── html_to_png.py      # HTML 转 PNG 工具
    ├── convert_html_to_png()  - 单文件转换（支持动态高度）
    └── batch_convert()        - 批量转换目录下所有 poster_*.html

output/
├── chapters/           # 提取的章节（MD、PDF）
├── images/             # 按章节组织的页面图片
└── posters/            # 海报文件
    └── chapter_XX/
        ├── styles/base.css    # 共享基础样式
        ├── poster_XX_XXX.html # 海报 HTML 源文件
        └── poster_XX_XXX.png  # 生成的海报图片

data/                   # 原始 PDF 文件（不上传 GitHub）
```

## 海报设计规范

### 字体
- **标题**：`ZCOOL KuaiLe`（活泼可爱）
- **副标题/卡片标题**：`ZCOOL XiaoWei`（文艺）
- **手写风格**：`Ma Shan Zheng`（适合提示语）
- **正文**：`Noto Sans SC`（易读）

### 颜色主题示例
- 粉色系：`#FF6B9D` / `#FFB7C5` / `#FFD1DC`
- 蓝色系：`#42A5F5` / `#90CAF9` / `#E3F2FD`
- 绿色系：`#66BB6A` / `#A5D6A7` / `#E8F5E9`
- 橙色系：`#FF9800` / `#FFCC80` / `#FFF3E0`
- 紫色系：`#7B1FA2` / `#E1BEE7` / `#F3E5F5`

### CSS 类说明
- `.poster-container`：海报主容器（1080x1920+）
- `.poster-bg`：背景层（绝对定位，z-index: 0）
- `.content-layer`：内容层（z-index: 10）
- `.section-card`：内容卡片
- `.cute-list`：带 emoji 图标的列表
- `.tip-box`：底部提示框

## 注意事项

- 优先使用 Claude 的多模态能力读取图片，比 OCR 准确度更高
- 大型 PDF 文件存放在 `data/` 目录，已在 `.gitignore` 中排除
- 生成 PNG 前确保安装了 `fonts-noto-color-emoji`，否则 emoji 会显示为方框
- 使用 `frontend-design` skill 可获得更好的设计指导

<!-- OPENSPEC:START -->
## OpenSpec 使用说明

当请求涉及以下内容时，请始终打开 `@/openspec/AGENTS.md`：
- 提及规划或提案（如：提案、规格、变更、计划等词语）
- 引入新功能、破坏性变更、架构调整或重大性能/安全工作
- 请求含糊不清，需要在编码前查阅权威规格

请保留此管理块，以便 'openspec update' 可以刷新说明。
<!-- OPENSPEC:END -->
