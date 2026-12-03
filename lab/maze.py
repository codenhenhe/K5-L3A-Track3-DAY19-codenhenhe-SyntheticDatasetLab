"""Grid environment and independent shortest-path verifier."""

import random
import re
from collections import deque
from dataclasses import dataclass


MOVES = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
Position = tuple[int, int]


@dataclass(frozen=True)
class Maze:
    rows: tuple[str, ...]
    start: Position
    goal: Position

    @classmethod
    def from_rows(cls, rows):
        rows = tuple(rows)
        if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
            raise ValueError("Grid must be a nonempty rectangle")

        markers = {"S": [], "G": []}
        for row_number, row in enumerate(rows):
            for column, tile in enumerate(row):
                if tile in markers:
                    markers[tile].append((row_number, column))
                elif tile not in ".#":
                    raise ValueError(f"Invalid tile: {tile!r}")
        if any(len(positions) != 1 for positions in markers.values()):
            raise ValueError("Grid must contain one S and one G")
        return cls(rows, markers["S"][0], markers["G"][0])

    def step(self, position, action):
        """Return the next position and an error code for an invalid move."""
        dr, dc = MOVES[action]
        row, column = position[0] + dr, position[1] + dc
        if not (0 <= row < len(self.rows) and 0 <= column < len(self.rows[0])):
            return position, "out_of_bounds"
        if self.rows[row][column] == "#":
            return position, "wall"
        return (row, column), None

    def neighbors(self, position):
        for action in MOVES:
            neighbor, error = self.step(position, action)
            if error is None:
                yield action, neighbor


def distances_to_goal(maze):
    distances = {maze.goal: 0}
    queue = deque([maze.goal])
    while queue:
        position = queue.popleft()
        for _, neighbor in maze.neighbors(position):
            if neighbor not in distances:
                distances[neighbor] = distances[position] + 1
                queue.append(neighbor)
    return distances


def generate_maze(seed, size):
    if not 3 <= size <= 12:
        raise ValueError("Maze size must be between 3 and 12")

    rng = random.Random(seed)
    for _ in range(200):
        start, goal = rng.sample(range(size * size), 2)
        sr, sc = divmod(start, size)
        gr, gc = divmod(goal, size)
        if abs(sr - gr) + abs(sc - gc) >= size - 1:
            tiles = ["#" if rng.random() < 0.25 else "." for _ in range(size * size)]
            tiles[start], tiles[goal] = "S", "G"
            maze = Maze.from_rows(
                "".join(tiles[offset:offset + size])
                for offset in range(0, len(tiles), size)
            )
            if maze.start in distances_to_goal(maze):
                return maze
    raise RuntimeError(f"Could not generate a solvable maze for seed {seed}")


@dataclass(frozen=True)
class Verdict:
    status: str
    reason: str
    shortest_steps: int
    invalid_step: int | None = None


def verify(maze, answer):
    shortest = distances_to_goal(maze).get(maze.start)
    if shortest is None:
        raise ValueError("Cannot grade an unsolvable maze")

    if not isinstance(answer, str) or not re.fullmatch(r"[UDLR]+", answer):
        return Verdict("FAIL", "invalid_format", shortest)

    position = maze.start
    for index, action in enumerate(answer, start=1):
        position, error = maze.step(position, action)
        if error:
            return Verdict("FAIL", error, shortest, index)
    if position != maze.goal:
        return Verdict("FAIL", "wrong_destination", shortest)
    if len(answer) != shortest:
        return Verdict("FAIL", "nonoptimal_path", shortest)
    return Verdict("PASS", "shortest_path", shortest)
