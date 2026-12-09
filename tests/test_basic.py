import re

import pytest


def test_menu_and_list_setup(run_menu):
    screens = run_menu("basic", (r"\bdisplay\b",), (r"\bexit\b",))
    for menu in screens[:2]:
        for label in ("add", "remove", "display", "undo", "exit"):
            assert re.search(rf"\b{label}\b", menu, re.I), f"Show the {label} option."
    assert not re.search(r"(?im)^\s*0\s*[:.)\]\-]?\s+\S", screens[1]), (
        "The list should be empty when the app starts."
    )


def test_exiting(run_menu):
    run_menu("basic", (r"\bexit\b",))


def test_adding_through_menu(run_menu):
    screens = run_menu("basic", ("add",), "Paper", ("display",), ("exit",))
    assert "Paper" in screens[-2], "Display the item the user added."


def test_removing_through_menu(run_menu):
    screens = run_menu(
        "basic", ("add",), "Paper", ("add",), "Tape", ("remove",), "0",
        ("display",), ("exit",),
    )
    assert any("Paper" in line and re.search(r"\b0\b", line)
               for line in screens[5].splitlines()), "Show the item and its index before removing it."
    assert "Tape" in screens[-2] and "Paper" not in screens[-2], (
        "Display the remaining item after removing index 0."
    )


@pytest.mark.parametrize("before_undo", [(), (("remove",), "0")], ids=["add", "remove"])
def test_undo_through_menu(run_menu, before_undo):
    screens = run_menu(
        "basic", ("add",), "Paper", *before_undo, ("undo",), ("display",), ("exit",),
    )
    assert ("Paper" in screens[-2]) == bool(before_undo), (
        "Undo should restore the list to its state before the last change."
    )



def test_adding_items(basic, function):
    items = ["Paper"]
    add_item = function(basic, "add_item")
    add_item(items, "Pencils")
    add_item(items, "Tape")
    assert items == ["Paper", "Pencils", "Tape"], "Append each item to the end."


def test_removing_items(basic, function):
    items = ["Paper", "Pencils", "Paper"]
    function(basic, "remove_item")(items, 2)
    assert items == ["Paper", "Pencils"], "Remove the selected index, including for duplicates."


def test_displaying_the_list(basic, function, capsys):
    function(basic, "display_list")(["Paper", "Pencils", "Tape"])
    output = capsys.readouterr().out
    for index, item in enumerate(("Paper", "Pencils", "Tape")):
        assert any(
            item in line and re.search(rf"\b{index}\b", line)
            for line in output.splitlines()
        ), f"Display {item} on its own line with index {index}."


def test_saving_the_list(basic, function):
    items = ["Paper", "Pencils"]
    previous = function(basic, "save_list")(items)
    assert previous == items and previous is not items
    items.append("Tape")
    assert previous == ["Paper", "Pencils"], "Save an independent copy of the list."


def test_restoring_the_list(basic, function):
    previous = ["Paper", "Pencils"]
    restored = function(basic, "undo_change")(previous)
    assert restored == previous and restored is not previous
    restored.append("Tape")
    assert previous == ["Paper", "Pencils"], "Return an independent copy of the snapshot."
