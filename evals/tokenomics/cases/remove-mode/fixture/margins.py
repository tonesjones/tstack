"""Print a sales report from a list of items."""
import argparse
import json

LEGACY_WIDTH = 24


def row(item):
    """One report line: name, then revenue."""
    return "%s  %.2f" % (item["name"], item["revenue"])


def legacy_row(item):
    """One line of the old fixed-width report."""
    return item["name"].ljust(LEGACY_WIDTH) + str(round(item["revenue"]))


def report(items, legacy=False):
    fmt = legacy_row if legacy else row
    return "\n".join(fmt(i) for i in items)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--legacy", action="store_true", help="use the old fixed-width format")
    a = ap.parse_args(argv)
    with open(a.file, encoding="utf-8") as fh:
        print(report(json.load(fh), a.legacy))


if __name__ == "__main__":
    main()
