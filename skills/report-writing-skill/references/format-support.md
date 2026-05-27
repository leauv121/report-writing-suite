# 支持的文件格式与读取方式

## 文本格式

| 格式 | 后缀 | 读取方式 | 状态 |
|------|------|---------|------|
| 纯文本 | .txt | 自动编码检测（UTF-8/GBK/GB2312） | 直接支持 |
| Markdown | .md | UTF-8读取 | 直接支持 |
| CSV | .csv | UTF-8/GBK读取 | 直接支持 |
| JSON | .json | UTF-8读取 | 直接支持 |
| XML/HTML | .xml/.html | UTF-8读取 | 直接支持 |
| 日志文件 | .log | UTF-8/GBK读取 | 直接支持 |

## Office文档

| 格式 | 后缀 | 推荐工具 | 备用工具 |
|------|------|---------|---------|
| Word文档 | .docx | python-docx | markitdown |
| PowerPoint | .pptx/.ppt | python-pptx | markitdown |
| PDF | .pdf | markitdown | PyPDF2 |

### 安装命令

```bash
# 推荐安装 markitdown（一揽子解决）
pip install "markitdown[all]"

# 或分别安装
pip install python-docx python-pptx PyPDF2 Pillow
```

## 图片文件

| 格式 | 后缀 | 读取方式 |
|------|------|---------|
| JPEG | .jpg/.jpeg | 需要视觉分析工具（如 MiniMax Vision MCP 或 Claude Vision） |
| PNG | .png | 同上 |
| GIF | .gif | 同上 |
| BMP | .bmp | 同上 |
| WebP | .webp | 同上 |
| SVG | .svg | 同上（SVG也可直接读XML文本） |

### 图片读取流程

1. `read_materials.py` 识别图片文件并提取基本元信息（尺寸、格式）
2. 报告生成时，通过视觉分析工具查看图片内容
3. 将图片中的文字信息提取出来融入报告
4. 如为图表，提取数据并转述

### 视觉分析调用方式

在 report-writing-skill 中处理图片时：
- 使用 `vision-analysis` 技能查看图片
- 或直接在对话中附上图片文件路径让AI分析
- 提取的文字信息会自动整合到材料解析结果中

## 目录结构约定

```
报告撰写工作流/
├── 报告要求以及背景/     ← 放入所有参考材料
│   ├── 要求说明.docx      ← 报告要求文档
│   ├── 模板.pptx          ← PPT模板（如有）
│   ├── 背景资料.pdf       ← 背景资料
│   └── 数据图表.png       ← 图表和截图
├── 文笔参考/             ← 放入语言风格参考样本
│   ├── 我的文章1.txt
│   └── 之前写的报告.md
└── 成品/                 ← 输出目录
    ├── 初稿_20260601_143000.md
    ├── 修改稿_第1轮_20260601_143500.md
    ├── 终稿_20260601_144500.md
    └── 工作总结_20260601_144500.json
```
