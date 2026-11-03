"""
Script Name: Find Folder
Written By: Kieran Hanrahan

Script Version: 3.0.0
Flame Version: 2025

URL: http://github.com/khanrahan/find-folder

Creation Date: 07.22.22
Update Date: 09.05.24

Description:

    Searches for a subdirectory of the current directory in the Media Hub.
    Useful for navigating a folder that contains many many subfolders with long
    names but you have a search term that would quickly find the folder you
    need.

Menus:

    Right-click selected folder in Media Hub Files -> Find... -> Find Folder

To Install:

    For all users, copy this file to:
    /opt/Autodesk/shared/python

    For a specific user, copy this file to:
    /opt/Autodesk/user/<user name>/python
"""


import os
from typing import Any

import flame
from PySide6 import QtWidgets

from find_folder_pyflame_message_window import PyFlameMessageWindow
from find_folder_window_main import WindowMain

TITLE = 'Find Folder'
VERSION_INFO = (3, 0, 0)
VERSION = '.'.join([str(num) for num in VERSION_INFO])
TITLE_VERSION = f'{TITLE} v{VERSION}'
MESSAGE_PREFIX = '[PYTHON]'


class FindFolder:
    """Searches for a subdirectory.

    Find matching subdirectories based on a search string, then navigate to the
    destination subdirectory the artist chooses.
    """

    def __init__(self, selection: tuple) -> None:
        """Create instance and show the window for the selected folder."""
        self._message(TITLE_VERSION)
        self._message(f'Script called from {__file__}')

        self.path_source = selection[0].path

        # Windows
        self._windows = {
            'parent': self._get_flame_parent(),
            'main': None,
        }
        self._windows['main'] = WindowMain(TITLE_VERSION, self._windows['parent'])

        # Window Starting Values
        self._windows['main'].find = ''
        self._windows['main'].names = self.get_folders()

        # Window Signals
        self._windows['main'].signal_find.connect(self._on_find_change)
        self._windows['main'].signal_ok.connect(self._on_ok_clicked)
        self._windows['main'].signal_cancel.connect(self._on_cancel_clicked)

        self._windows['main'].show()

    @staticmethod
    def _message(text: str) -> None:
        """Print message to shell window and prepend global MESSAGE_PREFIX."""
        print(' '.join([MESSAGE_PREFIX, text]))

    @staticmethod
    def _get_flame_parent() -> QtWidgets.QWidget | None:
        """Get the Flame main window QtWidget for use as parent window.

        Searches through all top-level Qt widgets to find the Flame main window
        by its object name 'CF Main Window'.

        Returns:
            The Flame main window QtWidget if found, otherwise None.
        """
        for widget in QtWidgets.QApplication.topLevelWidgets():
            if widget.objectName() == 'CF Main Window':
                return widget
        FindFolder._message('Could not find Flame main window!')
        return None

    def get_folders(self) -> list[str]:
        """Return all subdirectories in a folder."""
        walker = os.walk(self.path_source)

        root, dirs, files = next(walker)
        del root
        del files

        results = [d for d in dirs if d[0] != '.']  # results unsorted

        return results

    def filter_list(self) -> None:
        """Hide the rows of the list that do not contain the find text."""
        main = self._windows['main']
        main.rows_hidden = [main.find not in name for name in main.names]

    def _on_ok_clicked(self) -> None:
        """Handle OK button: close and go to the selected subdirectory."""
        name_selected = self._windows['main'].name_selected

        if name_selected is None:
            PyFlameMessageWindow.error(
                'Select a folder in the list first.',
                self._windows['main'],
                title=TITLE_VERSION)
            return

        self._windows['main'].close()

        folder_destination = name_selected
        path_destination = os.path.join(self.path_source, folder_destination)

        # introduced in flame 2021.2
        flame.mediahub.files.set_path(path_destination)

        self._message(f'MediaHub path changed to {path_destination}')
        self._message('Done!')

    def _on_cancel_clicked(self) -> None:
        """Handle Cancel button: close without changing the Media Hub path."""
        self._windows['main'].close()
        self._message('Cancelled!')

    def _on_find_change(self) -> None:
        """Handle a change to the find text: refilter the list."""
        self.filter_list()


def scope_selection_media_hub(selection: tuple) -> bool:
    """Return bool for whether selection is a single Media Hub Files folder."""
    valid_objects = (flame.PyMediaHubFilesFolder,)

    return len(selection) == 1 and isinstance(selection[0], valid_objects)


def get_mediahub_files_custom_ui_actions() -> list[dict[str, Any]]:
    """Add right click menu item to Media Hub Files."""
    menu_name = 'Find...'
    action = {
        'name': 'Find Folder',
        'isVisible': scope_selection_media_hub,
        'execute': FindFolder,
        'minimumVersion': '2025'
    }
    menu = {'name': menu_name, 'actions': [action]}
    return [menu]
