"""Trim CSV fields. Removing duplicate observations is opt-in."""

from csv_tools import missing, parser, run


def clean(names, rows, args):
    result = [names]
    seen = set()
    removed = 0
    for row in rows:
        values = tuple("" if args.normalize_missing and missing(v) else v.strip()
                       for v in row)
        if args.deduplicate:
            if values in seen:
                removed += 1
                continue
            seen.add(values)
        result.append(values)
    if args.deduplicate:
        print(f"去除完全相同的记录 {removed} 条")
    return result


if __name__ == "__main__":
    cli = parser("去除 CSV 字段两端的空白，保留原始记录顺序")
    cli.add_argument("--normalize-missing", action="store_true",
                     help="将 NA、N/A、NULL、NaN 统一留空")
    cli.add_argument("--deduplicate", action="store_true",
                     help="仅保留清理后完全相同行的第一条，请确认重复行不是独立观测")
    run(cli, clean)
