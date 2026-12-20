# Find Folder

Plugin for [Autodesk Flame](http://www.autodesk.com/products/flame)

Filter subdirectories of the current directory in Media Hub Files.  Useful when a directory contains a *LARGE* number of subdirectories.

![screenshot](screenshot.png)

## Compatibility
|Release Version|Flame Version|
|---|---|
|v3.X.X|Flame 2025 and up|
|v2.X.X|Flame 2022 up to 2024.2|
|v1.X.X|Flame 2021 up to 2021.2|

## Installation
Download the latest release from [Github](https://github.com/khanrahan/find-folder/releases).

Extract the zip and copy the `find-folder-#.#.#/` folder to the appropriate location below:

### Flame 2025 and newer
To make available to all users on the workstation, copy the folder to `/opt/Autodesk/shared/python/`

For specific users, copy the folder to the appropriate path below...
|Platform|Path|
|---|---|
|Linux|`/home/<user_name>/flame/python/`|
|Mac|`/Users/<user_name>/Library/Preferences/Autodesk/flame/python/`|

**Upgrading from an earlier v3.X.X release?** Delete the old single `find_folder.py` from your python folder first.  Otherwise Flame loads both copies and the menu item shows up twice.

### Flame 2021 up to 2024.2
These versions use the older v1.X.X and v2.X.X releases, which are a single script.

To make available to all users on the workstation, copy the script to `/opt/Autodesk/shared/python/`

For specific users, copy the script to `/opt/Autodesk/user/<user name>/python/`

### Last Step
Finally, inside of Flame, go to Flame (fish) menu `->` Python `->` Rescan Python Hooks

## Menus
 - Right-click selected folder in Media Hub Files -> `Find...` -> `Find Folder`

## Acknowledgments
PySide widgets from [pyflame-lib-knhn](https://github.com/khanrahan/pyflame-lib-knhn)
