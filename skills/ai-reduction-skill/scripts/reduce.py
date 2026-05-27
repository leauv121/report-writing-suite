#!/usr/bin/env python3
"""
AI降重脚本 — 对AI生成文本进行改写以降低AI检测率。

根据检测报告中的问题标记，应用对应策略进行改写，
支持逐段改写、全文重写和批量处理。

用法:
    python reduce.py --input "text.txt" --output "rewritten.txt"
    python reduce.py --text "要改写的文本" --strategies vocabulary,sentence
    python reduce.py --input "text.txt" --detection-report "detect_result.json" --output "rewritten.txt"
"""

import sys
import json
import re
import argparse
import random
from pathlib import Path
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


STRATEGIES = ["vocabulary", "sentence", "logic", "content", "all"]
REPORT_TYPES = ["思政", "国安", "博雅", "活动", "通识", "读书", "社会实践", "通用"]


AI_TO_HUMAN_WORDS = {
    "此外": ["另外", "还有", "顺便一提", "说起来"],
    "不仅如此": ["更关键的是", "还有一点", "另外"],
    "需要注意的是": ["得说一句", "不过要注意", "有一点值得提"],
    "值得注意的是": ["有意思的是", "挺有意思的是", "有个现象值得关注"],
    "综上所述": ["总的来看", "说到底", "回过头来看", "总结下来"],
    "不可否认": ["确实", "得承认", "说句实话"],
    "毋庸置疑": ["毫无疑问", "不用多说", "显然"],
    "发挥着重要作用": ["确实挺重要", "起的作用不小", "还挺关键的"],
    "扮演着重要角色": ["位置很重要", "承担了不少", "有相当分量"],
    "具有重大意义": ["意义不小", "影响挺大", "很关键"],
    "奠定了坚实基础": ["打下了好底子", "基础打得不错", "底子打得牢"],
    "多措并举": ["多方面一起做", "几种办法一起用", "从几个方面同时推进"],
    "统筹兼顾": ["方方面面都要照顾到", "综合来考虑", "几个方面都要顾"],
    "标本兼治": ["既要解决表面问题也要根除", "治标也要治本", "短期长期一起抓"],
    "全面推进": ["各个方面都在推", "全线推进", "方方面面都在做"],
    "至关重要": ["很关键", "非常重要", "至关重要（确实很重要）"],
    "不可或缺": ["少了它不行", "缺了它哪行", "必不可少"],
    "深远的": ["影响很大", "会持续很久的影响", "很长远"],
}


def apply_vocabulary_strategy(text: str) -> str:
    result = text
    for ai_word, human_options in AI_TO_HUMAN_WORDS.items():
        if ai_word in result:
            replacement = random.choice(human_options)
            result = result.replace(ai_word, replacement)
    return result


def break_template_sentences(text: str) -> str:
    lines = text.split('\n')
    result_lines = []
    for line in lines:
        line = re.sub(r'(首先)(.{2,20}?)(；)(其次)(.{2,20}?)(；)(最后)(.{2,20}?)(。)?',
                      r'先说\2。\4\5。\7\8。', line)

        line = re.sub(r'(第一)(.{2,20}?)(；)(第二)(.{2,20}?)(；)(第三)(.{2,20}?)(。)?',
                      r'\1点，\2。第\4点，\5。第\7点，\8。', line)

        line = re.sub(r'(一是)(.{2,20}?)(；)(二是)(.{2,20}?)(；)(三是)(.{2,20}?)(。)?',
                      r'头一个，\2。再一个，\5。还有一个，\8。', line)

        result_lines.append(line)
    return '\n'.join(result_lines)


def add_variation(text: str) -> str:
    sentences = re.split(r'(?<=[。！？；])', text)
    if len(sentences) < 3:
        return text

    result = list(sentences)
    for i in range(len(result)):
        if random.random() < 0.15 and not result[i].startswith(('但', '可', '不', '也', '还')):
            result[i] = result[i].strip()
            if result[i] and len(result[i]) > 5:
                prefix = random.choice(["说白了，", "其实吧，", "讲真，", ""])
                result[i] = prefix + result[i]
    return ''.join(result)


def inject_personal_voice(text: str) -> str:
    personal_phrases = [
        "我觉得", "我的理解是", "说实话",
        "我这边的感受是", "从我的角度来看",
        "按照我的观察", "我个人觉得",
    ]
    paragraphs = text.split('\n\n')
    result = []
    for i, para in enumerate(paragraphs):
        para = para.strip()
        if para and len(para) > 50 and random.random() < 0.2:
            injection = random.choice(personal_phrases)
            mid = len(para) // 2
            idx = para.find('，', mid)
            if idx > 0:
                para = para[:idx+1] + injection + "，" + para[idx+1:]
            else:
                para = injection + "，" + para
        result.append(para)
    return '\n\n'.join(result)


def inject_uncertainty(text: str) -> str:
    uncertainty_phrases = [
        "当然，这一点也未必就板上钉钉。",
        "不过话说回来，这个结论也不是绝对的。",
        "但反过来说，也有不同的看法。",
        "当然，这里面的因果关系可能没有这么简单。",
        "说实话，我对这一点也不是特别有把握。",
    ]
    paragraphs = text.split('\n\n')
    result = []
    for i, para in enumerate(paragraphs):
        result.append(para)
        if para.strip() and len(para) > 80 and random.random() < 0.15:
            result.append(random.choice(uncertainty_phrases))
    return '\n\n'.join(result)


def apply_sentence_strategy(text: str) -> str:
    text = break_template_sentences(text)
    text = add_variation(text)
    return text


def apply_logic_strategy(text: str) -> str:
    text = inject_uncertainty(text)
    return text


def apply_content_strategy(text: str) -> str:
    text = inject_personal_voice(text)
    return text


def rewrite_text(text: str, strategies: List[str], report_type: str = "通用") -> Dict:
    original = text
    applied = []

    if "vocabulary" in strategies or "all" in strategies:
        text = apply_vocabulary_strategy(text)
        applied.append("vocabulary")

    if "sentence" in strategies or "all" in strategies:
        text = apply_sentence_strategy(text)
        applied.append("sentence")

    if "logic" in strategies or "all" in strategies:
        text = apply_logic_strategy(text)
        applied.append("logic")

    if "content" in strategies or "all" in strategies:
        text = apply_content_strategy(text)
        applied.append("content")

    changed = text != original

    return {
        "rewritten_text": text,
        "strategies_applied": applied,
        "changed": changed,
        "original_length": len(original),
        "rewritten_length": len(text),
        "report_type": report_type,
    }


def rewrite_from_detection_report(
    text: str, detection_report: Dict, report_type: str
) -> Dict:
    strategies_to_apply = set()

    dim_summary = detection_report.get("dimension_summary", {})
    for dim_name, dim_data in dim_summary.items():
        if dim_data.get("risk") in ("high", "critical"):
            mapping = {
                "vocabulary": "vocabulary",
                "sentence_structure": "sentence",
                "logic_pattern": "logic",
                "content_depth": "content",
            }
            strategy = mapping.get(dim_name)
            if strategy:
                strategies_to_apply.add(strategy)

    high_risk = set(detection_report.get("high_risk_paragraphs", []))

    paragraphs = re.split(r'\n\s*\n', text.strip())
    rewritten_paragraphs = []
    details = []

    for i, para in enumerate(paragraphs, 1):
        para = para.strip()
        if not para:
            continue

        if i in high_risk:
            result = rewrite_text(para, list(strategies_to_apply), report_type)
            rewritten_paragraphs.append(result["rewritten_text"])
            details.append({
                "paragraph_id": i,
                "rewritten": result["changed"],
                "strategies_used": result["strategies_applied"],
                "length_change": result["rewritten_length"] - result["original_length"],
            })
        else:
            rewritten_paragraphs.append(para)
            details.append({
                "paragraph_id": i,
                "rewritten": False,
                "strategies_used": [],
                "length_change": 0,
            })

    return {
        "rewritten_text": '\n\n'.join(rewritten_paragraphs),
        "strategies_applied": list(strategies_to_apply),
        "paragraph_details": details,
        "rewritten_count": sum(1 for d in details if d["rewritten"]),
        "total_count": len(details),
    }


def main():
    parser = argparse.ArgumentParser(
        description="AI降重 — 改写文本降低AI检测率",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="示例:\n"
               "  python reduce.py --input text.txt --output rewritten.txt\n"
               "  python reduce.py --text '文本...' --strategies vocabulary,sentence\n"
               "  python reduce.py --input text.txt --detection-report result.json --output rewritten.txt"
    )
    parser.add_argument('--input', type=str, help='输入文本文件路径')
    parser.add_argument('--text', type=str, help='直接输入文本内容')
    parser.add_argument('--strategies', type=str, default='all',
                        help='改写策略，逗号分隔: vocabulary,sentence,logic,content,all')
    parser.add_argument('--detection-report', type=str, help='AI检测报告JSON文件')
    parser.add_argument('--report-type', type=str, default='通用',
                        choices=REPORT_TYPES, help='报告类型')
    parser.add_argument('--output', type=str, default=None, help='输出文件路径')

    args = parser.parse_args()

    if args.input:
        input_path = Path(args.input)
        if not input_path.exists():
            print(json.dumps({"error": f"文件不存在: {args.input}"}, ensure_ascii=False),
                  file=sys.stderr)
            sys.exit(1)
        text = input_path.read_text(encoding='utf-8')
    elif args.text:
        text = args.text
    else:
        parser.print_help()
        sys.exit(1)

    report_type = args.report_type if args.report_type else "通用"

    strategies = [s.strip() for s in args.strategies.split(",")]

    if args.detection_report:
        report_path = Path(args.detection_report)
        if not report_path.exists():
            print(json.dumps({"error": f"检测报告不存在: {args.detection_report}"},
                             ensure_ascii=False), file=sys.stderr)
            sys.exit(1)
        detection_report = json.loads(report_path.read_text(encoding='utf-8'))
        report_type_from_detection = detection_report.get("report_type", "通用")
        result = rewrite_from_detection_report(text, detection_report, report_type_from_detection)
    else:
        result = rewrite_text(text, strategies, report_type)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if "rewritten_text" in result:
            rewritten_text = result.pop("rewritten_text")
            output_path.write_text(rewritten_text, encoding='utf-8')
            print(f"改写文本已保存到: {args.output}")

            json_path = output_path.with_suffix('.json')
            json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2),
                                 encoding='utf-8')
            print(f"改写详情已保存到: {json_path}")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
