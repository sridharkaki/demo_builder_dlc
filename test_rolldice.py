"""Tests for rolldice (stdlib unittest, no third-party dependencies)."""

import io
import random
import unittest
from contextlib import redirect_stderr, redirect_stdout

import rolldice


class ParseTests(unittest.TestCase):
    def test_simple_sides_defaults_count_one(self):
        self.assertEqual(rolldice.parse("d20"), (1, 20, 0))
        self.assertEqual(rolldice.parse("D20"), (1, 20, 0))

    def test_explicit_count(self):
        self.assertEqual(rolldice.parse("2d6"), (2, 6, 0))

    def test_positive_and_negative_modifier(self):
        self.assertEqual(rolldice.parse("2d6+3"), (2, 6, 3))
        self.assertEqual(rolldice.parse("2d6-3"), (2, 6, -3))
        self.assertEqual(rolldice.parse("2d6 + 3"), (2, 6, 3))

    def test_surrounding_whitespace(self):
        self.assertEqual(rolldice.parse("  1d4+1  "), (1, 4, 1))

    def test_boundary_count_and_sides_one(self):
        self.assertEqual(rolldice.parse("1d1"), (1, 1, 0))

    def test_count_at_upper_bound_ok(self):
        self.assertEqual(rolldice.parse(f"{rolldice.MAX_COUNT}d1"),
                         (rolldice.MAX_COUNT, 1, 0))

    def test_count_over_upper_bound_rejected(self):
        with self.assertRaises(rolldice.NotationError):
            rolldice.parse(f"{rolldice.MAX_COUNT + 1}d1")

    def test_oversized_integer_string_rejected_not_crash(self):
        huge = "9" * 100000
        for value in (f"{huge}d6", f"d{huge}", f"1d6+{huge}"):
            with self.subTest(value=value[:12] + "..."):
                with self.assertRaises(rolldice.NotationError):
                    rolldice.parse(value)

    def test_invalid_notation(self):
        bad = ["", "d", "x", "1d", "d0", "0d6", "0d0", "-1d6", "1d6+",
               "1d6+x", "1d-6", "2 d 6", "foo", "d20 extra", None]
        for value in bad:
            with self.subTest(value=value):
                with self.assertRaises(rolldice.NotationError):
                    rolldice.parse(value)


class RollTests(unittest.TestCase):
    def test_rolls_within_bounds_and_total(self):
        rng = random.Random(1234)
        for _ in range(200):
            result = rolldice.roll("3d6+2", rng)
            self.assertEqual(result.count, 3)
            self.assertEqual(result.sides, 6)
            self.assertEqual(len(result.rolls), 3)
            for value in result.rolls:
                self.assertTrue(1 <= value <= 6)
            self.assertEqual(result.total, sum(result.rolls) + 2)

    def test_d1_always_one(self):
        rng = random.Random(0)
        for _ in range(20):
            self.assertEqual(rolldice.roll("5d1", rng).rolls, [1] * 5)

    def test_seeded_rng_is_deterministic(self):
        a = rolldice.roll("4d6+1", random.Random(99)).rolls
        b = rolldice.roll("4d6+1", random.Random(99)).rolls
        self.assertEqual(a, b)

    def test_default_rng_used_when_none(self):
        result = rolldice.roll("1d6")
        self.assertTrue(1 <= result.rolls[0] <= 6)

    def test_invalid_notation_raises(self):
        with self.assertRaises(rolldice.NotationError):
            rolldice.roll("not-dice")


class CliTests(unittest.TestCase):
    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = rolldice.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_no_args_returns_two_and_usage_on_stderr(self):
        code, out, err = self.run_cli([])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("usage", err)

    def test_help_returns_zero(self):
        for flag in ("-h", "--help"):
            with self.subTest(flag=flag):
                code, out, err = self.run_cli([flag])
                self.assertEqual(code, 0)
                self.assertIn("usage", out)
                self.assertEqual(err, "")

    def test_valid_roll_output_shape(self):
        code, out, err = self.run_cli(["2d6+3"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertTrue(out.startswith("2d6+3: "), out)
        self.assertIn(" = ", out)
        total = int(out.strip().split(" = ")[-1])
        self.assertTrue(2 + 3 <= total <= 12 + 3, out)

    def test_invalid_input_returns_one_and_reports_stderr(self):
        code, out, err = self.run_cli(["not-dice"])
        self.assertEqual(code, 1)
        self.assertIn("error:", err)

    def test_invalid_among_valid_still_processes_valid(self):
        code, out, err = self.run_cli(["d1", "nope", "d1"])
        self.assertEqual(code, 1)
        self.assertEqual(out.count(" = "), 2)
        self.assertIn("error:", err)


if __name__ == "__main__":
    unittest.main()
