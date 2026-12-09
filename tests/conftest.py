from collections import deque
from pathlib import Path

import pytest

from program_loader import load_program


RUBRIC = {
    "basic": {
        "Adding Items": (2, ('test_adding_items',)),
        "Removing Items": (2, ('test_removing_items',)),
        "Displaying the List": (2, ('test_displaying_the_list',)),
        "Saving the List": (2, ('test_saving_the_list',)),
        "Restoring the List": (2, ('test_restoring_the_list',)),
        "Menu and List Setup": (1, ('test_menu_and_list_setup',)),
        "Adding Through the Menu": (1, ('test_adding_through_menu',)),
        "Removing Through the Menu": (1, ('test_removing_through_menu',)),
        "Undo Through the Menu": (2, ('test_undo_through_menu',)),
        "Exiting": (1, ('test_exiting',)),
    },
    "advanced": {
        "Replace Item": (1, ("test_replacing_items", "test_replacing_through_menu")),
        "Complete Item": (1, ("test_completing_items", "test_undoing_completion")),
        "Separate List View": (1, ("test_viewing_lists",)),
        "Input Validation and Error Handling": (1, ("test_invalid_menu_choice", "test_validation_and_error_handling")),
    },
}


def rubric_key(nodeid):
    path, _, test = nodeid.partition("::")
    return Path(path).stem.removeprefix("test_"), test.partition("[")[0]


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield
    level, test = rubric_key(item.nodeid)
    if report.failed:
        for title, (marks, tests) in RUBRIC.get(level, {}).items():
            if test in tests:
                unit = "mark" if marks == 1 else "marks"
                report.sections.append(("RUBRIC", f"{level.title()} — {title} ({marks} {unit})"))
    return report


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_terminal_summary(terminalreporter):
    result = yield
    reports = {}
    for outcome in ("passed", "failed", "error", "skipped", "xfailed", "xpassed"):
        for report in terminalreporter.stats.get(outcome, ()):
            reports.setdefault(rubric_key(report.nodeid), []).append(report)

    deselected = {rubric_key(item.nodeid) for item in terminalreporter.stats.get("deselected", ())}
    terminalreporter.section("RUBRIC")
    for level, criteria in RUBRIC.items():
        if not any(key[0] == level for key in reports):
            continue
        terminalreporter.write_line(level.title())
        earned = 0
        available = 0
        complete_suite = True
        for title, (marks, tests) in criteria.items():
            keys = [(level, test) for test in tests]
            cases = [report for key in keys for report in reports.get(key, ())]
            available += marks
            if not cases or any(key not in reports or key in deselected for key in keys):
                complete_suite = False
                terminalreporter.write_line(f"  INCOMPLETE  {title}: —/{marks}")
                continue
            passed = all(report.passed and not getattr(report, "wasxfail", False) for report in cases)
            points = marks if passed else 0
            earned += points
            status = "PASS" if passed else "REVIEW"
            terminalreporter.write_line(f"  {status}  {title}: {points:g}/{marks:g}")
        if complete_suite:
            terminalreporter.write_line(f"  {level.title()} total: {earned:g}/{available:g}")
    return result


@pytest.fixture
def basic(monkeypatch, capsys):
    program = load_program("basic", monkeypatch)
    capsys.readouterr()
    return vars(program)


@pytest.fixture
def advanced(monkeypatch, capsys):
    program = load_program("advanced", monkeypatch)
    capsys.readouterr()
    return vars(program)


@pytest.fixture
def function():
    def get(namespace, name):
        candidate = namespace.get(name)
        assert callable(candidate), f"Define {name}() as specified in the README."
        return candidate

    return get

@pytest.fixture
def run_menu(capsys, monkeypatch):
    import re

    def run(level, *steps):
        pending = deque(steps)
        screens = []

        def choose(prompt=""):
            screen = capsys.readouterr().out + str(prompt)
            screens.append(screen)
            step = pending.popleft() if pending else None
            assert step is not None, f"The app asked for unexpected input.\n{screen}"
            if isinstance(step, str):
                return step
            if callable(step):
                return step(screen, pending, labeled_choice)
            return labeled_choice(screen, step[0])

        def labeled_choice(screen, label):
            for line in screen.splitlines():
                match = re.match(r"^\s*([\w-]+)(?:\s*[.)\]:=-]\s*|\s+)(.+)$", line)
                if match and re.search(label, match[2], re.I):
                    return match[1]
            pytest.fail(f"Show a labeled choice for {label!r}. Menu seen:\n{screen}")

        monkeypatch.setattr("builtins.input", choose)
        load_program(level, monkeypatch, direct=True)
        assert not pending, "The app exited before completing the session."
        return screens + [capsys.readouterr().out]

    return run

