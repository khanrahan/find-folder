# Find Folder

Autodesk Flame 2025+ plugin (Python 3.11, PySide6). Right-click a folder in
Media Hub Files and filter its subdirectories by a search term; OK navigates
the Media Hub to the chosen subdirectory. It follows the continue-folder layout
(see `../continue-folder/` and the `flame-script-refactor` skill).

## Running things

- Tests: `.venv/bin/python -m pytest -q` (`python` is not on PATH).
- Lint: `ruff check .` (ruff is installed globally, not in `.venv`).
- `flame` and the bundled PySide6 only import inside Flame, so
  `find_folder.py` and the window/widget modules cannot be imported or run
  here. The only test is `tests/test_version.py`, which reads the version
  without importing anything. Say so when a change touches anything else.

## Layout

All modules sit flat in the repo root, prefixed `find_folder_`, because Flame
loads every `find_folder*.py` from one folder.

- `find_folder.py`: entry point and controller (`FindFolder`), the Flame menu
  hook (`get_mediahub_files_custom_ui_actions`, scope function
  `scope_selection_media_hub`), and `TITLE` / `VERSION_INFO` constants. The
  controller keeps `get_folders()` (lists the non-hidden subdirectories of
  `path_source`) and `filter_list()` (hides rows that do not contain the find
  text).
- Windows: `_window_main` (`WindowMain`). It emits Qt signals; the controller
  connects them and pushes data in through properties.
- Widgets: `_pyflame_button`, `_pyflame_colors`, `_pyflame_label`,
  `_pyflame_line_edit`, `_pyflame_list_widget`, `_pyflame_window_message`
  plus `_pyflame_window_mixin` are copies of the pyflame-lib-knhn library
  (`../pyflame-lib-knhn/`), with only their imports renamed
  (`pyflame_*` -> `find_folder_pyflame_*`). Fix them there first, then copy
  across. Buttons have no callback: connect `clicked` to a small method that
  emits the window signal.
- Library copies come from the library's `master` branch. To check one,
  apply the same import renames to the library file and `diff` it against
  the copy; only an empty diff means it is current.
- There are no settings, token stores or presets.

## Conventions

- Module and class names use the same word order: `<script>_<group>_<thing>`
  -> `<Group><Thing>` (`window_main` -> `WindowMain`, `pyflame_button` ->
  `PyFlameButton`). Names put the item first (`rows_selected`, `name_selected`,
  `path_source`).
- Controller handlers are `_on_<thing>_clicked` / `_on_<thing>_change`.
- Style is set in `pyproject.toml`: single quotes, Google docstrings, code
  lines <= 88, docstring lines <= 79.
- Rename files with `git mv`, never a plain move.

## Leave as is

- The `find_folder.py` module docstring is a fixed Flame script header and
  fails D205/D212/D415, so it closes with `# noqa: D205, D212, D415`.
  Don't reformat it.
- The version appears in that header, in `VERSION_INFO` and in
  `pyproject.toml`; the header and `VERSION_INFO` are both required. Bump all
  three together, along with `Update Date`. `tests/test_version.py` checks
  they match.
- `FindFolder._windows` stays a dict keyed `'parent'`, `'main'`. The parent
  comes from `WindowMain.get_flame_parent()`; don't add a controller copy.
