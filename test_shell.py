import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock
from contextlib import chdir, redirect_stdout
import io
import synthvoice as sv


class Shell(unittest.TestCase):
    def test_templates(self):
        for q in sv.EXAMPLES:
            self.assertTrue(sv.preview(sv.plan(q)[1]))
        self.assertEqual(sv.plan("Mostre os últimos 7 commits.")[1][0][-1], "7")

    def test_unknown(self):
        for q in ("git", "rm -rf /", "buscar a\nb", "delete containers"):
            with self.assertRaises(ValueError):
                sv.plan(q)

    def test_literal(self):
        with tempfile.TemporaryDirectory() as d, chdir(d):
            term = "-x; $(touch BAD)"
            Path("one").write_text(term)
            self.assertIn(term, sv.run(sv.plan("buscar " + term)[1])[0])
            self.assertFalse(Path("BAD").exists())
            self.assertEqual(sv.run(sv.plan("buscar absent")[1]), ["Nenhum resultado."])

    def test_logs(self):
        with tempfile.TemporaryDirectory() as d, chdir(d):
            Path("app.log").write_text("fatal\nok\nERROR\n")
            Path("empty.log").touch()
            self.assertEqual(sv.run(sv.plan("2")[1]), ["2 ./app.log"])

    def test_cancel(self):
        with patch("builtins.input", side_effect=["1", "", "/q"]), \
             patch.object(sv, "run") as run, redirect_stdout(io.StringIO()):
            sv.main()
            run.assert_not_called()

    def test_voice(self):
        with patch.dict(os.environ, SYNTH_MODEL=__file__), \
             patch.object(sv.sp, "run", side_effect=[None, Mock(stdout="  Status.\n")]) as call:
            self.assertEqual(sv.listen(), "Status.")
            self.assertFalse(Path(call.call_args.args[0][4]).exists())

    def test_escape(self):
        self.assertNotIn("\033", sv.clean("\033[2J"))
