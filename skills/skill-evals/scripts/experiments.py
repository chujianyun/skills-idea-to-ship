#!/usr/bin/env python3
"""Prepare metadata-only routing exercises or swapped blind pairs. No model calls."""
import argparse
import json
import random
import uuid
from pathlib import Path

from eval_workspace import checksum, read, require, summarize, write


def metadata(root):
    lines = (Path(root) / "SKILL.md").read_text(encoding="utf-8").splitlines()
    require(lines and lines[0] == "---" and "---" in lines[1:], "Missing frontmatter")
    fields = {}
    for line in lines[1:lines.index("---", 1)]:
        key, _, value = line.partition(":")
        if key in ("name", "description"):
            value = value.strip().strip("'\"")
            require(value and value[0] not in "|>", "Use single-line name and description")
            fields[key] = value
    require(set(fields) == {"name", "description"}, "Missing name or description")
    return fields


def packets(out, tasks, key):
    out.mkdir(parents=True, exist_ok=False)
    key["packets"] = []
    for task in tasks:
        folder = out / uuid.uuid4().hex
        folder.mkdir()
        write(folder / "request.json", task)
        key["packets"].append({"folder": folder.name, "sha256": checksum(folder / "request.json")})
    write(out / "key.json", key)
    return {"workspace": str(out), "requests": len(tasks)}


def routes(args):
    skills = [metadata(s) for s in args.skills]
    names = [s["name"] for s in skills]
    require(len(set(names)) == len(names), "Duplicate skill name")
    cases = read(args.cases)
    require(isinstance(cases, list) and cases, "Expected nonempty routes array")
    ids, tasks = set(), []
    for case in cases:
        require(isinstance(case, dict), "Expected route object")
        cid = case["id"]
        require(type(cid) in (str, int) and str(cid).strip() and str(cid) not in ids, "Invalid route ID")
        ids.add(str(cid))
        require(case["expected"] in names + [None], "Expected route absent from catalog")
        require(isinstance(case["prompt"], str) and case["prompt"].strip(), "Missing prompt")
        tasks.append({"skills": skills, "prompt": case["prompt"]})
    return packets(args.out, tasks, {"mode": "routes", "cases": cases, "names": names})


def blind(args):
    iteration = args.iteration.resolve()
    result = summarize(args)
    require(not result["errors"], "Invalid iteration")
    runs = [r for r in read(result["benchmark"])["runs"]
            if r["case_id"] == args.case and r["repeat"] == args.repeat]
    require(len(runs) == 2, "Need a candidate and baseline for this case and repeat")
    outputs = []
    for run in runs:
        require(run["status"] == "completed" and not run["errors"], "Need two valid completed runs")
        root = iteration / run["path"] / "outputs"
        file = (root / args.file).resolve()
        require(file.is_relative_to(root.resolve()) and file.is_file(), "Unknown output")
        text = file.read_text(encoding="utf-8")
        require(text.strip(), "Missing content for blind review")
        outputs.append((run["config"], text))
    random.SystemRandom().shuffle(outputs)
    case = next(c for c in read(iteration / "evals.json")["evals"] if str(c["id"]) == args.case)
    common = {"prompt": case["prompt"], "criteria": case.get("scoring", {}).get("dimensions")
              or case["expected_output"]}
    tasks = [{**common, "A": outputs[i][1], "B": outputs[1-i][1]} for i in (0, 1)]
    return packets(args.out, tasks, {"mode": "blind", "order": [pair[0] for pair in outputs],
                                     "case": args.case, "repeat": args.repeat})


def score(args):
    key = read(args.out / "key.json")
    answers = []
    for packet in key["packets"]:
        folder = args.out / packet["folder"]
        require(checksum(folder / "request.json") == packet["sha256"], "Request changed")
        answers.append(read(folder / "answer.json"))
    if key["mode"] == "routes":
        require(len(answers) == len(key["cases"]), "Incomplete route packet list")
        counts = dict(correct=0, missed=0, false_positive=0, wrong_skill=0)
        records = []
        for case, answer in zip(key["cases"], answers):
            actual, target = answer["selected"], case["expected"]
            require(actual in key["names"] + [None], "Unknown skill selection")
            label = ("correct" if actual == target else "missed" if actual is None
                     else "false_positive" if target is None else "wrong_skill")
            counts[label] += 1
            records.append({"id": case["id"], "expected": target, "actual": actual, "result": label})
        return {"mode": "metadata_only", "total": len(records), **counts, "cases": records}
    require(key["mode"] == "blind" and len(answers) == 2, "Invalid blind pair")
    winners = []
    for i, answer in enumerate(answers):
        choice = answer["winner"]
        require(choice in ("A", "B", "tie"), "Use A, B or tie")
        require(isinstance(answer["evidence"], str) and answer["evidence"].strip(), "Missing evidence")
        winners.append("tie" if choice == "tie" else key["order"][i if choice == "A" else 1-i])
    return {"case": key["case"], "repeat": key["repeat"], "observation":
            winners[0] if winners[0] == winners[1] else "inconclusive", "reviews": answers}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    for action in (routes, blind, score):
        sub = commands.add_parser(action.__name__)
        sub.add_argument("--out", type=Path, required=True)
        sub.set_defaults(action=action)
        if action is routes:
            sub.add_argument("--skills", nargs="+", required=True)
            sub.add_argument("--cases", type=Path, required=True)
        if action is blind:
            sub.add_argument("--iteration", type=Path, required=True)
            sub.add_argument("--case", required=True)
            sub.add_argument("--repeat", type=int, default=1)
            sub.add_argument("--file", required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(args.action(args), ensure_ascii=False, indent=2))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(2, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
