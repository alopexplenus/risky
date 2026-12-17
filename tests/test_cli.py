import io

import pytest

from risky.cli import main, read_question
from risky.config import ENV_VARS


class FakeStdin(io.StringIO):
    def __init__(self, text: str = "", tty: bool = False):
        super().__init__(text)
        self._tty = tty

    def isatty(self) -> bool:
        return self._tty


def run(argv, stdin_text="", tty=False, handler=lambda q: f"ANSWER:{q}"):
    out = io.StringIO()
    code = main(argv, stdin=FakeStdin(stdin_text, tty), stdout=out, handler=handler)
    return code, out.getvalue()


def test_inline_argument():
    code, out = run(["what", "are", "the", "risks?"])
    assert code == 0
    assert out == "ANSWER:what are the risks?\n"


def test_stdin_when_no_argument():
    code, out = run([], stdin_text="  risks of X?\n")
    assert code == 0
    assert out == "ANSWER:risks of X?\n"


def test_argument_wins_over_stdin():
    assert read_question(["inline"], FakeStdin("piped")) == "inline"


def test_no_input_on_tty_is_usage_error(capsys):
    code, out = run([], tty=True)
    assert code == 2
    assert out == ""
    assert "no question" in capsys.readouterr().err


def test_blank_input_is_usage_error():
    code, _ = run([], stdin_text="   \n")
    assert code == 2


def test_handler_error_goes_to_stderr(capsys):
    def boom(_):
        raise RuntimeError("llm unavailable")

    code, out = run(["q"], handler=boom)
    assert code == 1
    assert out == ""
    assert "llm unavailable" in capsys.readouterr().err


def test_verbose_logs_to_stderr_not_stdout(capsys):
    code, out = run(["-v", "q"])
    assert code == 0
    assert out == "ANSWER:q\n"
    assert "question" in capsys.readouterr().err


def test_help_lists_every_env_var(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    for name, _ in ENV_VARS:
        assert name in out
