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


def test_viewing_lists(advanced, run_menu):
    screens = run_menu(
        advanced,
        ("add",), "Pack lunch", ("add",), "Charge laptop",
        ("check off|complete",), "0",
        ("display|view",), ("to.do|unfinished",),
        ("display|view",), ("completed|finished",),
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
def test_validation_and_error_handling(advanced, run_menu, invalid):
    def correct_index(screen, pending, choose):
        if "exit" in screen.lower():
            pending.appendleft("0")
            return choose(screen, "check off|complete")
        return "0"

    screens = run_menu(
        advanced, "invalid menu choice", ("add",), "Pack lunch",
        ("add",), "Charge laptop", ("check off|complete",), invalid,
        correct_index, ("display|view",), ("completed|finished",), ("exit",),
    )
    assert "Pack lunch" in screens[-2] and "Charge laptop" not in screens[-2], (
        "Reject the invalid index, then complete only the item at the corrected index."
    )
