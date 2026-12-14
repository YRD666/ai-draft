"""Unpivot selected CSV columns while retaining all other identifiers."""

from csv_tools import index, parser, run


def melt(names, rows, args):
    measures = [index(names, key) for key in args.columns]
    if len(measures) != len(set(measures)):
        raise ValueError("请勿重复选择同一个指标")
    keep = [i for i in range(len(names)) if i not in measures]
    header = [names[i] for i in keep] + [args.variable, args.value]
    if len(header) != len(set(header)) or not all(name.strip() for name in header):
        raise ValueError("输出列名冲突或为空，请指定 --variable 和 --value")
    table = [header]
    for row in rows:
        ids = [row[i] for i in keep]
        table.extend([*ids, names[i], row[i]] for i in measures)
    return table


if __name__ == "__main__":
    cli = parser("将多个指标列转为长表，其余列原样保留")
    cli.add_argument("--columns", required=True, nargs="+", help="要展开的列名，以空格分隔")
    cli.add_argument("--variable", default="指标", help="指标列名称")
    cli.add_argument("--value", default="数值", help="数值列名称")
    run(cli, melt)
