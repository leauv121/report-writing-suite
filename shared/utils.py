#!/usr/bin/env python3
"""
共享工具模块 — 跨技能共享的工具函数。

提供文件路径处理、文本规范化、时间格式化等通用功能。
"""

from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List


SUITE_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = Path("C:/Users/OOO/Desktop/工作流/报告撰写工作流")


def get_workspace_path(subdir: str = "") -> Path:
    p = WORKSPACE_ROOT
    if subdir:
        p = p / subdir
    return p


def normalize_text(text: str) -> str:
    lines = text.split('\n')
    cleaned = []
    for line in lines:
        line = line.strip()
        if line:
            cleaned.append(line)
    result = '\n\n'.join(cleaned)
    return result.strip()


def timestamp(format: str = "%Y%m%d_%H%M%S") -> str:
    return datetime.now().strftime(format)


def save_json(data: Dict[str, Any], filepath: Path) -> Path:
    import json
    filepath.parent.mkdir(parents=True, exist_ok=True)
    filepath.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding='utf-8')
    return filepath


def load_json(filepath: Path) -> Dict[str, Any]:
    import json
    if not filepath.exists():
        return {}
    return json.loads(filepath.read_text(encoding='utf-8'))


def get_skill_dir(skill_name: str) -> Path:
    return SUITE_ROOT / "skills" / skill_name


def check_library(name: str) -> bool:
    try:
        __import__(name)
        return True
    except ImportError:
        return False
