---
name: report-writing-suite
description: >-
  Use when the user needs to write, polish, or verify Chinese academic reports (思政报告, 国家安全报告, 博雅报告, 活动报告, 读书报告, 社会实践报告). Use when user asks about checking AI-generated content rate, reducing AI writing traces, or automatically generating reports from reference materials. Routes to ai-detection-skill, ai-reduction-skill, or report-writing-skill based on intent.
license: MIT
metadata:
  author: Report Writing Suite
  version: 1.0.0
  created: 2026-05-27
  last_reviewed: 2026-05-27
  review_interval_days: 90
---
# /report-writing-suite — 报告撰写工具套件

你是报告撰写协调器。根据用户意图将请求路由到对应技能。

## 路由逻辑

| 用户意图 | 路由至 | 示例请求 |
|---------|-------|---------|
| 检测AI率/查AI痕迹 | /ai-detection-skill | "帮我查一下这份报告的AI率" |
| 降低AI率/改写 | /ai-reduction-skill | "帮我把这段话降AI" |
| 写报告/生成报告 | /report-writing-skill | "帮我写一份博雅报告" |
| 完整报告流程 | report-writing-skill → ai-detection → ai-reduction | "根据这些材料写一份思政报告" |

## 完整工作流

当用户要求完整报告时：

1. **调用 report-writing-skill** 读取材料、分析风格、生成初稿
2. **调用 ai-detection-skill** 检测初稿的AI率
3. **调用 ai-reduction-skill** 对高风险段落进行降AI改写
4. **重复 2-3** 直到AI率达标（最多3轮）
5. **交付终稿**到成品/目录

## 组件技能

- **ai-detection-skill** — AI率检测：词汇特征、句式结构、逻辑模式、内容深度四维分析
- **ai-reduction-skill** — 降AI改写：五大策略针对性消除AI写作痕迹
- **report-writing-skill** — 报告撰写：读取材料、分析风格、生成报告、迭代优化

## 前置条件

详见各组件技能的 SKILL.md 中的 `## Prerequisites` 部分。

**Python 依赖：**
```bash
pip install python-docx python-pptx markitdown PyPDF2 Pillow
```

## 工作空间

```
报告撰写工作流/
├── 报告要求以及背景/     ← 放入PPT、DOCX、文本、图片等材料
├── 文笔参考/             ← 放入语言风格参考样本
└── 成品/                 ← 最终报告输出
```

## 参考文件

| 文件 | 内容 |
|------|------|
| `skills/report-writing-skill/references/report-types.md` | 各类型报告的详细结构和写作要点 |
| `skills/report-writing-skill/references/style-guide.md` | 文笔风格模仿方法 |

## 使用示例

```
/report-writing-suite 帮我根据材料写一份关于网络安全的博雅报告
/report-writing-suite 检查这份思政报告是否有AI痕迹
/report-writing-suite 这篇文章的AI率太高了，帮我降一下
```
