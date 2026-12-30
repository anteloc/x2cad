"""List drawing tasks or summarize anonymized JSONL trial metrics by workflow."""

import argparse
import json
from pathlib import Path
from statistics import median

CASES = json.loads(Path(__file__).with_name("agent-evals.json").read_text())
METRICS = (
    "seconds",
    "first_draft_s",
    "requests",
    "generated_tokens",
    "max_prompt_tokens",
    "tools",
    "edits",
    "model_s",
    "shell_s",
)


def summarize(rows):
    groups = {case: [] for case in CASES}
    for row in rows:
        case = row["case"]
        if (
            case not in groups
            or not isinstance(row["completed"], bool)
            or not isinstance(row["accepted"], bool)
        ):
            raise ValueError(f"Invalid trial for {case}")
        if row["accepted"] and not row["completed"]:
            raise ValueError("An incomplete drawing cannot pass review")
        groups[case].append(row)
    report = {}
    for case, trials in groups.items():
        if not trials:
            continue
        accepted = [t for t in trials if t["accepted"]]
        values = {}
        for metric in METRICS:
            samples = [t[metric] for t in accepted if t.get(metric) is not None]
            if samples:
                values[metric] = median(samples)
        report[case] = {
            "trials": len(trials),
            "completed": sum(t["completed"] for t in trials),
            "accepted": len(accepted),
            "medians": values,
        }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "trials", nargs="*", type=Path, help="One JSONL file per model and revision"
    )
    args = parser.parse_args()
    if not args.trials:
        for name, prompt in CASES.items():
            print(name, prompt, sep="\t")
        return
    results = {}
    for path in args.trials:
        with path.open() as stream:
            results[str(path)] = summarize(json.loads(line) for line in stream if line.strip())
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
