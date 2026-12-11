"""Release check of the code-and-results archive. Exit code 0 only if every check passes.

Usage: python validate_artifact.py <archive.zip | extracted archive root>

Checks
  1. MANIFEST.sha256 exists; every listed file exists and has the listed SHA-256; no file is missing from it.
  2. No platform or cache files (.DS_Store, __MACOSX/, Thumbs.db, __pycache__/, *.pyc) in a zip; in an extracted folder
     such files, which running Python or a file manager creates, are ignored.
  3. Every training record in results_v2/results.jsonl has its weights (results_v2/<run_id>.pt) and its test scores
     (results_v2/<scores_file>, listed in SCORES.sha256; score files that are present must match it, the others are
     in the release archive); every weight file belongs to a record; the hashes in analysis/model_hashes.txt match.
  4. Every run of analysis/run_ledger.csv with dir results_v2 has a training record.
  5. Every record file named in README.md exists.
  6. analysis/record_index.csv (which record is behind each reported value) matches the records (scripts/record_index.py).
A zip is extracted to a temporary directory first, so the check sees exactly what a reader unpacks."""
import sys, json, csv, re, hashlib, pathlib, tempfile, zipfile
sys.dont_write_bytecode = True                     # the check itself must not create cache files

JUNK = re.compile(r"(^|/)(\.DS_Store|Thumbs\.db|__MACOSX|__pycache__)(/|$)|\.pyc$")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check(root, archive=True):
    root = pathlib.Path(root); errors = []; err = errors.append
    files = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    if not archive:                      # an extracted folder: caches written by running the code are not shipped files
        files = {f for f in files if not JUNK.search(f) and not f.startswith(".git/")}
    # 1. manifest
    man = root / "MANIFEST.sha256"
    if not man.is_file():
        return ["MANIFEST.sha256 missing"]
    listed = {}
    for line in man.read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, f = line.split("  ", 1); listed[f] = h
    for f, h in listed.items():
        if f not in files:
            err(f"listed but missing: {f}")
        elif sha(root / f) != h:
            err(f"hash mismatch: {f}")
    scores = dict(l.split("  ", 1)[::-1] for l in (root / "SCORES.sha256").read_text(encoding="utf-8").splitlines()
                  if l.strip()) if (root / "SCORES.sha256").is_file() else {}
    for f in sorted(files - set(listed) - {"MANIFEST.sha256"} - set(scores)):
        err(f"not in the manifest: {f}")
    # 2. platform and cache files
    for f in sorted(files):
        if JUNK.search(f):
            err(f"platform or cache file: {f}")
    # 3. weights and scores of every training record
    recs = [json.loads(l) for l in (root / "results_v2/results.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    ids = {r["run_id"] for r in recs}
    for r in recs:
        if f"results_v2/{r['run_id']}.pt" not in files:
            err(f"weights missing: results_v2/{r['run_id']}.pt")
        sf = f"results_v2/{r['scores_file']}"
        if sf not in scores:
            err(f"scores not listed in SCORES.sha256: {sf}")
        elif sf in files and sha(root / sf) != scores[sf]:
            err(f"scores differ from SCORES.sha256: {sf}")
    for f in files:
        m = re.fullmatch(r"results_v2/([0-9a-f]{12})\.pt", f)
        if m and m.group(1) not in ids:
            err(f"weights without a record: {f}")
    mh = root / "analysis/model_hashes.txt"
    if mh.is_file():
        for line in mh.read_text(encoding="utf-8").splitlines():
            if line.strip():
                h, f = line.split(None, 1)
                if f in files and sha(root / f) != h:
                    err(f"model hash differs from analysis/model_hashes.txt: {f}")
    # 4. run ledger
    for row in csv.DictReader(open(root / "analysis/run_ledger.csv", encoding="utf-8")):
        if row["dir"] == "results_v2" and row["run_id"] not in ids:
            err(f"ledger run without a training record: {row['run_id']}")
    # 5. record files named in the README
    readme = (root / "README.md").read_text(encoding="utf-8")
    for f in sorted(set(re.findall(r"`((?:analysis|results_v2|results_baseline|probes)/[^`*<>]+?\.(?:jsonl|json|csv|md|txt|npz))`", readme))):
        if f not in files:
            err(f"named in README.md but missing: {f}")
    # 6. record index
    sys.path.insert(0, str(root))
    try:
        import importlib; RI = importlib.import_module("scripts.record_index")
        if (root / "analysis/record_index.csv").read_text(encoding="utf-8") != RI.index(root):
            err("analysis/record_index.csv does not match the records (a record was added or changed)")
    except (ImportError, OSError) as e:
        err(f"record index not checked: {e}")
    finally:
        sys.path.remove(str(root))
    return errors


if __name__ == "__main__":
    src = pathlib.Path(sys.argv[1])
    if src.suffix == ".zip":
        with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(src) as z:
            names = z.namelist()
            tops = {n.split("/", 1)[0] for n in names}
            assert len(tops) == 1, f"archive must have one top-level directory, has {sorted(tops)[:5]}"
            z.extractall(tmp)
            errors = check(pathlib.Path(tmp) / tops.pop())
    else:
        errors = check(src, archive=False)
    for e in errors[:50]:
        print("FAIL", e)
    print(f"{len(errors)} problem(s)" if errors else "artefact OK")
    sys.exit(1 if errors else 0)
