#!/usr/bin/env python3
"""Offline locator. Read only the distributed reference files. No network calls."""
import argparse
import csv
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "references"
TABLE = str.maketrans(
    "並亞來個們倫傳債傾僕儂兒內冊別刦刼則劃劉劍動勝勞勸勻匯區卻吳問啟喚嗎嚴國園圓圖執堅堯報塗塵壯壽夢婦嬾孫學宮實寧寫寶將對屆層屬島崑嶺師幾廈廟廣廬張彈後從復徵慶憤憶應懶懷戀戰戲揚摯撫擁擇據擬攜斷時暫曆曉書會東條棄棟楊楓榮樂樓樹橈橋機橫檔檢欄權歎歐歡歲歷歸歿殘殞氣淚淨淩準滬滿漢濟濤濫瀟灘灣為無煙燈燒燭燼爭爲爾狀獄獻現璽產畫異當發盡監盤盧眾碼禮種稱穩竇筆節範簡紀約紅紙終絕絲綠網緒緣編縱總績繼續罰羅義聖聞聯聲職聽腳膚臥臨臺與興舉舊艷華萬葉蓋蔣蔭薔薦蘇蘊蘭處虛衛衝裏裡複見親覺覽觸計託記訪許評詞詠詢詩該認語誤說請諍論諸謂謊謗講謝謠謫謬謹識譯議護讀讓讚責貴買賀資賓賞賦贈贊趙輕輪輸辭辯遊過達遠遲遷選遺還鄉鄭醞醫釋鈔銘錄錢錯鍾鐘鐫鐵鑑長門開閑閒間閣閱闊關陰陳陸陽隨隱隻雙雛雜離雲霧靈靑鞦韻頁項預頓頭頸頻題顏願顧風飄飛飯飲飽餘餞館饋馬馮馳驚體髮鬱魚魯鮮鴛鵷鶯鷗麗黃點黨齊齋齒齡龍",
    "并亚来个们伦传债倾仆侬儿内册别劫劫则划刘剑动胜劳劝匀汇区却吴问启唤吗严国园圆图执坚尧报涂尘壮寿梦妇懒孙学宫实宁写宝将对届层属岛昆岭师几厦庙广庐张弹后从复征庆愤忆应懒怀恋战戏扬挚抚拥择据拟携断时暂历晓书会东条弃栋杨枫荣乐楼树桡桥机横档检栏权叹欧欢岁历归殁残殒气泪净凌准沪满汉济涛滥潇滩湾为无烟灯烧烛烬争为尔状狱献现玺产画异当发尽监盘卢众码礼种称稳窦笔节范简纪约红纸终绝丝绿网绪缘编纵总绩继续罚罗义圣闻联声职听脚肤卧临台与兴举旧艳华万叶盖蒋荫蔷荐苏蕴兰处虚卫冲里里复见亲觉览触计托记访许评词咏询诗该认语误说请诤论诸谓谎谤讲谢谣谪谬谨识译议护读让赞责贵买贺资宾赏赋赠赞赵轻轮输辞辩游过达远迟迁选遗还乡郑酝医释钞铭录钱错钟钟镌铁鉴长门开闲闲间阁阅阔关阴陈陆阳随隐只双雏杂离云雾灵青秋韵页项预顿头颈频题颜愿顾风飘飞饭饮饱余饯馆馈马冯驰惊体发郁鱼鲁鲜鸳鹓莺鸥丽黄点党齐斋齿龄龙",
)


def norm(s):
    return re.sub(r"[^\w]", "", unicodedata.normalize("NFKC", s).lower().translate(TABLE))


def rows(name):
    with (ROOT / (name + ".tsv")).open(encoding="utf-8", newline="") as fp:
        yield from csv.DictReader(fp, delimiter="\t")


def date_spelling(s):
    """Normalize year, month and day glyphs for lookup, without changing calendars."""
    digits = str.maketrans("零〇一二三四五六七八九", "00123456789")
    def number(m):
        v = m[1].translate(digits)
        if "十" in v:
            a, b = v.split("十")
            return str(int(a or "1") * 10 + int(b or "0"))
        return str(int(v))
    s = re.sub(r"([一二][〇零一二三四五六七八九]{3})(?=年)", number, s)
    return re.sub(r"([一二三]?十[一二三四五六七八九]?|[一二三四五六七八九])(?=月|日)", number, s)


def day_labels(s):
    """Expand same-month abbreviated ranges for lookup only, never alter the source."""
    more = []
    for m, a, sep, b in re.findall(r"(\d{1,2})月(\d{1,2})日?([至到—–\-、])(\d{1,2})日", s):
        if 1 <= int(m) <= 12 and 1 <= int(a) <= int(b) <= 31:
            days = (a, b) if sep == "、" else range(int(a), int(b)+1)
            more.extend("{}月{}日".format(int(m), int(n)) for n in days)
    return "".join(more)


def ref_hits(terms):
    for path in sorted(ROOT.glob("*.md")):
        heading, level = "", ""
        for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if line.startswith("# "):
                heading, level = line[2:], ""
            elif line.startswith("## "):
                heading, level = line[3:], ""
            elif line.startswith("### "):
                level = line[4:]
            if not line.strip() or line.startswith("#"):
                continue
            cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
            cleaned = cleaned.replace("**", "").strip(" |")
            h = norm(date_spelling(heading + level)) + day_labels(heading + level) + day_labels(cleaned)
            t = norm(date_spelling(cleaned))
            if all(q in t or q in h for q in terms):
                i = min([t.index(q) for q in terms if q in t] or [0])
                start = max(0, i - 45)
                context = cleaned[start:start + 150]
                if start:
                    context = "…" + context
                if start + 150 < len(cleaned):
                    context += "…"
                rank = 5 if any(h.startswith(q) for q in terms) else 2
                if level and any(norm(level).startswith(q) for q in terms):
                    rank += 3
                if all(q in t for q in terms):
                    rank += 2
                yield rank, "{}:{}  {}\n  {}".format(path.name, line_no, " › ".join(v for v in (heading, level) if v), context)


def corpus_hits(terms, scope):
    grams = {r["编号"]: set(r["相邻字对"].split()) for r in rows("pairs")}
    if scope in ("all", "extra"):
        grams.update({r["编号"]: set(r["相邻字对"].split()) for r in rows("supplement-pairs")})
        names = {"nanshe-poems": "南社诗集", "nanshe-ci": "南社词集", "chengfu": "乘桴集"}
        for src, label in names.items():
            for r in rows(src):
                code = r["编号"]
                title = label + " · " + r.get("题名", r.get("题名线索", ""))
                detail = ["印页" + r["印页"]]
                if "篇首" in r:
                    detail.append("篇首 " + r["篇首"])
                if "阕数" in r:
                    detail.append(r["阕数"] + "阕")
                if code.startswith("J"):
                    detail.append("柳弃疾 安如")
                elif code.startswith("T"):
                    detail.append("柳弃疾 亚子")
                detail.append(r["读法"])
                yield from match_row(code, title, " · ".join(detail), r["影印"],
                                     terms, grams[code], [code[:4]] if len(code) == 5 else [])
    for src in ("poems", "pages"):
        if scope not in ("all", src):
            continue
        for row in rows(src):
            code = row["编号"]
            if src == "poems":
                title = row["题名"]
                desc = " · ".join(v for v in (row["体裁"], row["读法"], row["对读"]) if v)
                link = row["原文"]
                if row["对读"].startswith("K"):
                    anchors = re.findall(r"K([0-9]+)", row["对读"])
                    link += "".join("\n  https://www.shigeku.com/shiku/gs/liuyazi.htm#" + str(int(a)) for a in anchors)
            else:
                title = ("怀旧集" if code[0] == "H" else "南社纪略") + " " + row["篇章"]
                desc = "印页{} · 文件页{} · {}  {}".format(row["印页"], row["文件页"], row["类别"], row["检索词"])
                link = row["影印"]
            aliases = row.get("对读", "").lower().split()
            yield from match_row(code, title, desc, link, terms, grams[code], aliases)


def match_row(code, title, desc, link, terms, grams, aliases):
    title_key, desc_key = norm(date_spelling(title)), norm(date_spelling(desc))
    rank, flags = 0, []
    for q in terms:
        if q in {code.lower(), *(a.lower() for a in aliases)}:
            rank += 40
            continue
        is_pair = bool(re.fullmatch("[一-鿿]{2,}", q)) and all(
            q[i:i+2] in grams for i in range(len(q) - 1))
        if q not in title_key and q not in desc_key and not is_pair:
            return
        if is_pair:
            flags.append(q)
            rank += 6 if len(q) > 2 else 4
        if q in title_key:
            rank += 3
        if q in desc_key:
            rank += 2
    signal = "字对候选 " + "、".join(flags) if flags else "题名或索引"
    yield rank, "{}  {}  [{}]\n  {}\n  {}".format(code, title, signal, desc, link)


def main():
    ap = argparse.ArgumentParser(description="柳亚子资料定位。多个词取同一行或同一页的交集，常用繁体可查。")
    ap.add_argument("terms", nargs="+", help="用空格分开多个检索词")
    ap.add_argument("--only", choices=["all", "notes", "poems", "pages", "extra"], default="all", help="extra 查南社诗词与乘桴集，notes 查考证与读法")
    ap.add_argument("--limit", type=int, default=8)
    args = ap.parse_args()
    words = []
    for word in args.terms:
        word = date_spelling(word)
        word = re.sub(r"^([12]\d{3})[-./]0?(\d{1,2})[-./]0?(\d{1,2})$", r"\1年\2月\3日", word)
        match = re.fullmatch(r"([12]\d{3})年0?(\d{1,2})月(?:0?(\d{1,2})日)?", word)
        if match:
            year, month, day = match.groups()
            words.extend([year, month + "月" + (day + "日" if day else "")])
        else:
            words.append(norm(word))
    terms = list(dict.fromkeys(words))
    if "" in terms or args.limit < 1:
        ap.error("请输入有效词语，条数至少为1。")
    hits = []
    if args.only != "notes":
        hits.extend(corpus_hits(terms, args.only))
    if args.only in ("all", "notes"):
        hits.extend(ref_hits(terms))
    hits.sort(key=lambda x: -x[0])
    for _, entry in hits[:args.limit]:
        print(entry)
    print("共{}条候选，显示{}条。".format(len(hits), min(len(hits), args.limit)))
    if args.only != "notes":
        print("字对同现未必连续，OCR可能误识。引文回看原页。查无结果可试简体、异名或更短的词。")


if __name__ == "__main__":
    main()
