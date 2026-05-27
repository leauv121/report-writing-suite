#!/usr/bin/env python3
"""
自迭代脚本 — 执行 AI检测 → 降AI改写 → 验证 的迭代循环。

读取报告初稿，逐轮检测AI率、改写高风险段落、验证改善效果，
直到AI率降至目标值或达到最大迭代轮数。

用法:
    python iterate.py --input "draft.md" --output "成品/" --max-rounds 3 --target 35
"""

import sys
import json
import re
import argparse
import time
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional


DEFAULT_MAX_ROUNDS = 3
DEFAULT_TARGET_AI_RATE = 35.0
DETECT_SCRIPT = None
REDUCE_SCRIPT = None


def find_script(skill_dir: str, script_name: str) -> Optional[Path]:
    candidates = [
        Path(skill_dir) / "scripts" / script_name,
        Path(__file__).parent.parent.parent.parent / "skills" /
        "ai-detection-skill" / "scripts" / "detect.py",
        Path(__file__).parent.parent.parent.parent / "skills" /
        "ai-reduction-skill" / "scripts" / "reduce.py",
    ]

    for p in candidates:
        if p.exists():
            return p

    for script in ["detect.py", "reduce.py"]:
        for root in [Path("."), Path(__file__).parent.parent.parent.parent]:
            for found in root.rglob(script):
                if found.exists():
                    return found

    return None


def split_paragraphs(text: str) -> List[Tuple[int, str]]:
    paragraphs = re.split(r'\n\s*\n', text.strip())
    result = []
    for i, para in enumerate(paragraphs, 1):
        para = para.strip()
        if para:
            result.append((i, para))
    return result


def join_paragraphs(paragraphs: List[Tuple[int, str]]) -> str:
    return '\n\n'.join(p[1] for p in paragraphs)


def detect_ai_rate(text: str, report_type: str, work_dir: Path) -> Dict:
    global DETECT_SCRIPT
    if DETECT_SCRIPT is None:
        DETECT_SCRIPT = find_script(".", "detect.py")

    if DETECT_SCRIPT is None:
        return _detect_ai_rate_inline(text, report_type)

    detect_input = work_dir / "temp_detect_input.txt"
    detect_output = work_dir / "temp_detect_output.json"

    detect_input.write_text(text, encoding='utf-8')

    try:
        result = subprocess.run(
            [sys.executable, str(DETECT_SCRIPT),
             "--input", str(detect_input),
             "--report-type", report_type,
             "--output", str(detect_output)],
            capture_output=True, text=True, timeout=60,
            cwd=str(work_dir),
        )
        if detect_output.exists():
            return json.loads(detect_output.read_text(encoding='utf-8'))
    except Exception:
        pass

    return _detect_ai_rate_inline(text, report_type)


def _detect_ai_rate_inline(text: str, report_type: str) -> Dict:
    words = text.replace('\n', '').replace(' ', '')
    if len(words) < 50:
        return {
            "overall_ai_probability": 50.0,
            "risk_level": "medium",
            "note": "文本过短，使用简化检测",
        }

    ai_markers = [
        "此外", "不仅如此", "值得注意的是", "综上所述", "不可否认",
        "发挥着重要作用", "扮演着重要角色", "具有重大意义",
        "多措并举", "齐抓共管", "统筹兼顾", "标本兼治",
        "首先", "其次", "最后", "一方面", "另一方面",
    ]

    marker_count = sum(text.count(m) for m in ai_markers)
    total_chars = max(len(words), 1)
    density = marker_count / (total_chars / 100)

    personal_count = len(re.findall(
        r'(?:我认为|我觉得|在我看来|说实话|我发现|我注意到)', text))
    detail_count = len(re.findall(
        r'\d{4}年\d{1,2}月|\d+(?:\.\d+)?%|\d+(?:万|亿)', text))

    ai_score = min(100, density * 15)
    human_bonus = personal_count * 5 + detail_count * 3
    final_score = max(0, ai_score - human_bonus)

    if final_score > 80: risk = "critical"
    elif final_score > 55: risk = "high"
    elif final_score > 30: risk = "medium"
    else: risk = "low"

    return {
        "overall_ai_probability": round(final_score, 1),
        "risk_level": risk,
        "paragraph_count": len(re.split(r'\n\s*\n', text.strip())),
        "high_risk_paragraphs": [],
        "dimension_summary": {
            "vocabulary": {"avg": min(100, density * 15), "risk": risk},
            "sentence_structure": {"avg": min(100, density * 12), "risk": risk},
            "logic_pattern": {"avg": min(100, density * 10), "risk": risk},
            "content_depth": {"avg": min(100, density * 13), "risk": risk},
        },
    }


def reduce_ai_rate(text: str, detection_result: Dict, work_dir: Path) -> Dict:
    global REDUCE_SCRIPT
    if REDUCE_SCRIPT is None:
        REDUCE_SCRIPT = find_script(".", "reduce.py")

    if REDUCE_SCRIPT is None:
        return {"rewritten_text": text, "note": "reduce.py 未找到，跳过改写"}

    reduce_input = work_dir / "temp_reduce_input.txt"
    detection_json = work_dir / "temp_reduce_detection.json"
    reduce_output = work_dir / "temp_reduce_result.json"

    reduce_input.write_text(text, encoding='utf-8')
    detection_json.write_text(
        json.dumps(detection_result, ensure_ascii=False), encoding='utf-8')

    try:
        subprocess.run(
            [sys.executable, str(REDUCE_SCRIPT),
             "--input", str(reduce_input),
             "--detection-report", str(detection_json),
             "--output", str(reduce_output)],
            capture_output=True, text=True, timeout=60,
            cwd=str(work_dir),
        )
    except Exception:
        pass

    rewritten_text = text
    if reduce_output.exists():
        try:
            result = json.loads(reduce_output.read_text(encoding='utf-8'))
            if "rewritten_text" in result:
                rewritten_text = result["rewritten_text"]
        except Exception:
            pass

    return {"rewritten_text": rewritten_text}


def run_iteration(
    text: str,
    report_type: str,
    max_rounds: int,
    target_rate: float,
    work_dir: Path,
    output_dir: Path,
) -> Dict:
    rounds = []
    current_text = text
    current_rate = 100.0
    current_level = "unknown"

    for round_num in range(1, max_rounds + 1):
        print(f"\n{'='*50}")
        print(f"第 {round_num} 轮迭代")
        print(f"{'='*50}")

        print("正在检测AI率...")
        detection = detect_ai_rate(current_text, report_type, work_dir)
        current_rate = detection.get("overall_ai_probability", 100)
        current_level = detection.get("risk_level", "unknown")

        round_record = {
            "round": round_num,
            "pre_detection_rate": current_rate,
            "risk_level": current_level,
            "high_risk_paragraphs": detection.get("high_risk_paragraphs", []),
            "rewritten": False,
        }

        print(f"  当前AI率: {current_rate}% ({current_level})")

        if current_rate <= target_rate and current_level not in ("high", "critical"):
            print(f"  AI率已达目标（≤{target_rate}%），停止迭代")
            round_record["status"] = "target_reached"
            rounds.append(round_record)
            break

        if round_num == max_rounds:
            print(f"  已达最大迭代轮数（{max_rounds}），停止迭代")
            round_record["status"] = "max_rounds_reached"
            rounds.append(round_record)
            break

        print(f"  正在改写高风险段落...")
        reduce_result = reduce_ai_rate(current_text, detection, work_dir)
        rewritten = reduce_result.get("rewritten_text", current_text)

        if rewritten != current_text:
            current_text = rewritten
            round_record["rewritten"] = True
            print(f"  改写完成，进入下一轮验证")
        else:
            print(f"  改写未产生变化，可能需要手动调整")
            round_record["rewritten"] = False

        mid_version = output_dir / f"修改稿_第{round_num}轮_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        mid_version.write_text(current_text, encoding='utf-8')
        print(f"  中间稿已保存: {mid_version.name}")

        round_record["status"] = "continued"
        rounds.append(round_record)

    final_detection = detect_ai_rate(current_text, report_type, work_dir)
    final_rate = final_detection.get("overall_ai_probability", current_rate)

    return {
        "final_text": current_text,
        "initial_ai_rate": detection.get("overall_ai_probability", 100)
        if rounds else 100,
        "final_ai_rate": final_rate,
        "rate_reduction": round(current_rate - final_rate, 1),
        "total_rounds": len(rounds),
        "rounds": rounds,
        "report_type": report_type,
    }


def estimate_initial_rate(text: str) -> float:
    words = text.replace('\n', '').replace(' ', '')
    if len(words) < 50:
        return 50.0

    ai_markers = [
        "此外", "不仅如此", "值得注意的是", "综上所述",
        "发挥着重要作用", "扮演着重要角色", "具有重大意义",
        "多措并举", "统筹兼顾",
    ]
    marker_count = sum(text.count(m) for m in ai_markers)
    density = marker_count / (len(words) / 100)
    return round(min(95, density * 18), 1)


def main():
    parser = argparse.ArgumentParser(
        description="AI检测→降AI→验证 自迭代循环",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="示例:\n"
               "  python iterate.py --input draft.md --output 成品/\n"
               "  python iterate.py --input draft.md --max-rounds 5 --target 30"
    )
    parser.add_argument('--input', '-i', type=str, required=True,
                        help='报告初稿文件路径')
    parser.add_argument('--output', '-o', type=str, default='成品/',
                        help='输出目录路径')
    parser.add_argument('--max-rounds', type=int, default=DEFAULT_MAX_ROUNDS,
                        help=f'最大迭代轮数（默认: {DEFAULT_MAX_ROUNDS}）')
    parser.add_argument('--target', type=float, default=DEFAULT_TARGET_AI_RATE,
                        help=f'目标AI率（默认: {DEFAULT_TARGET_AI_RATE}%）')
    parser.add_argument('--report-type', '-r', type=str, default='通用',
                        help='报告类型')

    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(json.dumps({"error": f"文件不存在: {args.input}"},
                         ensure_ascii=False), file=sys.stderr)
        sys.exit(1)

    text = input_path.read_text(encoding='utf-8')

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    work_dir = output_dir / ".iterate_work"
    work_dir.mkdir(parents=True, exist_ok=True)

    start_time = datetime.now()
    print(f"开始自迭代流程")
    print(f"  输入文件: {input_path}")
    print(f"  目标AI率: ≤{args.target}%")
    print(f"  最大轮数: {args.max_rounds}")
    print(f"  报告类型: {args.report_type}")

    result = run_iteration(
        text, args.report_type, args.max_rounds,
        args.target, work_dir, output_dir)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    final_path = output_dir / f"终稿_{timestamp}.md"
    final_path.write_text(result["final_text"], encoding='utf-8')

    summary = {
        "report_type": args.report_type,
        "generation_time": start_time.isoformat(),
        "completion_time": datetime.now().isoformat(),
        "input_file": str(input_path.absolute()),
        "output_file": str(final_path.absolute()),
        "initial_ai_rate": f"{result['initial_ai_rate']:.1f}%",
        "final_ai_rate": f"{result['final_ai_rate']:.1f}%",
        "rate_reduction": f"{result['rate_reduction']:.1f}%",
        "total_iterations": result["total_rounds"],
        "iteration_details": result["rounds"],
    }

    summary_path = output_dir / f"工作总结_{timestamp}.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2),
                            encoding='utf-8')

    print(f"\n{'='*50}")
    print("迭代完成！")
    print(f"{'='*50}")
    print(f"  初稿AI率: {result['initial_ai_rate']:.1f}%")
    print(f"  终稿AI率: {result['final_ai_rate']:.1f}%")
    print(f"  降低幅度: {result['rate_reduction']:.1f}%")
    print(f"  迭代轮数: {result['total_rounds']}")
    print(f"  终稿路径: {final_path}")
    print(f"  工作总结: {summary_path}")

    if result['final_ai_rate'] > args.target:
        print(f"\n  ⚠ 注：终稿AI率（{result['final_ai_rate']:.1f}%）仍高于目标（{args.target}%），"
              f"建议手动调整或增加迭代轮数。")


if __name__ == "__main__":
    main()
