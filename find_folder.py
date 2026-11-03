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
from PySide6 import QtCore, QtGui, QtWidgets

from find_folder_pyflame_button import PyFlameButton
from find_folder_pyflame_label import PyFlameLabel
from find_folder_pyflame_line_edit import PyFlameLineEdit
from find_folder_pyflame_list_widget import PyFlameListWidget
from find_folder_pyflame_message_window import PyFlameMessageWindow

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

        self.main_window()

    @staticmethod
    def message(string):
        """Print message to shell window and append global MESSAGE_PREFIX."""
        print(' '.join([MESSAGE_PREFIX, string]))

    def get_folders(self):
        """Return all subdirectories in a folder."""
        walker = os.walk(self.src_path)

        root, dirs, files = next(walker)
        del root
        del files

        results = [d for d in dirs if d[0] != '.']  # results unsorted

        return results

    def main_window(self):
        """Enter search terms, view results, then confirm the selection."""

        def okay_button():
            """Close window and process the artist's selected subdirectory."""
            selected = [
                item for item in self.list_scroll.selectedItems()
                if not item.isHidden()]

            if not selected:
                PyFlameMessageWindow.error(
                    'Select a folder in the list first.',
                    self.window,
                    title=TITLE_VERSION)
                return

            self.window.close()

            self.dest_folder = selected[0].text()
            self.dest_path = os.path.join(self.src_path, self.dest_folder)

            # introduced in flame 2021.2
            flame.mediahub.files.set_path(self.dest_path)

            self.message(f'MediaHub path changed to {self.dest_path}')
            self.message('Done!')

        def cancel_button():
            """Do when cancel button is pressed."""
            self.window.close()
            self.message('Cancelled!')

        def filter_list():
            """Updates the results list when anything is typed in the Find bar."""
            for num in range(self.list_scroll.count()):
                if self.find.text() in self.list_scroll.item(num).text():
                    self.list_scroll.item(num).setHidden(False)
                else:
                    self.list_scroll.item(num).setHidden(True)

        self.window = QtWidgets.QWidget()

        self.window.setMinimumSize(600, 600)
        self.window.setStyleSheet('background-color: #272727')
        self.window.setWindowTitle(TITLE_VERSION)

        # Mac needs this to close the window
        self.window.setAttribute(QtCore.Qt.WA_DeleteOnClose)

        # PyFlameLineEdit class needs this
        self.window.setFocusPolicy(QtCore.Qt.StrongFocus)

        # Center Window
        resolution = QtGui.QGuiApplication.primaryScreen().screenGeometry()

        self.window.move(
                (resolution.width() / 2) - (self.window.frameSize().width() / 2),
                (resolution.height() / 2) - (self.window.frameSize().height() / 2))

        # Label
        self.find_label = PyFlameLabel('Find')

        # Line Edit
        self.find = PyFlameLineEdit('')
        self.find.textChanged.connect(filter_list)

        # List Widget
        self.list_scroll = PyFlameListWidget(self.window)
        self.list_scroll.addItems(self.get_folders())
        self.list_scroll.sortItems()
        self.list_scroll.itemDoubleClicked.connect(okay_button)

        # Buttons
        self.ok_btn = PyFlameButton('Ok', okay_button, button_color='blue')
        self.ok_btn.setAutoDefault(True)  # doesnt make Enter key work

        self.cancel_btn = PyFlameButton('Cancel', cancel_button)

        # Layout
        self.grid = QtWidgets.QGridLayout()
        self.grid.setHorizontalSpacing(10)
        self.grid.setVerticalSpacing(10)

        self.grid.addWidget(self.find_label, 0, 0)
        self.grid.addWidget(self.find, 0, 1)

        self.hbox = QtWidgets.QHBoxLayout()
        self.hbox.addStretch(1)
        self.hbox.addWidget(self.list_scroll)
        self.hbox.addStretch(1)

        self.hbox2 = QtWidgets.QHBoxLayout()
        self.hbox2.addStretch(1)
        self.hbox2.addWidget(self.cancel_btn)
        self.hbox2.addWidget(self.ok_btn)

        self.vbox = QtWidgets.QVBoxLayout()
        self.vbox.setContentsMargins(20, 20, 20, 20)
        self.vbox.addLayout(self.grid)
        self.vbox.addSpacing(20)
        self.vbox.addLayout(self.hbox)
        self.vbox.addSpacing(20)
        self.vbox.addLayout(self.hbox2)

        self.window.setLayout(self.vbox)

        self.window.show()
        return self.window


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
