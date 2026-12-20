from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from plan import main


class CliTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.src = Path(tmp.name) / "пример.csv"
        self.src.write_text("id;folders;files;gb\na;1;2;1.25\n", encoding="utf-8-sig")

    def check_run(self, args, expected, fragment):
        buf = StringIO()
        with redirect_stdout(buf), redirect_stderr(buf):
            self.assertEqual(main([str(self.src), *args]), expected)
        self.assertIn(fragment, buf.getvalue())

    def test_exact_capacity(self):
        self.check_run(['--free', '1.50'], 0, 'SPACE OK')

    def test_shortage(self):
        self.check_run(['--free', '1,49'], 1, 'SHORT 0.01')

    def test_tiny_shortage(self):
        self.check_run(['--free', '1.499999'], 1, 'SHORT 0.000001 GB')

    def test_changed(self):
        target = self.src.with_name('packages.csv')
        target.write_text('id;folders;files;gb\na;1;3;1.25\n', encoding='utf-8')
        self.check_run(['--free', '2', '--packages', str(target)], 1, 'a: files 2 -> 3')

    def test_missing_input(self):
        self.src.unlink()
        self.check_run(['--free', '2'], 2, 'ERROR')
