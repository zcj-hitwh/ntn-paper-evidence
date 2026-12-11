"""Reconcile curated manuscript claims with local CSV receipts. Python 3.9+."""
import argparse
import csv
import hashlib
import io
import json
import re
import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

COLUMNS = "series sample population kind metric unit value".split()
CLAIM = "id quote series population kind metric unit n op stated".split()
NUMBER = re.compile(r"[+-]?\d{1,32}(?:\.\d{1,16})?")
KINDS = {"simulation", "measurement", "analysis"}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def decimal_value(s):
    require(isinstance(s, str) and NUMBER.fullmatch(s), "expected a finite decimal string")
    return Fraction(Decimal(s))


def display(x, places):
    # Decimal half-up at the quoted precision, using exact rational arithmetic.
    n = abs(x) * 10 ** places
    k = (2 * n.numerator + n.denominator) // (2 * n.denominator)
    digits = str(k).zfill(places + 1)
    val = digits[:-places] + "." + digits[-places:] if places else digits
    return ("-" if x < 0 and k else "") + val


def local(root, name):
    require(isinstance(name, str) and name and not Path(name).is_absolute(), "expected a relative path")
    p = (root / name).resolve()
    require(p.is_relative_to(root) and p.is_file(), "input missing or outside manifest directory")
    return p.read_bytes()


def lines_of(raw, tex):
    for i, line in enumerate(raw.decode("utf-8-sig").splitlines(), 1):
        if tex:
            # Skip TeX comments, respecting escaped percent signs.
            for m in re.finditer(r"(\\*)%", line):
                if len(m.group(1)) % 2 == 0:
                    line = line[:m.start()]
                    break
        yield i, line


def read_series(raw):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    require(reader.fieldnames and sorted(reader.fieldnames) == sorted(COLUMNS), "incorrect CSV header")
    groups, seen = {}, set()
    for row in reader:
        loc = reader.line_num
        require(set(row) == set(COLUMNS) and all(isinstance(v, str) and v.strip() == v and v for v in row.values()),
                f"CSV line {loc}: missing or malformed cell")
        key = row["series"], row["sample"]
        require(key not in seen, f"CSV line {loc}: duplicate series/sample {key}")
        seen.add(key)
        require(row["kind"] in KINDS, f"CSV line {loc}: unknown evidence kind")
        row["number"] = decimal_value(row["value"])
        row["line"] = loc
        groups.setdefault(key[0], []).append(row)
    require(groups, "no receipt rows")
    for key, rows in groups.items():
        require(all(len({r[k] for r in rows}) == 1 for k in ("population", "metric", "unit", "kind")),
                f"{key}: mixed metadata within series")
    return groups


def inspect_claim(c, lines, groups):
    require(isinstance(c, dict) and set(c) == set(CLAIM), "incorrect claim fields")
    require(all(isinstance(c[k], str) and c[k].strip() == c[k] and c[k] for k in CLAIM if k != "n"),
            "claim fields must be nonempty strings")
    require(type(c["n"]) is int and c["n"] > 0, "n must be a positive integer")
    require(c["op"] in {"mean", "sum", "count_true"} and c["kind"] in KINDS, "unknown operation or kind")
    target = decimal_value(c["stated"])
    places = len(c["stated"].partition(".")[2])
    matches = [i for i, line in lines for _ in range(line.count(c["quote"]))]
    result = dict(id=c["id"], quote=c["quote"], series=c["series"], claimed={k: c[k] for k in ("metric","unit","population","kind","n","op","stated")},
                  manuscript_lines=matches, csv_lines=[], samples=[], computed=None)
    def finish(status, reason):
        return dict(result, status=status, reason=reason)

    if len(matches) != 1:
        return finish("UNRESOLVED", f"Expected one quote occurrence, found {len(matches)}.")
    pattern = r"(?<![\w.+-])" + re.escape(c["stated"]) + r"(?!\w|\.\d)"
    if not re.search(pattern, c["quote"]):
        return finish("UNRESOLVED", "Stated numeral does not occur as a token in the anchored quote.")
    rows = groups.get(c["series"])
    if not rows:
        return finish("UNRESOLVED", "No receipts for this series.")
    result.update(csv_lines=[r["line"] for r in rows], samples=[r["sample"] for r in rows])
    meta = {k: rows[0][k] for k in ("metric", "unit", "kind", "population")}
    meta["n"] = len(rows)
    result["observed"] = meta
    bad = [f"{k}: claim={c[k]}, receipts={v}" for k, v in meta.items() if c[k] != v]
    if bad:
        return finish("SCOPE_MISMATCH", ", ".join(bad))
    values = [r["number"] for r in rows]
    if c["op"] == "count_true":
        require(meta["unit"] == "boolean" and all(v in (0, 1) for v in values), "count_true requires Boolean 0/1 receipts")
    total = sum(values, Fraction(0))
    calc = total / len(values) if c["op"] == "mean" else total
    result["exact"] = str(calc)
    result["computed"] = display(calc, places)
    if decimal_value(result["computed"]) != target:
        return finish("CONTRADICTED", "Receipt statistic differs at the quoted precision.")
    return finish("MATCH", "Declared statistic and scope agree.")


def audit(manifest):
    manifest = Path(manifest).resolve()
    mb = manifest.read_bytes()
    cfg = json.loads(mb.decode("utf-8-sig"))
    require(isinstance(cfg, dict) and set(cfg) == {"manuscript", "receipts", "claims"}, "incorrect manifest fields")
    require(isinstance(cfg["claims"], list) and cfg["claims"], "empty claim list")
    ms, rs = [local(manifest.parent, cfg[k]) for k in ("manuscript", "receipts")]
    lines = list(lines_of(ms, cfg["manuscript"].lower().endswith(".tex")))
    groups = read_series(rs)
    rows = [inspect_claim(c, lines, groups) for c in cfg["claims"]]
    require(len({r["id"] for r in rows}) == len(rows), "duplicate claim id")
    sha = lambda data: hashlib.sha256(data).hexdigest()
    return dict(manuscript=cfg["manuscript"], receipts=cfg["receipts"],
                sha256=dict(manifest=sha(mb), manuscript=sha(ms), receipts=sha(rs)), rows=rows)


def markdown(report):
    def esc(x):
        return str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("|", r"\|").replace("\n", " ")
    out = ["# Manuscript evidence ledger", "",
           f"Manuscript: {esc(report['manuscript'])}. Receipts: {esc(report['receipts'])}.",
           "", "| ID / source line | Quoted claim | Series / CSV lines | Computed | Check | Evidence |",
           "|---|---|---|---:|---|---|"]
    for r in report["rows"]:
        nums = lambda v: ", ".join(map(str, v)) or "—"
        cells = [f"{r['id']} / {nums(r['manuscript_lines'])}", r["quote"],
                 f"{r['series']} / {nums(r['csv_lines'])}", r["computed"] if r["computed"] is not None else "—",
                 r["status"], r["reason"]]
        out.append("| " + " | ".join(map(esc, cells)) + " |")
    out.extend(["", "Input SHA-256 digests", ""])
    out.extend(f"- {label}: \x60{val}\x60" for label, val in report["sha256"].items())
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("manifest", type=Path)
    ap.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = ap.parse_args(argv)
    try:
        report = audit(args.manifest)
    except (ValueError, OSError, csv.Error) as exc:
        print(f"Invalid inputs: {exc}", file=sys.stderr)
        return 2
    print(markdown(report) if args.format == "markdown" else json.dumps(report, ensure_ascii=False, indent=2))
    return int(any(r["status"] != "MATCH" for r in report["rows"]))


if __name__ == "__main__":
    sys.exit(main())
