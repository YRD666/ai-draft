[![DataSense · AI DRAFT | AI 数据分析与论文写作导航](assets/draft.png)](https://www.datasense.cc/?utm_source=github&utm_medium=readme&utm_content=draft)

**[进入 DataSense 主站 ↗](https://www.datasense.cc/?utm_source=github&utm_medium=readme)　·　[比较六项服务](https://www.datasense.cc/services?utm_source=github&utm_medium=readme)　·　[使用指南](https://www.datasense.cc/guide?utm_source=github&utm_medium=readme)**

# AI DRAFT ｜ AI 数据分析与论文写作

**From Data to Draft.** 从原始数据到论文初稿。

英文 *draft* 意为「初稿」。**DRAFT** 也由五个关键词的首字母组成，分别是 **D**ata（数据）、**R**esearch（研究）、**A**nalysis（分析）、**F**igures（图表）和 **T**ext（文本）。

这里有 **9 个 Python 工具和 1 个浏览器工具**。用 [draft.py](draft.py) 生成统计报告，用 [脚本工具箱](scripts/) 清理数据、绘图、整理表格和写作材料，或打开 [brief.html](brief.html) 准备研究需求。全部可以离线运行，无需账号和 API 密钥。

## 快速开始 · 用 Python 生成一份统计报告

[下载仓库 ZIP](https://github.com/YRD666/ai-draft/archive/refs/heads/main.zip) 并解压，在解压后的目录运行以下命令。使用 Python 3.9 或更高版本，无需安装第三方包。Windows 用户可将 `python3` 换成 `py`。

```bash
python3 draft.py examples/lunch.csv --value 等候分钟 --group 窗口
```

用浏览器打开生成的 `report.html`。[示例数据](examples/lunch.csv) 是虚构的食堂排队记录。12 条记录中有 1 条缺少等候时间，三个窗口的平均等候时间分别为 5、8 和 12 分钟。第二个窗口只用 3 条有效记录计算平均值。

![示例报告，展示各窗口的平均等候时间、有效记录数、缺失数、中位数和范围](assets/report.png)

### 换成自己的数据

准备一份带表头的 UTF-8 CSV 文件。用 `--value` 指定数值列，省略 `--group` 就能查看全表的汇总结果。用 `-o` 指定新的输出路径，程序会保留已有文件。

```bash
python3 draft.py examples/lunch.csv --value 满意度 -o satisfaction.html
```

- 空字段、`NA`、`N/A`、`null` 和 `NaN` 计为缺失，数值 0 参与计算。其他无法解析的数值会提示所在行。
- 报告包含分组名称和统计结果。分享报告前请检查是否包含敏感信息，避免将自己的数据或报告提交到公开仓库。
- 开发者可运行 `python3 -m unittest discover -s tests -v` 复现[测试](tests/)。

## 脚本工具箱

每个脚本都支持 `--help`。从仓库根目录运行，保留整个 `scripts/` 目录。命令会新建文件，重复运行时请更换 `-o` 后的文件名。

| 任务 | 脚本 | 输出 |
| --- | --- | --- |
| 清理字段两端空白，可选统一缺失标记和去重 | [clean.py](scripts/clean.py) | CSV |
| 查看每列的缺失比例、不同值数量与数值范围 | [describe.py](scripts/describe.py) | Markdown 概览 |
| 比较不同组的频数或组内比例 | [crosstab.py](scripts/crosstab.py) | Markdown 交叉表 |
| 比较两个数值列，按组着色，显示重合点 | [scatter.py](scripts/scatter.py) | SVG 散点图 |
| 把多个指标列展开为多行 | [melt.py](scripts/melt.py) | 长表 CSV |
| 选择列、调整列顺序、截取前几行 | [table.py](scripts/table.py) | Markdown 表格 |
| 提取一至六级井号标题，略过围栏代码块 | [outline.py](scripts/outline.py) | 分层提纲 |
| 按原顺序整理文献条目和链接 | [references.py](scripts/references.py) | 编号文献清单 |

### 示例一 · 等候时间与满意度

先看每一列缺了多少数据，再比较三个窗口的评分分布。脚本默认保留重复行，两次独立观测可能得到相同结果。仅在确认有重复录入时给 `clean.py` 加 `--deduplicate`。

```bash
python3 scripts/clean.py examples/lunch.csv --normalize-missing -o clean.csv
python3 scripts/describe.py clean.csv -o overview.md
python3 scripts/crosstab.py clean.csv --rows 窗口 --cols 满意度 --percent -o scores.md
python3 scripts/scatter.py clean.csv --x 等候分钟 --y 满意度 --group 窗口 -o lunch.svg
```

打开 `scores.md` 能看到二号窗口有 75% 的记录打了 4 分。交叉表只用窗口和满意度，两列都完整，所以包含 12 条记录。散点图还需要等候时间，因此只显示 11 条有效记录。图中有两条记录重合在「12 分钟、3 分」，用较大的圆点表示。

![按窗口分组的等候时间与满意度散点图](examples/lunch.svg)

### 示例二 · 把宽表整理成论文附表

沿用上一步的 `clean.csv`。每条记录有两个指标，展开后共 24 行，空值也保留。第二条命令将前 6 行转为可以粘贴到 Markdown 文稿的表格。

```bash
python3 scripts/melt.py clean.csv --columns 等候分钟 满意度 -o long.csv
python3 scripts/table.py long.csv --columns 窗口 指标 数值 --limit 6 -o excerpt.md
```

### 示例三 · 整理提纲与参考文献

使用[示例文稿](examples/paper.md)和[虚构文献](examples/references.csv)，可以单独运行下面两条命令。

```bash
python3 scripts/outline.py examples/paper.md -o outline.md
python3 scripts/references.py examples/references.csv -o references.md
```

文献 CSV 必须有「题名」，可选「作者」「年份」「来源」「链接」。脚本只整理已有条目，不联网查证或补写资料。投稿前请核对来源并按期刊要求调整格式。

## 从统计结果到论文初稿

[DataSense](https://www.datasense.cc/?utm_source=github&utm_medium=readme) 提供六类在线服务。如果想进一步分析等候时间与满意度的关系，可以选**数据分析**。已有结果，想制作汇报图，可以选**绘图**。需要把研究方法、结果和讨论写成初稿，可以按投稿或分章要求选择**期刊论文**或**学位论文**。

[![以目标成果为起点，沿实证写作、分析与论述、图形表达三个方向选择六条生产线](assets/map.png)](assets/map.svg)

## 从想拿到的成果开始

点击服务名，主站会打开对应的需求填写页面。

| 生产线 | 开始前准备 | 主要成果 |
| --- | --- | --- |
| [期刊论文 Paper ↗](https://www.datasense.cc/?service=paper&utm_source=github&utm_medium=readme) | 原始研究数据、背景或分析目标、语言。可附期刊要求和范文 | 含方法、结果和讨论的期刊初稿 |
| [学位论文 Thesis ↗](https://www.datasense.cc/?service=thesis&utm_source=github&utm_medium=readme) | 原始数据、至少一篇范文、背景或目标、语言 | 按章节组织的学位论文初稿 |
| [专题论文 Writeup ↗](https://www.datasense.cc/?service=writeup&utm_source=github&utm_medium=readme) | 主题和背景，确认语言、层次和字数范围 | 围绕资料展开论证的专题初稿 |
| [数据分析 Analysis ↗](https://www.datasense.cc/?service=analysis&utm_source=github&utm_medium=readme) | 数据文件、变量含义、需要回答的问题 | 统计结果、解读及相关表图 |
| [绘图 Drawing ↗](https://www.datasense.cc/?service=drawing&utm_source=github&utm_medium=readme) | 数据、变量和展示重点。可附样式参考图 | 图表预览与绘图文件 |
| [流程图 Flowchart ↗](https://www.datasense.cc/?service=flowchart&utm_source=github&utm_medium=readme) | 起点、步骤、条件分支和终点 | 流程预览和可编辑的 draw.io 源文件 |

## 离线整理需求

1. 打开 [单文件工具](brief.html)，在 GitHub 文件页选择「Download raw file」，或下载整个仓库的 ZIP 并解压。
2. 用浏览器打开 [brief.html](brief.html)，选择服务，点击「载入虚构示例」，再换成自己的问题、材料和交付要求。
3. 下载中文 TXT 需求单。点击「前往主站」后，手动粘贴需求并按页面提示补充材料。

工具无需安装依赖。切换服务时会临时保留各自的草稿，刷新或关闭页面前请下载。主站链接只带服务名称和来源标记，填写内容不会随链接发送。请勿在公开 Issue 中上传研究数据、个人信息或未发表稿件。

## 六条生产线如何工作

下图概括主站的业务流程和分工。不同任务需要确认的内容有所不同，具体文件以项目实际生成为准。

[![描述需求、明确方案、按服务处理、查看交付。模型辅助理解与表达，程序负责计算和文件整理，使用者负责确认与复核。](assets/workflow.png)](assets/workflow.svg)

用同一个虚构课题「校园食堂的午餐体验」看看六种任务分别怎样处理。每条线都可以单独开始。

### 01　期刊论文 · 围绕一个研究问题组织证据

**研究问题 → 分析方案 → 统计结果与图表 → 期刊初稿**

例如研究等候时间与满意度的关系。先明确等候时间的单位和评分方式，再围绕同一个问题组织分析。方法部分交代样本和计算方式，结果部分呈现数据，讨论部分说明抽样局限。单次问卷中的关联不能直接解释为因果关系。

### 02　学位论文 · 按学校要求分章

**范文与课题 → 章节结构 → 分析与图表 → 分章初稿**

例如评价高峰期服务体验。范文用来参考章节结构，研究结论来自自己的材料。抽样方法放在研究设计章，不同时段的满意度比较放在结果章，改进建议再回到这些结果逐项讨论。

### 03　专题论文 · 从资料形成论证

**主题与资料 → 确认大纲 → 按观点组织材料 → 专题初稿**

例如比较错峰就餐和增设分流窗口。可以用管理制度和案例讨论两种措施各自的适用条件，无需原始数据。若要估计平均等候时间缩短了几分钟，还需要实际观测记录和相应分析。

### 04　数据分析 · 回答数值问题

**数据与变量说明 → 明确分析方案 → 统计计算 → 结果解读**

例如比较两个食堂的满意度。先弄清一行代表一名学生还是一次就餐，再处理缺失记录、汇总各组人数与评分。阅读报告时，除了看差异大小，也要看样本构成是否可比。

### 05　绘图 · 把变量映射到图形

**数据与用途 → 选择图形和坐标 → 绘制图表 → 预览与下载**

例如把时间放在横轴、排队人数放在纵轴，用不同颜色区分窗口。缺测时段留空，避免把没有记录误画成零人。首页绘图需要数据，参考图用于说明样式。只有原图时，可登录后在「新建绘图」中选择「复刻已有图」。

### 06　流程图 · 让每个判断都有去向

**文字步骤 → 提取判断条件 → 连接分支 → 预览与 draw.io 源文件**

例如收到问卷后先判断是否重复。重复的问卷剔除，其余问卷继续检查必填项。缺项的转人工复核，完整的进入数据表。下载源文件后，可以在 draw.io 中调整节点、文字和连线。

**[带着需求去主站 ↗](https://www.datasense.cc/?utm_source=github&utm_medium=readme&utm_content=workflow)　·　[了解工作方法](https://www.datasense.cc/methodology?utm_source=github&utm_medium=readme)**

论文类成果供作者复核。使用前请核对原始数据、计算结果、引用来源和图表标注，并遵守所在机构及目标期刊的要求。

## 开源范围

本仓库的 [Python 统计工具](draft.py)、[脚本工具箱](scripts/)、[需求整理工具](brief.html)、虚构示例、测试、文档和图形按 [MIT 许可证](LICENSE) 开放。可编辑的图形包括[封面](assets/draft.svg)、[生产线导图](assets/map.svg)和[工作流程图](assets/workflow.svg)。

离线工具独立运行。DataSense 主站的分析、写作、绘图和交付流程由主站维护，核心脚本、内部提示词和后台服务均不包含在本仓库中。
