#!/usr/bin/env python3
"""
报告生成脚本 — 根据材料要求和风格指引编写报告。

整合材料解析结果和风格分析结果，按报告类型生成初稿。

用法:
    python generate_report.py --materials "data/materials_parsed.json" \
        --style "data/style_profile.json" --output "draft.md"
    python generate_report.py --materials "data/materials_parsed.json" \
        --report-type 思政 --output "draft.md"
"""

import sys
import json
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional


REPORT_TYPES = ["思政", "国安", "博雅", "活动", "通识", "读书", "社会实践"]

REPORT_STRUCTURES = {
    "思政": {
        "title_prefix": "思想政治学习报告",
        "sections": [
            "引言与学习背景",
            "理论学习要点",
            "个人认识与体会",
            "联系实际与反思",
            "今后努力方向",
            "结语",
        ],
        "min_words": 1500,
        "max_words": 3000,
        "focus": "个人成长与理论联系实际",
    },
    "国安": {
        "title_prefix": "国家安全教育报告",
        "sections": [
            "引言",
            "当前安全形势概述",
            "重点领域分析",
            "存在的挑战与风险",
            "应对策略与建议",
            "个人思考与总结",
        ],
        "min_words": 2000,
        "max_words": 4000,
        "focus": "专业分析与独立判断",
    },
    "博雅": {
        "title_prefix": "博雅教育学习报告",
        "sections": [
            "阅读/学习概述",
            "主要内容梳理",
            "核心观点评析",
            "个人感悟与思考",
            "跨学科联想与延伸",
            "总结",
        ],
        "min_words": 1500,
        "max_words": 3000,
        "focus": "个人感悟与跨学科思维",
    },
    "活动": {
        "title_prefix": "活动总结报告",
        "sections": [
            "活动概况",
            "活动过程描述",
            "参与情况与互动",
            "活动成效与亮点",
            "存在的问题与不足",
            "改进建议与总结",
        ],
        "min_words": 1000,
        "max_words": 2000,
        "focus": "细节描写与真情实感",
    },
    "通识": {
        "title_prefix": "通识教育学习报告",
        "sections": [
            "课程/阅读概述",
            "知识要点梳理",
            "核心思想解读",
            "个人思考与启发",
            "实践应用设想",
            "总结与感悟",
        ],
        "min_words": 1200,
        "max_words": 2500,
        "focus": "知识内化与个人见解",
    },
    "读书": {
        "title_prefix": "读书报告",
        "sections": [
            "书籍基本信息",
            "内容概要",
            "主要观点与论证",
            "个人评价与思考",
            "阅读启示与收获",
            "结语",
        ],
        "min_words": 1000,
        "max_words": 2500,
        "focus": "真实阅读体验与个人观点",
    },
    "社会实践": {
        "title_prefix": "社会实践报告",
        "sections": [
            "实践背景与目的",
            "实践过程记录",
            "主要工作与成果",
            "问题分析与反思",
            "收获与成长",
            "总结与展望",
        ],
        "min_words": 1500,
        "max_words": 3000,
        "focus": "真实经历与深度反思",
    },
}


STYLE_GUIDELINES = {
    "anti_ai_phrases": [
        "不要使用：此外、不仅如此、值得注意的是、综上所述、不可否认",
        "不要使用：发挥着重要作用、扮演着重要角色、具有重大意义",
        "不要使用：多措并举、齐抓共管、统筹兼顾、标本兼治",
        "不要连续使用三个以上的排比句",
        "不要使用'首先...其次...最后...'结构",
    ],
    "human_touch": [
        "加入个人经历或观察（至少一处具体事例）",
        "句长要有变化：长句和短句交替使用",
        "适度加入口语化表达（如'说实话''其实''说白了'）",
        "在论述中加入适度的不确定或自我质疑",
        "使用具体的数字、时间、人名、地名增强真实感",
    ],
    "structure_tips": [
        "段落长度不宜完全一致，有的段落3-4句话，有的1-2句话",
        "避免每个段落都以主题句开头",
        "在逻辑严密处故意插入1-2句'跑题'的个人感受",
        "结语不要回到开头的问题——人类写作的结语往往有新发现",
    ],
}


def get_default_style() -> Dict:
    return {
        "tone": "正式但不僵硬",
        "sentence_variation": "句长富于变化",
        "personal_perspective": "适度加入个人视角",
        "specificity": "注重具体案例和细节",
        "anti_patterns": STYLE_GUIDELINES["anti_ai_phrases"],
        "enhancements": STYLE_GUIDELINES["human_touch"],
        "structure": STYLE_GUIDELINES["structure_tips"],
    }


def extract_requirements(materials: Dict) -> Dict:
    req = {
        "report_type": "通用",
        "topic": "未指定主题",
        "word_count": {"min": 1000, "max": 3000},
        "special_requirements": [],
        "source_materials_summary": "",
    }

    all_text = ""
    for f in materials.get("files", []):
        content = f.get("content", "")
        if content:
            all_text += content + "\n"

    req["all_content"] = all_text

    report_type_keywords = {
        "思政": ["思政", "思想", "政治", "教育", "学习心得"],
        "国安": ["国家安全", "国安", "安全观", "安全形势"],
        "博雅": ["博雅", "通识", "博雅教育"],
        "活动": ["活动", "总结", "实践", "志愿", "社团"],
        "读书": ["读书", "书评", "读后感", "读后", "阅读"],
        "社会实践": ["社会实践", "调研", "走访", "下乡"],
    }

    for rtype, keywords in report_type_keywords.items():
        if any(kw in all_text for kw in keywords):
            req["report_type"] = rtype
            break

    topic_patterns = [
        r'主题[：:]\s*(.{2,50}?)(?:[\n，。])',
        r'题目[：:]\s*(.{2,50}?)(?:[\n，。])',
        r'关于(.{2,30}?)的(?:报告|论文|文章)',
        r'撰写.*?关于(.{2,30}?)(?:的|报告)',
    ]
    import re
    for pat in topic_patterns:
        match = re.search(pat, all_text)
        if match:
            req["topic"] = match.group(1).strip()
            break

    word_patterns = [
        r'(\d{3,5})\s*字',
        r'不少于\s*(\d{3,5})\s*字',
        r'至少\s*(\d{3,5})\s*字',
        r'(\d{3,5})\s*字以上',
    ]
    for pat in word_patterns:
        match = re.search(pat, all_text)
        if match:
            count = int(match.group(1))
            req["word_count"] = {"min": count, "max": count * 2}
            break

    if "格式" in all_text or "模板" in all_text:
        req["special_requirements"].append("有格式/模板要求，参见源材料")

    if "引用" in all_text or "参考文献" in all_text or "参考" in all_text:
        req["special_requirements"].append("有引用要求")

    source_files = [f.get("filename", "") for f in materials.get("files", [])]
    req["source_files"] = source_files

    return req


def generate_writing_prompt(
    requirements: Dict,
    style: Dict,
    report_type: str,
) -> str:
    struct = REPORT_STRUCTURES.get(
        report_type, REPORT_STRUCTURES["通识"])

    style_notes = style if style else get_default_style()

    prompt_parts = [
        f"## 报告生成指令\n",
        f"**报告类型**：{report_type}",
        f"**报告主题**：{requirements.get('topic', '未指定')}",
        f"**参考字数**：{struct['min_words']}-{struct['max_words']}字",
        f"**写作重心**：{struct['focus']}\n",
        "### 报告结构",
    ]

    for i, section in enumerate(struct["sections"], 1):
        prompt_parts.append(f"{i}. {section}")

    prompt_parts.append(f"\n### 素材内容\n")
    prompt_parts.append(requirements.get("all_content", "无素材")[:5000])

    prompt_parts.append(f"\n### 写作风格要求\n")

    if isinstance(style_notes.get("tone"), dict):
        prompt_parts.append(f"- 语域：{style_notes['tone'].get('register', '正式')}")
    else:
        prompt_parts.append(f"- 整体风格：{style_notes.get('tone', '正式但不僵硬')}")

    prompt_parts.append(f"- 句式：{style_notes.get('sentence_variation', '句长富于变化')}")

    prompt_parts.append(f"\n### 核心要求\n")

    for tip in style_notes.get("anti_patterns", STYLE_GUIDELINES["anti_ai_phrases"]):
        prompt_parts.append(f"- {tip}")

    prompt_parts.append("")
    for tip in style_notes.get("enhancements", STYLE_GUIDELINES["human_touch"]):
        prompt_parts.append(f"- {tip}")

    return '\n'.join(prompt_parts)


def generate_skeleton(requirements: Dict, report_type: str) -> str:
    struct = REPORT_STRUCTURES.get(report_type, REPORT_STRUCTURES["通识"])
    topic = requirements.get("topic", "未指定主题")

    lines = [
        f"# {struct['title_prefix']}：{topic}",
        "",
        f"> 生成时间：{datetime.now().strftime('%Y年%m月%d日')}",
        f"> 报告类型：{report_type}",
        f"> 状态：初稿（待AI检测与修订）",
        "",
        "---",
        "",
    ]

    for section in struct["sections"]:
        lines.append(f"## {section}")
        lines.append("")
        lines.append("（待撰写）")
        lines.append("")

    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="根据材料要求和风格指引生成报告初稿",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="示例:\n"
               "  python generate_report.py -m data/materials.json -s data/style.json\n"
               "  python generate_report.py -m data/materials.json -r 思政"
    )
    parser.add_argument('--materials', '-m', type=str, required=True,
                        help='材料解析结果JSON文件')
    parser.add_argument('--style', '-s', type=str, default=None,
                        help='风格分析结果JSON文件（可选）')
    parser.add_argument('--report-type', '-r', type=str, default=None,
                        choices=REPORT_TYPES, help='报告类型（覆盖自动检测）')
    parser.add_argument('--output', '-o', type=str, default='draft.md',
                        help='输出文件路径')

    args = parser.parse_args()

    materials_path = Path(args.materials)
    if not materials_path.exists():
        print(json.dumps({"error": f"材料文件不存在: {args.materials}"},
                         ensure_ascii=False), file=sys.stderr)
        sys.exit(1)

    materials = json.loads(materials_path.read_text(encoding='utf-8'))
    requirements = extract_requirements(materials)

    if args.report_type:
        requirements["report_type"] = args.report_type

    report_type = requirements["report_type"]

    style = None
    if args.style:
        style_path = Path(args.style)
        if style_path.exists():
            style = json.loads(style_path.read_text(encoding='utf-8'))
    else:
        style = get_default_style()

    prompt = generate_writing_prompt(requirements, style, report_type)
    skeleton = generate_skeleton(requirements, report_type)

    output = {
        "prompt": prompt,
        "skeleton": skeleton,
        "requirements": requirements,
        "report_type": report_type,
        "style_available": style is not None,
        "generation_instructions": (
            "请根据上述 prompt 中的指令生成报告内容。"
            "报告将填充到 skeleton 的对应章节中。"
            "生成后请保存为 markdown 文件，然后运行 AI检测+降AI 迭代流程。"
        ),
        "next_step": "python scripts/iterate.py --input <draft.md> --output 成品/",
    }

    json_output = json.dumps(output, ensure_ascii=False, indent=2)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        json_path = output_path.with_suffix('.json')
        json_path.write_text(json_output, encoding='utf-8')

        skeleton_path = output_path.with_suffix('.skel.md')
        skeleton_path.write_text(skeleton, encoding='utf-8')
        print(f"骨架已保存: {skeleton_path}")

        prompt_path = output_path.with_suffix('.prompt.md')
        prompt_path.write_text(prompt, encoding='utf-8')
        print(f"生成指令已保存: {prompt_path}")

        print(f"报告要求解析完成: {json_path}")
    else:
        print(json_output)


if __name__ == "__main__":
    main()
