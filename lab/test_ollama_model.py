import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import ollama_model
import run
from maze import Maze, verify


class OllamaTests(unittest.TestCase):
    @patch("ollama_model.OPENER.open")
    def test_default_cli_generates_a_dataset_and_audits_it_offline(self, open_request):
        responses = [
            {"models": [{"name": "test-model:4b", "digest": "test-digest"}]},
            {"version": "test-version"},
            {"response": "Final answer\n<path> R or L </path>\n", "done": True},
        ]
        open_request.side_effect = [io.BytesIO(json.dumps(item).encode()) for item in responses]
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            output = Path(tmp) / "dataset.json"
            argv = ["run.py", "generate", "--tasks", "1", "--attempts", "1", "--output", str(output)]
            with (
                patch("sys.argv", argv),
                patch("ollama_model.MODEL", "test-model:4b"),
            ):
                run.main()

            dataset = json.loads(output.read_text(encoding="utf-8"))
            record, = dataset["rejected"]
            self.assertEqual(dataset["config"]["backend"], "ollama")
            self.assertEqual(dataset["config"]["model_digest"], "test-digest")
            self.assertEqual(dataset["config"]["ollama_version"], "test-version")
            self.assertEqual(record["raw_response"], "Final answer\n<path> R or L </path>\n")
            self.assertEqual(record["answer"], "R or L")
            self.assertEqual(record["verdict"]["reason"], "invalid_format")

            requests = [call.args[0] for call in open_request.call_args_list]
            self.assertEqual([request.full_url for request in requests], [
                "http://127.0.0.1:11434/api/tags",
                "http://127.0.0.1:11434/api/version",
                "http://127.0.0.1:11434/api/generate",
            ])
            payload = json.loads(requests[-1].data)
            self.assertEqual(payload["model"], "test-model:4b")
            self.assertFalse(payload["stream"])
            maze = Maze.from_rows(record["grid"])
            self.assertIn("\n".join(maze.rows), payload["prompt"])
            self.assertIn(f"from start {maze.start} to goal {maze.goal}", payload["prompt"])
            self.assertEqual(payload["options"]["seed"], int(record["sample_seed"]))
            self.assertEqual(payload["options"]["num_predict"], 1536)

            with (
                patch("sys.argv", ["run.py", "audit", "--output", str(output)]),
                patch("ollama_model.model_metadata", side_effect=AssertionError),
            ):
                run.main()
            self.assertEqual(open_request.call_count, 3)
            record["verdict"]["status"] = "PASS"
            self.assertFalse(run.audit_dataset(dataset))

    @patch("ollama_model.request_json", return_value={"models": []})
    def test_missing_model_reports_how_to_install_it(self, request):
        with self.assertRaisesRegex(RuntimeError, "ollama pull test-model:4b"):
            ollama_model.model_metadata("test-model:4b")
        request.assert_called_once_with("/api/tags")

    def test_normalizes_tags_and_repeated_identical_paths(self):
        self.assertEqual(run.extract_answer("<PATH> RD </PATH>"), "RD")
        repeated = "<path>RD</path>\nChecked again: <PATH> RD </PATH>"
        self.assertEqual(run.extract_answer(repeated), "RD")
        self.assertEqual(run.extract_answer(" RD\n"), "RD")

    def test_parser_rejects_competing_and_malformed_paths(self):
        cases = (
            "<path>RD</path> or <path>DR</path>",
            "<path>RD</path><path>DR",
            "<path>RD</path><path",
            "<path><path>RD</path></path>",
            "<path>RD</path></path>",
        )
        maze = Maze.from_rows(("S.", ".G"))
        for response in cases:
            with self.subTest(response=response):
                answer = run.extract_answer(response)
                self.assertEqual(verify(maze, answer).status, "FAIL")
