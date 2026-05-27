#!/usr/bin/env python3
"""
文笔风格分析脚本 — 从用户提供的文笔参考样本中提取语言风格特征。

分析词汇偏好、句式特征、语气风格、结构习惯和特色表达五个维度，
生成风格指引文件供报告生成时使用。

用法:
    python analyze_style.py --input "文笔参考/" --output "data/style_profile.json"
"""

import sys
import json
import re
import argparse
from pathlib import Path
from collections import Counter
from typing import Dict, List, Any


def split_sentences(text: str) -> List[str]:
    raw = re.split(r'[。！？；\n]', text)
    return [s.strip() for s in raw if len(s.strip()) >= 2]


def split_words(text: str) -> List[str]:
    return [w for w in re.findall(r'[\u4e00-\u9fa5]+', text)]


def analyze_style(text: str) -> Dict[str, Any]:
    sentences = split_sentences(text)
    words = split_words(text)

    if not sentences:
        return {"error": "没有检测到有效的句子"}

    total_chars = len(text.replace('\n', '').replace(' ', ''))
    sent_lengths = [len(s) for s in sentences]
    avg_sent_len = sum(sent_lengths) / len(sent_lengths) if sent_lengths else 0
    sent_var = sum((l - avg_sent_len) ** 2 for l in sent_lengths) / len(sent_lengths) if sent_lengths else 0

    formal_markers = len(re.findall(
        r'(?:应当|必须|需要|应该|务必|切记|注意|强调|指出|表明|显示|证明)', text))
    informal_markers = len(re.findall(
        r'(?:吧|啊|呢|哦|嘛|呗|啦|哈|哇|嗯|哎|嗨)', text))

    if informal_markers > formal_markers:
        tone = "口语化"
    elif formal_markers > informal_markers * 3:
        tone = "正式/书面化"
    elif formal_markers > informal_markers:
        tone = "偏正式"
    else:
        tone = "中性"

    first_person = len(re.findall(r'我(?:们|认为|觉得|发现|看到|来)', text))
    objective_markers = len(re.findall(
        r'(?:数据显示|研究表明|据统计|调查发现|结果|实验|分析)', text))

    if first_person > objective_markers * 2:
        subjectivity = "主观/个人视角主导"
    elif objective_markers > first_person * 2:
        subjectivity = "客观/数据驱动"
    else:
        subjectivity = "主客观均衡"

    emotive_words = len(re.findall(
        r'(?:令人|感到|觉得|感觉|激动|失望|振奋|遗憾|欣喜|担忧|震惊)', text))
    if emotive_words > total_chars * 0.005:
        emotional_intensity = "高"
    elif emotive_words > total_chars * 0.002:
        emotional_intensity = "中"
    else:
        emotional_intensity = "低"

    paragraph_starts = re.findall(
        r'(?:^|\n\n)(.{1,20})(?:，|。|！|？|\n)', text, re.MULTILINE)
    common_starts = Counter(paragraph_starts).most_common(5)

    quote_pattern = r'([「『《"\'][^」』》"\']*[」』》"\'""])|(?:——.{2,30}?(?:，|。))'
    quotes = re.findall(quote_pattern, text)
    quote_count = len(quotes)

    four_char_count = sum(1 for w in words if len(w) == 4)

    rhetorical_questions = len(re.findall(r'[^，。]*？', text))
    exclamations = len(re.findall(r'！', text))

    return {
        "text_stats": {
            "total_chars": total_chars,
            "total_sentences": len(sentences),
            "total_words": len(words),
            "unique_words": len(set(words)),
        },
        "sentence_features": {
            "average_length": round(avg_sent_len, 1),
            "length_variance": round(sent_var, 1),
            "min_length": min(sent_lengths) if sent_lengths else 0,
            "max_length": max(sent_lengths) if sent_lengths else 0,
            "interpretation": _interpret_sentence_style(avg_sent_len, sent_var),
        },
        "tone_style": {
            "register": tone,
            "subjectivity": subjectivity,
            "emotional_intensity": emotional_intensity,
            "formality_score": round(formal_markers / max(total_chars / 100, 1), 2),
            "conversational_score": round(informal_markers / max(total_chars / 100, 1), 2),
        },
        "structural_habits": {
            "paragraph_opening_preferences": [
                {"phrase": p[0].strip(), "count": p[1]} for p in common_starts[:5]
            ],
            "quote_frequency": quote_count,
            "rhetorical_questions": rhetorical_questions,
            "exclamations": exclamations,
            "four_char_phrase_density": round(
                four_char_count / max(len(words), 1) * 100, 1),
        },
        "vocabulary_preferences": _extract_vocab_prefs(words, text),
    }


def _interpret_sentence_style(avg_len: float, variance: float) -> str:
    if variance < 30:
        variation = "句长非常均匀"
    elif variance < 60:
        variation = "句长有一定变化"
    elif variance < 120:
        variation = "句长变化丰富"
    else:
        variation = "句长变化极大"

    if avg_len < 15:
        length_desc = "偏好短句"
    elif avg_len < 30:
        length_desc = "中等句长"
    elif avg_len < 50:
        length_desc = "偏好长句"
    else:
        length_desc = "超长句"

    return f"{length_desc}，{variation}"


def _extract_vocab_prefs(words: List[str], text: str) -> Dict:
    word_freq = Counter(words)
    top_words = word_freq.most_common(30)

    noun_pattern = r'[\u4e00-\u9fa5]{2,4}(?:的[\u4e00-\u9fa5]{2,6})?'
    adjective_pattern = r'(?:非常|很|极其|十分|相当|挺)[\u4e00-\u9fa5]{2,4}'

    nouns = re.findall(noun_pattern, text)
    adjectives = re.findall(adjective_pattern, text)

    return {
        "top_words": [{"word": w, "count": c} for w, c in top_words[:20]],
        "noun_phrase_examples": list(set(nouns))[:10],
        "adjective_phrase_examples": list(set(adjectives))[:10],
        "writing_style_hints": _generate_style_hints(words, text),
    }


def _generate_style_hints(words: List[str], text: str) -> List[str]:
    hints = []
    word_freq = Counter(words)
    top = [w for w, _ in word_freq.most_common(20)]

    if any('我' in t for t in top):
        hints.append("作者习惯用第一人称，写作时保持'我'的在场感")
    else:
        hints.append("作者回避第一人称，写作时减少'我'的使用")

    four_char_ratio = sum(1 for w in words if len(w) == 4) / max(len(words), 1)
    if four_char_ratio > 0.15:
        hints.append("作者常用四字短语，可适度使用成语和四字结构")
    elif four_char_ratio < 0.05:
        hints.append("作者较少使用四字短语，行文偏口语化或散文化")

    comma_density = text.count('，') / max(len(text), 1) * 100
    if comma_density > 3:
        hints.append("长句多逗号分隔，注意保持句内停顿节奏")
    elif comma_density < 1.5:
        hints.append("短句为主，逗号使用较克制")

    return hints


def scan_directory(directory: Path) -> List[Path]:
    supported = {'.txt', '.md', '.docx', '.pptx', '.ppt', '.pdf'}
    files = []
    if not directory.exists():
        return files
    for item in sorted(directory.rglob('*')):
        if item.is_file() and item.suffix.lower() in supported:
            files.append(item)
    return files


def read_file_content(filepath: Path) -> str:
    suffix = filepath.suffix.lower()
    if suffix in {'.txt', '.md'}:
        for enc in ['utf-8', 'gbk', 'gb2312']:
            try:
                return filepath.read_text(encoding=enc)
            except (UnicodeDecodeError, UnicodeError):
                continue
        return filepath.read_text(encoding='utf-8', errors='replace')

    if suffix == '.docx':
        try:
            from docx import Document
            doc = Document(str(filepath))
            return '\n'.join(p.text for p in doc.paragraphs if p.text.strip())
        except ImportError:
            return f"[无法读取DOCX: python-docx未安装] 文件: {filepath.name}"

    if suffix in {'.pptx', '.ppt'}:
        try:
            from pptx import Presentation
            prs = Presentation(str(filepath))
            texts = []
            for slide in prs.slides:
                for shape in slide.shapes:
                    if shape.has_text_frame:
                        for para in shape.text_frame.paragraphs:
                            if para.text.strip():
                                texts.append(para.text.strip())
            return '\n'.join(texts)
        except ImportError:
            return f"[无法读取PPT: python-pptx未安装] 文件: {filepath.name}"

    return f"[不支持的格式] 文件: {filepath.name}"


def main():
    parser = argparse.ArgumentParser(
        description="分析文笔参考样本的语言风格",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="示例:\n  python analyze_style.py --input 文笔参考/ --output data/style_profile.json"
    )
    parser.add_argument('--input', type=str, required=True,
                        help='包含文笔参考样本的目录路径')
    parser.add_argument('--output', type=str,
                        default='data/style_profile.json',
                        help='输出JSON文件路径')

    args = parser.parse_args()

    input_dir = Path(args.input)
    if not input_dir.exists():
        print(json.dumps({
            "error": f"目录不存在: {args.input}",
            "hint": "请将文笔参考样本放入该目录后再运行",
            "style_profile": None,
        }, ensure_ascii=False), file=sys.stderr)
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps({
            "status": "no_samples",
            "note": "文笔参考目录为空，将使用默认写作风格",
            "default_style": {
                "tone": "正式但不僵硬",
                "sentence_variation": "句长富于变化",
                "personal_perspective": "适度加入个人视角",
                "specificity": "注重具体案例和细节",
            }
        }, ensure_ascii=False, indent=2), encoding='utf-8')
        sys.exit(0)

    files = scan_directory(input_dir)
    if not files:
        print(json.dumps({
            "status": "no_supported_files",
            "note": "文笔参考目录中无支持的文本文件",
        }, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)

    combined_text = ""
    file_results = []

    for filepath in files:
        content = read_file_content(filepath)
        if content and not content.startswith("[无法"):
            combined_text += content + "\n\n"
            file_results.append({
                "file": filepath.name,
                "chars": len(content),
                "format": filepath.suffix.lower(),
            })

    if not combined_text.strip():
        print(json.dumps({"error": "所有文件读取失败或为空"}, ensure_ascii=False),
              file=sys.stderr)
        sys.exit(1)

    style_profile = analyze_style(combined_text)
    style_profile["source_files"] = file_results
    style_profile["combined_chars"] = len(combined_text)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(style_profile, ensure_ascii=False, indent=2), encoding='utf-8')

    print(f"风格分析完成: {len(files)} 个文件 -> {args.output}")
    print(f"  总字数: {style_profile['combined_chars']}")
    print(f"  句长: 平均{style_profile['sentence_features']['average_length']}字")
    print(f"  语域: {style_profile['tone_style']['register']}")
    if style_profile.get('vocabulary_preferences', {}).get('writing_style_hints'):
        print(f"  风格提示: {len(style_profile['vocabulary_preferences']['writing_style_hints'])}条")


if __name__ == "__main__":
    main()
