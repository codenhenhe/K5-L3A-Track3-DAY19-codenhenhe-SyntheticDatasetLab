"""Request maze solutions from a local Ollama server."""

import json
from http.client import IncompleteRead
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener


ENDPOINT = "http://127.0.0.1:11434"
OPENER = build_opener(ProxyHandler({}))
MODEL = "qwen3:4b-instruct"
OPTIONS = {
    "num_ctx": 2048,
    "num_predict": 1536,
    "temperature": 0.7,
    "top_p": 0.8,
}
PROMPT_TEMPLATE = """Find a shortest path from start {start} to goal {goal}.
Coordinates are (row, column), zero-indexed from the top left.
U subtracts 1 from the row. D adds 1 to the row.
L subtracts 1 from the column. R adds 1 to the column.

Grid, from top row to bottom row:
{grid}

A dot is open and # is a wall. Stay inside the grid and avoid every wall.
Keep any reasoning brief. Check that the moves reach the goal by a shortest route.
End with one path enclosed in <path> and </path> tags. Inside the tags, write
only one unbroken string of uppercase U, D, L, and R moves."""


def request_json(path, payload=None):
    request = Request(
        ENDPOINT + path,
        data=json.dumps(payload).encode("utf-8") if payload is not None else None,
        headers={"Content-Type": "application/json"},
    )
    try:
        with OPENER.open(request, timeout=120) as response:
            result = json.load(response)
    except HTTPError as error:
        with error:
            detail = error.read(1024).decode("utf-8", errors="replace")
        raise RuntimeError(f"Ollama HTTP {error.code} at {path}: {detail}") from error
    except (URLError, TimeoutError, ConnectionError, IncompleteRead) as error:
        raise RuntimeError(f"Cannot reach Ollama at {ENDPOINT}. Check `ollama serve`: {error}") from error
    except ValueError as error:
        raise RuntimeError("Ollama returned invalid JSON.") from error
    if not isinstance(result, dict):
        raise RuntimeError(f"Expected a JSON object from Ollama at {path}.")
    return result


def model_metadata(model):
    for installed in request_json("/api/tags")["models"]:
        if model == installed["name"]:
            return {
                "model_digest": installed["digest"],
                "ollama_version": request_json("/api/version")["version"],
            }
    raise RuntimeError(f"Model {model} is unavailable. Run `ollama pull {model}`.")


def generate_path(maze, seed, config):
    prompt = config["prompt_template"].format(
        grid="\n".join(maze.rows), start=maze.start, goal=maze.goal,
    )
    result = request_json("/api/generate", {
        "model": config["model"],
        "prompt": prompt,
        "stream": False,
        "options": {**config["options"], "seed": seed},
    })
    content = result.get("response")
    if result.get("done") is not True or not isinstance(content, str):
        raise RuntimeError("Ollama did not return a complete text response.")
    return content
