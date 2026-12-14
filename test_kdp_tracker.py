"""Tests for date and money math in the KDP preorder tracker.

Run offline: python -m unittest test_kdp_tracker.py
"""

import unittest
from datetime import date

from kdp_tracker import (
    to_cents,
    format_currency,
    royalty_estimate,
    parse_date,
    format_date,
    days_between,
    days_until,
    KDPError,
)


class MoneyMathTests(unittest.TestCase):
    def test_to_cents_whole_dollars(self):
        self.assertEqual(to_cents("10"), 1000)
        self.assertEqual(to_cents(10), 1000)

    def test_to_cents_cents(self):
        self.assertEqual(to_cents("12.34"), 1234)
        self.assertEqual(to_cents("0.99"), 99)
        self.assertEqual(to_cents("0.01"), 1)

    def test_to_cents_rounds_half_up(self):
        self.assertEqual(to_cents("12.345"), 1235)
        self.assertEqual(to_cents("12.344"), 1234)

    def test_to_cents_negative(self):
        self.assertEqual(to_cents("-5.50"), -550)

    def test_format_currency_positive(self):
        self.assertEqual(format_currency(1234), "$12.34")
        self.assertEqual(format_currency(1000), "$10.00")
        self.assertEqual(format_currency(99), "$0.99")
        self.assertEqual(format_currency(5), "$0.05")

    def test_format_currency_negative(self):
        self.assertEqual(format_currency(-550), "-$5.50")
        self.assertEqual(format_currency(-100), "-$1.00")

    def test_royalty_estimate_whole(self):
        # $9.99 = 999 cents, 70% rate -> 699.3 -> 699 cents per order, x 3 = 2097
        self.assertEqual(royalty_estimate("9.99", 70, 3), 2097)

    def test_royalty_estimate_zero_orders(self):
        self.assertEqual(royalty_estimate("9.99", 70, 0), 0)

    def test_royalty_estimate_zero_rate(self):
        self.assertEqual(royalty_estimate("9.99", 0, 10), 0)


class DateMathTests(unittest.TestCase):
    def test_parse_date_valid(self):
        self.assertEqual(parse_date("2026-10-01"), date(2026, 10, 1))
        self.assertEqual(parse_date("2026-12-31"), date(2026, 12, 31))

    def test_parse_date_invalid_raises(self):
        with self.assertRaises(KDPError):
            parse_date("not-a-date")
        with self.assertRaises(KDPError):
            parse_date("10-01-2026")

    def test_format_date(self):
        self.assertEqual(format_date(date(2026, 10, 1)), "2026-10-01")

    def test_days_between(self):
        self.assertEqual(days_between(date(2026, 10, 1), date(2026, 10, 5)), 4)
        self.assertEqual(days_between(date(2026, 10, 5), date(2026, 10, 1)), -4)
        self.assertEqual(days_between(date(2026, 10, 1), date(2026, 10, 1)), 0)

    def test_days_until_future(self):
        # Deterministic relative to a fixed date would be better, but this
        # just checks it returns an int for a future date.
        result = days_until("2030-01-01")
        self.assertIsInstance(result, int)
        self.assertGreater(result, 0)

    def test_days_until_past(self):
        result = days_until("2000-01-01")
        self.assertIsInstance(result, int)
        self.assertLess(result, 0)


if __name__ == "__main__":
    unittest.main()
