"""Fill a findings-doc template with generated tables, so no number is copied by hand.

  python3 -I experiments/single-turn-pilot-2026-11-23/fill_doc.py TEMPLATE TABLES OUT

A template line `<!-- TABLE: Table 2 -->` is replaced by the block of TABLES whose `### ` heading starts with
"Table 2" (the heading, any note under it, and the table), down to the next `### ` heading.
"""
import re
import sys


def blocks(path):
    out, cur = {}, None
    for line in open(path):
        if line.startswith("### "):
            cur = line[4:].strip()
            out[cur] = [line]
        elif cur is not None:
            out[cur].append(line)
    return {k: "".join(v).rstrip() + "\n" for k, v in out.items()}


def main():
    template, tables, out = sys.argv[1:4]
    b = blocks(tables)
    res = []
    for line in open(template):
        m = re.match(r"<!-- TABLE: (.+?) -->\s*$", line)
        if not m:
            res.append(line)
            continue
        hit = [k for k in b if k.startswith(m.group(1))]
        if len(hit) != 1:
            sys.exit("template marker %r matches %d table blocks" % (m.group(1), len(hit)))
        res.append(b[hit[0]])
    open(out, "w").write("".join(res))
    print("wrote", out)


if __name__ == "__main__":
    main()
