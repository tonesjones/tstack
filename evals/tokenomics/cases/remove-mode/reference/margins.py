"""Print a sales report from a list of items."""
import argparse
import json


def margin(item):
    if not item["revenue"]:
        return "n/a"
    m = 100 * (item["revenue"] - item["cost"]) / item["revenue"]
    return "(%.1f%%)" % -m if m < 0 else "%.1f%%" % m


def row(item):
    """One report line: name, revenue, then margin."""
    return "%s  %.2f  %s" % (item["name"], item["revenue"], margin(item))


def report(items):
    return "\n".join(row(i) for i in items)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    a = ap.parse_args(argv)
    with open(a.file, encoding="utf-8") as fh:
        print(report(json.load(fh)))


if __name__ == "__main__":
    main()
