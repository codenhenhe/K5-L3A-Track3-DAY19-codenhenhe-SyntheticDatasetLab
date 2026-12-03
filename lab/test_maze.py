import unittest

from maze import Maze, Verdict, distances_to_goal, generate_maze, verify


class MazeTests(unittest.TestCase):
    def setUp(self):
        self.maze = Maze.from_rows(("S..#.", ".#...", "...#G"))

    def test_expected_verdicts(self):
        cases = {
            "RRDRRD": Verdict("PASS", "shortest_path", 6),
            "RLRRDRRD": Verdict("FAIL", "nonoptimal_path", 6),
            "RRRRDD": Verdict("FAIL", "wall", 6, 3),
            "URRDRRDD": Verdict("FAIL", "out_of_bounds", 6, 1),
            "RR": Verdict("FAIL", "wrong_destination", 6),
            "": Verdict("FAIL", "invalid_format", 6),
            "RRDRRD or RLRRDRRD": Verdict("FAIL", "invalid_format", 6),
        }
        for answer, expected in cases.items():
            with self.subTest(answer=answer):
                self.assertEqual(verify(self.maze, answer), expected)

    def test_accepts_multiple_shortest_paths(self):
        maze = Maze.from_rows(("S.", ".G"))
        for answer in ("RD", "DR"):
            with self.subTest(answer=answer):
                self.assertEqual(verify(maze, answer), Verdict("PASS", "shortest_path", 2))

    def test_rejects_unsolvable_maze(self):
        with self.assertRaisesRegex(ValueError, "unsolvable"):
            verify(Maze.from_rows(("S#G",)), "RR")

    def test_generator_replays_and_produces_solvable_mazes(self):
        for seed in range(10):
            with self.subTest(seed=seed):
                maze = generate_maze(seed, 5)
                self.assertEqual(generate_maze(seed, 5), maze)
                self.assertIn(maze.start, distances_to_goal(maze))


if __name__ == "__main__":
    unittest.main()
