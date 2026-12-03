"""Sample maze solutions and publish a graded dataset."""

import argparse
import json
import random
import re
import sys
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from tempfile import NamedTemporaryFile

import ollama_model
from maze import generate_maze, verify


DATASET_PATH = Path(__file__).with_name("dataset.json")


def maze_batch(rng, count, size):
    batch = []
    seen = set()
    for _ in range(50 * count):
        seed = rng.getrandbits(64)
        maze = generate_maze(seed, size)
        if maze.rows not in seen:
            seen.add(maze.rows)
            batch.append((seed, maze))
            if len(batch) == count:
                return batch
    raise ValueError(f"Could not generate {count} distinct {size}×{size} mazes")


def summarize(passed, rejected):
    passed_tasks = {record["task_id"] for record in passed}
    rejected_tasks = {record["task_id"] for record in rejected}
    total = len(passed) + len(rejected)
    return {
        "tasks": len(passed_tasks | rejected_tasks),
        "attempts": total,
        "pass": len(passed),
        "fail": len(rejected),
        "retained": len(passed),
        "pass_rate": len(passed) / total,
        "mixed_outcome_tasks": len(passed_tasks & rejected_tasks),
        "failure_reasons": dict(sorted(Counter(
            record["verdict"]["reason"] for record in rejected
        ).items())),
    }


def extract_answer(response):
    paths = re.findall(r"<path>([^<>]*)</path>", response, flags=re.IGNORECASE)
    tag_count = len(re.findall(r"</?path\b", response, flags=re.IGNORECASE))
    unique_paths = {path.strip() for path in paths}
    # Every tag must belong to a complete pair and all pairs must agree.
    if tag_count == 2 * len(paths) and len(unique_paths) == 1:
        return unique_paths.pop()
    return response.strip()


def build_dataset(config, *, saved_responses=None):
    seed = config["seed"]
    size = config["size"]
    task_count = config["tasks"]
    evaluation = maze_batch(random.Random(f"eval:{seed}"), task_count, size)
    sampling = random.Random(f"sample:{seed}")
    passed, rejected = [], []

    for task_id, (maze_seed, maze) in enumerate(evaluation, start=1):
        for attempt in range(1, config["attempts_per_task"] + 1):
            sample_seed = sampling.getrandbits(31)
            if saved_responses is None:
                response = ollama_model.generate_path(maze, sample_seed, config)
            else:
                response = saved_responses[task_id, attempt]
            answer = extract_answer(response)
            verdict = verify(maze, answer)
            record = {
                "task_id": task_id,
                # Strings preserve 64-bit seeds when the JSON is read by JavaScript.
                "maze_seed": str(maze_seed),
                "attempt": attempt,
                "sample_seed": str(sample_seed),
                "grid": list(maze.rows),
                "raw_response": response,
                "answer": answer,
                "verdict": asdict(verdict),
            }
            (passed if verdict.status == "PASS" else rejected).append(record)
        if saved_responses is None:
            print(f"Graded maze {task_id}/{task_count}", file=sys.stderr)

    return {
        "config": config,
        "summary": summarize(passed, rejected),
        "passed": passed,
        "rejected": rejected,
    }


def audit_dataset(dataset):
    config = dataset["config"]
    responses = {
        (row["task_id"], row["attempt"]): row["raw_response"]
        for row in dataset["passed"] + dataset["rejected"]
    }
    return build_dataset(config, saved_responses=responses) == dataset


def publish(dataset, output):
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent, delete=False) as file:
        temporary = Path(file.name)
        try:
            json.dump(dataset, file, indent=2, ensure_ascii=False)
            file.write("\n")
            file.close()
            temporary.replace(output)
        finally:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    generate = commands.add_parser("generate", help="Run the model and write a graded dataset")
    generate.add_argument("--seed", type=int, default=20)
    generate.add_argument("--size", type=int, choices=range(3, 13), default=3)
    generate.add_argument("--tasks", type=int, default=6)
    generate.add_argument("--attempts", type=int, default=4)
    audit = commands.add_parser("audit", help="Verify the saved attempts and counts offline")
    for command in (generate, audit):
        command.add_argument("--output", type=Path, default=DATASET_PATH)
    args = parser.parse_args()

    try:
        if args.command == "generate":
            if args.tasks < 1 or args.attempts < 1:
                parser.error("--tasks and --attempts must be positive")
            model = ollama_model.MODEL
            config = {
                "backend": "ollama",
                "model": model,
                **ollama_model.model_metadata(model),
                "seed": args.seed,
                "size": args.size,
                "tasks": args.tasks,
                "attempts_per_task": args.attempts,
                "answer_format": "path_tag_normalized",
                "prompt_template": ollama_model.PROMPT_TEMPLATE,
                "options": ollama_model.OPTIONS,
            }
            dataset = build_dataset(config)
            publish(dataset, args.output)
        else:
            dataset = json.loads(args.output.read_text(encoding="utf-8"))
            if not audit_dataset(dataset):
                parser.exit(1, f"Dataset does not match the replay: {args.output}\n")
            print(f"Verified every record and count in {args.output}")
    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(dataset["summary"], indent=2))


if __name__ == "__main__":
    main()
