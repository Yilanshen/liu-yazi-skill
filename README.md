# 柳亚子 · 思想与诗文

一个能查出处、辨异文、按年代拟答的中文 Agent Skill。可以用它对读柳亚子的诗词、书札和日记，也可以只用 Python 在本地查找诗句和日期。

*An evidence-based Chinese-language skill for studying Liu Yazi (1887–1958). It links poems, letters and diary entries to sources and marks reconstructed dialogue as fictional.*

[使用规则](skills/liu-yazi/SKILL.md) · [资料范围](skills/liu-yazi/references/method.md) · [版本与出处](skills/liu-yazi/references/editions.md) · [诗、信、日记对读](skills/liu-yazi/references/choices.md)

## 从一个问题开始

**柳亚子去过苏曼殊信里提到的红叶寺吗？**

《乘桴集》里有两条线索。柳问当地友人，对方没听过这个寺名。临行时五岛又提出一处可能的地点，柳在自注里说没来得及亲访。所以可以说他追问过寺名，不能凭这两条写成他到过那里。见[印页2–3](https://upload.wikimedia.org/wikipedia/commons/c/c5/NCL-000797693_%E4%B9%98%E6%A1%B4%E9%9B%86.pdf#page=18)和[印页37](https://upload.wikimedia.org/wikipedia/commons/c/c5/NCL-000797693_%E4%B9%98%E6%A1%B4%E9%9B%86.pdf#page=53)。

在仓库根目录运行下面的命令，可以自己找回这两条。

```sh
python3 skills/liu-yazi/scripts/search.py 红叶寺 --only extra
```

## 在 Codex 中使用

从 GitHub 的 **Code → Download ZIP** 下载并解压。将 [skills/liu-yazi](skills/liu-yazi) 整个目录复制到 Codex 的技能目录，默认位置为 `~/.codex/skills/liu-yazi`。请保留其中的 `agents`、`references` 和 `scripts` 子目录。若已装过旧版，先备份自己的修改。重启 Codex 后，在对话中输入 `$liu-yazi` 并附上问题。

> $liu-yazi 请核查1949年2月26日至28日，哪天换日记本、哪天登船、哪天启航？分开列出编者说明和同行人的记录。

> $liu-yazi 替朋友整理遗稿，手头只有几种定本，有两份疑似重稿。该等稿齐再印吗？请比较《报兰皋书》和1950年给儿子无忌的信。

> $liu-yazi 把时间停在1949年4月7日，拟一封给旧友的短札。另起一段说明哪些内容有原文依据，哪些属于推演。

## 离线查资料

普通检索只用 Python 3 标准库，无须模型、账户或网络。中文关键词可以用空格组合，结果含文件行号或原页链接。查阅外部影印页需要联网。

```sh
python3 skills/liu-yazi/scripts/search.py 分湖便是子陵滩 --only poems
python3 skills/liu-yazi/scripts/search.py 1949-05-29 --only notes
python3 skills/liu-yazi/scripts/search.py 通讯 选举 --only pages
python3 skills/liu-yazi/scripts/search.py 答大慈 --only extra
```

| 从哪里开始 | 可以查什么 |
|---|---|
| [诗词细读](skills/liu-yazi/references/poetry.md) · [诗集异文](skills/liu-yazi/references/poem-witnesses.md) | 题名差异、组诗次序、自注及赠答对象 |
| [书札](skills/liu-yazi/references/letters.md) · [书信版本](skills/liu-yazi/references/letters-sources.md) | 61组往来线索，另收《报兰皋书》、来函及相关篇目 |
| [日记](skills/liu-yazi/references/diary.md) · [同行人记录](skills/liu-yazi/references/diary-checks.md) | 24组日期和事件，区分当日记录、转述和旁证 |
| [《乘桴集》](skills/liu-yazi/references/chengfu.md) · [两书篇目](skills/liu-yazi/references/books.md) | 东渡诗词、《怀旧集》和《南社纪略》的影印定位 |

### 阅读边界

- 第三版含863条离线检索记录，计数单位有页、题和篇，同一作品可能在不同来源重现。字对命中只用于找候选页，引用前请回看原件。
- 《磨剑室诗词集》《书信辑录》《乘桴日记》《旅港日记》《北行日记》尚未全部取得可逐页核读的指定版本。1929年《乘桴集》是诗词集，不能当作《乘桴日记》。
- 拟答、拟诗和跨时代推演均须标明。请勿把生成文字署为柳亚子原作。
- 仓库只含技能、研究笔记、索引和工具，原书及影印件由来源站点提供。可选的本地 PDF 和竖排识别工具另有依赖，见[整卷核读说明](skills/liu-yazi/references/method.md)。请将自己的原书、缓存和私人资料留在仓库外。

## 校验与勘误

在仓库根目录执行 `python3 tests/check.py`，可离线检查索引、内部链接和检索样例。若发现误字、系年或归属问题，欢迎在 Issues 中给出篇名、底本、页码或可公开访问的出处，并说明建议修改的判断。请勿上传私人信件或无权分享的全文。

方法参考[女娲](https://github.com/alchaincyf/nuwa-skill)和 [Historical Persona Distiller](https://github.com/111pointer111/claude-marketplace/tree/main/skills/historical-persona-distiller)。本项目独立整理，使用时不依赖这些仓库。
