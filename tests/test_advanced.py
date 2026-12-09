import pytest


def test_replacing_items(advanced, function):
    items = ["Pack lunch", "Charge laptop"]
    function(advanced, "replace_item")(items, 1, "Pack bag")
    assert items == ["Pack lunch", "Pack bag"], "Replace only the selected item."


def test_completing_items(advanced, function):
    todo = ["Pack lunch", "Charge laptop", "Pack bag"]
    completed = ["Check weather"]
    function(advanced, "complete_item")(todo, completed, 1)
    assert todo == ["Pack lunch", "Pack bag"], "Remove the selected to-do item."
    assert completed == ["Check weather", "Charge laptop"], "Append it to the completed list."


def test_viewing_lists(run_menu):
    screens = run_menu(
        "advanced",
        ("add",), "Pack lunch", ("add",), "Charge laptop",
        ("check off|complete",), "0",
        ("display|view",), ("to.do|unfinished",),
        ("display|view",), (r"\b(?:completed|finished)\b",),
        ("exit",),
    )
    todo_view = screens[8]
    completed_view = screens[10]
    assert "Charge laptop" in todo_view and "Pack lunch" not in todo_view, (
        "The to-do view should show only unfinished items."
    )
    assert "Pack lunch" in completed_view and "Charge laptop" not in completed_view, (
        "The completed view should show only completed items."
    )



@pytest.mark.parametrize("invalid", ["word", "-1", "99"], ids=["text", "negative", "out-of-range"])
def test_validation_and_error_handling(run_menu, invalid):
    def correct_index(screen, pending, choose):
        if "exit" in screen.lower():
            pending.appendleft("0")
            return choose(screen, "check off|complete")
        return "0"

    screens = run_menu(
        "advanced", ("add",), "Pack lunch",
        ("add",), "Charge laptop", ("check off|complete",), invalid,
        correct_index, ("display|view",), (r"\b(?:completed|finished)\b",), ("exit",),
    )
    assert "Pack lunch" in screens[-2] and "Charge laptop" not in screens[-2], (
        "Reject the invalid index, then complete only the item at the corrected index."
    )


def test_invalid_menu_choice(run_menu):
    run_menu("advanced", "invalid menu choice", ("exit",))


def test_replacing_through_menu(run_menu):
    screens = run_menu(
        "advanced", ("add",), "Pack lunch", ("replace",), "0", "Wash dishes",
        ("display|view",), (r"to.do|unfinished",), ("exit",),
    )
    assert "Wash dishes" in screens[-2] and "Pack lunch" not in screens[-2], (
        "Display the replacement item in the to-do list."
    )


def test_undoing_completion(run_menu):
    screens = run_menu(
        "advanced", ("add",), "Pack lunch", ("add",), "Charge laptop",
        ("check off|complete",), "0", ("undo",),
        ("display|view",), ("to.do|unfinished",),
        ("display|view",), (r"\b(?:completed|finished)\b",), ("exit",),
    )
    assert "Pack lunch" in screens[9] and "Charge laptop" in screens[9], (
        "Undo should restore both items to the to-do list."
    )
    assert "Pack lunch" not in screens[-2], "Undo should also restore the completed list."
