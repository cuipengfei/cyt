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

从扫描版 PDF 提取章节内容并转换为结构化 Markdown 的完整流程：

#### 步骤 1：确定章节页码范围

1. **查看 PDF 信息**（获取总页数）：
```bash
python src/pdf_utils.py data/崔玉涛育儿百科.pdf --info
```

2. **手动查看 PDF**（使用 PDF 阅读器定位章节起止页码）

示例：假设第 15 章位于第 220-245 页。

#### 步骤 2：提取章节 PDF

```bash
python src/pdf_utils.py data/崔玉涛育儿百科.pdf --extract 220 245 output/chapters/chapter_15.pdf
```

#### 步骤 3：转换为图片

**重要**：使用 Python 脚本而非命令行工具，因为需要编程调用：

```python
from src.pdf_utils import pdf_to_images
from pathlib import Path

pdf_path = Path("output/chapters/chapter_15.pdf")
output_dir = Path("output/images/chapter_15")
output_dir.mkdir(parents=True, exist_ok=True)

# 转换为 PNG 图片（每页一张）
pdf_to_images(pdf_path, output_dir)
# 输出：output/images/chapter_15/page_001.png, page_002.png, ...
```

#### 步骤 4：用 Claude 读取图片并生成 Markdown

**关键技巧**：不要使用 tesseract OCR，直接用 Claude 的多模态能力读取图片效果更好。

```python
# 示例流程（在对话中执行）：
# 1. Read 工具读取图片
Read(file_path="output/images/chapter_15/page_001.png")
Read(file_path="output/images/chapter_15/page_002.png")
# ...

# 2. 分析内容并编写 Markdown
# 识别章节标题、小节、列表、表格等结构
# 输出到 output/chapters/chapter_15.md
```

**Markdown 格式要求**：
- 使用 `#` `##` `###` 分级标题
- 列表用 `-` 或 `1.`
- 表格用 Markdown 表格语法
- 保留关键的 emoji 和强调符号
- 分段清晰，便于后续提取主题

#### 步骤 5：验证与修正

1. **检查 Markdown 文件**：
```bash
# 查看文件大小（确保内容完整）
ls -lh output/chapters/chapter_15.md

# 查看前 50 行
head -50 output/chapters/chapter_15.md
```

2. **常见问题修正**：
   - OCR 错别字（如"的"识别为"白勺"）
   - 表格对齐问题
   - 漏掉的页面内容

3. **提交到 git**：
```bash
git add output/chapters/chapter_15.md output/chapters/chapter_15.pdf
git commit -m "Add chapter 15 Markdown extraction"
```

### 工作流 2：Markdown 转海报（完整流程）

以第 14 章为参考模板，为新章节创建海报的完整步骤：

#### 步骤 1：分析 Markdown 内容

1. 阅读章节 Markdown 文件（如 `output/chapters/chapter_XX.md`）
2. 识别 **主题分组**（如：了解宝宝、体检指南、走路问题、喂养常识等）
3. 决定海报数量（通常 6-8 张，每个主题一张）
4. 为每张海报确定标题和核心内容点

#### 步骤 2：创建目录结构

```bash
mkdir -p output/posters/chapter_XX/styles
cp output/posters/chapter_14/styles/base.css output/posters/chapter_XX/styles/
```

最终结构：
```
output/posters/chapter_XX/
├── styles/
│   └── base.css           # 复制 chapter_14 的 base.css（无需修改）
├── poster_01_主题名.html
├── poster_02_主题名.html
├── ...
└── poster_08_主题名.html
```

#### 步骤 3：设计 HTML 海报

**每张海报的标准结构**：

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=2160">
  <title>主题名 - XX~XX个月</title>
  <link rel="stylesheet" href="styles/base.css">
  <style>
    /* 1. 颜色变量定义 */
    :root {
      --primary: #FF6B9D;      /* 主色 */
      --secondary: #FFB7C5;    /* 辅助色 */
      --accent: #FFD1DC;       /* 强调色 */
      --text: #5D4157;         /* 文字色 */
    }

    /* 2. 背景层定制 */
    .poster-bg {
      background: linear-gradient(180deg, #FFF0F5 0%, #FFE4EC 100%);
    }

    /* 3. 装饰元素（可选，注意尺寸要匹配 2160px） */
    .deco-circle { ... }

    /* 4. 【关键】布局差异化样式 */
    /* 所有 px 值基于 2160px 宽度设计 */
    /* 参考下方"布局差异化原则" */
  </style>
</head>
<body>
  <div class="poster-container">
    <!-- 背景层 -->
    <div class="poster-bg">
      <!-- 装饰元素 -->
    </div>

    <!-- 内容层 -->
    <div class="content-layer">
      <h1 class="main-title">主题标题</h1>
      <p class="book-info">📖 崔玉涛育儿百科 | XX~XX 个月</p>

      <!-- 根据布局类型插入对应的内容容器 -->
      <div class="timeline-container">...</div>
      <!-- 或 -->
      <div class="dashboard-grid">...</div>
      <!-- 等等 -->

      <div class="tip-box">💡 温馨提示文字</div>
    </div>
  </div>
</body>
</html>
```

**布局差异化原则**（每张海报必须选择不同的布局类型）：

| 布局类型 | 适用主题 | CSS 关键类 | 视觉特征 |
|---------|---------|-----------|---------|
| **时间轴** | 成长里程碑、日程安排 | `.timeline-container`, `.timeline-item` | 垂直中线 + 左右交替节点 |
| **仪表盘** | 体检指标、数据汇总 | `.dashboard-grid`, `.chart-panel` | 2x2 或 3x2 网格卡片 |
| **蜿蜒路径** | 学习进程、发展阶段 | `.path-container`, `.path-stop` | S 型路径 + 站点标记 |
| **圆形盘子** | 饮食推荐、菜单 | `.menu-container`, `.plate-card` | 圆形容器 + 扇形分区 |
| **漫画分镜** | 行为引导、故事讲解 | `.comic-grid`, `.comic-panel` | 带边框的分镜格子 + 对话框 |
| **相册拍立得** | 社交场景、情绪案例 | `.album-container`, `.photo-card` | 照片卡片 + 胶带装饰 |
| **积木砌墙** | 技能清单、能力图谱 | `.blocks-container`, `.block-card` | LEGO 风格堆叠 + 圆点装饰 |
| **浮云气泡** | 护理提示、温馨建议 | `.cloud-container`, `.cloud-card` | 不对称圆角 + 阴影浮动 |

**Emoji 使用技巧**：
```css
/* 用 :nth-child() 为列表项分配不同 emoji */
.cute-list li:nth-child(1)::before { content: '🍼'; }
.cute-list li:nth-child(2)::before { content: '🥄'; }
.cute-list li:nth-child(3)::before { content: '🥦'; }
/* 避免所有列表项都用同一个 emoji */
```

**颜色主题分配**：为每张海报选择不同的颜色主题，避免视觉疲劳。

#### 步骤 4：生成 PNG

1. **修改 `src/html_to_png.py` 中的章节路径**：

```python
def main():
    poster_dir = Path(__file__).parent.parent / "output" / "posters" / "chapter_XX"  # 改这里
    # ...
```

2. **运行生成脚本**：

```bash
python src/html_to_png.py
```

脚本会：
- 自动扫描所有 `poster_*.html` 文件
- 动态检测 `.poster-container` 的实际高度
- 截取完整内容（支持超长海报）
- 输出同名 PNG 文件

3. **验证 emoji 渲染**：如果 emoji 显示为方框，确保已安装字体：

```bash
sudo apt-get install fonts-noto-color-emoji
fc-cache -fv
```

#### 步骤 5：质量检查与迭代

使用 `bd create` 创建 issue 追踪发现的问题：

```bash
# 示例：发现海报 3 和 5 布局过于相似
bd create --title="poster_03 和 poster_05 布局差异化" --type=task --priority=1

# 示例：发现 emoji 图标重复
bd create --title="优化 poster_06 的 emoji 图标分配" --type=task --priority=2
```

常见检查点：
- [ ] 每张海报都有独特的布局类型
- [ ] 颜色主题在各海报间有差异
- [ ] Emoji 图标在同一海报内不重复
- [ ] 文字内容准确（无错别字）
- [ ] PNG 图片无截断（尤其是海报 1 和 8）
- [ ] 所有 HTML/PNG 文件已提交到 git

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
- `.poster-container`：海报主容器（2160x3840+，高 DPI 移动端优化）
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
- **高 DPI 设计**：海报使用 2160px 宽度 + 大字体（正文 88px），在手机微信查看时文字清晰易读
- 所有内嵌 CSS 的 px 值都基于 2160px 设计，新建海报时注意保持比例

## 第 14 章实战经验总结

基于第 14 章（12-14 个月宝宝）的完整开发流程，以下是关键经验：

### 成功案例

1. **章节内容提取**：
   - 原始 PDF：`data/崔玉涛育儿百科.pdf`
   - 提取范围：第 XXX-XXX 页 → `output/chapters/chapter_14.pdf`
   - Markdown 输出：33,587 字节 → `output/chapters/chapter_14.md`

2. **海报设计**：
   - 共 8 张海报，每张对应一个主题
   - 所有海报使用统一的 `styles/base.css`
   - 每张海报在 `<style>` 标签中定义独特的布局 CSS
   - 文件命名：`poster_XX_主题名.html/png`

3. **布局差异化**：
   - poster_01：时间轴布局（成长里程碑）
   - poster_02：仪表盘网格（体检指南）
   - poster_03：蜿蜒路径（走路问题）
   - poster_04：圆形盘子（喂养常识）
   - poster_05：浮云气泡（日常护理）
   - poster_06：积木砌墙（早教建议）
   - poster_07：漫画分镜（情绪管理）
   - poster_08：相册拍立得（社交培养）

4. **技术细节**：
   - Playwright 动态高度检测避免了截断问题
   - Emoji 字体安装解决了方框显示问题
   - 使用 `:nth-child()` 实现 emoji 图标差异化

### 遇到的问题与解决方案

| 问题 | 原因 | 解决方案 |
|-----|------|---------|
| **海报布局过于相似** | 最初所有海报都用卡片布局 | 引入 8 种布局类型，强制差异化 |
| **Emoji 显示为方框** | WSL/Linux 缺少 emoji 字体 | `sudo apt-get install fonts-noto-color-emoji` |
| **PNG 图片截断** | 固定视口高度 1920px | 使用 `bounding_box()` 动态调整视口 |
| **睡眠措辞过于绝对** | "整晚连续睡眠" | 改为"夜间长睡眠（逐渐安睡整晚）" |

### 未来章节的建议

1. **内容提取阶段**：
   - 一次性读取所有图片页面，避免多次对话
   - 注意识别表格和复杂列表结构
   - 保留原文的分段和层次关系

2. **海报设计阶段**：
   - 先阅读 Markdown，列出主题清单
   - 为每个主题匹配最合适的布局类型
   - 提前规划颜色主题分配（避免连续海报颜色相同）
   - 使用 `bd create` 追踪布局差异化任务

3. **PNG 生成阶段**：
   - 先生成一张海报测试 emoji 渲染
   - 检查长海报（poster_01, poster_08）是否完整
   - 批量生成后逐一预览验证

4. **质量把控**：
   - 使用 `bd create` 创建 review issue
   - 检查文字准确性（无错别字）
   - 验证布局独特性
   - 确认颜色主题差异

<!-- OPENSPEC:START -->
## OpenSpec 使用说明

当请求涉及以下内容时，请始终打开 `@/openspec/AGENTS.md`：
- 提及规划或提案（如：提案、规格、变更、计划等词语）
- 引入新功能、破坏性变更、架构调整或重大性能/安全工作
- 请求含糊不清，需要在编码前查阅权威规格

请保留此管理块，以便 'openspec update' 可以刷新说明。
<!-- OPENSPEC:END -->
