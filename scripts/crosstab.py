"""Build a contingency table with counts or row percentages."""

from collections import Counter
from csv_tools import index, missing, parser, run


def crosstab(names, rows, args):
    i, j = index(names, args.rows), index(names, args.cols)
    if i == j:
        raise ValueError("请选择两个不同的分类列")
    counts = Counter()
    totals = Counter()
    columns = {}
    for row in rows:
        a, b = row[i].strip(), row[j].strip()
        if missing(a) or missing(b):
            continue
        counts[a, b] += 1
        totals[a] += 1
        columns[b] = None
    if not totals:
        raise ValueError("没有两列都有效的记录")
    print(f"排除缺失记录 {len(rows) - sum(totals.values())} 条")
    table = [[f"{args.rows} / {args.cols}", *columns, "有效行数"]]
    for a, n in totals.items():
        values = [counts[a, b] for b in columns]
        if args.percent:
            values = [f"{v / n:.1%}" for v in values]
        table.append([a, *values, n])
    return table


if __name__ == "__main__":
    cli = parser("按首次出现的类别顺序生成 Markdown 交叉表，排除任一分类列缺失的记录")
    cli.add_argument("--rows", required=True, help="行分类列")
    cli.add_argument("--cols", required=True, help="列分类列")
    cli.add_argument("--percent", action="store_true", help="显示行内百分比")
    run(cli, crosstab, as_markdown=True)
