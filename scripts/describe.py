"""Summarize missingness and numeric ranges without printing raw text values."""

from decimal import Decimal, InvalidOperation
from csv_tools import missing, parser, run


def numeric_range(values):
    try:
        numbers = [Decimal(value) for value in values]
    except InvalidOperation:
        return None
    if not all(v.is_finite() for v in numbers):
        return None
    return str(min(numbers)), str(max(numbers))


def describe(names, rows, args):
    table = [["列名", "内容", "有效数", "缺失数", "缺失比例", "不同值数", "最小值", "最大值"]]
    for i, name in enumerate(names):
        values = [row[i].strip() for row in rows if not missing(row[i])]
        count = len(values)
        limits = numeric_range(values) if count else None
        kind = "数值" if limits else ("文本或混合" if count else "全缺失")
        table.append([name, kind, count, len(rows) - count,
                      f"{(len(rows) - count) / len(rows):.1%}", len(set(values)),
                      *(limits or ("—", "—"))])
    return table


if __name__ == "__main__":
    run(parser("生成各列的缺失比例、取值数量与数值范围表"), describe, as_markdown=True)
