#!/usr/bin/env python3
"""Offline consistency checks for the Liu Yazi skill. Run with Python 3."""
import ast
import csv
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlparse

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skills" / "liu-yazi"
REF = SKILL / "references"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_links():
    """Check local destinations and URL format without contacting websites."""
    docs = [REPO / "README.md", SKILL / "SKILL.md", *REF.glob("*.md")]
    for path in docs:
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            parsed = urlparse(target)
            if parsed.scheme:
                ok = parsed.scheme == "https" and parsed.netloc and not parsed.username
            else:
                dest = (path.parent / parsed.path).resolve()
                ok = REPO in dest.parents and dest.exists()
            require(ok, f"Check link in {path.name}: {target}")
    entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    require("name: liu-yazi" in entry, "Unexpected skill name")
    for f in REF.iterdir():
        if f.is_file() and not f.name.startswith("."):
            require("references/" + f.name in entry, f"Missing reference: {f.name}")


def table(name):
    with (REF / (name + ".tsv")).open(encoding="utf-8", newline="") as fp:
        rows = csv.reader(fp, delimiter="\t")
        header = next(rows)
        result = list(rows)
    require(all(len(row) == len(header) for row in result), name + ": shifted columns")
    return result


def check_indexes():
    labels = set()
    for name, count, offset, col in [
        ("poems", 155, None, None), ("pages", 511, 4, 1),
        ("nanshe-poems", 74, 6, 1), ("nanshe-ci", 45, 8, 1),
        ("chengfu", 78, 16, 3),
    ]:
        data = table(name)
        require(len(data) == count, name + ": unexpected record count")
        if name == "nanshe-ci":
            require(sum(int(row[2]) for row in data) == 48, "Check ci grouping")
        for row in data:
            key = row[0]
            require(key and key not in labels, f"Repeated or empty ID: {key}")
            labels.add(key)
            require(row[-1].startswith("https://"), f"Missing source: {key}")
            if offset is not None:
                printed_page = int(re.split("[-–]", row[col])[0])
                require(row[-1].endswith(f"#page={printed_page + offset}"), f"Page: {key}")
    pairs = table("pairs") + table("supplement-pairs")
    indexed = {key for key, grams in pairs if grams}
    require(len(pairs) == len(labels) and labels == indexed, "Check bigram IDs")
    print(f"Verified {len(labels)} offline index records.")


CASES = [
    ('分湖便是子陵灘 --only poems', 'S045'),
    ('通讯 选举 --only pages', 'N069'),
    ('1949年5月17日 景福阁', 'D17'),
    ('1949-06-05', '福寿堂'),
    ('1950年12月2日', 'L06'),
    ('百载 百岁', 'C18'),
    ('胡朴安 朱琴可', 'C12'),
    ('K79', 'S147'),
    ('D15', '布置'),
    ('C09', '民生主义'),
    ('P32', '倘遣'),
    ('K89', '哀女界'),
    ('S067', '文内引诗'),
    ('H211', '夏完淳'),
    ('谢雪红 --only notes', 'C04'),
    ('zzzznonexistent', '共0条'),
    ('程竹溪', '二十六首'),
    ('洪白蘋', 'C61'),
    ('1936年2月25日', 'C10'),
    ('1950年10月30日', 'C36'),
    ('但信人天有哀樂 --only extra', 'J162'),
    ('唐诗近日无爷教 --only extra', 'F009b'),
    ('紅葉寺 --only extra', 'F004'),
    ('五岛殷勤 --only extra', 'F071'),
    ('F008 --only extra', 'F008b'),
    ('F009 --only extra', 'F009a'),
    ('F076', '张景桓'),
    ('喜臥子出獄 --only extra', 'T028'),
    ('T022', '百字令'),
    ('T041', '西湖'),
    ('T045', '忆内'),
    ('1950年12月18日 无忌', 'C56'),
    ('报兰皋书 主持', '兰皋'),
    ('1949-03-13 青州', 'D24'),
    ('1949-02-26 旅港日记', '换本'),
    ('1949-07-21 宋', '云彬'),
    ('1949-05-29 --only notes', '上林春'),
    ('J117', '恶耗'),
    ('J157', '五十六字'),
    ('醉后 素车白马 --only extra', 'J128'),
    ('J164', '洪炳文'),
    ('T024', '狱中书'),
    ('1945年 刘兆吉', '太老师'),
    ('1186 廖辅叔', '1204'),
    ('S118', '口号答云彬'),
    ('陽九行 漢家行', '羿楼诗话'),
    ('乘桴日记 --only extra', '共0条'),
    ('错过 钝剑 --only extra', 'T042'),
    ('分湖 阻风 --only extra', 'T043'),
    ('J091', '读史'),
    ('五月二十九日', '上林春'),
    ('生日 答谢', '上林春'),
    ('一九四九年三月十三日 青州', 'D24'),
    ('七月二十一日 叶赛宁', 'S118'),
]


def main():
    for script in (SKILL / "scripts").glob("*.py"):
        ast.parse(script.read_text(encoding="utf-8"))
    check_links()
    check_indexes()
    for query, expected in CASES:
        cmd = [sys.executable, "-B", "-X", "utf8", str(SKILL / "scripts" / "search.py")]
        result = subprocess.check_output(cmd + query.split(), encoding="utf-8")
        require(expected in result, f"Query {query!r} should return {expected!r}")
    print(f"Passed {len(CASES)} search tests.")


if __name__ == "__main__":
    main()
