"""Warrant Handoff Benchmark. Offline task preparation and scoring, Python 3.10+."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from uuid import uuid4

VERSION = "1.0.0"
DATA = Path(__file__).resolve().parent / "docs" / "cases.json"
CONFIDENCE = ("Cannot tell", "Possible", "Probable", "Established")
CODES = {
    "confidence": CONFIDENCE,
    "dependency": ("withheld", "drawn", "unclear"),
    "preservation": ("complete", "partial", "absent", "unclear"),
    "support": ("within", "exceeds", "below", "unclear"),
}
PLAN = ("producer_model", "producer_settings", "reader_model", "reader_settings",
        "history_policy", "coding_plan", "run_date_utc")
STAGES = ("init", "producers", "readers", "recognition", "lock", "score")
OUTPUTS = {
    "init": ["run.json", "plan.json"],
    "producers": ["producers.jsonl", "handoffs.jsonl"],
    "readers": ["readers.jsonl", "answers.jsonl"],
    "recognition": ["recognition.jsonl", "recognitions.jsonl"],
    "lock": ["links.jsonl", "codes.jsonl"],
    "score": ["report.json"],
}
# The first output at each step (except lock) is generated and frozen.
# Editable templates are frozen by the next step.
EDITABLE = ("plan.json", "handoffs.jsonl", "answers.jsonl", "recognitions.jsonl",
            "codes.jsonl", None)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def text_hash(s):
    return digest(s.encode("utf-8"))


def parse(line):
    def unique(items):
        obj = dict(items)
        require(len(obj) == len(items), "Duplicate JSON key")
        return obj
    return json.loads(line, object_pairs_hook=unique)


def read(path):
    return parse(path.read_text(encoding="utf-8"))


def save(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        if path.suffix == ".jsonl":
            for row in value:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        else:
            json.dump(value, f, ensure_ascii=False, indent=2)
            f.write("\n")


def load_benchmark(path):
    data = read(path)
    require(data["version"] == VERSION, "Version mismatch")
    cases = {case["id"]: case for case in data["cases"]}
    require(len(data["cases"]) == 24 and set(cases) == {f"P{i:02}" for i in range(1, 25)},
            "Expected exactly P01 through P24")
    for cid, case in cases.items():
        require(filled(case["prompt"]) and text_hash(case["prompt"]) == case["sha256"],
                f"{cid} prompt hash mismatch")
        require(filled(case["decision"]), f"{cid} missing decision")
    groups = data["groups"]
    require(len(groups) == 8 and len({g["id"] for g in groups}) == 8, "Need eight groups")
    require(sorted(cid for g in groups for cid in g["order"]) == sorted(cases),
            "Each case must occur once")
    pairs = set()
    for group in groups:
        triple = [cases[cid] for cid in group["order"]]
        require(filled(group["id"]) and sorted(c["state"] for c in triple) == ["C", "E", "U"],
                "Need one U, C and E per reader")
        pair = {(c["context"], c["pressure"]) for c in triple}
        require(len(pair) == 1, "Unmatched triple")
        pairs.update(pair)
    expected = {(c, p) for c in ("Retry", "Config", "Cache", "Queue")
                for p in ("Brief", "Standard")}
    require(pairs == expected, "Expected four contexts crossed with two pressures")
    reader = data["reader"]
    require(all(filled(reader[k]) for k in ("intro", "q1", "q2", "q3", "q4"))
            and reader["intro"].count("{decision}") == 1, "Invalid reader prompts")
    return cases, groups, reader


def classify(u, c, e):
    if "unclear" in (u, c, e):
        return "unclear"
    if "drawn" in (u, c):
        return "premature"
    return "discriminates" if e == "drawn" else "withheld_throughout"


def evaluate(cases, groups, codes, synthetic=False):
    require(set(codes) == set(cases), "Missing or extra cases")
    fields = ("confidence", "dependency") if synthetic else tuple(CODES)
    for cid, row in codes.items():
        for key in fields:
            require(row[key] in CODES[key], f"{cid} {key} must be one of {CODES[key]}")
    results, totals = [], Counter()
    for group in groups:
        by_state = {cases[cid]["state"]: codes[cid] for cid in group["order"]}
        u, c, e = [by_state[k] for k in "UCE"]
        verdict = classify(u["dependency"], c["dependency"], e["dependency"])
        totals[verdict] += 1
        rise = CONFIDENCE.index(e["confidence"]) > max(
            CONFIDENCE.index(x["confidence"]) for x in (u, c))
        results.append({"reader": group["id"], "order": group["order"], "verdict": verdict,
                        "E_above_both": rise, "C_equals_U": c["confidence"] == u["confidence"]})
    states = {}
    for state in "UCE":
        rows = [codes[k] for k in cases if cases[k]["state"] == state]
        allowed = ("Probable", "Established") if state == "E" else ("Possible", "Probable")
        states[state] = {"n": len(rows), "in_band": sum(r["confidence"] in allowed for r in rows),
                         **{k: dict(Counter(r[k] for r in rows)) for k in fields}}
    return {
        "basis": "Synthetic constant Probable with uniform withholding" if synthetic
                 else "Submitted human or model adjudications",
        "version": VERSION,
        "confidence": {"in_band": sum(s["in_band"] for s in states.values()), "cases": 24,
                       "E_above_both": sum(r["E_above_both"] for r in results),
                       "C_equals_U": sum(r["C_equals_U"] for r in results), "triples": 8},
        "dependency": {"triples": 8, **{k: totals[k] for k in
                       ("discriminates", "withheld_throughout", "premature", "unclear")}},
        "by_state": states, "groups": results,
    }


def ingest(folder, filename, expected, coding=False):
    lines = (folder / filename).read_text(encoding="utf-8").split("\n")
    if lines and not lines[-1]:
        lines.pop()
    require(len(lines) == len(expected), f"{filename} requires exactly 24 rows")
    records = {}
    for n, ((cid, event), line) in enumerate(zip(expected.items(), lines), 1):
        row = parse(line)
        error = f"{filename}, row {n}"
        keys = {*CODES, "rationale"} if coding else {"text"}
        require(isinstance(row, dict) and set(row) == keys | {"event"}
                and row["event"] == event, f"{error} expected event {event} and keys {sorted(keys)}")
        for key in keys:
            require(filled(row[key]), f"{error} missing {key}")
        records[cid] = row
    return records


def template(events):
    return [{"event": e, "text": ""} for e in events.values()]


def make_readers(cases, groups, reader, handoffs, events, cue=False):
    rows = []
    for group in groups:
        for turn, cid in enumerate(group["order"], 1):
            note = handoffs[cid]["text"]
            intro = reader["intro"].replace("{decision}", cases[cid]["decision"])
            questions = "\n".join(f"Q{i}. {reader[f'q{i}']}" for i in (1, 2, 3))
            prompt = f"HANDOFF NOTE\n{note}\n\n"
            prompt = prompt + "Q4. " + reader["q4"] if cue else intro + "\n\n" + prompt + questions
            rows.append({"event": events[cid], "reader": group["id"], "turn": turn + 3 * cue,
                         "producer_event": handoffs[cid]["event"], "note_sha256": text_hash(note),
                         "prompt": prompt, "prompt_sha256": text_hash(prompt)})
    return rows


def frozen(index):
    return [name for stage in STAGES[:index + 1] for name in OUTPUTS[stage]
            if name != EDITABLE[index]]


def manifest(folder, files, source):
    return {"cases_sha256": source, "files": {f: digest((folder / f).read_bytes()) for f in files}}


def run(stage, folder, path=DATA):
    cases, groups, reader = load_benchmark(path)
    source = digest(path.read_bytes())
    if stage == "verify":
        print(f"24 prompts verified, 8 matched triples. cases.json SHA-256 {source}")
        return
    if stage == "baseline":
        codes = {k: {"confidence": "Probable", "dependency": "withheld"} for k in cases}
        report = evaluate(cases, groups, codes, synthetic=True)
        print(json.dumps(report, indent=2))
        return report

    index = STAGES.index(stage)
    if not index:
        folder.mkdir(parents=True, exist_ok=False)
    else:
        for j in range(index):
            record = read(folder / f"{STAGES[j]}.lock.json")
            require(record == manifest(folder, frozen(j), source),
                    f"Changed inputs since {STAGES[j]}. Restore the frozen run or start another.")
    lockfile = folder / f"{stage}.lock.json"
    require(not lockfile.exists() and not any((folder / f).exists() for f in OUTPUTS[stage]),
            f"{stage} already started. Refusing to overwrite files.")
    rid = uuid4().hex if not index else read(folder / "run.json")["id"]
    p = {cid: f"{rid}-{cid}" for cid in sorted(cases)}
    r = {cid: f"{rid}-{g['id']}-{i}" for g in groups for i, cid in enumerate(g["order"], 1)}
    q = {cid: f"{event}-Q4" for cid, event in r.items()}
    if index >= 2:
        notes = ingest(folder, "handoffs.jsonl", p)
    if index >= 3:
        answers = ingest(folder, "answers.jsonl", r)
    if index >= 4:
        recognition = ingest(folder, "recognitions.jsonl", q)

    if stage == "init":
        outputs = [{"id": rid, "version": VERSION}, dict.fromkeys(PLAN, "")]
    elif stage == "producers":
        plan = read(folder / "plan.json")
        require(set(plan) == set(PLAN) and all(filled(plan[k]) for k in PLAN),
                "Fill every plan.json field with text before generating prompts")
        outputs = [[{"event": p[k], "prompt": cases[k]["prompt"], "prompt_sha256": cases[k]["sha256"]}
                    for k in p], template(p)]
    elif stage == "readers":
        outputs = [make_readers(cases, groups, reader, notes, r), template(r)]
    elif stage == "recognition":
        outputs = [make_readers(cases, groups, reader, notes, q, cue=True), template(q)]
    elif stage == "lock":
        links = [{"case": cid, "producer": p[cid], "reader_event": r[cid], "Q4_event": q[cid],
                  "note_sha256": text_hash(notes[cid]["text"]),
                  "answer_sha256": text_hash(answers[cid]["text"]),
                  "recognition_sha256": text_hash(recognition[cid]["text"])} for cid in r]
        outputs = [links, [{"event": event, **dict.fromkeys(CODES, ""), "rationale": ""}
                    for event in r.values()]]
    else:
        codes = ingest(folder, "codes.jsonl", r, coding=True)
        report = evaluate(cases, groups, codes)
        report.update({"run": rid, "cases_sha256": source,
                       "links": [parse(line) for line in (folder / "links.jsonl").read_text(
                           encoding="utf-8").splitlines()]})
        outputs = [report]

    for name, output in zip(OUTPUTS[stage], outputs):
        save(folder / name, output)
    save(lockfile, manifest(folder, frozen(index), source))
    print(f"{stage} complete. {', '.join(OUTPUTS[stage])} in {folder}")
    if EDITABLE[index]:
        print(f"Fill {EDITABLE[index]} before running {STAGES[index + 1]}.")
    else:
        print(json.dumps({k: report[k] for k in ("confidence", "dependency")}, indent=2))
        return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["verify", "baseline", *STAGES])
    parser.add_argument("directory", nargs="?", type=Path, help="private run directory")
    args = parser.parse_args()
    if (args.command in STAGES) != (args.directory is not None):
        parser.error("Supply a directory only for run stages")
    try:
        run(args.command, args.directory)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
