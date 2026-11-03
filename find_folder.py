"""
Script Name: Find Folder
Written By: Kieran Hanrahan

Script Version: 3.0.0
Flame Version: 2025

URL: http://github.com/khanrahan/find-folder

Creation Date: 07.22.22
Update Date: 09.05.24

Description:

    Searches for a subdirectory of the current directory in the Media Hub.  Useful for
    navigating a folder that contains many many subfolders with long names but you have
    a search term that would quickly find the folder you need.

Menus:

    Right-click selected folder in Media Hub Files -> Find... -> Find Folder

To Install:

    For all users, copy this file to:
    /opt/Autodesk/shared/python

    For a specific user, copy this file to:
    /opt/Autodesk/user/<user name>/python
"""


import os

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

    def __init__(self, selection):
        """Ensure that only 1 folder is selected by the artist."""
        self.message(TITLE_VERSION)
        self.message(f'Script called from {__file__}')

        self.src_path = selection[0].path

        self.dest_folder = ''
        self.dest_path = ''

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
        self._windows['main'].signal_find.connect(self.filter_list)
        self._windows['main'].signal_ok.connect(self.okay_button)
        self._windows['main'].signal_cancel.connect(self.cancel_button)

        self._windows['main'].show()

    @staticmethod
    def message(string):
        """Print message to shell window and append global MESSAGE_PREFIX."""
        print(' '.join([MESSAGE_PREFIX, string]))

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
        FindFolder.message('Could not find Flame main window!')
        return None

    def get_folders(self):
        """Return all subdirectories in a folder."""
        walker = os.walk(self.src_path)

        root, dirs, files = next(walker)
        del root
        del files

        results = [d for d in dirs if d[0] != '.']  # results unsorted

        return results

    def okay_button(self):
        """Close window and process the artist's selected subdirectory."""
        selected = self._windows['main'].name_selected

        if selected is None:
            PyFlameMessageWindow.error(
                'Select a folder in the list first.',
                self._windows['main'],
                title=TITLE_VERSION)
            return

        self._windows['main'].close()

        self.dest_folder = selected
        self.dest_path = os.path.join(self.src_path, self.dest_folder)

        # introduced in flame 2021.2
        flame.mediahub.files.set_path(self.dest_path)

        self.message(f'MediaHub path changed to {self.dest_path}')
        self.message('Done!')

    def cancel_button(self):
        """Do when cancel button is pressed."""
        self._windows['main'].close()
        self.message('Cancelled!')

    def filter_list(self):
        """Updates the results list when anything is typed in the Find bar."""
        main = self._windows['main']
        main.rows_hidden = [main.find not in name for name in main.names]


def scope_folders(selection):
    """Determine if selection is a folder in the Media Hub > Files tab."""
    valid_objects = (flame.PyMediaHubFilesFolder,)

    return (len(selection) == 1 and isinstance(selection[0], valid_objects))


def get_mediahub_files_custom_ui_actions():
    """Python hook to add custom item to right click menu in MediaHub."""
    return [{'name': 'Find...',
             'actions': [{'name': 'Find Folder',
                          'isVisible': scope_folders,
                          'execute': FindFolder,
                          'minimumVersion': '2025'}]
            }]
