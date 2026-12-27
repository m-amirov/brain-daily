"""Deterministic checks for the six private Brain Daily draft puzzles."""
from itertools import permutations, combinations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def require(ok, message):
    if not ok:
        raise ValueError(message)

def order_rule(seq, rule):
    pos = seq.index(rule["a"])
    op = rule["op"]
    if op == "immediately_before":
        return pos + 1 == seq.index(rule["b"])
    if op == "before":
        return pos < seq.index(rule["b"])
    if op == "not_edge":
        return 0 < pos < len(seq) - 1
    if op == "not_first":
        return pos != 0
    raise ValueError(f"Unknown order rule {op}")

def code_rule(seq, rule):
    op = rule["op"]
    if op == "sum_eq":
        return sum(seq[i] for i in rule["indices"]) == rule["value"]
    if op == "offset_eq":
        return seq[rule["left"]] == seq[rule["right"]] + rule["offset"]
    if op == "odd":
        return seq[rule["index"]] % 2 == 1
    raise ValueError(f"Unknown code rule {op}")

def solve(spec):
    t = spec["type"]
    if t == "order":
        return [list(s) for s in permutations(spec["items"])
                if all(order_rule(s, r) for r in spec["rules"])]
    if t == "code":
        return [list(s) for s in permutations(spec["items"], spec["length"])
                if all(code_rule(s, r) for r in spec["rules"])]
    if t == "grid_left":
        return [f"{spec['row_labels'][r]}{c+1}" for r, row in enumerate(spec["grid"])
                for c, cell in enumerate(row) if c > 0
                and cell["shape"] == spec["target_shape"]
                and cell["label"] == spec["target_label"]
                and row[c-1]["shape"] == spec["left_shape"]]
    if t == "duplicate_rows":
        return [[a, b] for a, b in combinations(spec["rows"], 2)
                if spec["rows"][a] == spec["rows"][b]]
    if t == "count_rows":
        return [k for k, row in spec["rows"].items()
                if row[0] != spec["first_not"]
                and all(row.count(shape) == n for shape, n in spec["counts"].items())]
    raise ValueError(f"Unsupported mechanic {t}")

def verify_puzzle(p):
    ident = p["id"]
    require(p["format"] in {"logic", "visual"}, ident + ": format")
    require(p["rev"] >= 1 and p["prompt"] and p["explanation"] and p["origin"], ident + ": incomplete")
    opts = p["options"]
    spec = p["proof"]
    require(2 < len(opts) <= 4 and len(set(opts)) == len(opts), ident + ": duplicate choices")
    require(len(opts) == len(spec["candidates"]), ident + ": count mismatch")
    # Cross-check human-readable choices against solver candidates, not just answer ID.
    for title, candidate in zip(opts, spec["candidates"]):
        if spec["type"] == "order":
            rendered = " · ".join(spec["labels"][x] for x in candidate)
        elif spec["type"] == "code":
            rendered = "".join(str(x) for x in candidate)
        elif spec["type"] == "duplicate_rows":
            rendered = " и ".join(candidate)
        else:
            rendered = candidate
        require(title == rendered, ident + ": option differs from proof candidate")
    solutions = solve(spec)
    require(len(solutions) == 1, f"{ident}: expected one solution, got {len(solutions)}")
    require(p["solution"] == solutions[0], ident + ": declared solution mismatch")
    matches = [i for i, c in enumerate(spec["candidates"]) if c == solutions[0]]
    require(len(matches) == 1, ident + ": no unique answer among options")
    require(p["answer"] == "ABCD"[matches[0]], ident + ": answer option mismatch")
    return f"{ident}: {p['answer']} ({p['options'][matches[0]]})"

def verify_all(data):
    require(data["schema"] == 1 and data["published"] is False, "Unexpected schema/published state")
    rows = data["puzzles"]
    require(len(rows) == 6 and len({p["id"] for p in rows}) == 6, "Expected six unique IDs")
    require(sum(p["format"] == "logic" for p in rows) == 3, "Expected three logic tasks")
    require(sum(p["format"] == "visual" for p in rows) == 3, "Expected three visual tasks")
    return [verify_puzzle(p) for p in rows]

if __name__ == "__main__":
    data = json.loads((ROOT / "content/pilot.json").read_text(encoding="utf-8"))
    results = verify_all(data)
    for result in results:
        print(result)
    print(f"PASS: {len(results)}/6 unique solutions. Human-readable prompt/visual inspection separate.")
