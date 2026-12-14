"""Plot a UTF-8 CSV as a standalone SVG, without external dependencies."""

import argparse
import csv
import math
import re
from collections import Counter, defaultdict
from html import escape
from pathlib import Path


MISSING = {"", "na", "n/a", "null", "nan"}
PALETTE = ("#087f83", "#5655bb", "#cd5a29", "#b93275", "#3e7529", "#336abd")


def read_points(stream, x, y, group=None):
    rows = csv.reader(stream, strict=True)
    header = [name.strip() for name in next(rows, [])]
    for key in (x, y, group):
        if key is not None and (not key or header.count(key) != 1):
            raise ValueError(f"请确认列名「{key}」存在且唯一。")
    ix, iy = header.index(x), header.index(y)
    ig = header.index(group) if group else None
    points = defaultdict(Counter)
    skipped = 0
    for row in rows:
        if not row:
            continue
        if len(row) != len(header):
            raise ValueError(f"第 {rows.line_num} 行的列数与表头不一致。")
        values = row[ix].strip(), row[iy].strip()
        if any(v.casefold() in MISSING for v in values):
            skipped += 1
            continue
        try:
            coords = tuple(map(float, values))
            if not all(map(math.isfinite, coords)):
                raise ValueError
        except ValueError:
            raise ValueError(f"第 {rows.line_num} 行的坐标无效。") from None
        label = (row[ig].strip() or "（分组为空）") if group else "全部"
        points[coords][label] += 1
    if not points:
        raise ValueError("没有可绘制的坐标。")
    return points, skipped


def axis(values, start, end):
    """Use evenly spaced ticks, rounding the interval up to a readable step."""
    low, high = min(values), max(values)
    if low == high:
        pad = max(1, abs(low) * .1)
        low, high = low - pad, high + pad
    interval = (high - low) / 6
    if not 0 < interval < math.inf:
        raise ValueError("坐标范围过大或过小，请换算单位后重试。")
    unit = 10 ** math.floor(math.log10(interval))
    step = next(n * unit for n in (1, 2, 2.5, 5, 10) if n * unit >= interval)
    first, last = math.floor(low / step), math.ceil(high / step)

    def position(v):
        return start + (end - start) * ((v / step - first) / (last - first))

    ticks = [(position(i * step), f"{i * step:.10g}") for i in range(first, last + 1)]
    return position, ticks


def safe(value):
    return escape(re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]", "", value))


def render(points, skipped, x, y, group=None):
    totals = Counter()
    for counts in points.values():
        totals.update(counts)
    colors = {name: PALETTE[i] if i < len(PALETTE) else f"hsl({i * 137 % 360},60%,40%)"
              for i, name in enumerate(totals)}
    xpos, xticks = axis([a for a, b in points], 145, 930)
    ypos, yticks = axis([b for a, b in points], 476, 145)
    height = 612 + 34 * ((len(totals) + 2) // 3)
    caption = f"{safe(y)} × {safe(x)}"
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="{height}" '
        f'viewBox="0 0 1024 {height}" font-family="system-ui, sans-serif" fill="#132943">',
        f'<title>{caption}</title>',
        f'<rect width="1024" height="{height}" fill="#f4f8fc"/>',
        '<rect width="1024" height="104" fill="#102842"/>',
        '<text x="50" y="43" font-size="19" fill="#69ebd5" font-weight="700">AI DRAFT</text>',
        f'<text x="50" y="80" font-size="27" fill="white">{caption}</text>',
        f'<text x="972" y="61" text-anchor="end" font-size="18" fill="white">'
        f'有效 {sum(totals.values())}　·　缺失 {skipped}</text>',
        '<rect x="116" y="116" width="844" height="390" rx="12" fill="white"/>',
        f'<text transform="translate(32 312) rotate(-90)" text-anchor="middle">{safe(y)}</text>',
        f'<text x="538" y="558" text-anchor="middle">{safe(x)}</text>',
    ]
    for horizontal, ticks in [(True, yticks), (False, xticks)]:
        for pos, label in ticks:
            line = f'M116 {pos}h844' if horizontal else f'M{pos} 116v390'
            color = "#92a8bc" if label == "0" else "#dbe6ef"
            tx, ty, align = (106, pos + 5, "end") if horizontal else (pos, 528, "middle")
            svg.append(f'<path d="{line}" stroke="{color}"/>')
            svg.append(f'<text x="{tx}" y="{ty}" text-anchor="{align}" font-size="14">{label}</text>')

    # Shared coordinates form one marker, partitioned by group frequency.
    for (a, b), counts in points.items():
        total = sum(counts.values())
        radius = min(25, 7 * math.sqrt(total))
        details = " · ".join(f"{safe(k)} × {v}" for k, v in counts.items())
        svg.append(f'<g transform="translate({xpos(a)} {ypos(b)})" stroke="white" stroke-width="1.5">'
                   f'<title>({a:g}, {b:g}) · {details}</title>')
        angle = 0
        for name, count in counts.items():
            if count == total:
                svg.append(f'<circle r="{radius}" fill="{colors[name]}"/>')
            else:
                start = angle
                angle += math.tau * count / total
                path = (f'M0 0L{radius * math.cos(start)} {radius * math.sin(start)}'
                        f'A{radius} {radius} 0 {int(count * 2 > total)} 1 '
                        f'{radius * math.cos(angle)} {radius * math.sin(angle)}Z')
                svg.append(f'<path d="{path}" fill="{colors[name]}"/>')
        svg.append('</g>')

    for i, (name, count) in enumerate(totals.items()):
        left, top = 65 + i % 3 * 318, 595 + i // 3 * 34
        svg.append(f'<circle cx="{left}" cy="{top}" r="7" fill="{colors[name]}"/>')
        svg.append(f'<text x="{left + 16}" y="{top + 5}">{safe(name)} · {count}</text>')
    note = f"按{safe(group)}分组。 " if group else ""
    svg.append(f'<text x="50" y="{height - 18}" fill="#435e78" font-size="15">'
               f'{note}圆点大小表示同一坐标的记录数，最多显示到 13 条。悬停可查看实际数量。</text>')
    return "\n".join(svg + ["</svg>"])


def main():
    parser = argparse.ArgumentParser(description="从 CSV 绘制离线 SVG 散点图")
    parser.add_argument("csv", type=Path)
    parser.add_argument("--x", required=True, help="横轴数值列")
    parser.add_argument("--y", required=True, help="纵轴数值列")
    parser.add_argument("--group", help="可选分组列")
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        with args.csv.open(encoding="utf-8-sig", newline="") as stream:
            points, skipped = read_points(stream, args.x, args.y, args.group)
        svg = render(points, skipped, args.x, args.y, args.group)
        with args.output.open("x", encoding="utf-8") as output:
            output.write(svg)
    except FileExistsError:
        parser.error("输出文件已存在，请更换文件名。")
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    print(f"已生成 {args.output}，跳过 {skipped} 条坐标缺失的记录。")


if __name__ == "__main__":
    main()
