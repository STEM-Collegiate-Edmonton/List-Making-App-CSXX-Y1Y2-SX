# List Making App Assignment Draft

## Basic Premise

Build a console app in the `basic` directory that manages a list of your choice, such as a shopping list or a reading list. Write and test the list functions first, then use them in the menu.

### Required Functions

| Function | Inputs | Process | Output |
|---|---|---|---|
| `add_item(items, item)` | List, item text | Use `append()` to add the item to the end. | Updates the list. |
| `remove_item(items, index)` | List, valid index | Remove the item at that index. | Updates the list. |
| `display_list(items)` | List | Loop through the list and show each item with its index, starting at `0`. | Prints one line per item. |
| `save_list(items)` | Current list | Use `copy()` to make an independent snapshot. | Returns the snapshot. |
| `undo_change(previous_items)` | Saved snapshot | Copy the snapshot. | Returns the restored list. |

### Menu Options

Run the menu in `main()`. Start with an empty list and repeat the menu until the user exits.

| Option | Action |
|---|---|
| **Add an Item** | Ask for the item text, call `save_list()`, then call `add_item()`. |
| **Remove an Item** | Call `display_list()`, ask for an index, call `save_list()`, then call `remove_item()`. |
| **Display the List** | Call `display_list()` with the current list. |
| **Undo the Previous Change** | If a snapshot exists, make the result of `undo_change()` the current list and clear the snapshot. |
| **Exit** | End the program. |

> Fully completing the Basic Requirements earns **16/20 marks, or 80%**.

## Basic Assessment — 16 Marks

| Assessment Item | Criteria | Marks |
|---|---|---:|
| Menu and List Setup | Begins with an empty list and provides the required menu options while the program is running. | 2 |
| Adding Items | Accepts an item from the user and correctly adds it to the end of the list. | 3 |
| Removing Items | Displays usable indices and removes the item selected by the user. | 3 |
| Displaying the List | Traverses the list and clearly displays each current item. | 2 |
| Undo | Uses an independent copy of the list to correctly restore its state before the most recent add or remove operation. | 4 |
| Exiting | Allows the user to exit the menu and end the program normally. | 2 |
|  | **Total** | **16** |

## Advanced Premise

Extend your Basic app in the `advanced` directory. Keep the Basic features and use two lists to track to-do and completed items. You may start by copying your Basic program.

### Required Functions

| Function | Inputs | Process | Output |
|---|---|---|---|
| `replace_item(todo_items, index, new_item)` | To-do list, valid index, replacement text | Replace the item at that index. | Updates the to-do list. |
| `complete_item(todo_items, completed_items, index)` | Both lists, valid to-do index | Remove the selected item and append it to the completed list. | Updates both lists. |

### Menu Options

| Option | Action |
|---|---|
| **Add or Remove an Item** | Apply the Basic add and remove options to the to-do list. |
| **Replace an Item** | Show the to-do list, ask for an index and new text, then call `replace_item()`. |
| **Check Off an Item** | Show the to-do list, ask for an index, then call `complete_item()`. |
| **Display the List** | Ask which list to show, then call `display_list()` with that list. |
| **Undo the Previous Change** | Save both lists before each change. Use `undo_change()` to restore both lists to their previous state. |

Validate menu choices and indices. Handle input errors so the user can try again without losing the saved undo state.

## Advanced Assessment — 4 Marks

| Assessment Item | Criteria | Marks |
|---|---|---:|
| Replacing Items | Allows the user to select an existing to-do item by index and replace it with a new value. | 1 |
| Completing Items | Correctly moves a selected item from the to-do list into the completed list. | 1 |
| Viewing Lists | Allows the user to separately view both unfinished and completed items. | 1 |
| Validation and Error Handling | Prevents invalid menu choices and indices from crashing the program and allows the user to correct invalid input. | 1 |
|  | **Total** | **4** |

## Testing Before Submission

Use pytest to check your programs before submitting.

You can install `pytest` again for this project with:
```text
pip install pytest
```
You can run your project tests with
```text
pytest tests
```

To run one suite from the assignment folder, use `pytest tests/test_basic.py` for Basic or `pytest tests/test_advanced.py` for Advanced. If a test fails, read the failure message and the rubric criterion it lists.
