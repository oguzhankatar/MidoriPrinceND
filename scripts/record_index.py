"""Index of the records behind the reported values: for every record of the files that hold reported
values, whether it is used (canonical) or superseded, and by which line.
  analysis/empirical_n.jsonl (mode emp): the last record per (cipher, rounds, statistic, input difference) is used
      (last_records in scripts/confirm_eval.py); earlier records of the same key are superseded (identical_result tells
      whether the superseding record gives the same N_emp, i.e. a repeated command);
  analysis/classical_rev.jsonl: every replicate (mode reps) is used; per (cipher, rounds, difference, estimator, budget)
      the last combination record (mode combo) is used;
  analysis/confirm_eval.jsonl: the last record per setting is used.
A record appended later (for example an accidental rerun) changes this index, so `--check` (run by validate_artifact.py)
detects any change of the records behind the reported values.
Usage: python -m scripts.record_index [--check]   -> analysis/record_index.csv"""
import csv, io, json, sys, pathlib

HEAD = ["file", "line", "key", "use", "superseded_by_line", "identical_result"]


def _lines(path):
    p = pathlib.Path(path)
    if not p.is_file():
        return []
    return [(i + 1, json.loads(l)) for i, l in enumerate(p.read_text(encoding="utf-8").splitlines()) if l.strip()]


def index(root="."):
    root = pathlib.Path(root); rows = []

    def add(fname, recs, keyf, valf=None):
        last = {}
        for ln, r in recs:
            k = keyf(r)
            if k is not None:
                last[k] = (ln, r)
        for ln, r in recs:
            k = keyf(r)
            if k is None:
                continue
            lln, lr = last[k]
            if lln == ln:
                rows.append([fname, ln, "|".join(map(str, k)), "canonical", "", ""])
            else:
                same = "" if valf is None else ("yes" if valf(r) == valf(lr) else "no")
                rows.append([fname, ln, "|".join(map(str, k)), "superseded", lln, same])

    add("analysis/empirical_n.jsonl", _lines(root / "analysis/empirical_n.jsonl"),
        lambda r: (r.get("cipher", "midori64"), r["rounds"], r["statistic"], r.get("delta")) if r["mode"] == "emp" else None,
        lambda r: r.get("log2_N_emp"))
    cr = _lines(root / "analysis/classical_rev.jsonl")
    add("analysis/classical_rev.jsonl", cr, lambda r: ("reps", r["seed"], r["T"]) if r["mode"] == "reps" else None)
    add("analysis/classical_rev.jsonl", cr,
        lambda r: ("combo", r["cipher"], r["rounds"], r["delta"], r["estimator"], r["budget"]) if r["mode"] == "combo" else None,
        lambda r: r["stats"]["combo5"]["log2_N_emp"])
    add("analysis/confirm_eval.jsonl", _lines(root / "analysis/confirm_eval.jsonl"), lambda r: ("confirm", r["setting"]))
    rows.sort(key=lambda x: (x[0], x[1]))
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n"); w.writerow(HEAD); w.writerows(rows)
    return buf.getvalue()


if __name__ == "__main__":
    txt = index()
    if "--check" in sys.argv:
        ok = pathlib.Path("analysis/record_index.csv").read_text(encoding="utf-8") == txt
        print("record index", "unchanged" if ok else "DIFFERS from the records"); sys.exit(0 if ok else 1)
    pathlib.Path("analysis/record_index.csv").write_text(txt, encoding="utf-8", newline="\n")
    n = txt.count("\n") - 1
    print("analysis/record_index.csv", n, "records,", txt.count(",superseded,"), "superseded")
