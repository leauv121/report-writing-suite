#!/usr/bin/env python3
"""
AI检测脚本 — 对文本进行AI生成概率的多维度分析。

通过对词汇特征、句式结构、逻辑模式和内容深度四个维度的分析，
判断文本的AI生成概率，标记高风险段落和具体问题。

用法:
    python detect.py --input "text.txt" --output "result.json"
    python detect.py --text "要检测的文本内容" --output "result.json"
    python detect.py --input "text.txt" --report-type 思政 --output "result.json"

输出:
    JSON格式的检测报告，包含段落级和全文级的评分、风险标记和改进建议。
"""

import sys
import json
import re
import argparse
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Tuple


REPORT_TYPES = ["思政", "国安", "博雅", "活动", "通识", "读书", "社会实践", "通用"]


AI_TRANSITION_WORDS = [
    "此外", "另外", "不仅如此", "需要指出的是", "值得注意的是",
    "综上所述", "不可否认", "毋庸置疑", "显而易见", "众所周知",
    "从某种程度上说", "换句话说", "换言之", "与此同时",
    "首先", "其次", "再次", "最后", "第一", "第二", "第三",
    "一方面", "另一方面",
]

AI_ADJECTIVES = [
    "重要的", "关键的", "显著的", "不可或缺的", "至关重要的",
    "深远的", "根本的", "本质的", "核心的", "基础的",
]

AI_VERB_PATTERNS = [
    "发挥着重要作用", "扮演着重要角色", "体现出重要价值",
    "具有重大意义", "产生深远影响", "提供了有力支撑",
    "奠定了坚实基础", "开辟了新路径", "提供了新思路",
]

AI_FOUR_CHAR = [
    "多措并举", "齐抓共管", "统筹兼顾", "标本兼治", "综合治理",
    "全面推进", "持续深化改革", "不断完善", "着力加强",
    "大力推动", "积极引导", "加快构建", "深入实施",
]

AI_CONCLUSION_PATTERNS = [
    "总之", "总而言之", "综上所述", "通过以上分析",
    "基于上述讨论", "本文从", "展望未来", "我们有理由相信",
]

TYPE_SPECIFIC_PATTERNS = {
    "思政": [
        "以.+为指导", "坚持.+原则", "贯彻.+精神", "落实.+要求",
        "不忘初心", "牢记使命", "坚定理想信念", "增强四个意识",
        "坚定四个自信", "做到两个维护",
    ],
    "国安": [
        "总体国家安全观", "维护国家安全", "国家安全形势",
        "传统安全威胁", "非传统安全威胁",
    ],
    "通用": [],
}


def split_paragraphs(text: str) -> List[str]:
    paragraphs = re.split(r'\n\s*\n', text.strip())
    return [p.strip() for p in paragraphs if len(p.strip()) >= 20]


def count_patterns(text: str, patterns: List[str]) -> int:
    count = 0
    for pattern in patterns:
        count += len(re.findall(re.escape(pattern), text))
    return count


def calc_sentence_variance(text: str) -> float:
    sentences = re.split(r'[。！？；]', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) >= 2]
    if len(sentences) < 2:
        return 0.0
    lengths = [len(s) for s in sentences]
    mean_len = sum(lengths) / len(lengths)
    variance = sum((l - mean_len) ** 2 for l in lengths) / len(lengths)
    return variance


def detect_parallel_structure(text: str) -> int:
    patterns = [
        r'(要.{2,10}?)(?:，|。)(要.{2,10}?)(?:，|。)(要.{2,10}?)',
        r'(一是.{2,20}?)(?:；|。|，)(二是.{2,20}?)(?:；|。|，)(三是)',
        r'(第一.{2,20}?)(?:。|；)(第二.{2,20}?)(?:。|；)(第三)',
    ]
    count = 0
    for p in patterns:
        count += len(re.findall(p, text))
    return count


def detect_template_structure(text: str) -> int:
    score = 0
    if re.search(r'问题|挑战|困境|不足', text) and re.search(r'对策|建议|措施|方案|路径', text):
        score += 1
    if re.search(r'引言|前言|背景', text) and re.search(r'结语|总结|展望', text):
        score += 1
    return score


def detect_personal_perspective(text: str) -> int:
    patterns = [
        r'我(?:认为|觉得|觉得|的理解|看来|观察|发现|注意到)',
        r'在我看来', r'说实话', r'老实说', r'说实话',
        r'(?:记得|想起|回忆)(?:有一次|当初|以前|小时候)',
    ]
    count = 0
    for p in patterns:
        count += len(re.findall(p, text))
    return count


def detect_specific_details(text: str) -> int:
    date_pattern = r'\d{4}年\d{1,2}月|\d{4}-\d{2}-\d{2}'
    place_pattern = r'(?:在|位于|来自|前往)(?:[\u4e00-\u9fa5]{2,8}(?:市|省|区|县|村|镇|街道))'
    name_pattern = r'(?:[A-Z][a-z]+ [A-Z][a-z]+|[\u4e00-\u9fa5]{2,4}(?:教授|博士|主任|局长|经理|同学|老师))'
    number_pattern = r'\d+(?:\.\d+)?%|\d+(?:\.\d+)?(?:万|亿|千|百)'
    details = 0
    details += len(re.findall(date_pattern, text))
    details += len(re.findall(place_pattern, text))
    details += len(re.findall(name_pattern, text))
    details += len(re.findall(number_pattern, text))
    return details


def analyze_vocabulary(text: str, report_type: str) -> Dict:
    total_chars = max(len(text.replace('\n', '').replace(' ', '')), 1)
    transition_count = count_patterns(text, AI_TRANSITION_WORDS)
    adjective_count = count_patterns(text, AI_ADJECTIVES)
    verb_pattern_count = count_patterns(text, AI_VERB_PATTERNS)
    four_char_count = count_patterns(text, AI_FOUR_CHAR)
    type_specific = TYPE_SPECIFIC_PATTERNS.get(report_type, [])
    type_specific_count = count_patterns(text, type_specific)

    density = (transition_count + adjective_count + verb_pattern_count +
               four_char_count + type_specific_count) / (total_chars / 100)

    score = min(100, density * 12)

    if score > 80:
        risk = "critical"
    elif score > 55:
        risk = "high"
    elif score > 30:
        risk = "medium"
    else:
        risk = "low"

    return {
        "score": round(score, 1),
        "risk": risk,
        "details": {
            "transition_words": transition_count,
            "ai_adjectives": adjective_count,
            "verb_patterns": verb_pattern_count,
            "four_char_phrases": four_char_count,
            "type_specific_patterns": type_specific_count,
        }
    }


def analyze_sentence_structure(text: str) -> Dict:
    variance = calc_sentence_variance(text)
    parallel_count = detect_parallel_structure(text)
    template_count = detect_template_structure(text)
    conclusion_count = count_patterns(text, AI_CONCLUSION_PATTERNS)

    uniform_penalty = max(0, 60 - variance * 0.8)
    parallel_score = min(30, parallel_count * 10)
    template_score = min(25, template_count * 12)
    conclusion_score = min(15, conclusion_count * 5)

    score = min(100, uniform_penalty + parallel_score + template_score + conclusion_score)

    if score > 80:
        risk = "critical"
    elif score > 55:
        risk = "high"
    elif score > 30:
        risk = "medium"
    else:
        risk = "low"

    return {
        "score": round(score, 1),
        "risk": risk,
        "details": {
            "sentence_length_variance": round(variance, 1),
            "parallel_structures": parallel_count,
            "template_structures": template_count,
            "conclusion_patterns": conclusion_count,
        }
    }


def analyze_logic_pattern(text: str) -> Dict:
    cause_effect_pairs = len(re.findall(
        r'(?:因为|由于|之所以).{2,30}?(?:所以|因此|于是|导致|从而|使得)', text))

    question_answer_pairs = 0
    questions = re.findall(r'(?:问题|挑战|困境|不足|短板).{2,30}?(?:？|\?)', text)
    answers = re.findall(r'(?:对策|建议|措施|方案|路径|解决).{2,30}?(?:。|；)', text)
    question_answer_pairs = min(len(questions), len(answers))

    uncertainty = len(re.findall(
        r'(?:可能|或许|未必|不一定|有待|尚需|仍需|值得)'
        r'(?:讨论|研究|商榷|探讨|观察|验证)', text))

    perfect_structure_score = max(0, 60 - uncertainty * 8)
    cause_effect_score = min(20, cause_effect_pairs * 4)
    qa_score = min(20, question_answer_pairs * 5)

    score = min(100, perfect_structure_score + cause_effect_score + qa_score)

    if score > 80:
        risk = "critical"
    elif score > 55:
        risk = "high"
    elif score > 30:
        risk = "medium"
    else:
        risk = "low"

    return {
        "score": round(score, 1),
        "risk": risk,
        "details": {
            "cause_effect_pairs": cause_effect_pairs,
            "question_answer_pairs": question_answer_pairs,
            "uncertainty_expressions": uncertainty,
        }
    }


def analyze_content_depth(text: str) -> Dict:
    total_chars = max(len(text), 1)
    details = detect_specific_details(text)
    perspective = detect_personal_perspective(text)

    paragraphs = split_paragraphs(text)
    total_paragraphs = max(len(paragraphs), 1)

    detail_density = details / max(total_paragraphs, 1)
    perspective_density = perspective / max(total_paragraphs, 1)

    detail_score = max(0, 70 - detail_density * 15)
    perspective_score = max(0, 30 - perspective_density * 10)

    score = min(100, detail_score + perspective_score)

    if score > 80:
        risk = "critical"
    elif score > 55:
        risk = "high"
    elif score > 30:
        risk = "medium"
    else:
        risk = "low"

    return {
        "score": round(score, 1),
        "risk": risk,
        "details": {
            "specific_details": details,
            "personal_expressions": perspective,
            "paragraph_count": total_paragraphs,
        }
    }


def determine_overall_risk(probability: float) -> str:
    if probability > 80:
        return "critical"
    elif probability > 55:
        return "high"
    elif probability > 30:
        return "medium"
    return "low"


def analyze_paragraph(paragraph: str, para_id: int, report_type: str, chars: int) -> Dict:
    if chars < 50:
        return {
            "paragraph_id": para_id,
            "text_preview": paragraph[:20] + "...",
            "note": "文本过短，检测结果仅供参考",
            "overall_ai_probability": 50.0,
            "risk_level": "medium",
            "scores": {},
            "flagged_items": [],
        }

    vocab = analyze_vocabulary(paragraph, report_type)
    sent = analyze_sentence_structure(paragraph)
    logic = analyze_logic_pattern(paragraph)
    content = analyze_content_depth(paragraph)

    overall = (
        vocab["score"] * 0.25 +
        sent["score"] * 0.25 +
        logic["score"] * 0.25 +
        content["score"] * 0.25
    )

    flagged = []
    if vocab["score"] > 50:
        flagged.append({
            "type": "ai_vocabulary",
            "score": vocab["score"],
            "detail": f"AI高频词汇密度偏高（{vocab['score']}%）"
        })
    if sent["score"] > 50:
        flagged.append({
            "type": "template_sentence",
            "score": sent["score"],
            "detail": f"句式模板化程度偏高（{sent['score']}%）"
        })
    if logic["score"] > 50:
        flagged.append({
            "type": "perfect_logic",
            "score": logic["score"],
            "detail": f"逻辑过于完美无瑕（{logic['score']}%）"
        })
    if content["score"] > 50:
        flagged.append({
            "type": "shallow_content",
            "score": content["score"],
            "detail": f"内容缺乏具体细节和个人视角（{content['score']}%）"
        })

    suggestions = []
    if vocab["score"] > 50:
        suggestions.append("减少'此外''值得注意的是'等AI标志性过渡词")
    if sent["score"] > 50:
        suggestions.append("打破句式模板，增加句长变化")
    if logic["score"] > 50:
        suggestions.append("加入适度的不确定表达和个人质疑")
    if content["score"] > 50:
        suggestions.append("增加具体的时间、地点、人物等细节，加入个人观察")

    return {
        "paragraph_id": para_id,
        "text_preview": paragraph[:40] + ("..." if len(paragraph) > 40 else ""),
        "scores": {
            "vocabulary": vocab["score"],
            "sentence_structure": sent["score"],
            "logic_pattern": logic["score"],
            "content_depth": content["score"],
        },
        "overall_ai_probability": round(overall, 1),
        "risk_level": determine_overall_risk(overall),
        "flagged_items": flagged,
        "suggestions": suggestions,
    }


def analyze_text(text: str, report_type: str = "通用") -> Dict:
    paragraphs = split_paragraphs(text)
    if not paragraphs:
        return {"error": "未检测到有效段落（每段至少20字）"}

    paragraph_results = []
    for i, para in enumerate(paragraphs, 1):
        result = analyze_paragraph(para, i, report_type, len(para))
        paragraph_results.append(result)

    valid_results = [r for r in paragraph_results if "scores" in r]
    if not valid_results:
        return {"error": "所有段落过短，无法进行有效检测"}

    avg_probability = sum(r["overall_ai_probability"] for r in valid_results) / len(valid_results)
    high_risk_paragraphs = [
        r["paragraph_id"] for r in valid_results
        if r["risk_level"] in ("high", "critical")
    ]

    vocab_avg = sum(r["scores"]["vocabulary"] for r in valid_results) / len(valid_results)
    sent_avg = sum(r["scores"]["sentence_structure"] for r in valid_results) / len(valid_results)
    logic_avg = sum(r["scores"]["logic_pattern"] for r in valid_results) / len(valid_results)
    content_avg = sum(r["scores"]["content_depth"] for r in valid_results) / len(valid_results)

    def dim_risk(score):
        if score > 80: return "critical"
        if score > 55: return "high"
        if score > 30: return "medium"
        return "low"

    issues = []
    if content_avg > 50:
        issues.append(f"内容缺乏具体案例和数据支撑（{content_avg:.0f}%）")
    if sent_avg > 50:
        issues.append(f"句式结构过于模板化（{sent_avg:.0f}%）")
    if vocab_avg > 50:
        issues.append(f"AI高频词汇使用过多（{vocab_avg:.0f}%）")
    if logic_avg > 50:
        issues.append(f"逻辑过于完美，缺乏人类写作的自然跳跃（{logic_avg:.0f}%）")

    recommendations = []
    if high_risk_paragraphs:
        recommendations.append(
            f"重点关注第{'、'.join(map(str, high_risk_paragraphs))}段，"
            f"建议使用降AI改写"
        )
    if content_avg > 50:
        recommendations.append("增加个人观察和具体案例来丰富内容深度")
    if vocab_avg > 50:
        recommendations.append("减少AI标志性用语，改用更自然的表达")
    if sent_avg > 50:
        recommendations.append("打破'问题-分析-对策'的僵硬结构，加入更多个人思考")

    return {
        "analysis_type": "ai_detection",
        "report_type": report_type,
        "overall_ai_probability": round(avg_probability, 1),
        "risk_level": determine_overall_risk(avg_probability),
        "paragraph_count": len(paragraph_results),
        "high_risk_paragraphs": high_risk_paragraphs,
        "dimension_summary": {
            "vocabulary": {"avg": round(vocab_avg, 1), "risk": dim_risk(vocab_avg)},
            "sentence_structure": {"avg": round(sent_avg, 1), "risk": dim_risk(sent_avg)},
            "logic_pattern": {"avg": round(logic_avg, 1), "risk": dim_risk(logic_avg)},
            "content_depth": {"avg": round(content_avg, 1), "risk": dim_risk(content_avg)},
        },
        "top_issues": issues if issues else ["未发现明显AI写作痕迹"],
        "recommendations": recommendations,
        "paragraph_details": paragraph_results,
    }


def main():
    parser = argparse.ArgumentParser(
        description="AI检测 — 分析文本的AI生成概率",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="示例:\n"
               "  python detect.py --input report.txt\n"
               "  python detect.py --text '一段文字...' --report-type 思政\n"
               "  python detect.py --input report.txt --report-type 国安 --output result.json"
    )
    parser.add_argument('--input', type=str, help='输入文本文件路径')
    parser.add_argument('--text', type=str, help='直接输入文本内容')
    parser.add_argument('--report-type', type=str, default='通用',
                        choices=REPORT_TYPES, help='报告类型')
    parser.add_argument('--output', type=str, default=None, help='输出JSON文件路径')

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

    result = analyze_text(text, args.report_type)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2),
                               encoding='utf-8')
        print(f"检测结果已保存到: {args.output}")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
