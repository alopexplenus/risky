"""Opt-in live tests: `--live` calls the real API, `--write-examples` also writes examples/.

Without these options (the default) no test touches the network or writes files.
Live tests must never run in CI (no key, shared budget, non-deterministic answers),
so both options are refused when the CI environment variable is set.
"""

import os

import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--live", action="store_true", help="run tests that call the real OpenAI API (costs money)")
    parser.addoption(
        "--write-examples", action="store_true", help="with live tests: write outputs to examples/ (implies --live)"
    )


def pytest_configure(config: pytest.Config) -> None:
    live = config.getoption("--live") or config.getoption("--write-examples")
    if live and os.environ.get("CI"):
        raise pytest.UsageError("live tests (--live/--write-examples) are local-only and must not run in CI")


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    if config.getoption("--live") or config.getoption("--write-examples"):
        return
    skip = pytest.mark.skip(reason="live API test; run with --live")
    for item in items:
        if "live" in item.keywords:
            item.add_marker(skip)
