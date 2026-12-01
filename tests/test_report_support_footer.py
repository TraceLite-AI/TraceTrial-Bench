from __future__ import annotations

import io
import os
import unittest
from unittest import mock

from tracetrial_bench import cli


class _Stream(io.StringIO):
    def __init__(self, tty: bool) -> None:
        super().__init__()
        self._tty = tty

    def isatty(self) -> bool:
        return self._tty


def _footer_output(tty: bool, env: dict[str, str]) -> str:
    stream = _Stream(tty)
    with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(cli.sys, "stderr", stream):
        cli._print_support_footer()
    return stream.getvalue()


class SupportFooterTest(unittest.TestCase):
    def test_shown_on_interactive_terminal(self) -> None:
        output = _footer_output(tty=True, env={})
        self.assertIn("arXiv:2610.32285", output)
        self.assertIn("TRACETRIAL_NO_FOOTER=1", output)

    def test_hidden_when_stderr_is_not_a_terminal(self) -> None:
        self.assertEqual(_footer_output(tty=False, env={}), "")

    def test_hidden_when_opted_out(self) -> None:
        self.assertEqual(_footer_output(tty=True, env={"TRACETRIAL_NO_FOOTER": "1"}), "")

    def test_hidden_in_ci(self) -> None:
        self.assertEqual(_footer_output(tty=True, env={"CI": "true"}), "")

    def test_report_keeps_stdout_to_the_report_path(self) -> None:
        stdout, stderr = _Stream(True), _Stream(True)
        args = mock.Mock(run_dir="run")
        with (
            mock.patch.dict(os.environ, {}, clear=True),
            mock.patch.object(cli, "generate_trace_report", return_value="run/report.html"),
            mock.patch.object(cli.sys, "stdout", stdout),
            mock.patch.object(cli.sys, "stderr", stderr),
        ):
            self.assertEqual(cli._report(args), 0)
        self.assertEqual(stdout.getvalue(), "run/report.html\n")
        self.assertIn("Found this useful?", stderr.getvalue())

    def test_failed_report_shows_no_footer(self) -> None:
        stderr = _Stream(True)
        args = mock.Mock(run_dir="run")
        with (
            mock.patch.dict(os.environ, {}, clear=True),
            mock.patch.object(cli, "generate_trace_report", side_effect=ValueError("bad run")),
            mock.patch.object(cli.sys, "stderr", stderr),
        ):
            self.assertEqual(cli._report(args), 1)
        self.assertEqual(stderr.getvalue(), "error: bad run\n")


if __name__ == "__main__":
    unittest.main()
