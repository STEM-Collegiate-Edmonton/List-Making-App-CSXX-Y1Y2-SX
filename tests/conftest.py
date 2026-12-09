from collections import defaultdict, deque
from pathlib import Path
import runpy

import pytest


RUBRIC = {
    "test_menu_and_list_setup": ("Basic", "Menu and List Setup", 2),
    "test_adding_items": ("Basic", "Adding Items", 3),
    "test_adding_through_menu": ("Basic", "Adding Items", 3),
    "test_removing_items": ("Basic", "Removing Items", 3),
    "test_removing_through_menu": ("Basic", "Removing Items", 3),
    "test_displaying_the_list": ("Basic", "Displaying the List", 2),
    "test_undo": ("Basic", "Undo", 4),
    "test_undo_through_menu": ("Basic", "Undo", 4),
    "test_exiting": ("Basic", "Exiting", 2),
    "test_replacing_items": ("Advanced", "Replacing Items", 1),
    "test_completing_items": ("Advanced", "Completing Items", 1),
    "test_viewing_lists": ("Advanced", "Viewing Lists", 1),
    "test_validation_and_error_handling": ("Advanced", "Validation and Error Handling", 1),
}


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield
    criterion = RUBRIC.get(item.name.split("[", 1)[0])
    if criterion and report.failed and report.when in ("setup", "call"):
        level, title, marks = criterion
        unit = "mark" if marks == 1 else "marks"
        report.sections.append(("RUBRIC", f"{level} — {title} ({marks} {unit})"))
    return report


def pytest_terminal_summary(terminalreporter):
    failures_by_criterion = defaultdict(set)
    for outcome in ("failed", "error"):
        for report in terminalreporter.stats.get(outcome, ()):
            for section, criterion in report.sections:
                if section == "RUBRIC":
                    failures_by_criterion[criterion].add(report.nodeid)

    if failures_by_criterion:
        terminalreporter.section("Rubric criteria to review")
        for criterion, cases in sorted(failures_by_criterion.items()):
            terminalreporter.write_line(criterion)
            for case in sorted(cases):
                terminalreporter.write_line(f"  {case}")


def load_program(level):
    path = Path(__file__).resolve().parents[1] / level / "main.py"
    return runpy.run_path(str(path))


@pytest.fixture
def basic():
    return load_program("basic")


@pytest.fixture
def advanced():
    return load_program("advanced")


@pytest.fixture
def function():
    def get(namespace, name):
        candidate = namespace.get(name)
        assert callable(candidate), f"Define {name}() as specified in the README."
        return candidate

    return get

@pytest.fixture
def run_menu(function, capsys, monkeypatch):
    import re

    def run(namespace, *steps):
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
                match = re.match(r"^\s*([\w-]+)\s*[.)\]:=-]\s*(.+)$", line)
                if match and re.search(label, match[2], re.I):
                    return match[1]
            pytest.fail(f"Show a labeled choice for {label!r}. Menu seen:\n{screen}")

        monkeypatch.setattr("builtins.input", choose)
        try:
            function(namespace, "main")()
        except SystemExit as exit_request:
            assert exit_request.code in (0, None), "Exit should end the program normally."
        assert not pending, "The app exited before completing the session."
        return screens + [capsys.readouterr().out]

    return run

