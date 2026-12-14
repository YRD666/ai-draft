"""Extract an outline from Markdown ATX headings outside code fences."""

import argparse
import re
from pathlib import Path


def outline(text):
    levels = []
    items = []
    fence = None
    for line in text.splitlines():
        if fence:
            if fence.fullmatch(line):
                fence = None
            continue
        start = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if start:
            marker = start[1]
            # The closing fence can be longer than its opener.
            fence = re.compile(r" {0,3}" + marker + marker[0] + r"*[ \t]*")
            continue
        heading = re.fullmatch(r" {0,3}(#{1,6})([ \t]+.*)", line)
        if not heading:
            continue
        title = re.sub(r"[ \t]+#+[ \t]*$", "", heading[2]).strip()
        if not title:
            continue

        # A jump from H2 to H4 is still a single step beneath its parent.
        depth = len(heading[1])
        while levels and levels[-1] >= depth:
            levels.pop()
        items.append("  " * len(levels) + "- " + title)
        levels.append(depth)
    if not items:
        raise ValueError("没有找到标题，请使用 # 加空格的 Markdown 标题。")
    return "\n".join(items) + "\n"


def main():
    parser = argparse.ArgumentParser(description="从 Markdown 提取分层提纲，略过围栏代码")
    parser.add_argument("paper", type=Path, help="使用 # 至 ###### 标题的 UTF-8 文档")
    parser.add_argument("-o", "--output", type=Path, required=True, help="新建的 Markdown 文件")
    args = parser.parse_args()
    try:
        result = outline(args.paper.read_text(encoding="utf-8-sig"))
        with args.output.open("x", encoding="utf-8") as output:
            output.write(result)
    except FileExistsError:
        parser.error("输出文件已存在，请更换文件名。")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"已生成 {args.output}")


if __name__ == "__main__":
    main()
