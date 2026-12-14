"""Build a self-contained descriptive report from a local CSV file."""

import argparse
import csv
import math
from collections import defaultdict
from dataclasses import dataclass, field
from html import escape
from pathlib import Path
from statistics import mean, median


@dataclass
class Sample:
    values: list = field(default_factory=list)
    missing: int = 0

    def add(self, raw, line):
        if raw.casefold() in {"", "na", "n/a", "null", "nan"}:
            self.missing += 1
            return
        try:
            number = float(raw)
            if not math.isfinite(number):
                raise ValueError
        except ValueError:
            raise ValueError(f"第 {line} 行的数值无效，请检查数据列。") from None
        self.values.append(number)

    def metrics(self):
        if not self.values:
            return (None,) * 4
        return mean(self.values), median(self.values), min(self.values), max(self.values)


def summarize(stream, column, group=None):
    reader = csv.reader(stream, strict=True)
    headers = [name.strip() for name in next(reader, [])]
    for key in (column, group):
        if key is not None and (not key or headers.count(key) != 1):
            raise ValueError(f"请确认列名「{key}」存在且唯一。")
    index = headers.index(column)
    by = headers.index(group) if group else None
    groups = defaultdict(Sample)
    for row in reader:
        if not row:
            continue
        if len(row) != len(headers):
            raise ValueError(f"第 {reader.line_num} 行的列数与表头不一致。")
        name = (row[by].strip() or None) if by is not None else "全部"
        groups[name].add(row[index].strip(), reader.line_num)
    if not groups:
        raise ValueError("没有可读取的数据行。")
    return dict(groups)


def render(groups, column, group=None):
    series = [(escape(name) if name is not None else "（分组为空）", sample,
               sample.metrics()) for name, sample in groups.items()]
    valid = sum(len(s.values) for s in groups.values())
    missing = sum(s.missing for s in groups.values())
    means = [stats[0] for _, _, stats in series if stats[0] is not None]
    scale = max(map(abs, means), default=0) or 1
    signed = any(x < 0 for x in means)
    origin = 50 if signed else 0
    bars, rows = [], []
    for label, sample, stats in series:
        avg = stats[0]
        cells = ["—" if x is None else f"{x:,.2f}" for x in stats]
        rows.append(f"<tr><th>{label}</th><td>{len(sample.values)}</td>"
                    f"<td>{sample.missing}</td><td>" + "</td><td>".join(cells) + "</td></tr>")
        width = 0 if avg is None else avg / scale * (100 - origin)
        left = origin + min(0, width)
        color = "#edab72" if width < 0 else "#60e3cd"
        bars.append(f'<div class="bar"><span>{label}</span><div class="track">'
                    f'<i style="left:{left}%;width:{abs(width)}%;background:{color}"></i>'
                    f'</div><b>{cells[0]}</b></div>')

    title = escape(column) + (" · 按" + escape(group) + "分组" if group else "")
    return f"""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline'">
<title>AI DRAFT | {title}</title>
<style>
*{{box-sizing:border-box}}
body{{background:#eff4fa;color:#132943;font:16px/1.6 system-ui,sans-serif;margin:0}}
main{{width:min(940px,94%);margin:4vh auto;overflow-wrap:anywhere}}
header,section{{padding:clamp(16px,4vw,36px);border-radius:20px;margin-bottom:18px}}
header{{background:linear-gradient(113deg,#09172c,#173e58);color:white}}
strong{{color:#60e3cd;letter-spacing:2px}}
h1{{font-size:clamp(24px,4vw,36px);margin:12px 0 4px}}
h2{{font-size:18px;margin:0 0 14px}}
p{{margin:0 0 24px;color:#c8daec}}
.bar{{display:grid;grid-template-columns:22% 1fr 22%;gap:10px;align-items:center;margin-top:12px}}
.track{{position:relative;height:12px;background:#ffffff19;border-radius:4px}}
.track:after{{content:"";position:absolute;left:{origin}%;height:100%;border-left:1px solid #fff9}}
i{{position:absolute;height:100%;border-radius:4px}}
section{{background:white}}
.scroll{{overflow:auto}}
table{{width:100%;white-space:nowrap;border-collapse:collapse}}
th,td{{padding:12px 8px;border-bottom:1px solid #e2eaf4}}
b,td,th{{text-align:right;font-variant-numeric:tabular-nums}}
th:first-child{{text-align:left}}
thead,footer{{color:#526782;font-size:14px}}
</style>
<main><header><strong>AI DRAFT　/　DataSense</strong><h1>{title}</h1>
<p>共 {valid + missing} 条记录　·　有效 {valid}　·　缺失 {missing}</p>
<h2>平均值</h2>{''.join(bars)}</header>
<section><h2>描述统计</h2><div class="scroll"><table>
<thead><tr><th>组别</th><th>有效</th><th>缺失</th><th>平均值</th><th>中位数</th>
<th>最小值</th><th>最大值</th></tr></thead><tbody>{''.join(rows)}</tbody>
</table></div></section>
<footer>缺失值不参与计算。横线表示该组没有有效数值。图表仅描述这份数据，不能据此推断因果关系。</footer>
</main></html>"""


def main():
    parser = argparse.ArgumentParser(description="将本地 CSV 转为离线 HTML 统计报告")
    parser.add_argument("csv", type=Path, help="UTF-8 编码的 CSV 文件")
    parser.add_argument("--value", required=True, help="数值列")
    parser.add_argument("--group", help="可选的分组列")
    parser.add_argument("-o", "--output", type=Path, default=Path("report.html"))
    args = parser.parse_args()
    try:
        with args.csv.open(encoding="utf-8-sig", newline="") as stream:
            groups = summarize(stream, args.value, args.group)
        report = render(groups, args.value, args.group)
        with args.output.open("x", encoding="utf-8") as output:
            output.write(report)
    except FileExistsError:
        parser.error("输出文件已存在，请用 -o 指定其他文件名。")
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(f"已生成 {args.output}，用浏览器打开即可。")


if __name__ == "__main__":
    main()
