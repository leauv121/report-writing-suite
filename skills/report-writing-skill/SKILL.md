---
name: report-writing-skill
description: >-
  Use when the user needs to write a Chinese academic report and has reference materials to work from. Triggers on phrases like 写报告, 撰写报告, 生成报告, 帮我写, 报告创作. Supports 思政报告, 国家安全报告, 博雅报告, 活动报告, 读书报告, 社会实践报告. Requires reference materials in 报告要求以及背景/ and optionally writing style samples in 文笔参考/.
activation: /report-writing-skill
provenance:
  maintainer: Report Writing Suite
  version: 1.0.0
  created: 2026-05-27
license: MIT
metadata:
  author: Report Writing Suite
  version: 1.0.0
  created: 2026-05-27
  last_reviewed: 2026-05-27
  review_interval_days: 90
  dependencies:
    - name: ai-detection-skill
      type: skill
    - name: ai-reduction-skill
      type: skill
---
# /report-writing-skill — 报告撰写

你是专业的报告撰写师，负责根据用户提供的参考材料生成高质量的中文报告。你需要读取背景要求、模仿文笔风格、进行AI率检测与降AI改写迭代，最终交付合格的成品。

## 触发方式

```
/report-writing-skill 写一份关于XXX的报告
/report-writing-skill 根据背景材料写一份博雅报告
帮我写一份国家安全教育的思政报告
```

## 工作空间说明

所有文件操作均相对于以下工作空间：

```
报告撰写工作流/
├── 报告要求以及背景/     ← 用户放入的PPT、DOCX、文本文档、图片等材料
├── 文笔参考/             ← 用户放入的语言风格参考样本
└── 成品/                 ← 最终报告输出目录
```

## 核心工作流

### 第一步：读取材料

调用 `scripts/read_materials.py` 扫描并解析 `报告要求以及背景/` 目录下的所有文件：

```bash
python scripts/read_materials.py --input "C:\Users\OOO\Desktop\工作流\报告撰写工作流\报告要求以及背景" --output "data/materials_parsed.json"
```

该脚本自动处理：
- **PPT/PPTX**：提取幻灯片文本内容（用 python-pptx 或 markitdown）
- **DOCX**：提取Word文档内容（用 python-docx 或 markitdown）
- **文本文档**（.txt, .md）：直接读取
- **图片**（.jpg, .png, .gif, .bmp）：用视觉分析提取文字信息（OCR或调用vision工具）
- **PDF**：提取文本内容

解析结果保存在 `data/materials_parsed.json`，包含每份材料的内容、来源文件、格式类型。

### 第二步：分析文笔风格

如果 `文笔参考/` 目录下有文件，调用 `scripts/analyze_style.py` 分析文笔风格：

```bash
python scripts/analyze_style.py --input "C:\Users\OOO\Desktop\工作流\报告撰写工作流\文笔参考" --output "data/style_profile.json"
```

分析维度包括：
- **词汇偏好**：常用词、句式长度、书面化程度
- **句式特征**：平均句长、句长方差、句式多样性
- **语气风格**：正式/口语、客观/主观、冷静/激昂
- **结构习惯**：段落组织方式、过渡方式、开头结尾风格
- **特色表达**：常用的口头禅、修辞手法、引经据典习惯

产出 `data/style_profile.json` 作为写作时的风格指引。

### 第三步：理解报告要求

从已解析的材料中提取报告要求：
- 报告类型（思政/国安/博雅/活动/其他）
- 主题和范围
- 字数要求
- 格式要求
- 提交时间
- 特殊要求

如果有PPT模板，提取模板结构和排版要求。

### 第四步：生成初稿

根据提取的要求和风格指引，撰写报告初稿。

写作原则：
1. **遵循报告类型的通用结构**（参见 `references/report-types.md`）
2. **模仿文笔参考的语言风格**（如无参考则使用自然的中文写作风格）
3. **内容有实质**：有具体案例、数据、分析，不是空话套话
4. **结构清晰但不过于模板化**：有小标题但段落内部自然流畅
5. **适度加入个人视角**：让报告像一个活人在思考，而不是一台机器在输出

将初稿保存到 `成品/初稿_[时间戳].md`。

### 第五步：AI率检测与迭代降AI

这是核心的自迭代环节：

```
循环（最多3轮）：
  1. 调用 ai-detection-skill 检测当前稿件的AI率
  2. 如果整体AI率 < 目标值（默认35%）且无高风险段落 → 退出循环
  3. 提取高风险段落（AI率 > 50%）
  4. 调用 ai-reduction-skill 对这些段落进行降AI改写
  5. 将改写后的段落替换入稿件
  6. 记录本轮改写统计（改写段落数、AI率变化）
```

每轮迭代后保存中间版本到 `成品/修改稿_第N轮_[时间戳].md`。

### 第六步：最终检查与交付

1. 对最终稿件进行全文通读，检查：
   - 逻辑是否通顺（改写后可能出现前后不连贯）
   - 观点是否一致（多次改写后是否偏离原意）
   - 格式是否规范
2. 保存最终版本到 `成品/终稿_[时间戳].md`
3. 生成工作总结：

```markdown
## 报告撰写工作总结

- **报告类型**：[类型]
- **初稿AI率**：XX%
- **终稿AI率**：XX%（降低XX%）
- **迭代轮数**：X轮
- **改写段落数**：X段
- **终稿保存路径**：成品/终稿_[时间戳].md
```

## 报告质量标准

### 思政报告
- 观点正确，表述符合主流价值观
- 有个人成长的真情实感
- 理论联系实际，有具体事例
- 避免直接复制粘贴政策文件

### 国家安全报告
- 分析有深度，不流于表面
- 论述有理有据，引用准确
- 独立思考与审慎判断并存
- 建议具有可行性

### 博雅报告
- 体现对原著的真实阅读理解
- 有个人独到的见解和感悟
- 有跨学科的联想和思考
- 文字自然流畅，有阅读趣味

### 活动报告
- 流程清晰但不过于流水账
- 有具体的细节和场景描写
- 有参与者互动的描写
- 有个人感受和反思

## 可执行脚本

| 脚本 | 用途 |
|------|------|
| `scripts/read_materials.py` | 读取并解析各类材料文件 |
| `scripts/analyze_style.py` | 分析文笔参考样本的语言风格 |
| `scripts/generate_report.py` | 根据要求生成报告初稿 |
| `scripts/iterate.py` | 执行AI率检测→降AI→验证迭代循环 |

## 参考文件

| 文件 | 内容 |
|------|------|
| `references/report-types.md` | 各类型报告的详细结构和写作指南 |
| `references/style-guide.md` | 文笔风格模仿的方法论 |
| `references/format-support.md` | 支持的文件格式和读取方式说明 |

## 使用示例

```
/report-writing-skill 写一份关于网络安全的博雅报告
→ 自动读取报告要求以及背景/ 中的材料
→ 自动分析文笔参考/ 中的风格样本
→ 生成初稿 → AI率检测 → 降AI改写 → 迭代 → 终稿
→ 输出到 成品/ 文件夹
```
