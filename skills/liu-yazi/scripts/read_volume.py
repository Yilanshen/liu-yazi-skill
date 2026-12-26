#!/usr/bin/env python3
"""Read a local e-book by file page. No network access. Optional exclusive JSONL cache."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
from search import norm


def sections(text):
    pages = text.split("\f")
    if len(pages) > 1 and not pages[-1].strip():
        pages.pop()
    return pages


def read(source, first, last, ocr):
    kind = source.suffix.lower()
    if kind == ".jsonl":
        with source.open(encoding="utf-8-sig") as fp:
            header = json.loads(next(fp, "{}"))
            if header.get("format") != "liu-yazi-pages-1":
                raise ValueError("仅支持本工具生成的页缓存。")
            data = [json.loads(line) for line in fp]
        return header["total"], data
    if kind == ".txt":
        pages = sections(source.read_text(encoding="utf-8-sig"))
        mode = "输入文本"
    elif kind == ".pdf" and sys.platform == "darwin" and shutil.which("swift"):
        with tempfile.TemporaryDirectory() as tmp:
            cmd = ["swift", "-module-cache-path", tmp,
                   str(Path(__file__).with_name("pdf_pages.swift")), str(source),
                   str(first or 1), str(last or 0), "ocr" if ocr else "text"]
            obj = subprocess.run(cmd, stdout=subprocess.PIPE, check=True)
            lines = [json.loads(line) for line in obj.stdout.splitlines()]
        return lines[0]["total"], lines[1:]
    elif kind == ".pdf" and not ocr:
        mode = "文字层"
        if shutil.which("pdftotext"):
            obj = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(source), "-"],
                                 stdout=subprocess.PIPE, check=True)
            pages = sections(obj.stdout.decode("utf-8"))
        else:
            try:
                from pypdf import PdfReader
            except ImportError:
                raise ValueError("此环境需 pdftotext 或 pypdf，亦可输入用换页符分隔的 UTF-8 文本。") from None
            pages = [page.extract_text() or "" for page in PdfReader(str(source)).pages]
    else:
        raise ValueError("支持 PDF、UTF-8 TXT 或本脚本导出的 JSONL。内置 OCR 需要 macOS 和 Swift。")
    return len(pages), [dict(page=i, text=t, source=mode) for i, t in enumerate(pages, 1)]


def main():
    p = argparse.ArgumentParser(description="按文件页检查本地电子书，定位字句和缺页风险。不会自动写入技能。")
    p.add_argument("path", type=Path)
    p.add_argument("--start", type=int, help="文件页，起于1")
    p.add_argument("--end", type=int, help="结束文件页，含此页")
    p.add_argument("--expect-pages", type=int, help="预期文件总页数，包含封面等")
    p.add_argument("--find", nargs="+", help="忽略标点，多个词限同页")
    p.add_argument("--ocr", action="store_true", help="macOS 对缺少文字的 PDF 页试用 Vision")
    p.add_argument("--vertical", choices=["dense", "sparse"], help="按栏读取竖排 PDF，密排或疏排，需 RapidOCR 和 Poppler")
    p.add_argument("--save", type=Path, help="另存可复查的本地 JSONL，须用新文件名")
    p.add_argument("--show", action="store_true", help="显示指定范围内的页文，检索时只显示命中页")
    a = p.parse_args()
    if any(n is not None and n < 1 for n in (a.start, a.end, a.expect_pages)):
        p.error("文件页和页数须为正数。")
    file = a.path.expanduser().resolve(strict=True)
    if a.ocr and file.suffix.lower() != ".pdf":
        p.error("仅 PDF 支持 --ocr。")
    terms = [norm(t) for t in a.find or []]
    if "" in terms:
        p.error("请给出有效检索词。")
    if a.vertical:
        if file.suffix.lower() != ".pdf" or a.ocr:
            p.error("--vertical 仅用于 PDF，不与 --ocr 并用。")
        from vertical import read_vertical
        total, data = read_vertical(file, a.start or 1, a.end, a.vertical)
    else:
        total, data = read(file, a.start, a.end, a.ocr)
    if not data or total < 1:
        p.error("未提取到页面。")
    first, last = a.start or data[0]["page"], a.end or data[-1]["page"]
    if first > last or first < 1 or last > total:
        p.error("文件页范围超出本卷。")
    data = [r for r in data if first <= r["page"] <= last]
    if [r["page"] for r in data] != list(range(first, last + 1)):
        p.error("页面缺失、顺序有误或不在本次缓存中。")
    if a.expect_pages and a.expect_pages != total:
        p.error("文件共{}页，与预期{}页不符。".format(total, a.expect_pages))
    if a.save:
        target = a.save.expanduser().resolve()
        if target.suffix.lower() != ".jsonl" or Path(__file__).resolve().parents[1] in target.parents:
            p.error("请在技能目录外为缓存指定新的 .jsonl 文件。")
        with open(target, "x", encoding="utf-8", opener=private_file) as f:
            for row in [{"format":"liu-yazi-pages-1", "total":total}] + data:
                print(json.dumps(row, ensure_ascii=False), file=f)
    low, hits = [], 0
    for row in data:
        page, txt = row["page"], row["text"]
        clean = norm(txt)
        if len(re.findall("[一-鿿]", clean)) < 20 or row["source"].endswith(("失败", "未改善")):
            low.append(page)
        if terms and not all(t in clean for t in terms):
            continue
        hits += 1
        if a.show or terms or not a.save:
            print("文件页{}\t{}\t{}字".format(page, row["source"], len(clean)))
        if a.show:
            print(txt)
    print("文件共{}页，本次{}至{}，检查{}页，命中{}页。".format(total, first, last, len(data), hits))
    print("少字、空白或识别待查的文件页共{}页。".format(len(low)), ",".join(map(str, low)))
    print("页序连续只说明输入连续。须回看印页、目录、卷首卷尾与正文。")


def private_file(path, flags):
    import os
    return os.open(path, flags, 0o600)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, IndexError, KeyError, TypeError, subprocess.CalledProcessError) as e:
        sys.exit("读取失败。{}".format(e))
