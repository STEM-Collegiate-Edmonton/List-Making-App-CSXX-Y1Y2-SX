from collections import deque
from pathlib import Path
import runpy

import pytest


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

