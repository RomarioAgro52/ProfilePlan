"""Unit tests for local inventories. No network or real user files."""
from decimal import Decimal
from io import StringIO
import unittest

from inventory import load_rows, compare, capacity


def rows(body):
    return load_rows(StringIO('id;folders;files;gb\n' + body))


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.items = rows("a;10;12;1,1\nb;5;8;2.0\n")

    def test_decimal_comma(self):
        self.assertEqual(self.items['a'], (10, 12, Decimal('1.1')))

    def test_reserve(self):
        self.assertEqual(capacity(self.items, 20), Decimal('3.72'))

    def test_round_up(self):
        self.assertEqual(capacity(rows('x;1;2;0.01'), 1), Decimal('0.02'))

    def test_reordered(self):
        self.assertEqual(compare(self.items, rows("b;5;8;2\na;10;12;1.10")), [])

    def test_equal_totals(self):
        alt = rows('a;10;11;1.1\nb;5;9;2')
        self.assertEqual(compare(self.items, alt),
                         ['a: files 12 -> 11', 'b: files 8 -> 9'])

    def test_missing_extra(self):
        alt = rows('b;5;8;2\nc;10;12;1.1')
        self.assertEqual(compare(self.items, alt), ['a: missing', 'c: extra'])

    def test_repeated_id(self):
        with self.assertRaises(ValueError):
            rows("x;1;1;1\nx;2;2;2")

    def test_empty(self):
        with self.assertRaises(ValueError):
            rows('')

    def test_bad_rows(self):
        for line in [';3;2;1', 'x;-1;0;0', 'x;1;2;NaN', 'x;4;4;3;1',
                     'x;2;1;', 'x;1;3;1e3', 'x;1;9;-2', 'x;1;9']:
            with self.subTest(line=line), self.assertRaises(ValueError):
                rows(line)

    def test_negative_reserve(self):
        with self.assertRaises(ValueError):
            capacity(self.items, -1)
