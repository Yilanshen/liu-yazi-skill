# 柳亚子 · 思想与诗文

**[免安装体验《史料三问》](https://yilanshen.github.io/liu-yazi-skill/)**　·　[下载 v3.0.0](https://github.com/Yilanshen/liu-yazi-skill/releases/tag/v3.0.0)　·　[资料范围](skills/liu-yazi/references/method.md)　·　[使用规则](skills/liu-yazi/SKILL.md)

用柳亚子的诗词、书信和日记核对史实，比较他在不同年代如何看待同一个问题。这个中文 Agent Skill 可以按年份拟答，标明哪些是推演，也能用 Python 离线查到原书页码。

**Liu Yazi · Thought and Poetry** is a Chinese-language skill for studying Liu Yazi (1887–1958). It traces changes in his views, links claims to sources and labels imagined replies.

## 柳亚子去过苏曼殊信里的红叶寺吗？

**他打听过，这一趟没来得及去。** 答案藏在《乘桴集》里相隔三十多页的两条自注中。

| 翻到原页 | 能核实什么 |
| --- | --- |
| [印页 3 · 示长井、德永](https://upload.wikimedia.org/wikipedia/commons/c/c5/NCL-000797693_%E4%B9%98%E6%A1%B4%E9%9B%86.pdf#page=19) | 柳亚子回忆苏曼殊来信相邀。他问了当地朋友，几个人都没听过这个寺名。 |
| [印页 37 · 赠五岛安之丞](https://upload.wikimedia.org/wikipedia/commons/c/c5/NCL-000797693_%E4%B9%98%E6%A1%B4%E9%9B%86.pdf#page=53) | 临别时五岛指出一处可能的地点。柳亚子也写明，自己未及亲访。 |

如果你在写传记，写到“打听过寺址”就有了依据。两处寺名是否真指同一座寺，还要另查。

[继续答题 →](https://yilanshen.github.io/liu-yazi-skill/) 《北行日记》开篇当天，船就开了吗？写旧诗的柳亚子，一直反对新诗吗？三道题都附出处，使用预设题解，无需账号或模型。

## 在 Codex 中安装

在要使用的项目目录里运行一行命令，按提示确认安装范围。需要 Node.js 和 npx，版本要求见 [skills CLI](https://github.com/vercel-labs/skills#readme)。

```sh
npx skills add Yilanshen/liu-yazi-skill --skill liu-yazi -a codex
```

<details>
<summary>也可以手动安装 ZIP</summary>

[下载 v3.0.0 ZIP](https://github.com/Yilanshen/liu-yazi-skill/archive/refs/tags/v3.0.0.zip) 并解压。将其中的 [skills/liu-yazi](skills/liu-yazi) 整个文件夹复制到 `~/.codex/skills/`，确认 `~/.codex/skills/liu-yazi/SKILL.md` 存在。已有旧版请先备份个人修改。两种安装方式任选其一。

</details>

重启 Codex，在相应项目里试着提问。

> $liu-yazi 我在写柳亚子年表，可以写“游红叶寺”吗？请对读《乘桴集》两条自注，标出印页，再改成一句有依据的话。

## 还可以怎么问

> $liu-yazi 请核查1949年2月26日至28日，哪天换日记本、哪天登船、哪天启航？分开列出编者说明和同行人的记录。

> $liu-yazi 替朋友整理遗稿，手头只有几种定本，有两份疑似重稿。该等稿齐再印吗？请比较《报兰皋书》和1950年给儿子无忌的信。

> $liu-yazi 把时间停在1949年4月7日，拟一封给旧友的短札。另起一段说明哪些内容有原文依据，哪些属于推演。

## 离线查资料

下载并解压上面的 ZIP，在仓库根目录运行。普通检索只需 Python 3 标准库，无须安装 Skill 或登录账号。打开影印页需要联网。

```sh
python3 skills/liu-yazi/scripts/search.py 红叶寺 --only extra
```

这条命令会找到 F004 和 F071，各带一处影印链接。F004 从印页 2 起，相关自注在下一页。也可以用空格组合关键词，按日期查记录。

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

[版本与出处](skills/liu-yazi/references/editions.md) · [诗、信、日记对读](skills/liu-yazi/references/choices.md)

### 阅读边界

- 第三版含863条离线检索记录，计数单位有页、题和篇，同一作品可能在不同来源重现。字对命中只用于找候选页，引用前请回看原件。
- 《磨剑室诗词集》《书信辑录》《乘桴日记》《旅港日记》《北行日记》尚未全部取得可逐页核读的指定版本。1929年《乘桴集》是诗词集，不能当作《乘桴日记》。
- 拟答、拟诗和跨时代推演均须标明。请勿把生成文字署为柳亚子原作。
- 仓库只含技能、研究笔记、索引和工具，原书及影印件由来源站点提供。可选的本地 PDF 和竖排识别工具另有依赖，见[整卷核读说明](skills/liu-yazi/references/method.md)。请将自己的原书、缓存和私人资料留在仓库外。

## 校验与勘误

在仓库根目录执行 `python3 tests/check.py`，可离线检查索引、内部链接和检索样例。如果这次查证帮到了你，欢迎给项目点个 Star。若发现误字、系年或归属问题，欢迎在 [Issues](https://github.com/Yilanshen/liu-yazi-skill/issues) 中给出篇名、底本、页码或可公开访问的出处，并说明建议修改的判断。请勿上传私人信件或无权分享的全文。

方法参考[女娲](https://github.com/alchaincyf/nuwa-skill)和 [Historical Persona Distiller](https://github.com/111pointer111/claude-marketplace/tree/main/skills/historical-persona-distiller)。本项目独立整理，使用时不依赖这些仓库。
