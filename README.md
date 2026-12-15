[![DataSense · AI DRAFT | AI 数据分析与论文写作导航](assets/draft.png)](https://www.datasense.cc/?utm_source=github&utm_medium=readme&utm_content=draft)

**[进入 DataSense 主站 ↗](https://www.datasense.cc/?utm_source=github&utm_medium=readme)　·　[比较 15 项服务](https://www.datasense.cc/services?utm_source=github&utm_medium=readme)　·　[使用指南](https://www.datasense.cc/guide?utm_source=github&utm_medium=readme)**

# AI DRAFT ｜ AI 数据分析与论文写作

**From Data to Draft.** 从原始数据到论文初稿。

英文 *draft* 意为「初稿」。**DRAFT** 也由五个关键词的首字母组成，分别是 **D**ata（数据）、**R**esearch（研究）、**A**nalysis（分析）、**F**igures（图表）和 **T**ext（文本）。

这里有 **9 个 Python 工具和 1 个浏览器工具**。用 [draft.py](draft.py) 生成统计报告，用 [脚本工具箱](scripts/) 清理数据、绘图、整理表格和写作材料，或打开 [brief.html](brief.html) 准备研究需求。全部可以离线运行，无需账号和 API 密钥。

**主站新增 9 项服务**，覆盖选题开题、任务书、课题申报、文献综述、论文智评、改稿、语言润色、翻译和答辩。[查看 15 项服务与交付内容](#online-services) · [比较免费试用范围](#new-services)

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

<a id="online-services"></a>

## DataSense 主站的 15 条生产线

只有研究方向，可以从选题开始。已经写好论文，想知道哪里需要改，可以先做免费智评。有了导师意见，可以直接提交改稿要求。**每项服务都能单独使用**，点击表格里的服务名即可进入对应页面。

[![按课题准备、研究写作、数据与图形、评审与修改、文献与交流选择 15 项服务](assets/map.png)](assets/map.svg)

<a id="new-services"></a>

### 新增 9 项服务 · 免费范围与交付文件

| 服务入口 | 开始前准备 | 免费部分 | 完整交付 |
| --- | --- | --- | --- |
| [AI 选题与开题报告 ↗](https://www.datasense.cc/?service=proposal&utm_source=github&utm_medium=readme) | 研究方向或已有题目 | 10 个选题和思路，文献检索与大纲预览 | 付费生成完整开题报告（Word） |
| [毕业论文任务书 ↗](https://www.datasense.cc/?service=assignment&utm_source=github&utm_medium=readme) | 论文题目、专业 | 生成、编辑并预览任务框架 | 付费生成任务书（Word） |
| [课题申报书 ↗](https://www.datasense.cc/?service=grant&utm_source=github&utm_medium=readme) | 课题名称、专业、基金类别、申报级别 | 检索文献，编辑并预览框架 | 付费生成申报书初稿（Word） |
| [文献综述 ↗](https://www.datasense.cc/?service=literature_review&utm_source=github&utm_medium=readme) | 研究题目、专业 | 选择文献，编辑大纲并试读 | 付费生成综述全文（Word） |
| [论文智评 ↗](https://www.datasense.cc/?service=assessment&utm_source=github&utm_medium=readme) | DOCX 论文、评审类型 | 评分、问题位置和修改建议 | 免费查看完整在线评审报告 |
| [AI 论文改稿 ↗](https://www.datasense.cc/?service=editing&utm_source=github&utm_medium=readme) | DOCX 论文，另附修改要求或导师批注 | 查看修改方案 | 付费下载修改稿和修改说明（两份 Word） |
| [降 AI 味 ↗](https://www.datasense.cc/?service=humanizer&utm_source=github&utm_medium=readme) | DOCX 论文 | 查看表达分析，对比一段试改 | 付费下载润色稿和修改对照（两份 Word） |
| [论文翻译 ↗](https://www.datasense.cc/?service=translation&utm_source=github&utm_medium=readme) | DOCX 论文、目标语言、学科领域 | 对照原文前 500 个非空白字符试译 | 付费下载纯译文和双语对照版（两份 Word） |
| [答辩 PPT + 演讲稿 ↗](https://www.datasense.cc/?service=defense&utm_source=github&utm_medium=readme) | 论文、答辩类型、模板、演讲时长 | 编辑逐页大纲，预览 3 页幻灯片 | 付费生成完整 PPTX 和逐页演讲稿 |

**上传论文前**，请确认文件中的文字可以复制。智评、改稿、降 AI 味和翻译需要 DOCX，最大 35 MB。答辩支持 PDF 或 DOCX（最大 50 MB），也支持 TXT（最大 16 MB）。[查看各项材料要求](https://www.datasense.cc/guide?utm_source=github&utm_medium=readme)

### 论文初稿、数据分析与绘图

| 生产线 | 开始前准备 | 主要成果 |
| --- | --- | --- |
| [期刊论文 Paper ↗](https://www.datasense.cc/?service=paper&utm_source=github&utm_medium=readme) | 原始研究数据、背景或分析目标、语言。可附期刊要求和范文 | 含方法、结果和讨论的期刊初稿 |
| [学位论文 Thesis ↗](https://www.datasense.cc/?service=thesis&utm_source=github&utm_medium=readme) | 原始数据、至少一篇范文、背景或目标、语言 | 按章节组织的学位论文初稿 |
| [专题论文 Writeup ↗](https://www.datasense.cc/?service=writeup&utm_source=github&utm_medium=readme) | 主题和背景，确认语言、层次和字数范围 | 围绕资料展开论证的专题初稿 |
| [数据分析 Analysis ↗](https://www.datasense.cc/?service=analysis&utm_source=github&utm_medium=readme) | 数据文件、变量含义、需要回答的问题 | 统计结果、解读及相关表图 |
| [绘图 Drawing ↗](https://www.datasense.cc/?service=drawing&utm_source=github&utm_medium=readme) | 数据、变量和展示重点。可附样式参考图 | 图表预览与绘图文件 |
| [流程图 Flowchart ↗](https://www.datasense.cc/?service=flowchart&utm_source=github&utm_medium=readme) | 起点、步骤、条件分支和终点 | 流程预览和可编辑的 draw.io 源文件 |

## 离线整理需求

[离线工具](brief.html) 目前提供期刊论文、学位论文、专题论文、数据分析、绘图和流程图六种模板。新增的 9 项服务请从上表直接进入主站。

1. 打开 [单文件工具](brief.html)，在 GitHub 文件页选择「Download raw file」，或下载整个仓库的 ZIP 并解压。
2. 用浏览器打开 [brief.html](brief.html)，选择服务，点击「载入虚构示例」，再换成自己的问题、材料和交付要求。
3. 下载中文 TXT 需求单。点击「前往主站」后，手动粘贴需求并按页面提示补充材料。

工具无需安装依赖。切换服务时会临时保留各自的草稿，刷新或关闭页面前请下载。主站链接只带服务名称和来源标记，填写内容不会随链接发送。请勿在公开 Issue 中上传研究数据、个人信息或未发表稿件。

## 15 条生产线如何工作

下图概括主站的业务流程和分工。不同任务需要确认的内容有所不同，具体文件以项目实际生成为准。

[![描述需求、明确方案、按服务处理、查看交付。模型辅助理解与表达，程序负责计算和文件整理，使用者负责确认与复核。](assets/workflow.png)](assets/workflow.svg)

以下用虚构课题「校园食堂的午餐体验」说明每项服务能帮你完成什么。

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

### 07　AI 选题与开题报告 · 把方向缩小到一个可研究的问题

只有「校园餐饮体验」这个方向时，可以先比较 10 个选题，结合能拿到的数据选出一个。已有题目时可直接检索文献，编辑开题大纲，再决定是否生成全文。

### 08　毕业论文任务书 · 明确工作和进度

填入论文题目和专业，补充学校要求及截止日期。把问卷设计、试调查、数据整理和初稿提交分别安排到任务框架中，预览后再生成任务书。

### 09　课题申报书 · 对照申报指南安排研究

例如申请校园服务改进课题，可以上传申报指南，选择相关文献，核对研究目标、实施计划和预期成果。正式提交前，逐项检查申报条件与格式要求。

### 10　文献综述 · 比较不同研究的证据

按题目和专业检索并选择文献，试读前可调整大纲。例如将「实际等候时长」与「感知等候时长」分开讨论，避免把两个指标混用。引用和结论请对照原文复核。

### 11　论文智评 · 找到优先修改的位置

上传论文，按本科、研究生、期刊或职称用途选择评审类型。可以重点查看报告是否指出抽样范围过窄、结论超出数据支持范围等问题。评分供自查，改稿可另行选择。

### 12　AI 论文改稿 · 按反馈逐项修订

例如导师要求说明缺失记录的处理方法，提交文字要求或上传批注后，先核对修改方案。拿到修改稿后，可按修改说明逐项检查，特别留意样本量和统计结果。

### 13　降 AI 味 · 减少套话和重复表达

先对比一段原文和试改稿，检查专业术语、数字和语气是否保留。全文润色保持原语种，提供修改对照，不提供 AI 检测分数。

### 14　论文翻译 · 先核对术语再翻译全文

指定目标语言和学科领域，可补充「感知等候时长」的固定译法。先核对试译，再通过双语对照版逐段检查变量名称、单位和表述。文末参考文献保留原文。

### 15　答辩 PPT + 演讲稿 · 按时长安排讲述重点

选择开题汇报、中期汇报或毕业答辩，设置模板与时长。例如把问卷设计压缩为一页，把主要时间留给结果和局限。调整逐页大纲并查看 3 页预览后，再决定是否生成完整演示文稿和讲稿。

**[带着需求去主站 ↗](https://www.datasense.cc/?utm_source=github&utm_medium=readme&utm_content=workflow)　·　[了解工作方法](https://www.datasense.cc/methodology?utm_source=github&utm_medium=readme)**

论文类成果供作者复核。使用前请核对原始数据、计算结果、引用来源和图表标注，并遵守所在机构及目标期刊的要求。

## 开源范围

本仓库的 [Python 统计工具](draft.py)、[脚本工具箱](scripts/)、[需求整理工具](brief.html)、虚构示例、测试、文档和图形按 [MIT 许可证](LICENSE) 开放。可编辑的图形包括[封面](assets/draft.svg)、[生产线导图](assets/map.svg)和[工作流程图](assets/workflow.svg)。

离线工具独立运行。DataSense 主站的分析、写作、绘图和交付流程由主站维护，核心脚本、内部提示词和后台服务均不包含在本仓库中。
