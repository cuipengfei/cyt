# Spec: Poster Generation

## 概述

将育儿百科章节内容转换为可分享的手机海报图片。

## ADDED Requirements

### Requirement: 海报模板系统

系统 **SHALL** 提供可复用的海报 HTML 模板，支持不同配色方案和内容布局。

#### Scenario: 生成单张海报

**Given** 一个海报模板和内容数据
**When** 调用海报生成函数
**Then** 生成包含标题、内容和装饰元素的 HTML 文件

#### Scenario: 应用配色方案

**Given** 一个基础模板和指定的配色方案
**When** 渲染海报
**Then** 海报使用指定的背景色、文字色和装饰色

---

### Requirement: HTML 转 PNG 图片

系统 **MUST** 能将 HTML 海报文件转换为高质量 PNG 图片。

#### Scenario: 转换单个 HTML 文件

**Given** 一个 1080x1920 的海报 HTML 文件
**When** 执行转换
**Then** 生成同尺寸的 PNG 图片，文字清晰无失真

#### Scenario: 批量转换

**Given** 多个 HTML 海报文件
**When** 执行批量转换
**Then** 所有文件转换为对应的 PNG 图片

---

### Requirement: 内容提取与分组

系统 **SHALL** 能从 Markdown 章节文件中提取内容并按主题分组。

#### Scenario: 按主题提取内容

**Given** 第14章 Markdown 文件
**When** 执行内容提取
**Then** 内容被分为：了解宝宝、体检、走路、喂养、护理、早教、情绪、社交等主题

#### Scenario: 内容精简

**Given** 一个主题的原始内容
**When** 生成海报内容
**Then** 内容被精简为适合海报展示的要点（不超过 300 字）
