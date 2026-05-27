#!/usr/bin/env python3
"""
材料读取脚本 — 扫描并解析报告撰写所需的所有参考材料。

支持格式: PPT/PPTX, DOCX, TXT, MD, PDF, JPG/PNG/GIF/BMP
对于文本格式直接读取，对于二进制格式尝试使用可用库解析，
对于图片文件标记为需要视觉分析。

用法:
    python read_materials.py --input "报告要求以及背景/" --output "data/materials_parsed.json"
"""

import sys
import json
import argparse
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any


SUPPORTED_TEXT = {'.txt', '.md', '.csv', '.log', '.json', '.xml', '.html', '.htm'}
SUPPORTED_DOCX = {'.docx'}
SUPPORTED_PPT = {'.pptx', '.ppt'}
SUPPORTED_IMAGE = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff', '.svg'}
SUPPORTED_PDF = {'.pdf'}

ALL_SUPPORTED = SUPPORTED_TEXT | SUPPORTED_DOCX | SUPPORTED_PPT | SUPPORTED_IMAGE | SUPPORTED_PDF


def file_hash(filepath: Path) -> str:
    try:
        return hashlib.md5(filepath.read_bytes()).hexdigest()[:12]
    except Exception:
        return "unknown"


def try_import(module_name: str) -> bool:
    from importlib.util import find_spec
    return find_spec(module_name) is not None


def read_text_file(filepath: Path) -> Dict[str, Any]:
    encodings = ['utf-8', 'gbk', 'gb2312', 'gb18030', 'latin-1']
    for enc in encodings:
        try:
            content = filepath.read_text(encoding=enc)
            return {
                "format": "text",
                "encoding": enc,
                "content": content,
                "char_count": len(content),
                "line_count": content.count('\n') + 1,
            }
        except (UnicodeDecodeError, UnicodeError):
            continue
    try:
        content = filepath.read_text(encoding='utf-8', errors='replace')
        return {
            "format": "text",
            "encoding": "utf-8 (with errors replaced)",
            "content": content,
            "char_count": len(content),
            "line_count": content.count('\n') + 1,
        }
    except Exception as e:
        return {"format": "text", "error": str(e), "content": ""}


def read_docx_file(filepath: Path) -> Dict[str, Any]:
    try:
        from docx import Document
        doc = Document(str(filepath))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        full_text = '\n'.join(paragraphs)
        return {
            "format": "docx",
            "content": full_text,
            "paragraph_count": len(paragraphs),
            "char_count": len(full_text),
            "parser": "python-docx",
        }
    except ImportError:
        pass
    try:
        from markitdown import MarkItDown
        md = MarkItDown()
        result = md.convert(str(filepath))
        return {
            "format": "docx",
            "content": result.text_content,
            "char_count": len(result.text_content),
            "parser": "markitdown",
        }
    except ImportError:
        return {
            "format": "docx",
            "error": "python-docx 和 markitdown 均未安装，无法解析DOCX文件",
            "hint": "请执行: pip install python-docx 或 pip install markitdown",
            "content": "",
        }
    except Exception as e:
        return {"format": "docx", "error": str(e), "content": ""}


def read_ppt_file(filepath: Path) -> Dict[str, Any]:
    try:
        from pptx import Presentation
        prs = Presentation(str(filepath))
        slides = []
        for i, slide in enumerate(prs.slides, 1):
            slide_texts = []
            for shape in slide.shapes:
                if shape.has_text_frame:
                    for para in shape.text_frame.paragraphs:
                        if para.text.strip():
                            slide_texts.append(para.text.strip())
            slides.append({
                "slide_number": i,
                "layout": slide.slide_layout.name if slide.slide_layout else "unknown",
                "text": '\n'.join(slide_texts),
            })
        full_text = '\n\n'.join(
            f"[幻灯片{s['slide_number']}]\n{s['text']}" for s in slides if s['text']
        )
        return {
            "format": "pptx",
            "content": full_text,
            "slide_count": len(slides),
            "char_count": len(full_text),
            "slides": slides,
            "parser": "python-pptx",
        }
    except ImportError:
        pass
    try:
        from markitdown import MarkItDown
        md = MarkItDown()
        result = md.convert(str(filepath))
        return {
            "format": "pptx",
            "content": result.text_content,
            "char_count": len(result.text_content),
            "parser": "markitdown",
        }
    except ImportError:
        return {
            "format": "pptx",
            "error": "python-pptx 和 markitdown 均未安装，无法解析PPT文件",
            "hint": "请执行: pip install python-pptx 或 pip install markitdown",
            "content": "",
        }
    except Exception as e:
        return {"format": "pptx", "error": str(e), "content": ""}


def read_pdf_file(filepath: Path) -> Dict[str, Any]:
    try:
        from markitdown import MarkItDown
        md = MarkItDown()
        result = md.convert(str(filepath))
        return {
            "format": "pdf",
            "content": result.text_content,
            "char_count": len(result.text_content),
            "parser": "markitdown",
        }
    except ImportError:
        pass
    try:
        import PyPDF2
        with open(filepath, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            pages = []
            for page in reader.pages:
                text = page.extract_text()
                if text and text.strip():
                    pages.append(text.strip())
            full_text = '\n\n'.join(pages)
            return {
                "format": "pdf",
                "content": full_text,
                "page_count": len(reader.pages),
                "char_count": len(full_text),
                "parser": "PyPDF2",
            }
    except ImportError:
        return {
            "format": "pdf",
            "error": "markitdown 和 PyPDF2 均未安装，无法解析PDF文件",
            "hint": "请执行: pip install markitdown 或 pip install PyPDF2",
            "content": "",
        }
    except Exception as e:
        return {"format": "pdf", "error": str(e), "content": ""}


def read_image_file(filepath: Path) -> Dict[str, Any]:
    from PIL import Image
    try:
        img = Image.open(str(filepath))
        return {
            "format": "image",
            "content": "",
            "parser": "vision-analysis (需要调用视觉分析技能)",
            "image_info": {
                "width": img.width,
                "height": img.height,
                "mode": img.mode,
                "format": img.format,
            },
            "hint": "图片文件需要通过视觉分析工具提取文字信息。"
                    "建议在生成报告时直接查看图片内容。",
        }
    except ImportError:
        return {
            "format": "image",
            "content": "",
            "error": "Pillow 未安装",
            "hint": "请执行: pip install Pillow",
            "parser": "需要视觉分析",
        }
    except Exception as e:
        return {"format": "image", "content": "", "error": str(e), "parser": "需要视觉分析"}


def parse_single_file(filepath: Path) -> Dict[str, Any]:
    suffix = filepath.suffix.lower()
    base_info = {
        "filename": filepath.name,
        "path": str(filepath.absolute()),
        "size_bytes": filepath.stat().st_size if filepath.exists() else 0,
        "modified": datetime.fromtimestamp(
            filepath.stat().st_mtime).isoformat() if filepath.exists() else None,
        "hash": file_hash(filepath),
    }

    if suffix in SUPPORTED_TEXT:
        result = read_text_file(filepath)
    elif suffix in SUPPORTED_DOCX:
        result = read_docx_file(filepath)
    elif suffix in SUPPORTED_PPT:
        result = read_ppt_file(filepath)
    elif suffix in SUPPORTED_PDF:
        result = read_pdf_file(filepath)
    elif suffix in SUPPORTED_IMAGE:
        result = read_image_file(filepath)
    else:
        result = {"format": "unknown", "error": f"不支持的文件格式: {suffix}", "content": ""}

    return {**base_info, **result}


def scan_directory(directory: Path) -> List[Path]:
    files = []
    if not directory.exists():
        return files
    for item in sorted(directory.rglob('*')):
        if item.is_file() and item.suffix.lower() in ALL_SUPPORTED:
            files.append(item)
    return files


def main():
    parser = argparse.ArgumentParser(
        description="读取并解析报告撰写所需的参考材料文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="示例:\n  python read_materials.py --input 报告要求以及背景/ --output data/materials.json"
    )
    parser.add_argument('--input', type=str, required=True,
                        help='包含参考材料的目录路径')
    parser.add_argument('--output', type=str, default='data/materials_parsed.json',
                        help='输出JSON文件路径')

    args = parser.parse_args()

    input_dir = Path(args.input)
    if not input_dir.exists():
        print(json.dumps({
            "error": f"目录不存在: {args.input}",
            "hint": "请将参考材料放入该目录后再运行",
        }, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)

    files = scan_directory(input_dir)
    results = []
    errors = []
    libraries_available = {
        "python-docx": try_import("docx"),
        "python-pptx": try_import("pptx"),
        "markitdown": try_import("markitdown"),
        "PyPDF2": try_import("PyPDF2"),
        "Pillow": try_import("PIL"),
    }

    for filepath in files:
        parsed = parse_single_file(filepath)
        results.append(parsed)
        if "error" in parsed:
            errors.append({
                "file": filepath.name,
                "error": parsed["error"],
            })

    output = {
        "scan_time": datetime.now().isoformat(),
        "source_directory": str(input_dir.absolute()),
        "total_files": len(files),
        "files_parsed": len([r for r in results if r.get("content")]),
        "files_with_errors": len(errors),
        "libraries_available": libraries_available,
        "files": results,
        "errors": errors,
        "summary_by_format": {},
    }

    for r in results:
        fmt = r.get("format", "unknown")
        output["summary_by_format"][fmt] = output["summary_by_format"].get(fmt, 0) + 1

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding='utf-8')

    print(f"扫描完成: {len(files)} 个文件 -> {args.output}")
    print(f"  成功解析: {output['files_parsed']} 个")
    print(f"  错误: {len(errors)} 个")
    print(f"  格式分布: {output['summary_by_format']}")

    if errors:
        print("\n可用库状态:")
        for lib, available in libraries_available.items():
            status = "已安装" if available else "未安装"
            print(f"  {lib}: {status}")


if __name__ == "__main__":
    main()
