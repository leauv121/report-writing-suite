<p align="center">
  <h1 align="center">📝 Report Writing Suite</h1>
  <p align="center">AI 驱动的中文报告撰写工具套件<br>检测 · 改写 · 生成 · 迭代 — 四步产出高质量报告</p>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License">
  <img src="https://img.shields.io/badge/python-3.8+-green.svg" alt="Python">
  <img src="https://img.shields.io/badge/platform-cross--platform-lightgrey.svg" alt="Platform">
  <img src="https://img.shields.io/badge/skills-3-orange.svg" alt="Skills">
</p>

---

## 这是什么

一套面向大学生的中文报告撰写工具。三个 AI 技能协同工作：

1. **检测** — 四维分析判断文本的 AI 生成概率
2. **改写** — 五策略消除 AI 写作痕迹，让文本更像人写的
3. **生成** — 读取你的参考材料、模仿你的文笔风格、自动迭代优化直到达标

你只需要把 PPT、Word 文档、图片等材料放入对应文件夹，剩下的交给它。

## 为什么需要它

- 手动写报告费时费力，AI 直接生成又有明显的机器痕迹
- 学校的查 AI 率检测越来越普遍，纯 AI 生成提交有风险
- 你需要的是「看起来像你亲自写的」报告，不是「看起来像 AI 写的」报告

这个工具在「AI 辅助」和「人类写作」之间找到了平衡点。

## 架构

```
                 用户输入: "帮我写一份博雅报告"
                           │
                           ▼
              ┌─────────────────────────┐
              │   report-writing-skill  │
              │       (报告撰写)         │
              │                         │
              │  1. 读取材料 (PPT/DOCX/  │
              │     PDF/图片)            │
              │  2. 分析文笔风格         │
              │  3. 生成初稿             │
              └───────────┬─────────────┘
                          │
                          ▼
              ┌─────────────────────────┐
              │   ai-detection-skill    │
              │      (AI 率检测)         │
              │                         │
              │  词汇特征──────25%       │
              │  句式结构──────25%       │
              │  逻辑模式──────25%       │
              │  内容深度──────25%       │
              │                         │
              │  AI率 > 35%? ──Yes──┐   │
              └─────────────────────┤───┘
                                    ▼
                        ┌─────────────────────────┐
                        │   ai-reduction-skill     │
                        │      (降 AI 改写)         │
                        │                          │
                        │  策略A: 打破模板句式       │
                        │  策略B: 增加具体细节       │
                        │  策略C: 融入个人视角       │
                        │  策略D: 打破完美逻辑       │
                        │  策略E: 词汇去AI化         │
                        └───────────┬──────────────┘
                                    │
                                    ▼
                        回到检测（最多3轮）
                                    │
                                    ▼ 达标
                              📄 终稿输出
```

## 快速开始

### 1. 安装依赖

```bash
pip install python-docx python-pptx markitdown PyPDF2 Pillow
```

### 2. 准备素材

将参考材料放入工作空间：

```
报告撰写工作流/
├── 报告要求以及背景/     ← 报告要求、PPT模板、背景资料、图片等
├── 文笔参考/             ← （可选）你自己写过的文章，用于模仿风格
└── 成品/                 ← 报告输出目录
```

### 3. 使用

在 AI 对话中直接输入：

```
/report-writing-skill 帮我根据材料写一份关于网络安全的博雅报告
```

或分步使用：

```
# 单独检测 AI 率
/ai-detection-skill 检测以下文本的AI率：[粘贴文本]

# 单独改写降 AI
/ai-reduction-skill 帮我把这段话降AI：[粘贴文本]
```

### 4. 命令行（Windows PowerShell）

```powershell
.\report-writing-suite.ps1 detect -InputPath ".\draft.md" -ReportType 思政
.\report-writing-suite.ps1 reduce -InputPath ".\draft.md" -OutputPath ".\rewritten.md"
.\report-writing-suite.ps1 iterate -InputPath ".\draft.md" -OutputPath ".\成品\"
.\report-writing-suite.ps1 check
```

## 支持的报告类型

| 类型 | 说明 | 写作重点 |
|------|------|---------|
| 思政报告 | 思想政治学习报告 | 理论联系实际 + 个人成长体会 |
| 国家安全报告 | 总体国家安全观教育 | 专业分析 + 独立判断 |
| 博雅报告 | 通识教育/博雅教育 | 个人感悟 + 跨学科联想 |
| 活动报告 | 社团/志愿/实践活动 | 细节描写 + 真情实感 |
| 读书报告 | 书籍阅读报告 | 真实阅读体验 + 个人观点 |
| 社会实践报告 | 调研/走访/下乡 | 真实经历 + 深度反思 |

## AI 率检测：四维分析模型

对文本从四个维度评分（每个维度 0-100%，越高越像 AI）：

| 维度（权重） | 检测目标 | 典型信号 |
|------------|---------|---------|
| 词汇特征 (25%) | AI 高频词汇密度 | 此外、值得注意的是、发挥着重要作用、多措并举 |
| 句式结构 (25%) | 句式模板化程度 | 排比连用、总分总结构、句长均匀、结论模板 |
| 逻辑模式 (25%) | 逻辑完美度 | 完美的因果链、无矛盾无犹豫、问题对策一一对应 |
| 内容深度 (25%) | 细节缺失度 | 缺乏具体案例/数据/人称/时间/地点 |

## 文件结构

```
report-writing-suite/
├── SKILL.md                          # Suite 级协调器
├── README.md                         # 本文件
├── LICENSE                           # MIT License
├── requirements.txt                  # Python 依赖
├── .gitignore
├── report-writing-suite.ps1          # Windows PowerShell 启动器
├── install.sh                        # 跨平台安装器
├── .claude-plugin/
│   └── marketplace.json              # Claude Code 插件注册
├── shared/
│   ├── config.json                   # 共享配置
│   └── utils.py                      # 共享工具函数
└── skills/
    ├── ai-detection-skill/           # AI 率检测技能
    │   ├── SKILL.md                  # 技能定义 (<500行)
    │   └── scripts/detect.py         # 四维分析引擎
    ├── ai-reduction-skill/           # 降 AI 改写技能
    │   ├── SKILL.md                  # 技能定义 (<500行)
    │   └── scripts/reduce.py         # 五策略改写引擎
    └── report-writing-skill/         # 报告撰写技能（主技能）
        ├── SKILL.md                  # 技能定义 (<500行)
        ├── scripts/
        │   ├── read_materials.py     # 材料读取器 (PPT/DOCX/PDF/图片)
        │   ├── analyze_style.py      # 文笔风格分析器
        │   ├── generate_report.py    # 报告生成器
        │   └── iterate.py            # 自迭代引擎
        └── references/
            ├── report-types.md       # 各类型报告写作指南
            ├── style-guide.md        # 风格模仿方法论
            └── format-support.md     # 支持的文件格式说明
```

## 支持的平台

| 平台 | 状态 | 安装命令 |
|------|------|---------|
| OpenCode | 原生支持 | `cp -R ./ ~/.config/opencode/skills/report-writing-suite` |
| Claude Code | 支持 | `/plugin install report-writing-suite` |
| Codex CLI | 支持 | `cp -R ./ ~/.agents/skills/report-writing-suite` |
| Gemini CLI | 支持 | `cp -R ./ ~/.gemini/skills/report-writing-suite` |
| Cursor | 支持 | `cp -R ./ .cursor/rules/report-writing-suite` |

## 安装

```bash
# 克隆仓库
git clone https://github.com/leauv121/report-writing-suite.git

# 进入目录
cd report-writing-suite

# 运行跨平台安装器
chmod +x install.sh
./install.sh
```

## 技术要点

- **自迭代闭环**：检测→改写→验证，最多3轮自动迭代，AI 率从 >70% 降至 <35%
- **零 API 依赖**：AI 率检测和改写均为规则引擎 + LLM 指令驱动，不依赖外部付费 API
- **跨格式读取**：自动处理 PPT/DOCX/PDF/图片等材料格式
- **风格模仿**：从参考样本中提取五维风格特征（句长、语气、用词、结构、特色印记）
- **按报告类型定制**：每种报告类型（思政/国安/博雅/活动等）有独立的写作指南和检测标准
- **安全**：不包含任何硬编码密钥，所有操作本地完成

## 贡献

这个项目基于 [Agent Skills Open Standard](https://agentskills.io/specification) 构建。

欢迎提 Issue 和 PR。

## License

MIT © 2026 zyx07523
