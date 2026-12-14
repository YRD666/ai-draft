"""Shared file handling for the small, offline CSV commands."""

import argparse
import csv
from html import escape
from pathlib import Path

MISSING = {"", "na", "null", "nan", "n/a"}


def missing(value):
    return value.strip().casefold() in MISSING


def parser(description):
    cli = argparse.ArgumentParser(description=description)
    cli.add_argument("source", type=Path, help="UTF-8 CSV 文件")
    cli.add_argument("-o", "--output", type=Path, required=True, help="新文件路径")
    return cli


def read_table(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        names = [v.strip() for v in next(reader, [])]
        if not names or not all(names) or len(names) != len(set(names)):
            raise ValueError("请提供非空、不重复的列名")
        rows = []
        for row in reader:
            if not row:
                continue
            if len(row) != len(names):
                raise ValueError(f"第 {reader.line_num} 行列数与表头不一致")
            rows.append(row)
    if not rows:
        raise ValueError("CSV 没有数据行")
    return names, rows


def index(names, column):
    if column not in names:
        raise ValueError(f"找不到列「{column}」，可用列为 {'、'.join(names)}")
    return names.index(column)


def markdown(table):
    def cell(value):
        text = escape(str(value), quote=False).replace("\\", "&#92;")
        for char in "|[]*_~`":
            text = text.replace(char, f"&#{ord(char)};")
        return "<br>".join(text.splitlines())

    lines = ["| " + " | ".join(map(cell, row)) + " |" for row in table]
    lines.insert(1, "|" + " --- |" * len(table[0]))
    return "\n".join(lines) + "\n"


def run(cli, transform, *, as_markdown=False):
    args = cli.parse_args()
    try:
        names, rows = read_table(args.source)
        table = transform(names, rows, args)
        if as_markdown:
            text = markdown(table)
            with args.output.open("x", encoding="utf-8") as file:
                file.write(text)
        else:
            with args.output.open("x", encoding="utf-8-sig", newline="") as file:
                csv.writer(file).writerows(table)
    except FileExistsError:
        cli.error("输出已存在，请用 -o 选择新文件名")
    except (OSError, csv.Error, ValueError) as exc:
        cli.error(str(exc))
    print(f"已生成 {args.output}，共 {len(table) - 1} 行数据")
