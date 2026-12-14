"""Format a local CSV reading list as numbered Markdown references."""

import argparse
import csv
import re
from pathlib import Path
from urllib.parse import urlsplit


def plain(value):
    """Treat catalog fields as text even if they contain Markdown syntax."""
    return re.sub(r"([\\`*_{}\[\]<>~])", r"\\\1", value)


def references(stream):
    reader = csv.reader(stream, strict=True)
    fields = [field.strip() for field in next(reader, [])]
    if "题名" not in fields or len(set(fields)) != len(fields):
        raise ValueError("请提供「题名」列，并确保表头列名不重复。")
    entries = []
    for row in reader:
        if not row:
            continue
        if len(row) != len(fields):
            raise ValueError(f"第 {reader.line_num} 行的列数与表头不一致。")
        item = dict(zip(fields, (" ".join(value.split()) for value in row)))
        if not item["题名"]:
            raise ValueError(f"第 {reader.line_num} 行缺少题名。")
        parts = [plain(item[key]) for key in ("作者", "年份", "题名", "来源") if item.get(key)]
        url = item.get("链接")
        if url:
            parsed = urlsplit(url)
            if (parsed.scheme not in ("https", "http") or not parsed.hostname
                    or re.search(r"[\s<>\\]", url)):
                raise ValueError(f"第 {reader.line_num} 行需要完整的 HTTP 或 HTTPS 链接。")
            parts.append(f"<{url}>")
        entries.append(f"{len(entries) + 1}. " + " · ".join(parts))
    if not entries:
        raise ValueError("文献清单为空。")
    return "## 参考文献\n\n" + "\n".join(entries) + "\n"


def main():
    parser = argparse.ArgumentParser(description="按 CSV 排列顺序整理 Markdown 编号文献清单")
    parser.add_argument("csv", type=Path, help="UTF-8 CSV，题名必填，作者、年份、来源、链接可选")
    parser.add_argument("-o", "--output", type=Path, required=True, help="新建的 Markdown 文件")
    args = parser.parse_args()
    try:
        with args.csv.open(encoding="utf-8-sig", newline="") as source:
            result = references(source)
        with args.output.open("x", encoding="utf-8") as output:
            output.write(result)
    except FileExistsError:
        parser.error("输出文件已存在，请更换文件名。")
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(f"已生成 {args.output}")


if __name__ == "__main__":
    main()
