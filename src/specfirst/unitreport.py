"""A pytest plugin: what a run did, test by test, for specfirst.unitparts.

    python -m pytest -p specfirst.unitreport --unit-report=FILE --unit-runner=PID ...

FILE gets one JSON object a line, written as it happens, so that a run that is
killed or hangs has said how far it came:

    {"collected": [node IDs], "deselected": n, "skipped": [files and classes skipped whole]}
    {"start": node ID}
    {"end": node ID, "as": [categories], "s": seconds}
    {"warnings": n, "exit": exit status}

The categories are those pytest counts in its last line ("passed", "error",
"xfailed"). The file is an option and not an environment variable: a test that
starts a pytest of its own does not hand it on. PID is the process that started
this one: when it is no longer the parent, the run ends at its next test.
"""

from __future__ import annotations

import json
import os

import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--unit-report", metavar="FILE", help="write what each test did to FILE")
    parser.addoption("--unit-runner", metavar="PID", type=int,
                     help="end at the next test once PID is no longer the parent")


def pytest_configure(config: pytest.Config) -> None:
    path = config.getoption("--unit-report")
    if path:
        config.pluginmanager.register(Report(config, path), "specfirst-unit-report")


class Report:
    def __init__(self, config: pytest.Config, path: str):
        self.config = config
        self.runner = config.getoption("--unit-runner") or os.getppid()
        self.deselected = self.warnings = 0
        self.skipped: list[str] = []
        self.categories: list[str] = []
        self.seconds = 0.0
        self.file = open(path, "w", encoding="utf-8", newline="\n")

    def say(self, **fields: object) -> None:
        self.file.write(json.dumps(fields) + "\n")
        self.file.flush()

    def pytest_deselected(self, items: list[pytest.Item]) -> None:
        self.deselected += len(items)

    def pytest_collectreport(self, report: pytest.CollectReport) -> None:
        if report.skipped:
            self.skipped.append(report.nodeid)

    @pytest.hookimpl(trylast=True)
    def pytest_collection_finish(self, session: pytest.Session) -> None:
        self.say(collected=[item.nodeid for item in session.items], deselected=self.deselected,
                 skipped=self.skipped)

    def pytest_warning_recorded(self) -> None:
        self.warnings += 1

    def pytest_runtest_logstart(self, nodeid: str) -> None:
        if os.getppid() != self.runner:
            # The gate was ended by a signal that did not reach this process.
            pytest.exit("the process that started this part has ended", returncode=3)
        self.categories, self.seconds = [], 0.0
        self.say(start=nodeid)

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        category = self.config.hook.pytest_report_teststatus(report=report, config=self.config)[0]
        if category:
            self.categories.append(category)
        self.seconds += report.duration

    def pytest_runtest_logfinish(self, nodeid: str) -> None:
        self.say(end=nodeid, s=round(self.seconds, 3), **{"as": self.categories})

    @pytest.hookimpl(trylast=True)
    def pytest_sessionfinish(self, exitstatus: int) -> None:
        self.say(warnings=self.warnings, exit=int(exitstatus))
