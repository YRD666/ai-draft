"""Turn selected CSV columns into a Markdown table."""

from csv_tools import index, parser, run


def table(names, rows, args):
    if args.limit is not None and args.limit < 1:
        raise ValueError("--limit 必须为正整数")
    selected = args.columns or names
    positions = [index(names, key) for key in selected]
    return [selected] + [[row[i] for i in positions] for row in rows[:args.limit]]


if __name__ == "__main__":
    cli = parser("选列并导出 Markdown 表格，保留原始数值精度")
    cli.add_argument("--columns", nargs="+", help="按所需顺序指定列名")
    cli.add_argument("--limit", type=int, help="仅导出前几行")
    run(cli, table, as_markdown=True)
