"""Command-line interface.

The question comes from the positional argument or, if absent, from stdin.
The answer is written to stdout; diagnostics go to stderr (DEBUG with --verbose).
"""

import argparse
import logging
import sys
from collections.abc import Callable
from typing import TextIO

from risky.config import ENV_VARS
from risky.orchestrator import analyze

log = logging.getLogger("risky")

MAX_QUESTION_CHARS = 4000  # guards cost and context size; a risk question is a few sentences


def help_epilog() -> str:
    width = max(len(name) for name, _ in ENV_VARS)
    env = "\n".join(f"  {name:<{width}}  {desc}" for name, desc in ENV_VARS)
    return (
        f"environment variables (also read from ./.env; real environment wins):\n{env}\n\n"
        "exit codes:\n  0  success (or question out of scope)\n  1  runtime error\n  2  usage error\n\n"
        'examples:\n  risky "What are the risks of moving our CI to self-hosted runners?"\n'
        '  echo "..." | risky --verbose > report.md'
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="risky",
        description="Answer a business question with a structured multi-agent risk analysis.",
        epilog=help_epilog(),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "question",
        nargs="*",
        help="the question to analyze; read from stdin if omitted",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="print debug info to stderr")
    return parser


def read_question(args: list[str], stdin: TextIO) -> str | None:
    """Inline argument wins; otherwise read piped stdin. Returns None if nothing usable."""
    if args:
        text = " ".join(args)
    elif not stdin.isatty():
        text = stdin.read()
    else:
        return None
    return text.strip() or None


def setup_logging(verbose: bool) -> None:
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    log.handlers[:] = [handler]
    log.setLevel(logging.DEBUG if verbose else logging.WARNING)
    log.propagate = False


def main(
    argv: list[str] | None = None,
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
    handler: Callable[[str], str] = analyze,
) -> int:
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    parser = build_parser()
    ns = parser.parse_args(argv)
    setup_logging(ns.verbose)

    question = read_question(ns.question, stdin)
    if question is None:
        parser.print_usage(sys.stderr)
        print("error: no question given (pass it as an argument or via stdin)", file=sys.stderr)
        return 2

    if len(question) > MAX_QUESTION_CHARS:
        print(f"error: question too long ({len(question)} chars, max {MAX_QUESTION_CHARS})", file=sys.stderr)
        return 2

    log.debug("question: %r", question)
    try:
        answer = handler(question)
    except Exception as exc:  # last-resort guard: keep tracebacks out of normal output
        log.debug("unhandled error", exc_info=True)
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(answer, file=stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
