"""Check the released data files and recalculate the main study summaries offline."""
import csv
import json
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import prod
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
if not __debug__:
    raise SystemExit("Run Python without -O to enable the checks.")


def rows(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def total(records, column):
    return sum(int(row[column]) for row in records)


def check_files():
    paths = set()
    for entry in (ROOT / "SHA256SUMS").read_text().splitlines():
        digest, name = entry.split("  ")
        assert (ROOT / name).parent == DATA
        assert sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
        paths.add(name)
    assert paths == {str(p.relative_to(ROOT).as_posix()) for p in DATA.iterdir() if p.is_file()}
    print(f"Checksums verified for {len(paths)} files.")


def check_trees():
    trees = [json.loads(line) for line in (DATA / "trees.jsonl").read_text().splitlines()]
    identifiers = {r["id"] for r in trees}
    sources = rows("sources")
    assert len(identifiers) == len(trees) == len(sources) == 70
    assert identifiers == {r["id"] for r in sources}
    assert Counter(r["group"] for r in sources) == {"A": 29, "B": 41}
    size, best = [], []
    successful = 0
    for t in trees:
        m, p, s = t["sites"], t["parents"], t["state"]
        assert len(p) == len(s) == m + 1 and p[0] == -1 and s[0] == 1
        assert all(0 <= p[i] < i and 0 <= s[i] <= 7 for i in range(1, len(s)))
        leaves = set(range(1, len(p))) - set(p)
        assert len(leaves) == t["leaves"] and all(s[i] for i in leaves)
        assert sum(bool(x) for x in s[1:]) == t["assigned"]
        assert (int(t["classes"]) - 1).bit_length() == t["bits"] + 1
        n = int(t["states"])
        assert n == 8 ** m
        counts = {key: int(v) for key, v in t["order_counts"].items()}
        assert set(counts) == set(t["order_safe"]) == {"original", "reverse", "small_first", "large_first"}
        peak = max(counts.values())
        winners = {k for k in counts if counts[k] == peak}
        assert winners == set(t["maximizers"])
        assert 0 <= min(counts.values()) <= peak <= int(t["size_count"]) <= n
        size.append(Fraction(int(t["size_count"]), n))
        best.append(Fraction(peak, n))
        successful += all(t["order_safe"][k] for k in winners)
    pct = [float(sum(values) * 100 / len(trees)) for values in (size, best)]
    saved = sum(t["size_safe"] for t in trees)
    assert [round(x, 2) for x in pct] == [93.65, 92.25]
    assert (saved, successful) == (53, 70)
    print(f"Uniform coverage, size vs. best sibling order: {pct[0]:.2f}% vs. {pct[1]:.2f}%")
    print(f"Protected snapshots: {saved}/70 vs. {successful}/70")
    data = rows("encodings")
    assert len(data) == 630
    assert {(r["id"], r["observed"], r["k"]) for r in data} == set(product(identifiers, ["leaf","named","all"], "012"))
    leaf = [r for r in data if (r["observed"], r["k"]) == ("leaf", "1")]
    controls = rows("controls")
    assert len(controls) == 70 and {r["id"] for r in controls} == identifiers
    widths = {r["id"]: int(r["joint_bits"]) for r in leaf}
    assert all(widths[t["id"]] == t["bits"] + 1 for t in trees)
    assert total(leaf, "choice_bits") == 2755 and total(leaf, "joint_bits") == 2639
    assert (prod(int(t["classes"]) for t in trees) - 1).bit_length() == 2604

    def padded(table, column):
        return sum((int(row[column]) + 7) // 8 for row in table)

    assert [padded(leaf, k) for k in ("choice_bits", "joint_bits")] == [375, 364]
    assert [padded(controls, k) for k in ("sparse_bits", "sparse_pruned_bits")] == [333, 332]
    print("Per-file padding, branch choice / tree / sparse / pruned sparse: 375 / 364 / 333 / 332 bytes")


def reads(mask):
    # Root 1. Write 2 at one of six sites and clear one of the five optional sites.
    assert len(mask) == 5 and set(mask) <= {"0", "1"}
    after_write, after_clear = [], []
    for w in range(6):
        state = [1] + list(map(int, mask))
        state[w] = 2
        after_write.append(next(x for x in reversed(state) if x))
        for c in range(1, 6):
            changed = state.copy()
            changed[c] = 0
            after_clear.append(next(x for x in reversed(changed) if x))
    return after_write, after_clear


def check_fields():
    limits = {"raw": 5, "deepest_two": 2, "deepest_one": 1, "empty": 0}
    scores = Counter()
    pairs = defaultdict(dict)
    groups = defaultdict(Counter)
    cases = rows("masks")
    assert len(cases) == 512
    for r in cases:
        mode, rule, policy = r["history"], r["writer"], r["post"]
        target, raw = r["true_mask"], r["raw_mask"]
        keep = [i for i, x in enumerate(raw) if x == "1"]
        while len(keep) > limits[policy]:
            keep.pop(0)
        assert r["out_mask"] == "".join("1" if i in keep else "0" for i in range(5))
        gold, answer = reads(target), reads(r["out_mask"])
        first, last = [[x != y for x, y in zip(a, b)] for a, b in zip(gold, answer)]
        both = [v or first[j // 5] for j, v in enumerate(last)]
        counts = dict(equivalent=int(not any(both)), write_errors=sum(first),
                      final_errors=sum(last), any_step_errors=sum(both))
        assert all(int(r[k]) == v for k, v in counts.items())
        scores[policy] += counts["equivalent"]
        pairs[mode, rule, target, raw][policy] = counts["equivalent"]
        groups[mode, rule, policy].update(counts)
    assert len(pairs) == 128 and all(set(p) == set(limits) for p in pairs.values())
    assert all(p["raw"] == p["deepest_two"] for p in pairs.values())
    assert [scores[k] for k in limits] == [92, 92, 15, 4]
    assert sum(p["deepest_two"] > p["deepest_one"] for p in pairs.values()) == 79
    assert sum(p["deepest_two"] < p["deepest_one"] for p in pairs.values()) == 2
    for r in rows("ablation"):
        g = groups[r["history"], r["writer"], r["post"]]
        assert all(int(r[key]) == value for key, value in g.items())
    print("Behavioral matches among 128 field outputs, raw / two / one / empty: 92 / 92 / 15 / 4")


def check_summaries():
    limits = [r for r in rows("widths") if r["q"] == "1"]
    assert [total(limits, k) for k in ("distinct", "merge_without_bit", "saves_bit")] == [989, 490, 132]
    projects = rows("editorconfig")
    assert [total(projects, k) for k in ("groups", "tested_keys", "ordinary", "boundary")] == [88, 352, 2, 8]
    assert total(rows("models"), "responses") == 256
    for r in rows("chains"):
        if r["strategy"] in ("exact", "explicit_ids", "raw"):
            assert r["safe"] == r["states"] and int(r["incorrect_reads"]) == 0
    print("Checked enumeration, EditorConfig, model and chain summaries.")


if __name__ == "__main__":
    check_files()
    check_trees()
    check_fields()
    check_summaries()
